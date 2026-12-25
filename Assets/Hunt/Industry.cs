using System.Collections.Generic;
using UnityEngine;

public partial class Duel {
    public static readonly string[] Miners={"Simple","Average","Advanced","Professional","Master","Ultra","Legendary","Perfect","Ludicrous"};
    public static readonly int[] Wages={512,1024,2048,4096,15360,71680,275000,1000000,10000000};
    public static readonly float[] Yields={.125f,.25f,.5f,1,6,36,216,1296,17500};
    public static readonly float[] TrainTimes={2,4,4,4,5,6,7,10,10};
    // Minerals per load on normal ground. Rich fields add one, and a tenth on top for the elite tiers.
    static readonly int[] loads={1,1,1,1,6,36,216,1296,17505};
    static float Richness(int tier)=>(loads[tier-1]+1f)/loads[tier-1]*(tier>=6?1.1f:1);
    public readonly List<Unit> workers=new();
    public class Job {
        public Unit depot;            // where it was trained
        public int vein=-1;           // cell it stands on to dig, -1 while it has none
        public int rock=-1;           // key cell of the mineral field it digs
        public float idle,dug;        // wait before the next search, progress of the current load
        public bool rich;
    }
    readonly Dictionary<Unit,Job> jobs=new();
    // Mineral fields are solid and two cells wide. Every cell of one leads to its key cell.
    readonly Dictionary<int,int> rocks=new();
    /// <summary>Minerals in one field at the start, the amount of the source map.</summary>
    public const double FieldSize=9999999;
    readonly Dictionary<int,double> dugOut=new();
    /// <summary>Minerals still in this field.</summary>
    public double Left(int rock)=>FieldSize-(dugOut.TryGetValue(rock,out double gone)?gone:0);
    /// <summary>For tests: what a field still holds.</summary>
    public void SetLeft(int rock,double left)=>dugOut[rock]=FieldSize-left;
    /// <summary>Miners that dig or walk to this field, and what they bring in per second.</summary>
    public int Crew(int rock,out float rate){
        int n=0;rate=0;
        foreach(var p in jobs)if(p.Value.rock==rock&&p.Value.vein>=0&&!p.Key.held&&p.Key.carrier==null){n++;rate+=OreRate(p.Key);}
        return n;
    }
    public bool Rich(int rock){
        foreach(var m in World.Minerals)if(RockKey(m)==rock)return RichField(m);
        return false;
    }
    public bool IsRock(int cell)=>rocks.ContainsKey(cell);
    double Take(int rock,double load){
        if(rock<0)return load;
        double left=Left(rock);
        if(load<left){dugOut[rock]=FieldSize-left+load;return load;}
        // Used up: the rock stays where it is, its crew looks for the next one.
        dugOut[rock]=FieldSize;banks.Clear();
        foreach(var j in jobs.Values)if(j.rock==rock&&j.vein>=0){j.vein=-1;j.idle=.5f;}
        return left;
    }
    static int RockKey(Vector3 m)=>Mathf.FloorToInt(m.x)+256*Mathf.FloorToInt(m.z);
    static Vector2 RockCenter(int key)=>new(key&255,(key>>8)+.5f);
    void LayRocks(){
        foreach(var m in World.Minerals){
            int key=RockKey(m);
            for(int c=key-1;c<=key;c++){rocks[c]=key;blocks.Add(c);}
        }
    }
    /// <summary>Middle of a mineral field from its key cell.</summary>
    public static Vector2 Rock(int key)=>RockCenter(key);
    /// <summary>The field this miner digs, -1 while it has none.</summary>
    public int RockOf(Unit w)=>jobs.TryGetValue(w,out var j)&&j.vein>=0?j.rock:-1;
    // A miner digs from the cell right beside a field: one at each end, two in front and two behind.
    static bool Beside(Vector2 p,Vector2 rock){
        float x=Mathf.Abs(rock.x-p.x),y=Mathf.Abs(rock.y-p.y);
        return (x<1.6f&&y<.1f||x<.6f&&y<1.1f)&&Mathf.Abs(H(rock)-H(p))<=.25f;
    }
    readonly Dictionary<int,int> banks=new();
    int Bank(int c){
        if(banks.TryGetValue(c,out int value))return value;
        Vector2 p=Route.At(c);
        int bonus=0;
        foreach(var m in World.Minerals){
            if(!Beside(p,new Vector2(m.x,m.z))||Left(RockKey(m))<=0)continue;
            bonus=Mathf.Max(bonus,RichField(m)?2:1);
        }
        banks[c]=bonus;return bonus;
    }
    public bool Site(int id,int c)=>Footprint(id,c);
    static readonly int[] flood=new int[1600];
    readonly HashSet<int> reached=new();
    int NearbyBank(Unit depot)=>NearbyBank(Corner(Route.Cell(depot.p),Width(depot.plan)),Width(depot.plan));
    // Closest free field cell on foot, from a building's corner or from a single cell.
    // A bounded flood, so a walled-in start costs nothing.
    int NearbyBank(int start,int size){
        reached.Clear();int count=0;
        for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            int inner=start+x+256*y;flood[count++]=inner;reached.Add(inner);
        }
        int busy=-1;
        for(int i=0;i<count;i++){
            int a=flood[i],x=a&255,z=a>>8;
            if((size==1||i>=size*size)&&Bank(a)>0&&Open(a)){
                if(!Claimed(a))return a;
                if(busy<0)busy=a;
            }
            for(int k=0;k<4&&count<flood.Length;k++){
                int u=x+(k==0?1:k==1?-1:0),v=z+(k==2?1:k==3?-1:0);
                if((uint)u>255||(uint)v>255)continue;
                int b=u+256*v;
                if(reached.Contains(b)||!Open(b)||!World.CanStep(x,z,u,v))continue;
                reached.Add(b);flood[count++]=b;
            }
        }
        return busy;
    }
    // Crews spread along the field while there is room.
    bool Claimed(int cell){
        foreach(var j in jobs.Values)if(j.vein==cell)return true;
        return false;
    }
    /// <summary>Key cell of the mineral field meant by a click on it or right beside it, -1 for open ground.</summary>
    public int FieldAt(int cell){
        if(rocks.TryGetValue(cell,out int key))return key;
        int best=-1;float near=float.MaxValue;Vector2 p=Route.At(cell);
        for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
            if((uint)((cell&255)+x)>255||!rocks.TryGetValue(cell+x+256*y,out key))continue;
            float n=(RockCenter(key)-p).sqrMagnitude;
            if(n<near){near=n;best=key;}
        }
        return best;
    }
    /// <summary>Closest place to dig at one field, a free one if asked. -1 when there is none.</summary>
    int SpotAt(int rock,Vector2 from,bool free){
        int best=-1;float near=float.MaxValue;
        if(Left(rock)<=0)return -1;
        for(int y=-1;y<=1;y++)for(int x=-2;x<=1;x++){
            int c=rock+x+256*y;
            if(!Open(c)||!Beside(Route.At(c),RockCenter(rock))||free&&Claimed(c))continue;
            float n=(Route.At(c)-from).sqrMagnitude;
            if(n<near){near=n;best=c;}
        }
        return best;
    }
    int FieldAround(int cell,int radius,bool free){
        int best=-1;float near=float.MaxValue;
        for(int y=-radius;y<=radius;y++)for(int x=-radius;x<=radius;x++){
            int u=(cell&255)+x,v=(cell>>8)+y,c=u+256*v,n=x*x+y*y;
            if((uint)u>255||(uint)v>255||n>=near||Bank(c)==0||!Open(c)||free&&Claimed(c))continue;
            best=c;near=n;
        }
        return best;
    }
    /// <summary>Sends a miner to a field, or to stand on open ground as a scout.</summary>
    void Post(Unit w,int cell){
        var j=jobs[w];j.vein=-1;j.idle=j.dug=0;
        int rock=FieldAt(cell);
        w.held=rock<0;
        if(rock<0){w.goal=cell;w.path=Route.Find(w.p,cell,blocks);return;}
        // First the chosen field, then free places beside its neighbours, then double up.
        int spot=SpotAt(rock,w.p,true);
        if(spot>=0){Work(w,spot,rock);return;}
        spot=FieldAround(rock,8,true);
        if(spot>=0)Work(w,spot);
        else if((spot=SpotAt(rock,w.p,false))>=0)Work(w,spot,rock);
    }
    void Work(Unit w,int vein,int rock=-1){
        var j=jobs[w];
        for(int y=-1;y<=1&&rock<0;y++)for(int x=-1;x<=1&&rock<0;x++)
            if(rocks.TryGetValue(vein+x+256*y,out int key)&&Beside(Route.At(vein),RockCenter(key))&&Left(key)>0)rock=key;
        j.rock=rock;j.vein=vein;j.rich=Bank(vein)>1;j.dug=0;
        w.goal=vein;w.path=Route.Find(w.p,vein,blocks);
    }
    void SpawnMiner(Unit depot,int tier,int cell){
        var worker=Enlist(new Unit(Route.At(cell),Miner,10){level=tier+1,yieldRate=Yields[tier]});
        workers.Add(worker);
        jobs.Add(worker,new Job{depot=depot});
        if(depot!=null){
            if(depot.rally>=0)March(worker,depot,depot.staff);
            else{
                int vein=NearbyBank(depot);
                if(vein>=0)Work(worker,vein);
            }
            depot.staff++;
        }
        Raise(Fx.Hired,worker.p,worker,tier+1,82+tier);
    }
    /// <summary>For the tests.</summary>
    public bool HasBank(Unit depot)=>NearbyBank(depot)>=0;
    // One load takes four seconds and is paid on the spot. Miners stay at their field and need no Depot.
    public const float LoadTime=4;
    void TickWorkers(){
        foreach(var u in workers){
            u.boost=Decay(u.boost);
            if(u.carrier!=null){u.pending.Clear();continue;}
            float pace=Pace(u);
            if(u.path.Count==0&&u.pending.TryDequeue(out var next))Post(u,next.cell);
            if(u.held){if(u.path.Count>0)Move(u,4*pace);continue;}
            var j=jobs[u];
            if(j.vein<0){
                if(u.path.Count>0){Move(u,4*pace);continue;}
                if(j.idle>0){j.idle=Decay(j.idle);continue;}
                int vein=NearbyBank(Route.Cell(u.p),1);
                if(vein<0){j.idle=2;continue;}
                Work(u,vein);
            }
            if(u.path.Count>0){Move(u,4*pace);continue;}
            // Shut off or built over: look for another place.
            if(Route.Cell(u.p)!=j.vein){j.vein=-1;j.idle=2;continue;}
            j.dug+=dt*pace;
            if(j.dug<LoadTime)continue;
            j.dug-=LoadTime;
            double load=LoadTime*u.yieldRate*(j.rich?Richness(u.level):1);
            load=Take(j.rock,load);
            ore+=load;
            Raise(Fx.Income,u.p,u,(float)load);
        }
    }
    void KillWorker(Unit u){
        var depot=jobs[u].depot;if(depot!=null)depot.staff--;
        jobs.Remove(u);workers.Remove(u);
    }
    /// <summary>The miner is cutting at its field right now.</summary>
    public bool Digging(Unit u)=>!u.held&&u.carrier==null&&u.path.Count==0&&u.pending.Count==0&&jobs.TryGetValue(u,out var job)&&job.vein>=0&&Route.Cell(u.p)==job.vein;
    /// <summary>Part of the current load that is cut, 0 to 1.</summary>
    public float Dug(Unit u)=>jobs.TryGetValue(u,out var job)?job.dug/LoadTime:0;
    /// <summary>Minerals per second this miner brings in right now.</summary>
    public float OreRate(Unit u)=>Digging(u)?u.yieldRate*(jobs[u].rich?Richness(u.level):1)*Pace(u):0;

    // ---- rally points: where a Depot or Mercenary Center sends what it makes
    Unit rallying;
    public static bool Rallies(int kind)=>kind==4||kind==7||kind==Transport;
    /// <summary>Where units bound for a rally point really go: beside the mineral field, or the point itself.</summary>
    int RallyGoal(Unit b)=>b.rally<0?-1:Beside(b.rally,b.p);
    int Beside(int stop,Vector2 from){
        int rock=FieldAt(stop),spot=rock<0?-1:SpotAt(rock,from,false);
        return spot<0?stop:spot;
    }
    /// <summary>The own place of one unit at a stop, so that they do not stand on each other.</summary>
    int Muster(int stop,int turn){
        if(FieldAt(stop)>=0)return stop;
        // Open ground means waiting there: a spot beside a field would send the miner to dig.
        var around=Spread(stop,16);
        for(int k=0;k<16;k++){int c=around[(turn+k)&15];if(FieldAt(c)<0)return c;}
        return stop;
    }
    /// <summary>Sends a miner along every stop of a building or vehicle. At the last one it digs or waits.</summary>
    void March(Unit w,Unit b,int turn){
        w.pending.Clear();Post(w,Muster(b.rally,turn));
        foreach(int stop in b.stops)w.pending.Enqueue((1,Muster(stop,turn)));
    }
    /// <summary>The same for mercenaries, builders and vehicles.</summary>
    void March(Unit u,Unit b){
        Command(u,1,Place(b.rally,b.p));
        for(int i=0;i<b.stops.Count;i++)Command(u,1+Queued,Place(b.stops[i],Route.At(i==0?b.rally:b.stops[i-1])));
        int Place(int stop,Vector2 from)=>Wide(u)||FieldAt(stop)>=0?Beside(stop,from):Muster(stop,u.id);
    }
    public const int MostStops=16;
    /// <summary>184 picks the building, 188 the vehicle, 185 sets its point, with the queue bit one more stop. A click on the building or vehicle itself clears it.</summary>
    bool RallyOrder(int op,int cell){
        refusal="";
        if(op==184)return buildings.TryGetValue(Anchor(cell),out rallying)&&Rallies(rallying.kind);
        if(op==188){rallying=Force(cell);if(rallying!=null&&rallying.kind!=Transport)rallying=null;return rallying!=null;}
        var b=rallying;rallying=null;bool later=op>=Queued;
        if(b==null||b.hp<=0||!Rallies(b.kind))return false;
        if(buildings.TryGetValue(Anchor(cell),out var self)&&self==b||b.kind==Transport&&Vector2.Distance(b.p,Route.At(cell))<1.3f){b.rally=-1;b.stops.Clear();return true;}
        int field=FieldAt(cell);
        if(field<0&&!World.Walkable(cell&255,cell>>8)){refusal="Choose open ground or minerals";return false;}
        if(field>=0)cell=field;
        if(!later||b.rally<0){b.rally=cell;b.stops.Clear();return true;}
        if(b.stops.Count+1>=MostStops){refusal="No more than "+MostStops+" stops";return false;}
        if((b.stops.Count>0?b.stops[^1]:b.rally)!=cell)b.stops.Add(cell);
        return true;
    }
    /// <summary>The way new units take to the rally point, empty without one.</summary>
    public Stack<int> RallyPath(Unit b,out Vector2 from){
        int goal=RallyGoal(b);
        int exit=b.rally<0?-1:b.kind==Transport?Route.Cell(b.p):Exit(b,goal);
        from=b.kind==Transport||exit<0?b.p:Route.At(exit);
        return exit<0?new Stack<int>():Route.Find(from,goal,blocks);
    }
}
