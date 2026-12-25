using UnityEngine;
using System.Collections.Generic;

public partial class Duel {
    public sealed class Plan {
        public string title,model,detail;
        public int kind,tier,gas,ore,life;
        public float time;
        public Plan(string name,int kind,string model,int gas,int ore,int life,string detail,int tier=1,float time=5){
            this.title=name;this.kind=kind;this.model=model;this.gas=gas;
            this.ore=ore;this.life=life;this.detail=detail;this.tier=tier;this.time=time;
        }
        public string Price=>gas+ore==0?"Free":(gas>0?gas.ToString("N0")+" gas ":"")+(ore>0?ore.ToString("N0")+" min":"");
    }
    public static readonly Plan[] Plans={
        new("Generator",0,"Generator",0,0,400,"Produces gas. Place it once, then raise it through five milestones."),
        new("Wall",1,"Wall",4,0,25,"Blocks movement."),
        new("Turret",2,"Turret",8,0,20,"Fires at the Zealot within 6.",1,4),
        new("Market",3,"Crate",64,0,20,"Trade gas for minerals. Unlocks better turrets."),
        new("Collection Depot",4,"Generator",256,0,50,"Trains miners, Automated Miners and vehicles."),
        new("Ancient Library",5,"Beacon",0,512,200,"Unlocks final defences and Doom."),
        new("Detector",6,"Beacon",9999,1024,10,"Sight 20. Reveals cloak within 10.",1,10),
        new("Mercenary Center",7,"Turret",4096,512,20,"Hire and improve mercenaries."),
        new("Repository",8,"Crate",5000000,0,200,"Adds five supply.",1,10),
        new("Generator 4",0,"Generator",71500,1680,80000,"Retired.",4),
        new("Generator Max",0,"Generator",1871500,263680,1000000,"Retired.",6),
        new("Ultra Wall 1",1,"Wall",252,0,320,"Wall tier 6.",6),
        new("Mega Wall 1",1,"Wall",8188,32,10240,"Wall tier 11.",11),
        new("Mega Wall 4",1,"Wall",65532,480,81920,"Wall tier 14.",14),
        new("Mega Wall 5",1,"Wall",131068,996,163840,"Wall tier 15.",15),
        new("Power Wall 2",1,"Wall",524284,4040,400000,"Wall tier 17. Shielded.",17),
        new("Final Wall",1,"Wall",1524284,504040,500000,"Wall tier 18. Shielded.",18),
        new("Turret 6",2,"Turret",512,0,40,"32 damage per second.",6,20),
        new("Turret 11",2,"Turret",8192,10480,40,"40,960 damage per second.",11),
        new("Turret 12",2,"Turret",8192,30960,40,"160,000 damage per second.",12),
        new("Turret 13",2,"Turret",1008192,780960,40,"524,270 damage every 0.2s.",13,10),
        new("Final Turret",2,"Turret",0,20000000,100000,"Twenty 524,270 impacts every 0.1s.",14),
        new("Mine 1",9,"Generator",0,32,50,"1 gas per second.",1,1),
        new("Mine 2",9,"Generator",0,256,50,"8 gas per second.",4),
        new("Old Mine 6",9,"Generator",0,1024,50,"32 gas per second.",6),
        new("Mine 3",9,"Generator",0,4096,50,"128 gas per second.",8),
        new("Old Mine 10",9,"Generator",0,16384,50,"512 gas per second.",10),
        new("Mine 4",9,"Generator",0,65536,50,"2,048 gas per second.",12),
        new("Old Mine 14",9,"Generator",0,262144,50,"8,192 gas per second.",14),
        new("Mine 5",9,"Generator",0,1000000,50,"32,768 gas per second.",16)
    };
    /// <summary>Blueprints kept only so that the numbers of the others stay put.</summary>
    public static bool Retired(int id)=>id is 9 or 10 or 24 or 26 or 28;
    public static readonly int[] MinePlans={22,23,25,27,29};
    /// <summary>Number on a mine, 1 to 5, or the tier of anything else.</summary>
    public static int Grade(int kind,int tier)=>kind!=9?tier:tier<4?1:tier<8?2:tier<12?3:tier<16?4:5;
    static readonly int[] marketLife={20,50,120};
    public double ore;
    public int Supply=>15+5*Count(8);
    /// <summary>Miners, including those in training.</summary>
    public int Used=>workers.Count+Training(82,90);
    /// <summary>Finished structures of a kind at or above a tier.</summary>
    public int Count(int kind,int level=1){
        int n=0;foreach(var b in buildings.Values)if(b.kind==kind&&b.level>=level&&b.build<=0)n++;return n;
    }
    int Placed(int kind){int n=0;foreach(var b in buildings.Values)if(b.kind==kind)n++;return n;}
    // The library stands in for every market tier.
    bool Market(int level)=>Count(3,level)>0||Count(5)>0;
    /// <summary>Living miners of at least a tier, wherever they are.</summary>
    public int Crew(int tier){int n=0;foreach(var w in workers)if(w.level>=tier)n++;return n;}
    bool Employs(int tier)=>Crew(tier)>0;
    /// <summary>Miners a Generator milestone asks for: tier and number.</summary>
    public static (int tier,int count) Foreman(int level)=>level switch{2=>(3,1),3=>(5,1),4=>(6,1),5=>(7,1),6=>(8,4),_=>(0,0)};
    /// <summary>Best tier of the generator the hunter destroyed. The next one starts one tier below it.</summary>
    public int fallen;
    public int FirstTier=>Mathf.Max(1,fallen-1);
    /// <summary>Every milestone also adds a tenth to all mines.</summary>
    public static float MineBonus(int level)=>.1f*(level-1);
    float Network(){foreach(var b in buildings.Values)if(b.kind==0&&b.build<=0)return 1+MineBonus(b.level);return 1;}
    string WallTech(int tier){
        if(tier==16&&!Employs(7))return "Requires a Legendary Miner";
        if(tier>=17&&!Employs(8))return "Requires a Perfect Miner";
        if(tier==17){
            int n=0;
            foreach(var b in buildings.Values)if(b.kind==1&&(b.level==17||b.level==16&&b.upgrade>0))n++;
            if(n>=5)return "Limited to five Power Wall 2";
        }
        return "";
    }
    /// <summary>Missing technology for upgrading a structure to a tier, "" when met.</summary>
    public string UpgradeTech(int kind,int tier){
        if(kind==1)return WallTech(tier);
        if(kind==0){
            var (skill,number)=Foreman(tier);
            int have=Crew(skill);
            if(have>=number)return "";
            string who=Miners[skill-1]+" Miner";
            return number>1?"Requires "+number+" "+who+"s ("+have+"/"+number+")":"Requires "+("AU".IndexOf(who[0])>=0?"an ":"a ")+who;
        }
        if(kind!=2||tier<3)return "";
        if(tier<5)return Market(1)?"":"Requires a Market";
        if(tier<7)return Market(2)?"":"Requires the Underground Market";
        if(tier<11)return Market(3)?"":"Requires the Global Market";
        return Count(5)>0?"":"Requires the Ancient Library";
    }
    /// <summary>Why this structure cannot be upgraded now, "" when it can.</summary>
    public string UpgradeNeed(Unit b){
        if(b==null||b.hp<=0||b.kind<0)return "Nothing to upgrade";
        if(b.build>0)return "Under construction";
        if(b.level>=Rules.Limit(b.kind))return "Maximum level";
        if(b.upgrade>0)return "Upgrading";
        string tech=UpgradeTech(b.kind,b.level+1);
        return tech!=""?tech:Afford(Rules.Cost(b.kind,b.level+1),Rules.OreCost(b.kind,b.level+1));
    }
    public bool CanUpgrade(Unit b)=>UpgradeNeed(b)=="";
    string Afford(double gas,double minerals)=>ore<minerals?"Need "+minerals.ToString("N0")+" minerals":rules.minerals<gas?"Need "+gas.ToString("N0")+" gas":"";

    /// <summary>Why a blueprint cannot be placed now, "" when it can.</summary>
    public string Requirement(int id){
        Plan plan=Plans[id];
        string tech="";
        if(Retired(id))return "Not available";
        switch(plan.kind){
            case 0:
                if(sacrificed)tech="The generator was sacrificed";
                else if(Placed(0)>0)tech="Generator already deployed";
                break;
            case 1:tech=WallTech(plan.tier);break;
            case 2:
                if(plan.tier==6&&!Market(1))tech="Requires a Market";
                else if(plan.tier>=11&&Count(5)==0)tech="Requires the Ancient Library";
                break;
            case 3:if(Placed(3)>0)tech="Market already deployed";break;
            case 6:
                if(Placed(6)>0)tech="Detector already deployed";
                else if(Count(5)==0)tech="Requires the Ancient Library";
                break;
            case 7:if(Placed(7)>0)tech="Mercenary Center already deployed";break;
            case 8:if(Placed(8)>2)tech="Limited to three Repositories";break;
            case 9:if(Fielded(Constructor)==0)tech="Requires an Automated Miner from a Depot";break;
        }
        return tech!=""?tech:Afford(plan.gas,plan.ore);
    }
    public static bool Planned(int op)=>op>=PlanBase&&op<PlanBase+Plans.Length;
    public static int PlanIndex(int mode)=>Planned(mode)?mode-PlanBase:mode-2;
    bool Place(Unit builder,int id,int cell){
        var plan=Plans[id];
        if(builder.kind==Constructor!=(plan.kind==9))return Deny(PlanBase+id);
        if(!Footprint(id,cell)||!ClearSite(id,cell)||!AtSite(builder,id,cell))return Deny(PlanBase+id,GoldLocked(Route.At(cell))?"Gold ground opens at 5:00":"Cannot build there");
        string need=builder.kind==Constructor&&!Retired(id)?Afford(plan.gas,plan.ore):Requirement(id);
        if(need!="")return Deny(PlanBase+id,need);
        rules.minerals-=plan.gas;ore-=plan.ore;
        var b=Enlist(new Unit(Center(cell,Width(id)),plan.kind,1){level=plan.tier,plan=id,build=plan.time,buildTime=plan.time});
        if(plan.kind==0){b.level=b.granted=FirstTier;fallen=0;}
        b.hp=MaxLife(b)*.1f;
        if(plan.kind==9)b.yieldRate=Rules.Income(plan.tier);
        buildings[cell]=b;
        Occupy(cell,Width(id),true);structureVersion++;
        Raise(Fx.Built,b.p,b,b.level,id);
        if(builder.kind==Constructor){builder.hp=0;forces.Remove(builder);squad.Remove(builder);}
        return true;
    }
    void Remove(Unit b){
        foreach(int op in b.queue)Refund(op);
        b.queue.Clear();
        int cell=Route.Cell(b.p);
        b.hp=0;Occupy(cell,Width(b.plan),false);buildings.Remove(cell);structureVersion++;
    }
    public static int MaxLife(Unit b)=>b.kind switch{
        Runner or Miner or Constructor=>10,
        Merc=>Mercs[b.level-1].life,
        Transport=>Transports[b.level-1].life,
        3=>marketLife[b.level-1],
        >=0 and <=2=>Rules.HP(b.kind,b.level),
        >2=>Plans[b.plan].life,
        _=>1
    };
    public static int MaxShield(Unit b)=>b.kind==1?Rules.Shield(b.level):b.kind==Merc?Mercs[b.level-1].shield:0;
    public static string Title(Unit b)=>b.kind switch{
        Runner=>"Probe",Hunter=>"Zealot",Miner=>Miners[b.level-1]+" Miner",Merc=>Mercs[b.level-1].name,
        Transport=>Transports[b.level-1].name,Constructor=>"Automated Miner",
        1 when b.sacred=>"Sacrificed Wall",
        2 when b.level==14=>"Final Turret",
        3 when b.level>1=>(b.level==2?"Underground":"Global")+" Market",
        >=0 and <=2=>Plans[b.kind].title,
        _=>Plans[b.plan].title
    };
    /// <summary>Chrono Boost speed.</summary>
    public static float Rate(Unit b)=>b.boost>0?1.7f:1;
    /// <summary>Full time scale: Chrono, cloak field and, for the economy and elite units, turret stacks.</summary>
    public float Pace(Unit u)=>Rate(u)*(u.kind==9?Network():1)*(u.kind==0||u.kind==9||u.kind==Merc||u.kind==Transport&&u.level<3?GasMultiplier:ninja?1.1f:1);

    // Refund value of generators, walls, turrets, markets and the depot.
    static bool Salvageable(Unit b)=>b.kind<=4&&b.build<=0&&!b.sacred;
    public float salvage;
    /// <summary>What a structure cost, a running upgrade included. Tiers that came for free are worth nothing.</summary>
    public static (int gas,int ore) Worth(Unit b){
        int gas=b.kind==4?Plans[b.plan].gas:Rules.TotalGas(b.kind,b.level)-Rules.TotalGas(b.kind,b.granted),minerals=Rules.TotalOre(b.kind,b.level)-Rules.TotalOre(b.kind,b.granted);
        if(b.upgrade>0){gas+=Rules.Cost(b.kind,b.level+1);minerals+=Rules.OreCost(b.kind,b.level+1);}
        return (gas,minerals);
    }
    void SalvageOne(Unit b){
        var (gas,minerals)=Worth(b);
        rules.minerals+=gas;ore+=minerals;
        Raise(Fx.Salvaged,b.p,b,gas+minerals,b.kind);
        Remove(b);
        if(b.kind==0&&b.level>1)DropPallet(b.p,b.level-1);
    }
    void SalvageAll(){
        foreach(var b in new List<Unit>(buildings.Values))
            if(Salvageable(b)&&!(b.kind==1&&b.level==18)&&!(b.kind==2&&b.level>12))SalvageOne(b);
    }
}
