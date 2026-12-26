using System.Collections.Generic;
using UnityEngine;

public partial class Duel {
    // Even footprints straddle a grid intersection. Its north-east cell remains
    // the single order / dictionary key, including when clicking a different tile.
    public static int Width(int plan){
        var p=Plans[plan];
        return p.kind switch{
            0 or 3 or 4 or 5=>4,
            1 or 2 or 6 or 8=>2,
            7=>3,
            9=>p.tier>=14?4:p.tier>=4?2:1,
            _=>1
        };
    }
    public static Vector2 Center(int cell,int size)=>Route.At(cell)-(size%2==0?Vector2.one*.5f:Vector2.zero);
    public static int Corner(int cell,int size)=>cell-257*(size/2);
    readonly Dictionary<int,int> anchors=new();
    public int Anchor(int cell)=>anchors.TryGetValue(cell,out int key)?key:cell;
    void Occupy(int cell,int size,bool place){
        int start=Corner(cell,size);
        for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            int c=start+x+y*256;
            if(place){blocks.Add(c);anchors[c]=cell;}
            else{blocks.Remove(c);anchors.Remove(c);}
        }
    }
    public bool Footprint(int plan,int cell){
        int size=Width(plan),start=Corner(cell,size);
        if((cell&255)<size/2||(cell&255)-size/2+size>256||start<0||start+(size-1)*257>=65536)return false;

        for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            int c=start+x+256*y;
            if(!CanPlan(c))return false;
            int i=c&255,j=c>>8;
            if(x>0&&!World.CanStep(i-1,j,i,j)||y>0&&!World.CanStep(i,j-1,i,j))return false;
        }
        return true;
    }
    static Vector2 Edge(Vector2 from,Vector2 center,float half){
        Vector2 offset=from-center;
        return center+new Vector2(Mathf.Clamp(offset.x,-half,half),Mathf.Clamp(offset.y,-half,half));
    }
    static bool Near(Vector2 p,Unit u,float reach){
        if(u.kind<0)return Sight(p,u.p,reach);
        float half=Width(u.plan)*.5f;
        // Keep attack range measured to the nearest tile centre. Check sight
        // just inside the physical face, which can be lower on a ramp.
        return (p-Edge(p,u.p,half-.5f)).sqrMagnitude<=reach*reach&&Sight(p,Edge(p,u.p,half-.01f),reach);
    }
    /// <summary>Own units never block a site: they step aside when the builder arrives. A preview therefore ignores them.</summary>
    public bool ClearSite(int plan,int cell,bool preview=false){
        float r=Width(plan)*.5f;
        Vector2 center=Center(cell,Width(plan));
        bool Overlaps(Vector2 p,float radius)=>Mathf.Abs(p.x-center.x)<r+radius&&Mathf.Abs(p.y-center.y)<r+radius;
        bool Touch(Unit u,float radius)=>Overlaps(u.p,radius);
        if(Overlaps(spawn,.875f))return false;
        if(!preview&&Touch(runner,.375f)||active&&(!preview||Visible(hunter,false))&&Touch(hunter,.875f))return false;
        if(preview)return true;
        foreach(var w in workers)if(w.carrier==null&&(Touch(w,.375f)||w.leap&&Overlaps(Route.At(w.path.Peek()&65535),.375f)))return false;
        foreach(var v in forces)if(v.kind!=Constructor&&Touch(v,Wide(v)?.875f:.375f))return false;
        return true;
    }
    public bool CanPlace(int plan,int cell)=>Footprint(plan,cell)&&ClearSite(plan,cell)&&AtSite(runner,plan,cell);
    /// <summary>How close a builder comes to the outside of a site, from its centre.</summary>
    public const float BuildReach=.8f;
    static bool AtSite(Unit u,int plan,int cell){
        Vector2 edge=Edge(u.p,Center(cell,Width(plan)),Width(plan)*.5f-.01f);
        return Mathf.Abs(H(u.p)-H(edge))<1&&Sight(u.p,edge,BuildReach);
    }
    static bool Covers(int plan,int cell,Vector2 p,float radius){
        float r=Width(plan)*.5f+radius;Vector2 off=p-Center(cell,Width(plan));
        return Mathf.Abs(off.x)<r&&Mathf.Abs(off.y)<r;
    }
    /// <summary>Sends own units off a site. True while one still stands on it.</summary>
    bool MakeRoom(Unit builder,int plan,int cell){
        bool busy=false;
        foreach(var w in workers){
            if(w==builder||w.carrier!=null)continue;
            if(w.leap){busy|=Covers(plan,cell,Route.At(w.path.Peek()&65535),.375f);continue;}      // comes down first
            if(!Covers(plan,cell,w.p,.375f))continue;
            busy=true;
            if(w.path.Count>0&&!Covers(plan,cell,Route.At(w.goal),.375f)||!StepOff(w,plan,cell))continue;
            w.goal=Last(w.path);
            // One that was digging here looks for a new place once it has stepped away.
            jobs[w].vein=-1;jobs[w].idle=.5f;
        }
        foreach(var v in forces){
            float body=Wide(v)?.875f:.375f;
            if(v==builder||!Covers(plan,cell,v.p,body))continue;
            busy=true;
            if(v.path.Count>0&&v.goal>=0&&!Covers(plan,cell,Route.At(v.goal),body))continue;
            int spot=Aside(v,plan,cell,body);
            if(spot>=0){v.pending.Clear();Navigate(v,1,spot);}
        }
        builder.crowd=busy?builder.crowd+dt:0;
        if(builder.crowd<4)return busy;
        builder.crowd=0;return false;
    }
    static int Last(Stack<int> way){int c=-1;foreach(int a in way)c=a&65535;return c;}
    int Aside(Unit v,int plan,int cell,float body){
        int best=-1,here=Route.Cell(v.p);float near=float.MaxValue;
        for(int y=-5;y<=5;y++)for(int x=-5;x<=5;x++){
            int a=(here&255)+x,b=(here>>8)+y,c=a+256*b;
            if((uint)a>255||(uint)b>255||!Open(c)||Covers(plan,cell,Route.At(c),body+.5f))continue;
            float far=(Route.At(c)-v.p).sqrMagnitude;
            if(far>=near||Path(v,c).Count==0)continue;
            near=far;best=c;
        }
        return best;
    }
    bool StepOff(Unit u,int plan,int cell){
        int size=Width(plan),corner=Corner(cell,size)-257;
        float nearest=float.MaxValue;
        Stack<int> way=null;
        for(int y=0;y<size+2;y++)for(int x=0;x<size+2;x++){
            if(x>0&&y>0&&x<=size&&y<=size)continue;
            int c=corner+x+256*y;
            if(!Open(c))continue;
            float far=(Route.At(c)-u.p).sqrMagnitude;
            if(far>=nearest)continue;
            var path=Path(u,c);
            if(path.Count==0)continue;
            nearest=far;way=path;
        }
        if(way==null)return false;
        u.path=way;return true;
    }
    // Closest intersection with room for a vehicle, on the same level.
    int Parking(Vector2 p){
        int middle=Route.VertexCell(p),best=-1;
        float nearest=float.MaxValue;
        for(int y=-6;y<=6;y++)for(int x=-6;x<=6;x++){
            int column=(middle&255)+x,row=(middle>>8)+y,c=column+256*row;
            if((uint)column>255||(uint)row>255||!Route.WideOpen(c,blocks))continue;
            float far=(Route.Vertex(c)-p).sqrMagnitude;
            if(far<1.6f||far>=nearest||Mathf.Abs(H(Route.Vertex(c))-H(p))>.1f)continue;
            nearest=far;best=c;
        }
        return best;
    }
    public HashSet<int> Blocked=>blocks;
    readonly List<int> doors=new();
    /// <summary>The open cell around a building from which the way to the goal is shortest. Without a goal the first one.</summary>
    int Exit(Unit b,int goal){
        if(goal<0)return ExitCell(b);
        int size=Width(b.plan),start=Corner(Route.Cell(b.p),size);
        doors.Clear();
        for(int i=0;i<size;i++){
            int a=start+i,z=start+256*i;
            if(ExitOpen(a,-256))doors.Add(a-256);
            if(ExitOpen(a+256*(size-1),256))doors.Add(a+256*size);
            if(ExitOpen(z,-1))doors.Add(z-1);
            if(ExitOpen(z+size-1,1))doors.Add(z+size);
        }
        return Route.Nearest(doors,goal,blocks,false);
    }
    int VehicleExit(Unit b,int goal=-1){
        doors.Clear();
        int n=Width(b.plan),corner=Corner(Route.Cell(b.p),n);
        for(int i=1;i<n;i++){
            int row=corner+256*i,col=corner+i;
            if(Fits(col-256,256))doors.Add(col-256);
            if(Fits(col+256*(n+1),-256))doors.Add(col+256*(n+1));
            if(Fits(row-1,1))doors.Add(row-1);
            if(Fits(row+n+1,-1))doors.Add(row+n+1);
        }
        return doors.Count==0?-1:goal<0?doors[0]:Route.Nearest(doors,goal,blocks,true);
        bool Fits(int vertex,int inward){
            if(!Route.WideOpen(vertex,blocks))return false;
            int span=Mathf.Abs(inward)==1?256:1;
            int a=vertex-(inward<0?-inward:0);
            return Connected(a)&&Connected(a-span);
            bool Connected(int c)=>World.CanStep(c&255,c>>8,(c+inward)&255,(c+inward)>>8);
        }
    }
    int ExitCell(Unit b){
        int size=Width(b.plan),start=Corner(Route.Cell(b.p),size);
        for(int i=0;i<size;i++){
            int a=start+i,z=start+256*i;
            if(ExitOpen(a,-256))return a-256;
            if(ExitOpen(a+256*(size-1),256))return a+256*size;
            if(ExitOpen(z,-1))return z-1;
            if(ExitOpen(z+size-1,1))return z+size;
        }
        return -1;
    }
    bool ExitOpen(int a,int offset){
        int b=a+offset;
        return Open(b)&&World.CanStep(a&255,a>>8,b&255,b>>8);
    }
}