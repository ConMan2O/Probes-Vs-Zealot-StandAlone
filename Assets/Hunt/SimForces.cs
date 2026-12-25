using System.Collections.Generic;
using UnityEngine;

// Mercenaries, transports and mine constructors: mobile units outside the mining crew.
public partial class Duel {
    public readonly List<Unit> forces=new();
    /// <summary>Units that squad orders apply to. Picked over the wire, so both peers agree.</summary>
    public readonly List<Unit> squad=new();
    /// <summary>Transport carrying the runner, null on foot.</summary>
    public Unit ride;
    public const float BlinkRange=8,MercBlinkDelay=30,TransportBlinkDelay=60,Acquire=10;
    public static float SightOf(Unit u)=>u.kind==Merc?Mercs[u.level-1].sight:u.kind==Transport?Transports[u.level-1].sight:8;
    public float SpeedOf(Unit u)=>(u.kind==Merc?Mercs[u.level-1].speed+(tech[0]?1:0)+(tech[1]?1:0):u.kind==Transport?Transports[u.level-1].speed:3)*Pace(u);
    /// <summary>Everything mobile the hunter could attack, in a fixed order. Sight and cloak are not tested.</summary>
    public IEnumerable<Unit> Prey(){
        if(runner.hp>0&&ride==null)yield return runner;
        foreach(var w in workers)if(w.carrier==null)yield return w;
        foreach(var u in forces)yield return u;
    }
    void Deploy(int op,int cell){
        int merc=MercIndex(op);
        var offer=Offer(op);
        var u=Enlist(new Unit(op>=154&&op<=156?Route.Vertex(cell):Route.At(cell),merc>=0?Merc:op==153?Constructor:Transport,offer.life){
            level=merc>=0?merc+1:op==153?1:op-153,shield=offer.shield,guns=offer.damage,range=offer.range});
        forces.Add(u);
        Raise(Fx.Hired,u.p,u,u.level,op);
    }
    // Only Automated Miners build automated mines. The selected ones go first, nearest first.
    // A plain order may redirect a busy one, a queued order only takes one that is free.
    Unit MineBuilder(Vector2 near,bool later){
        Unit best=null;float score=float.MaxValue;
        bool chosen=false;foreach(var u in squad)chosen|=u.kind==Constructor;
        foreach(var u in chosen?squad:forces){
            if(u.kind!=Constructor)continue;
            bool busy=Construction(u.action);
            if(busy&&(later||!chosen))continue;
            float far=(u.p-near).sqrMagnitude+(busy?1e6f:0);
            if(far<score){score=far;best=u;}
        }
        return best;
    }
    void SendConstructor(int op,int cell){
        int plain=op&(Queued-1),id=PlanOf(plain);
        string need=GoldLocked(Route.At(cell))?"Gold ground opens at 5:00":!Footprint(id,cell)?"Cannot build there":Requirement(id);
        var builder=need==""?MineBuilder(Route.At(cell),op>=Queued):null;
        if(need==""&&builder==null)need="Every Automated Miner is busy";
        if(need!=""){Deny(plain,need);return;}
        Command(builder,plain,cell);
    }
    Unit Force(int id){foreach(var u in forces)if(u.id==id)return u;return null;}
    bool SquadOrder(int op,int cell){
        refusal="";
        bool later=op>=Queued;
        int plain=op&(Queued-1);
        switch(plain){
            case 166:squad.Clear();return true;
            case 167:{
                var u=Force(cell);
                if(u==null||squad.Contains(u))return false;
                squad.Add(u);return true;
            }
            case 178:case 179:case 180:case 181:case 182:case 183:return CargoOrder(plain,cell,later);
            case 175:return Board(Force(cell));
            case 176:return Alight();
        }
        if(squad.Count==0)return false;
        if(plain>=168&&plain<=170){
            int action=plain==168?1:plain-154;
            var spots=Spread(cell,squad.Count);
            for(int i=0;i<squad.Count;i++)
                Command(squad[i],action==15&&squad[i].kind!=Merc?1+(later?Queued:0):action+(later?Queued:0),spots[i]);
            return true;
        }
        if(later)return false;
        if(plain==171||plain==172){foreach(var u in squad)Halt(u,plain-154);return true;}
        if(plain==174){
            bool hold=false;
            foreach(var u in squad)if(u.kind==Merc&&!u.held)hold=true;
            foreach(var u in squad)if(u.kind==Merc)u.held=hold;
            return true;
        }
        bool done=false;
        if(plain==173){
            var spots=Spread(cell,squad.Count);
            for(int i=0;i<squad.Count;i++)done|=Blink(squad[i],Route.At(spots[i]));
            if(!done)refusal=squad[0].kind==Merc&&!tech[2]?"Requires Mercenary Blink":squad[0].skill>0?"Blink is recharging":"No open landing within 8";
        }
        if(plain==177){
            // Recall next to any friendly structure or unit, for a runner that knows Teleport.
            if(secondary!=4){refusal="Requires Teleport";return false;}
            var target=Ally(cell);
            if(target==null)return false;
            foreach(var u in squad){
                if(u.kind!=Merc||u.skill>0)continue;
                int landing=Landing(Route.Cell(target.p));
                if(landing<0)break;
                Jump(u,Route.At(landing),plain);
                u.skill=60;done=true;
            }
        }
        return done;
    }
    // Free cells around a point, nearest ring first, so a group does not stack up.
    readonly List<int> spots=new();
    List<int> Spread(int cell,int count){
        spots.Clear();
        spots.Add(cell);
        float level=H(Route.At(cell));
        for(int radius=1;radius<=6&&spots.Count<count;radius++)
        for(int y=-radius;y<=radius&&spots.Count<count;y++)for(int x=-radius;x<=radius&&spots.Count<count;x++){
            if(Mathf.Max(Mathf.Abs(x),Mathf.Abs(y))!=radius)continue;
            int column=(cell&255)+x,row=(cell>>8)+y;
            if((uint)column>255||(uint)row>255||!Open(column+256*row)||Mathf.Abs(H(Route.At(column+256*row))-level)>.5f)continue;
            spots.Add(column+256*row);
        }
        while(spots.Count<count)spots.Add(cell);
        return spots;
    }
    public int BlinkLanding(Unit u,Vector2 p)=>Leap(u,p,BlinkRange,false);
    /// <summary>
    /// Where a jump toward p ends. The click may be anywhere: the aim is cut to the range, and the free place
    /// closest to it is taken. The place must be nearer to the aim than the unit is now, else -1.
    /// </summary>
    int Leap(Unit u,Vector2 p,float range,bool seen){
        Vector2 way=p-u.p;
        float want=way.magnitude;
        if(want<1)return -1;
        if(want>range){way*=range/want;want=range;}
        Vector2 aim=u.p+way;
        bool wide=Wide(u);
        int here=Route.Cell(u.p),best=-1,reach=Mathf.CeilToInt(range)+1;
        float nearest=want*want*.8f;
        for(int y=(here>>8)-reach;y<=(here>>8)+reach;y++)for(int x=(here&255)-reach;x<=(here&255)+reach;x++){
            if(x<0||y<0||x>255||y>255)continue;
            int c=x+256*y;
            Vector2 at=wide?Route.Vertex(c):Route.At(c);
            float miss=(at-aim).sqrMagnitude;
            if(miss>=nearest)continue;
            float distance=(at-u.p).sqrMagnitude;
            if(distance<1||distance>range*range||c==here&&!wide)continue;
            if(wide?!Route.WideOpen(c,blocks):!Open(c))continue;
            if(seen&&!Lit(at))continue;
            nearest=miss;best=c;
        }
        return best;
    }
    bool Blink(Unit u,Vector2 p){
        if(u.skill>0||u.kind==Constructor||u.kind==Merc&&!tech[2])return false;
        int cell=BlinkLanding(u,p);
        if(cell<0)return false;
        Jump(u,Waypoint(u,cell),173);
        u.skill=u.kind==Merc?MercBlinkDelay:TransportBlinkDelay;
        return true;
    }
    bool Board(Unit u){
        if(u==null||u.kind!=Transport||ride!=null||channel>0||!Sight(runner.p,u.p,3)){refusal="Move closer to the transport";return false;}
        if(SeatsUsed(u)>=Capacity(u.level)){refusal="Transport full";return false;}
        Halt(runner,17);mending=null;
        ride=u;runner.p=u.p;
        Raise(Fx.Ability,u.p,runner,0,175,false,u.p,u);
        return true;
    }
    bool Alight(){
        if(ride==null)return false;
        int cell=Route.Cell(ride.p);
        if(!Open(cell))cell=Landing(cell);
        if(cell<0)return false;
        runner.p=Route.At(cell);
        Raise(Fx.Ability,runner.p,runner,0,176,false,runner.p,ride);
        ride=null;
        return true;
    }
    void TickForces(){
        for(int i=forces.Count-1;i>=0;i--){
            var u=forces[i];
            u.boost=Decay(u.boost);
            float local=dt*Pace(u);
            u.skill=Mathf.Max(0,u.skill-local);
            if(u.kind==Merc)Fight(u,local);
            else Move(u,SpeedOf(u));
            if(winner!=0)return;
        }
        // Standing units shuffle apart.
        for(int i=0;i<forces.Count;i++){
            var a=forces[i];
            if(a.path.Count>0||Wide(a))continue;
            Vector2 push=default;
            for(int j=0;j<forces.Count;j++){
                var away=a.p-forces[j].p;
                if(i==j||away.sqrMagnitude>=.64f)continue;
                push+=away.sqrMagnitude<.0001f?new Vector2(i<j?1:-1,.5f):away.normalized;
            }
            if(push==default)continue;
            var next=a.p+push.normalized*dt;
            int here=Route.Cell(a.p),cell=Route.Cell(next);
            if(cell==here||Open(cell)&&World.CanStep(here&255,here>>8,cell&255,cell>>8))a.p=next;
        }
        if(ride!=null)runner.p=ride.p;
        foreach(var w in workers)if(w.carrier!=null)w.p=w.carrier.p;
    }
    void Fight(Unit u,float local){
        var offer=Mercs[u.level-1];
        if(offer.regen>0){
            u.hp=Mathf.Min(offer.life,u.hp+offer.regen*local);
            u.shield=Mathf.Min(offer.shield,u.shield+offer.regen*local);
        }
        u.reload=Mathf.Max(u.reload-local,-local);
        bool seen=active&&hunter.hp>0&&Seen(hunter.p,false);
        bool reach=seen&&Sight(u.p,hunter.p,u.range);
        if(reach&&!u.held&&u.reload<=0){
            // Each comrade within six cells costs five percent, up to fifteen of them.
            int crowd=0;
            foreach(var other in forces)if(other!=u&&other.kind==Merc&&Vector2.Distance(other.p,u.p)<=6)crowd++;
            float damage=u.guns*(1-.05f*Mathf.Min(15,crowd));
            u.reload+=offer.period;u.shot=hunter.p;
            Raise(Fx.Shot,u.p,u,damage,Merc,false,hunter.p,hunter);
            HurtHunter(damage,u);
            if(winner!=0)return;
        }
        bool willing=!u.held&&(u.action==0||u.action==17||u.action==15||u.action==16);
        if(willing&&reach){u.engaged=true;return;}
        if(willing&&seen&&Vector2.Distance(u.p,hunter.p)<=Mathf.Max(Acquire,u.range+2)){
            u.engaged=true;u.scan-=dt;
            if(u.scan<=0){u.scan=.5f;u.path=Route.Find(u.p,Route.Cell(hunter.p),blocks);}
        }else if(u.engaged){
            u.engaged=false;u.scan=0;
            if(u.goal>=0&&(u.action==15||u.action==16))u.path=Route.Find(u.p,u.goal,blocks);
            else u.path.Clear();
        }
        Move(u,SpeedOf(u));
    }
}
