using System.Collections.Generic;
using UnityEngine;

// Orders given to buildings: market, training queues, research and one-off powers.
public partial class Duel {
    public sealed class Hire {
        public string name;
        public int gas,ore,life,shield,damage;
        public float period,range,speed,sight,time,regen;
        public string Price=>(gas>0?gas.ToString("N0")+" gas ":"")+(ore>0?ore.ToString("N0")+" min":"");
    }
    // Types 1-4 carry the numbers of the four hires on the source's Mercenary Center.
    public static readonly Hire[] Mercs={
        new(){name="Gunner",gas=25000,ore=25000,life=40,damage=40296,period=1,range=9,speed=3.05f,sight=9,time=1},
        new(){name="Marksman",gas=100000,ore=35000,life=10240,damage=160000,period=1,range=10,speed=3.15f,sight=9,time=1},
        new(){name="Commander",gas=5000000,ore=1000000,life=20480,damage=524270,period=.2f,range=13,speed=3.25f,sight=9,time=1},
        new(){name="Strider",gas=10000000,ore=2500000,life=100000,shield=100000,damage=3*524270,period=.2f,range=6,speed=3.35f,sight=9,time=1,regen=1000}
    };
    public static readonly Hire[] Transports={
        new(){name="Passenger Car",gas=1024,life=100,speed=3.5f,sight=11,time=3},
        new(){name="Transport Truck",gas=4096,life=1000,speed=4.5f,sight=13,time=6},
        new(){name="Dominion Train",gas=20480,life=10000,speed=5,sight=16,time=10}
    };
    public static readonly Hire[] Researches={
        new(){name="Mercenary Speed I",gas=1000000,ore=250000,time=10},
        new(){name="Mercenary Speed II",gas=5000000,ore=1000000,time=10},
        new(){name="Mercenary Blink",gas=1000000,ore=100000,time=10},
        new(){name="Strider Detection",gas=20000000,time=10}
    };
    // Older panels read the first three hires through these.
    public static readonly int[] HireGas={25000,100000,5000000},HireOre={25000,35000,1000000};
    static readonly Hire constructorHire=new(){name="Automated Miner",ore=1,life=10,speed=3,sight=8,time=5};
    public const int QueueLimit=5,MercLimit=40,ConstructorLimit=5;
    /// <summary>Finished research: speed I, speed II, blink, detection.</summary>
    public readonly bool[] tech=new bool[4];

    static int MercIndex(int op)=>op==157?3:op>=92&&op<=94?op-92:-1;
    /// <summary>Building kind that performs a training order, -1 when it is none.</summary>
    public static int Producer(int op)=>op>=82&&op<=90||op>=153&&op<=156?4:MercIndex(op)>=0||op>=158&&op<=161?7:-1;
    /// <summary>Price and duration of a training order (82-94, 153-161).</summary>
    public static Hire Offer(int op){
        if(op>=82&&op<=90)return minerOffers[op-82];
        if(MercIndex(op)>=0)return Mercs[MercIndex(op)];
        if(op==153)return constructorHire;
        if(op>=154&&op<=156)return Transports[op-154];
        return op>=158&&op<=161?Researches[op-158]:null;
    }
    static readonly Hire[] minerOffers=MinerOffers();
    static Hire[] MinerOffers(){
        var all=new Hire[9];
        for(int i=0;i<9;i++)all[i]=new Hire{name=Miners[i]+" Miner",gas=Wages[i],life=10,speed=4,sight=4,time=TrainTimes[i]};
        return all;
    }
    int Training(int from,int to){
        int n=0;
        foreach(var b in buildings.Values)foreach(int op in b.queue)if(op>=from&&op<=to)n++;
        return n;
    }
    int Fielded(int kind,int level=0){int n=0;foreach(var u in forces)if(u.kind==kind&&(level==0||u.level==level))n++;return n;}
    /// <summary>Why a training order is refused now, "" when it is possible.</summary>
    public string TrainNeed(int op){
        var offer=Offer(op);
        if(offer==null)return "Not available";
        if(op<=90){
            if(op==90&&(Training(90,90)>0||Ludicrous()))return "Limited to one Ludicrous Miner";
            if(Used>=Supply)return "Supply blocked";
        }else if(MercIndex(op)>=0){
            if(Fielded(Merc)+Training(92,94)+Training(157,157)>=MercLimit)return "Limited to "+MercLimit+" mercenaries";
        }else if(op==153){
            if(Fielded(Constructor)+Training(153,153)>=ConstructorLimit)return "Limited to "+ConstructorLimit+" Automated Miners";
        }else if(op<=156){
            if(Fielded(Transport,op-153)+Training(op,op)>0)return "One of each transport";
        }else{
            if(tech[op-158])return "Already researched";
            if(Training(op,op)>0)return "In progress";
            if(op==159&&!tech[0])return "Requires Mercenary Speed I";
        }
        return Afford(offer.gas,offer.ore);
    }
    bool Ludicrous(){foreach(var w in workers)if(w.level==9)return true;return false;}
    void Refund(int op){var offer=Offer(op);rules.minerals+=offer.gas;ore+=offer.ore;}
    bool Enqueue(Unit b,int op){
        string need=b.queue.Count>=QueueLimit?"Queue is full":TrainNeed(op);
        if(need!=""){
            if(op<=90&&Used>=Supply)Warn(Alert.SupplyBlocked,b.p);
            return Deny(op,need);
        }
        var offer=Offer(op);
        rules.minerals-=offer.gas;ore-=offer.ore;
        b.queue.Add(op);
        if(b.queue.Count==1)b.train=b.trainTime=offer.time;
        return true;
    }
    void Train(Unit b,float local){
        if(b.queue.Count==0)return;
        if(b.train>0&&(b.train-=local)>.0001f)return;
        b.train=0;
        int op=b.queue[0];
        if(op>=158&&op<=161)tech[op-158]=true;
        else{
            // Out on the side that is closest to where the unit goes.
            int goal=b.rally>=0?RallyGoal(b):op<=90?NearbyBank(b):-1;
            int cell=op>=154&&op<=156?VehicleExit(b,goal):Exit(b,goal);
            if(cell<0)return;           // walled in: wait for an exit
            if(op<=90)SpawnMiner(b,op-82,cell);
            else{
                Deploy(op,cell);
                var fresh=forces[^1];
                if(b.rally>=0)Command(fresh,1,Wide(fresh)?goal:FieldAt(b.rally)>=0?goal:Muster(b,fresh.id));
            }
        }
        if(op>=158)Raise(Fx.UpgradeDone,b.p,b,op-157,b.kind);
        b.queue.RemoveAt(0);
        b.trainTime=b.queue.Count>0?Offer(b.queue[0]).time:0;
        b.train=b.trainTime;
    }

    // One price for ten minerals, moved by every trade.
    int buyPrice=155,sellPrice=145;
    public int BuyRate=>buyPrice;
    public int SellRate=>sellPrice;
    public float marketCD;
    public static readonly int[] Lots={10,200,4000};
    static readonly int[] slide={5,100,2000};
    /// <summary>Gas charged for a whole lot of 10, 200 or 4000 minerals.</summary>
    public int BuyPrice(int lot)=>lot==0?buyPrice:lot==1?20*buyPrice+950:400*buyPrice+399000;
    /// <summary>Gas paid for a whole lot.</summary>
    public int SellPrice(int lot)=>lot==0?sellPrice:lot==1?sellPrice<=60?200:20*sellPrice-950:Mathf.Max(4000,400*sellPrice-399000);
    bool Trade(Unit market,int op){
        int lot=(op-76)%3,amount=Lots[lot];
        bool buying=op<79;
        if(lot>0&&marketCD>0)return Deny(op,"Market is busy");
        int price=buying?BuyPrice(lot):SellPrice(lot);
        if(buying?!rules.Spend(price):ore<amount)return Deny(op,buying?"Need gas":"Need minerals");
        if(buying){ore+=amount;buyPrice+=slide[lot];sellPrice+=slide[lot];}
        else{
            ore-=amount;rules.minerals+=price;
            buyPrice=Mathf.Max(20,buyPrice-slide[lot]);
            sellPrice=Mathf.Max(10,sellPrice-slide[lot]);
        }
        if(lot>0)marketCD=1;
        Raise(Fx.Trade,market.p,market,buying?amount:-amount,price);
        return true;
    }

    public int pace;
    /// <summary>Match speed. The caller scales real time by it before stepping.</summary>
    public float TimeScale=>pace==2?2:pace==1?1.5f:1;
    bool paceSet;
    /// <summary>Cloak field allowed / active.</summary>
    public bool ninjaOn=true,ninja;
    // A finished structure raises the field while no turret counts.
    void Settle(){
        Score();
        if(ninja||!ninjaOn||points>0||time<60)return;
        ninja=true;Warn(Alert.CloakOn,runner.p);
    }
    public bool sacrificed;
    /// <summary>Why the Sacrifice is refused, "" when possible.</summary>
    public string SacrificeNeed(){
        if(Count(0,Rules.Limit(0))==0)return "Requires Generator Max";
        int walls=0;
        foreach(var b in buildings.Values)if(b.kind==1&&b.level==17&&b.build<=0)walls++;
        return walls==0?"Requires a Power Wall 2":walls>1?"Keep exactly one Power Wall 2":"";
    }
    bool Sacrifice(){
        string need=SacrificeNeed();
        if(need!="")return Deny(151,need);
        Unit wall=null,generator=null;
        foreach(var b in buildings.Values){
            if(b.kind==0)generator=b;
            else if(b.kind==1&&b.level==17&&b.build<=0)wall=b;
        }
        Remove(generator);
        if(wall.upgrade>0){rules.minerals+=Rules.Cost(1,18);ore+=Rules.OreCost(1,18);wall.upgrade=0;}
        wall.level=18;wall.plan=16;wall.sacred=true;
        wall.hp=MaxLife(wall);wall.shield=MaxShield(wall);
        sacrificed=true;structureVersion++;
        Raise(Fx.Ability,generator.p,generator,0,151,false,wall.p,wall);
        return true;
    }
    /// <summary>Seconds until a called Doom kills the hunter, 0 when not called.</summary>
    public float doom;
    public const int DoomPrice=60000000;
    void Countdowns(){
        marketCD=Decay(marketCD);
        if(salvage>0&&(salvage=Decay(salvage))==0)SalvageAll();
        if(doom>0&&(doom=Decay(doom))==0){
            hunter.hp=0;
            Raise(Fx.Killed,hunter.p,hunter,0,Hunter,true);
            Win(1);
        }
    }
    void Win(int side){
        if(winner!=0)return;
        winner=side;
        var u=side==1?runner:hunter;
        Raise(Fx.Victory,u.p,u,0,side,side==2);
    }

    bool Facility(int op,int cell){
        switch(op){
            case 74:if(salvage<=0){salvage=5;Warn(Alert.SalvageAll,runner.p,5);}return true;
            case 75:salvage=0;return true;
            case 148:
                ninjaOn=!ninjaOn;
                if(ninja){ninja=false;Warn(Alert.CloakOff,runner.p);}
                return true;
            case 149:
                if(paceSet||active||cell>2)return false;
                paceSet=true;pace=cell;return true;
            case 151:return Sacrifice();
            case 152:autoRepair=!autoRepair;return true;
            case 164:{
                bool hold=false;
                foreach(var t in buildings.Values)if(t.kind==2&&!t.held)hold=true;
                foreach(var t in buildings.Values)if(t.kind==2)t.held=hold;
                return true;
            }
        }
        if(!buildings.TryGetValue(cell,out var b))return Deny(op);
        switch(op){
            case 5:{
                string need=UpgradeNeed(b);
                if(need!="")return Deny(op,need);
                rules.minerals-=Rules.Cost(b.kind,b.level+1);ore-=Rules.OreCost(b.kind,b.level+1);
                b.upgrade=b.upgradeTime=Rules.UpgradeTime(b.kind,b.level+1);
                Raise(Fx.UpgradeStarted,b.p,b,b.level+1,b.kind);
                // The surge gives away the region, not the place.
                if(b.kind==0)Warn(Alert.Surge,Region(b.p),b.level+1);
                return true;
            }
            case 19:
                if(b.upgrade<=0)return Deny(op);
                rules.minerals+=Rules.Cost(b.kind,b.level+1);ore+=Rules.OreCost(b.kind,b.level+1);
                b.upgrade=0;
                Raise(Fx.UpgradeCancelled,b.p,b,b.level+1,b.kind);
                return true;
            case 7:
                Raise(Fx.Destroyed,b.p,b,b.level,b.kind);
                Remove(b);return true;
            case 150:
                if(!Salvageable(b))return Deny(op,"Cannot be salvaged");
                SalvageOne(b);return true;
            case 162:
                if(b.kind!=2)return Deny(op);
                b.held=!b.held;return true;
            case 163:{
                int n=b.queue.Count;
                if(n==0)return Deny(op);
                Refund(b.queue[n-1]);b.queue.RemoveAt(n-1);
                if(n==1)b.train=b.trainTime=0;
                return true;
            }
            case 165:{
                if(b.build<=0)return Deny(op);
                rules.minerals+=Plans[b.plan].gas;ore+=Plans[b.plan].ore;
                // A Generator that came back keeps its tier for the next try.
                if(b.kind==0&&b.granted>1)fallen=b.granted+1;
                Raise(Fx.UpgradeCancelled,b.p,b,b.level,b.kind);
                Remove(b);return true;
            }
        }
        if(b.build>0)return Deny(op,"Under construction");
        if(b.kind==3&&op>=76&&op<=81)return Trade(b,op);
        if(b.kind==5&&op==91){
            if(doom>0||ore<DoomPrice)return Deny(op,doom>0?"Doom is coming":"Need 60,000,000 minerals");
            ore-=DoomPrice;doom=2;
            Warn(Alert.Doom,hunter.p,2);
            return true;
        }
        return Producer(op)==b.kind?Enqueue(b,op):Deny(op);
    }
}
