using UnityEngine;
using System.Collections.Generic;

public partial class Duel {
    // ProbeLearn card: one power from {0,1,6,7} and one from {2,3,4,5,8}.
    public static readonly string[] Powers={"Void Prison","Chrono Boost","Cloak","High Speed","Teleport","Blink","Force Field","Psi Shield","Advanced Blink"};
    public static readonly float[] Recharge={45,72,40,0,20,40,30,45,40};
    public static readonly float[] Span={4,11,10,0,2,0,6,8.5f,0};
    public static readonly float[] CastRange={8,10,0,0,80,6,6,12,8};
    public static readonly int[] PrimaryChoices={0,1,6,7},SecondaryChoices={2,3,4,5,8};
    public static bool IsPrimary(int power)=>power<2||power==6||power==7;
    public const int Learn=128;
    public int primary=-1,secondary=-1,charges=4;
    public int MaxCharges=>secondary==8?2:4;
    public float primaryCD,secondaryCD,prison,cloak;
    /// <summary>Autocast of Void Prison (hunter within 3, on by default) or Chrono Boost (off by default).</summary>
    public bool autoPrison=true,autoBoost;

    // Hunter powers. stealth covers both cloaks; steady means attacks do not break it.
    public float scanTime,scanCD,scan2Time,scan2CD,returnCD,stealth,stealthCD,shadowCD,shadowWait;
    public bool steady;
    public int shadows=3;
    public const int MaxShadows=4;
    public const float ShadowRefill=420;
    public Vector2 sweep,sweep2;
    float sweep2Radius;
    public float Sweep2Radius=>sweep2Radius;

    public Unit warded;
    public float ward;
    public bool Warded(Unit u)=>ward>0&&u==warded;
    /// <summary>Teleport is being channelled while this is above zero.</summary>
    public float channel;
    public Unit beacon;
    public float fieldTime;
    public Vector2 fieldAt;
    public readonly List<int> fieldCells=new();

    public bool hidden=>ride!=null||(cloak>0||ninja)&&!HunterDetects(runner.p);
    /// <summary>The hunter's detection: gear around itself, plus both scans.</summary>
    public bool HunterDetects(Vector2 p)=>active&&(Vector2.Distance(hunter.p,p)<=rules.Detect||Swept(p));
    public bool Swept(Vector2 p)=>scanTime>0&&Vector2.Distance(sweep,p)<=rules.ScanRadius||
        scan2Time>0&&Vector2.Distance(sweep2,p)<=sweep2Radius;
    public float RunSpeed=>channel>0?0:(Rules.RunnerSpeed+(time<Rules.BurstTime?Rules.BurstBonus:0))*(secondary==3?1.6f:1)*(cloak>0?2.5f:1)*Rate(runner);
    /// <summary>The same for a unit. A building is measured to its nearest side.</summary>
    public bool HunterDetects(Unit u)=>HunterDetects(u.kind<0?u.p:Edge(hunter.p,u.p,Width(u.plan)*.5f-.01f));
    /// <summary>Cloaked, but in plain sight of the Zealot: a faint shimmer shows where it is. It can not be attacked.</summary>
    public bool Glimpsed(Unit u)=>active&&u.hp>0&&u.carrier==null&&(u==runner?ride==null&&(cloak>0||ninja):u!=hunter&&ninja)&&Seen(u.p,true)&&!Visible(u,true);
    public bool Detected(Vector2 p){
        if(stealth<=0)return true;
        foreach(var b in buildings.Values)if(b.kind==6&&b.build<=0&&Vector2.Distance(b.p,p)<=10)return true;
        foreach(var u in Prey())if(u.kind==-4&&u.level==4&&tech[3]&&Vector2.Distance(u.p,p)<=12)return true;
        return false;
    }
    public float Vision(Unit b)=>b.kind==6?20:7;
    bool Open(int cell)=>cell>=0&&cell<65536&&World.Walkable(cell&255,cell>>8)&&!blocks.Contains(cell);
    void Jump(Unit unit,Vector2 dest,int op){
        Vector2 from=unit.p;
        unit.p=dest;unit.pending.Clear();unit.path.Clear();
        unit.action=17;unit.goal=unit.target=-1;
        Raise(Fx.Teleport,from,unit,0,op,unit==hunter,dest);
    }
    // Free cell next to a building, reachable from it on the same level.
    int Landing(int cell){
        if(buildings.TryGetValue(Anchor(cell),out var building))return ExitCell(building);
        foreach(int offset in new[]{-256,1,256,-1,-255,257,255,-257}){
            int landing=cell+offset;
            if(Mathf.Abs((landing&255)-(cell&255))<=1&&Open(landing)&&World.CanStep(cell&255,cell>>8,landing&255,landing>>8))return landing;
        }
        return -1;
    }
    void Refuse(bool red,int op)=>Raise(Fx.Denied,(red?hunter:runner).p,red?hunter:runner,0,op,red);

    bool HunterCast(int op,int cell){
        Vector2 p=Route.At(cell);
        // A scan looks from above: walls, rock and buildings are no hindrance.
        bool ground=World.Inside(cell&255,cell>>8);
        if(op==70&&scanCD<=0&&ground){
            sweep=p;scanTime=12.28f;scanCD=rules.ScanDelay;
            Raise(Fx.Ability,hunter.p,hunter,scanTime,op,true,p);return true;
        }
        if(op==BootScan&&rules.Scan2Radius>0&&scan2CD<=0&&ground){
            sweep2=p;scan2Time=12.28f;scan2CD=rules.Scan2Delay;sweep2Radius=rules.Scan2Radius;
            Raise(Fx.Ability,hunter.p,hunter,scan2Time,op,true,p);return true;
        }
        if(op==71&&returnCD<=0&&prison<=0&&Open(Route.Cell(spawn))){Jump(hunter,spawn,op);returnCD=180;return true;}
        if(op==72&&stealthCD<=0&&prison<=0){
            stealth=12;steady=false;stealthCD=55;
            Raise(Fx.Ability,hunter.p,hunter,stealth,op,true);return true;
        }
        if(op==Shadow&&shadowCD<=0&&shadows>0&&prison<=0){
            stealth=15;steady=true;shadowCD=30;
            if(shadows==MaxShadows)shadowWait=ShadowRefill;
            shadows--;
            Raise(Fx.Ability,hunter.p,hunter,stealth,op,true);return true;
        }
        Refuse(true,op);
        return false;
    }

    /// <summary>Runner powers: 64-69 and 128+power learn, 70 first power, 71 second power, 72 autocast.</summary>
    void Cast(bool red,int op,int cell){
        if(red){HunterOrder(op,cell);return;}
        if(op>=64&&op<70||op>=Learn&&op<Learn+Powers.Length){
            int choice=op<70?op-64:op-Learn;
            if(IsPrimary(choice)?primary>=0:secondary>=0){Refuse(false,op);return;}
            if(IsPrimary(choice))primary=choice;
            else{secondary=choice;charges=MaxCharges;}
            return;
        }
        bool done=channel<=0&&(op==70?CastPrimary(cell):op==71?CastSecondary(cell):op==72&&primary>=0&&primary<2);
        if(op==72&&done){if(primary==0)autoPrison=!autoPrison;else autoBoost=!autoBoost;}
        if(!done)Refuse(false,op);
    }
    // The runner itself, a building on the cell, or an ally standing there.
    Unit Ally(int cell){
        if(buildings.TryGetValue(Anchor(cell),out var b))return b;
        Unit found=null;
        float best=1.5f;
        foreach(var u in Prey()){
            float far=Vector2.Distance(u.p,Route.At(cell));
            if(u.hp>0&&far<best){best=far;found=u;}
        }
        return found;
    }
    bool CastPrimary(int cell){
        if(primary<0||primaryCD>0)return false;
        float range=CastRange[primary],span=Span[primary];
        Vector2 p=Route.At(cell);
        Unit target=null;
        if(primary==0){
            if(immune>0||!active||!Seen(hunter.p,false)||!Sight(runner.p,hunter.p,range))return false;
            target=hunter;
            prison=span;
            // The source grants immunity as the prison lands, so it includes the prison itself.
            immune=rules.Immunity;
        }else if(primary==6){
            if(!World.Walkable(cell&255,cell>>8)||Vector2.Distance(runner.p,p)>range||!Seen(p,false))return false;
            RaiseField(p,span);
        }else{
            target=Ally(cell);
            if(target==null||Vector2.Distance(runner.p,target.p)>range)return false;
            if(primary==1)target.boost=span;
            else{warded=target;ward=span;}
        }
        primaryCD=Recharge[primary];
        Raise(Fx.Ability,runner.p,runner,span,Learn+primary,false,target?.p??p,target);
        return true;
    }
    bool CastSecondary(int cell){
        Vector2 p=Route.At(cell);
        if(secondary==2&&secondaryCD<=0){
            cloak=Span[2];secondaryCD=Recharge[2];
            Raise(Fx.Ability,runner.p,runner,cloak,Learn+2);
            return true;
        }
        if(secondary==4&&secondaryCD<=0){
            var target=Ally(cell);
            if(target==null||target==runner||Vector2.Distance(target.p,runner.p)>CastRange[4])return false;
            beacon=target;channel=Span[4];secondaryCD=Recharge[4];
            runner.path.Clear();runner.pending.Clear();runner.action=17;
            Raise(Fx.Ability,runner.p,runner,channel,Learn+4,false,target.p,target);
            return true;
        }
        int landing=ProbeLanding(p);
        if(landing<0)return false;
        Jump(runner,Route.At(landing),Learn+secondary);
        if(charges==MaxCharges)secondaryCD=40;
        charges--;
        return true;
    }
    public int ProbeLanding(Vector2 p){
        if(secondary!=5&&secondary!=8||charges<=0)return -1;
        return Leap(runner,p,CastRange[secondary],secondary==5);
    }

    void RaiseField(Vector2 p,float span){
        DropField();
        fieldAt=p;fieldTime=span;
        for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
            int c=Route.Cell(p+new Vector2(x,y));
            if(blocks.Contains(c)||!World.Walkable(c&255,c>>8))continue;
            fieldCells.Add(c);blocks.Add(c);
        }
        Eject(runner);
        if(active)Eject(hunter);
        foreach(var u in Prey())if(u!=runner)Eject(u);
    }
    void DropField(){
        foreach(int c in fieldCells)blocks.Remove(c);
        fieldCells.Clear();fieldTime=0;
    }
    // Push a unit off the barrier to the nearest free cell of its own level.
    void Eject(Unit u){
        int here=Route.Cell(u.p);
        if(Wide(u)){
            bool hit=false;
            foreach(int c in fieldCells){
                Vector2 delta=u.p-Route.At(c);
                if(Mathf.Abs(delta.x)<1.375f&&Mathf.Abs(delta.y)<1.375f){hit=true;break;}
            }
            if(!hit)return;
            here=Route.VertexCell(u.p);
        }else if(!fieldCells.Contains(here))return;
        int pick=-1;
        float best=float.MaxValue;
        for(int y=-3;y<=3;y++)for(int x=-3;x<=3;x++){
            int c=here+x+256*y;
            if(Wide(u)?!Route.WideOpen(c,blocks):!Open(c))continue;
            Vector2 candidate=Waypoint(u,c);
            if(Mathf.Abs((c&255)-(here&255))>3||Mathf.Abs(H(candidate)-H(u.p))>.5f)continue;
            float far=(candidate-u.p).sqrMagnitude;
            if(far<best){best=far;pick=c;}
        }
        if(pick>=0){
            u.p=Waypoint(u,pick);
            if(u.path.Count>0&&u.goal>=0)u.path=Path(u,u.goal);
        }
    }

    static float Decay(float remaining)=>remaining<=dt+.001f?0:remaining-dt;
    void AdvancePowers(){
        primaryCD=Decay(primaryCD);secondaryCD=Decay(secondaryCD);
        cloak=Decay(cloak);prison=Decay(prison);immune=Decay(immune);
        scanTime=Decay(scanTime);scanCD=Decay(scanCD);scan2Time=Decay(scan2Time);scan2CD=Decay(scan2CD);
        returnCD=Decay(returnCD);stealth=Decay(stealth);stealthCD=Decay(stealthCD);shadowCD=Decay(shadowCD);
        if(shadows<MaxShadows&&active){
            if(shadowWait<=0)shadowWait=ShadowRefill;
            shadowWait=Decay(shadowWait);
            if(shadowWait==0)shadows++;
        }
        if((secondary==5||secondary==8)&&charges<MaxCharges&&secondaryCD==0&&++charges<MaxCharges)secondaryCD=40;
        runner.boost=Decay(runner.boost);
        ward=Decay(ward);
        if(ward==0)warded=null;
        if(fieldTime>0&&(fieldTime=Decay(fieldTime))==0)DropField();
        if(channel>0){
            channel=Decay(channel);
            if(runner.hp<=0||beacon.hp<=0)channel=0;
            else if(channel==0){
                int spot=Landing(Route.Cell(beacon.p));
                if(spot>=0)Jump(runner,Route.At(spot),Learn+4);
            }
        }
        if(runner.hp<=0||ride!=null||channel>0||primaryCD>0)return;
        if(primary==0&&autoPrison&&active&&Vector2.Distance(runner.p,hunter.p)<=3)CastPrimary(0);
        if(primary==1&&autoBoost){
            int cell=-1;
            foreach(var pair in buildings){
                var b=pair.Value;
                if((b.kind==0||b.kind==9)&&b.boost<=0&&Vector2.Distance(b.p,runner.p)<=7&&(cell<0||pair.Key<cell))cell=pair.Key;
            }
            if(cell>=0)CastPrimary(cell);
        }
    }
}
