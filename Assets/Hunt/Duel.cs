using System;
using System.Collections.Generic;
using UnityEngine;

public partial class Duel
{
    public static Vector2[] centers={new(43.2634f,211.9616f),new(122.4265f,204.93f),new(203.6716f,202.661f),new(120.5185f,84.5117f),new(128.5f,128.5f),new(125.3073f,205.256f)};
    public const int Runner=-1,Hunter=-2,Miner=-3,Merc=-4,Transport=-5,Constructor=-6;
    public class Unit {
        public int id;                              // stable for the whole match
        public Vector2 p;
        public Stack<int> path=new();
        public Queue<(int op,int cell)> pending=new();
        public int action,goal=-1,patrolOrigin=-1;
        public Unit foe;
        public float upgrade,upgradeTime,build,buildTime,scan,boost,yieldRate,guns,range;
        public int granted;                         // tier a Generator started at for free
        public int staff,plan,rally=-1;             // rally: cell its new units or passengers go to
        public readonly List<int> stops=new();      // where they go on to from there, one after the other
        public float hp,reload,shield,lastHurt=-99;
        public int kind,level=1,target=-1;
        public bool held,sacred,engaged;
        public Unit carrier;
        public float screenUntil;
        /// <summary>In the air over a cliff, on the way from here to the next waypoint.</summary>
        public bool leap;public Vector2 leapFrom;
        /// <summary>How long a builder has waited for others to leave the site.</summary>
        public float crowd;
        public float skill;                         // blink cooldown of a mobile unit
        public readonly List<int> queue=new();      // training orders, first one in progress
        public float train,trainTime;
        public Vector2 shot;
        public Unit(Vector2 p,int k,float hp){this.p=p;kind=k;this.hp=hp;}
    }
    public Vector2 home,spawn;
    public Unit runner,hunter;
    public Rules rules=new();
    public Dictionary<int,Unit> buildings=new();
    HashSet<int> blocks=new();
    public float time;
    public int winner,structureVersion;
    int lastId;
    public bool active=>time>=Rules.HeadStart;
    public Duel(int arena,bool trainMode=false){
        this.trainMode=trainMode;
        home=centers[arena];
        for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)blocks.Add(Route.Cell(home+new Vector2(i,j)));
        LayRocks();
        spawn=Route.At(Route.Cell(home+Vector2.down*3));
        for(int i=0;i<200;i++){
            var p=Route.At(Route.Cell(home+new Vector2(i%15-7,i/15-7)));
            if(World.Walkable((int)spawn.x,(int)spawn.y)&&!blocks.Contains(Route.Cell(spawn)))break;
            spawn=p;
        }
        runner=Enlist(new(spawn,Runner,10));
        hunter=Enlist(new(spawn,Hunter,rules.MaxHP));
        HunterInit();
        if(trainMode){
            int beside=Parking(spawn);
            Deploy(155,beside<0?Route.Cell(spawn):beside);
        }
    }
    Unit Enlist(Unit u){u.id=++lastId;return u;}
    public static float H(Vector2 p)=>World.Height(p.x,p.y);
    public static bool Sight(Vector2 from, Vector2 to,float range){
        Vector2 d=to-from;
        if(d.sqrMagnitude>range*range)return false;
        float h=H(from)+.75f;
        int n=Mathf.CeilToInt(d.magnitude*1.5f);
        for(int i=1;i<=n;i++)if(H(from+d*(i/(float)n))>h)return false;
        return true;
    }
    public bool Seen(Vector2 p,bool red){
        if(debugSee)return true;
        if(red)return active&&(Sight(hunter.p,p,rules.Sight)||Swept(p));
        return Detected(p)&&Lit(p);
    }
    /// <summary>Ground in sight of the Probe's side, whatever a cloak of the Zealot hides on it.</summary>
    public bool Lit(Vector2 p){
        if(debugSee)return true;
        if(runner.hp>0&&Sight(runner.p,p,11))return true;
        foreach(var w in workers)if(w.carrier==null&&Sight(w.p,p,4))return true;
        foreach(var u in forces)if(Sight(u.p,p,SightOf(u)))return true;
        foreach(var b in buildings.Values)if(b.kind==6&&b.build<=0?Vector2.Distance(b.p,p)<=20:Sight(b.p,p,7))return true;
        return false;
    }
    /// <summary>May that side see this unit right now? Fog, cloaks and riding included.</summary>
    public bool Visible(Unit u,bool red){
        if(u==null||u.hp<=0||u.carrier!=null)return false;
        if(debugSee)return u!=runner||ride==null;
        if(u==hunter)return red||active&&Seen(u.p,false);
        if(!red)return true;
        if(u==runner&&(ride!=null||hidden))return false;
        if(ninja&&!HunterDetects(u))return false;
        return Seen(u.p,true)||active&&u.kind>=0&&Sight(hunter.p,Edge(hunter.p,u.p,Width(u.plan)*.5f-.01f),rules.Sight);
    }
    public bool CanPlan(int c){
        var p=Route.At(c);
        return !blocks.Contains(c)&&World.Buildable((int)p.x,(int)p.y)&&Vector2.Distance(p,home)>4&&!GoldLocked(p);
    }
    /// <summary>The large arena's four gold bases around the shop. Every field inside is rich; building there opens after five minutes.</summary>
    public static readonly Rect[] GoldBases={
        Rect.MinMaxRect(93.03f,74.42f,108.88f,93.43f),Rect.MinMaxRect(105.57f,99.52f,152.49f,116.63f),
        Rect.MinMaxRect(130.85f,70.36f,158.3f,95.3f),Rect.MinMaxRect(95.49f,42.26f,134.5f,64.42f)
    };
    static bool InGold(Vector2 p){foreach(var area in GoldBases)if(area.Contains(p))return true;return false;}
    /// <summary>Is this World.Minerals entry a rich field? Use this, not its height flag.</summary>
    public bool RichField(Vector3 m)=>m.y>.5f||home==centers[3]&&InGold(new Vector2(m.x,m.z));
    public const float GoldOpens=300;
    public bool GoldLocked(Vector2 p){
        if(time>=GoldOpens)return false;
        return home==centers[3]&&InGold(p);
    }

    // Wire format: cell 0-15, op 16-25 (Queued is the op's top bit), hunter flag 26.
    public const int Queued=512,PlanBase=256,HunterBit=1<<26;
    public static bool Construction(int op)=>op>=21&&op<=23||Planned(op);
    static bool Motion(int op)=>op==1||op==15||op==16||op==20||Construction(op);
    public static int PlanOf(int op)=>Planned(op)?op-PlanBase:op-21;
    bool BuildOnArrival(Unit u){
        if(!Construction(u.action))return false;
        // The builder walks right up to the edge of its site.
        int plan=PlanOf(u.action);
        if(Footprint(plan,u.goal)){
            if(!AtSite(u,plan,u.goal))return false;
            // Standing on the plot: step off it first. The scan field marks that walk.
            if(u==runner&&Covers(plan,u.goal,u.p,.375f)){
                if(u.scan==1){if(u.path.Count>0)return false;}
                else if(StepOff(u,plan,u.goal)){u.scan=1;return false;}
            }
            // Miners and vehicles in the way leave first. Nobody moves for a building that cannot be paid.
            if((u.kind==Constructor||Requirement(plan)=="")&&MakeRoom(u,plan,u.goal)){u.path.Clear();u.scan=1;return false;}
        }
        int action=u.action;
        u.action=17;
        u.path.Clear();
        Place(u,PlanOf(action),u.goal);
        return true;
    }
    public static bool Wide(Unit u)=>u.kind==Hunter||u.kind==Transport;
    /// <summary>The Ludicrous Miner wears a jet pack, as in the source map: it jumps cliffs of one level on its way.</summary>
    public static bool Jets(Unit u)=>u.kind==Miner&&u.level==9;
    Stack<int> Path(Unit u,int cell){
        if(!Jets(u))return Route.Travel(u.p,cell,blocks,Wide(u));
        if(!u.leap)return Route.Fly(u.p,cell,blocks);
        // In the air it lands first.
        int landing=u.path.Peek();var way=Route.Fly(Route.At(landing&65535),cell,blocks);
        way.Push(landing);return way;
    }
    /// <summary>Forgets the way. One in the air still comes down.</summary>
    static void Stay(Unit u){
        if(!u.leap){u.path.Clear();return;}
        int landing=u.path.Peek();u.path.Clear();u.path.Push(landing);
    }
    public Vector2 Waypoint(Unit u,int c)=>Route.Point(c,Wide(u));
    void Navigate(Unit u,int op,int cell){
        u.action=op;
        u.goal=cell;
        u.scan=u.crowd=0;
        u.foe=null;
        u.engaged=false;
        u.patrolOrigin=op==16?Route.Cell(u.p):-1;
        u.target=u==hunter&&buildings.TryGetValue(cell,out var target)&&Visible(target,true)?cell:-1;
        if(BuildOnArrival(u))return;
        if(Construction(op)&&u.scan==1)return;      // already stepping off the plot
        u.path=Path(u,cell);
        if(op==16){
            // Patrol between reachable cells, even when clicked on a cliff.
            if(u.path.Count==0)u.action=18;
            else foreach(int c in u.path)u.goal=Route.Cell(Waypoint(u,c));
        }
    }
    void Halt(Unit u,int op){
        u.pending.Clear();u.path.Clear();
        u.action=op;u.target=u.goal=-1;u.foe=null;u.engaged=false;
    }
    // Movement orders shared by every mobile unit.
    void Command(Unit u,int op,int cell){
        if(op>=Queued){
            if(Motion(op-Queued)&&u.pending.Count<32)u.pending.Enqueue((op-Queued,cell));
        }else if(op==17||op==18)Halt(u,op);
        else if(Motion(op)){u.pending.Clear();Navigate(u,op,cell);}
    }
    /// <summary>Why the runner's last order was refused, for the message line.</summary>
    public string refusal="";
    bool Deny(int op,string why=""){
        refusal=why;
        Raise(Fx.Denied,runner.p,runner,0,op);
        return false;
    }
    public void Order(bool red,int op,int cell){
        if(winner!=0||cell<0||cell>65535)return;
        if(op==8){Win(red?1:2);return;}
        int plain=op&(Queued-1);
        if(red){
            if(Motion(plain)&&!Construction(plain)||op==17||op==18){if(active)Command(hunter,op,cell);}
            else if(op<Queued&&(active||op>=10&&op<=13||op==73||op>=192&&op!=Shadow&&op!=BootScan))HunterOrder(op,cell);
            return;
        }
        if(runner.hp<=0)return;
        if(op>=Queued?Motion(plain):Motion(op)||op==17||op==18){
            if(Construction(plain)&&Plans[PlanOf(plain)].kind==9){SendConstructor(op,cell);return;}
            if(ride!=null){Deny(op,"Leave the transport first");return;}
            if(channel>0&&op!=17){Deny(op,"Teleporting");return;}
            Command(runner,op,cell);
            return;
        }
        if(plain==185){if(!RallyOrder(op,cell))Deny(op,refusal);return;}
        if(op>=Queued){if(!SquadOrder(op,cell))Deny(op);return;}
        if(op>=64&&op<=72||op>=128&&op<=147){
            if(ride!=null)Deny(op,"Leave the transport first");else Cast(false,op,cell);
            return;
        }
        if(op>=2&&op<=4){
            if(ride!=null||channel>0)Deny(op);else Command(runner,PlanBase+op-2,cell);
            return;
        }
        if(op==6){StartMending(cell);return;}
        if(op==186){
            // Dismissing a miner frees its seat for a better one. Nothing is refunded.
            var spare=workers.Find(w=>w.id==cell);
            if(spare==null){Deny(op);return;}
            Raise(Fx.Killed,spare.p,spare,spare.level,Miner);
            spare.hp=0;KillWorker(spare);return;
        }
        if(op==187){if(!StepOut(cell))Deny(op,refusal);return;}
        if(op is 184 or 188){if(!RallyOrder(op,cell))Deny(op,refusal);return;}
        if(op>=166&&op<=183){if(!SquadOrder(op,cell))Deny(op,refusal);return;}
        Facility(op,cell);
    }
    // Orders run on simulation ticks on both peers. Attack-move periodically
    // reacquires a visible enemy, then resumes the original destination.
    Unit Quarry(Unit u){
        var guard=Screen(4);if(guard!=null)return guard;
        if(runner.hp>0&&Visible(runner,true))return runner;
        if(u.action==20)return u.target>=0&&buildings.TryGetValue(u.target,out var chosen)?chosen:null;
        Unit found=null;
        float nearest=float.MaxValue;
        void Weigh(Unit other,float bias){
            float dist=(u.p-other.p).sqrMagnitude+bias;
            if(dist>=nearest||!Visible(other,true)||Warded(other))return;
            found=other;nearest=dist;
        }
        foreach(var other in Prey())Weigh(other,0);
        if(found!=null)return found;
        foreach(var b in buildings.Values)Weigh(b,b.kind==1?10:0);
        return found;
    }
    void Move(Unit u,float speed){
        if(BuildOnArrival(u))return;
        // Waiting for others to clear the site: later orders wait too.
        if(u.kind!=Hunter&&Construction(u.action)&&u.scan==1&&u.path.Count==0)return;
        if(Construction(u.action)&&u.path.Count==0){Deny(u.action,"Cannot reach that site");u.action=17;}
        if(u==hunter&&(u.action==15||u.action==16||u.action==20)){
            u.scan-=dt;
            if(u.scan<=0||u.foe!=null&&u.foe.hp<=0){
                u.scan=.35f;
                var foe=Quarry(u);
                bool changed=foe!=u.foe;
                u.foe=foe;
                if(foe!=null)u.target=foe.kind>=0?Route.Cell(foe.p):-1;
                else if(u.action!=20)u.target=-1;
                if(changed||foe!=null&&foe.kind<0&&!Near(u.p,foe,1.65f)||foe!=null&&u.path.Count==0&&!Near(u.p,foe,1.65f))
                    u.path=Path(u,foe!=null?Route.Cell(foe.p):u.goal);
            }
            if(u.foe!=null&&u.foe.hp>0&&Near(u.p,u.foe,1.65f))return;
        }
        // A repair the player asked for is finished before what was lined up behind it.
        if(u.path.Count==0&&!u.engaged&&!(u==runner&&u.action==6&&bidden)){
            if(u.pending.TryDequeue(out var next))Navigate(u,next.op,next.cell);
            else if(u.action==1&&u!=hunter)u.action=17;     // arrived: idle again
            else if(u.action==16&&u.patrolOrigin!=u.goal&&u.foe==null){
                (u.goal,u.patrolOrigin)=(u.patrolOrigin,u.goal);
                u.path=Path(u,u.goal);
                if(u.path.Count==0)u.action=18;
            }
        }
        if(!u.path.TryPeek(out int c))return;
        float remaining=speed*dt;
        while(remaining>0&&u.path.TryPeek(out c)){
            var target=Waypoint(u,c);
            var next=Vector2.MoveTowards(u.p,target,remaining);
            if((c&Route.Hop)!=0){
                if(!u.leap){
                    if(blocks.Contains(c&65535)){if(u.goal<0)u.path.Clear();else u.path=Path(u,u.goal);return;}
                    u.leap=true;u.leapFrom=u.p;
                }
            }else if(!Route.Along(u.p,next,Wide(u),blocks)){
                if(u.foe!=null||u.goal<0){u.path.Clear();u.scan=0;}
                else u.path=Path(u,u.goal);
                return;
            }
            remaining-=Vector2.Distance(u.p,next);
            u.p=next;
            if(next!=target)return;
            u.path.Pop();u.leap=false;
        }
    }
    int stepNumber;
    public const float dt=.05f;
    public void Step(){
        if(winner!=0)return;
        time=++stepNumber*dt;
        AdvancePowers();
        FieldStep();
        Countdowns();
        if(winner!=0)return;
        if(runner.hp>0&&ride==null){
            Move(runner,RunSpeed*(ninja?1.1f:1));
            Mend();
        }
        TickWorkers();
        TickForces();
        if(winner!=0)return;
        rules.minerals+=TickBuildings();
        if(winner!=0)return;
        HunterStep();
    }
    // Returns the gas produced this tick.
    double TickBuildings(){
        double income=0;
        // Finishing work can add units but never adds or removes a building.
        foreach(var b in buildings.Values){
            float local=dt*Pace(b);
            b.boost=Decay(b.boost);
            if(b.build>0){
                b.build-=local;
                if(b.build>.0001f){
                    // Life grows with the structure, on top of any damage it takes meanwhile.
                    b.hp=Mathf.Min(MaxLife(b),b.hp+MaxLife(b)*.9f*local/b.buildTime);
                    continue;
                }
                b.build=0;b.hp=MaxLife(b);b.shield=MaxShield(b);
                Raise(Fx.Spawned,b.p,b,b.level,b.kind);
                structureVersion++;
                Settle();
            }
            if(b.upgrade>0&&(b.upgrade-=local)<.0001f){
                b.upgrade=0;
                b.hp-=MaxLife(b);
                b.level++;
                b.shield=MaxShield(b);
                b.hp+=MaxLife(b);
                Raise(Fx.UpgradeDone,b.p,b,b.level,b.kind);
                structureVersion++;
                Settle();
            }
            if(b.shield<MaxShield(b)&&time-b.lastHurt>=5)
                b.shield=Mathf.Min(MaxShield(b),b.shield+Rules.ShieldRegen(b.level)*local);
            if(b.kind==0)income+=(double)GasRate(b.level)*local;
            else if(b.kind==9)income+=(double)b.yieldRate*local;
            else if(b.kind==2)Fire(b,local);
            Train(b,local);
        }
        return income;
    }
    void Fire(Unit b,float local){
        b.reload=Mathf.Max(b.reload-local,-local);
        if(!active||winner!=0||b.held||b.reload>0||!Detected(hunter.p)||!Sight(b.p,hunter.p,Rules.Reach(b.level)))return;
        b.shot=hunter.p;b.reload+=Rules.Period(b.level);
        float damage=Rules.TowerDamage(b.level);
        Raise(Fx.Shot,b.p,b,damage,b.kind,false,hunter.p,hunter);
        HurtHunter(damage,b);
    }
}
