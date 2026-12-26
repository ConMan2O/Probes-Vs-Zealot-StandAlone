using System.Collections.Generic;
using UnityEngine;

// One search at a time on the simulation thread. Cell indices also identify structures.
public static class Route
{
    public static int Cell(Vector2 p) => Mathf.Clamp((int)p.x,0,255)+256*Mathf.Clamp((int)p.y,0,255);
    public static Vector2 At(int c) => new Vector2((c&255)+.5f,(c>>8)+.5f);
    static readonly int[] previous=new int[65536], queue=new int[65536];
    static readonly int[] offsets={1,-1,256,-256,257,255,-255,-257};
    // At radius .875 the Zealot fits between two walls exactly two cells apart.
    // Search grid intersections so the centre of that lane is a legal waypoint.
    static readonly byte[] vertices=new byte[65536];
    public static void ResetClearance()=>System.Array.Clear(vertices,0,vertices.Length);
    public static Vector2 Vertex(int c)=>new(c&255,c>>8);
    public static int VertexCell(Vector2 p)=>Cell(p+Vector2.one*.5f);
    public static bool WideOpen(int c,HashSet<int> blocked){
        if((uint)c>=65536||(c&255)==0||c<256)return false;
        if(vertices[c]==0){
            int x=c&255,y=c>>8;
            vertices[c]=(byte)(World.CanStep(x-1,y-1,x,y)?1:2);
        }
        return vertices[c]==1&&!blocked.Contains(c)&&!blocked.Contains(c-1)&&!blocked.Contains(c-256)&&!blocked.Contains(c-257);
    }
    public static bool WideStep(int a,int b,HashSet<int> blocked){
        if(!WideOpen(b,blocked))return false;
        if((a&255)==(b&255)||(a>>8)==(b>>8))return true;
        return WideOpen((a&255)|(b&~255),blocked)&&WideOpen((b&255)|(a&~255),blocked);
    }
    // Sweep the leading faces of the unit across grid edges. Test every cell
    // touched by each face, including the far corner on simultaneous crossings.
    public static bool Clear(Vector2 a,Vector2 b,bool wide,HashSet<int> blocked)=>Fits(a,b,wide?.875f:.375f,.00001f,blocked);
    /// <summary>One step along a line that was found clear. Its sides give way by a hair, or a line that just grazes a corner would be
    /// planned, refused and planned again for ever.</summary>
    public static bool Along(Vector2 a,Vector2 b,bool wide,HashSet<int> blocked)=>Fits(a,b,wide?.875f:.375f,-.002f,blocked);
    static bool Fits(Vector2 a,Vector2 b,float r,float skin,HashSet<int> blocked){
        return Sweep(a.x,a.y,b.x,b.y,r,skin,false,blocked)&&Sweep(a.y,a.x,b.y,b.x,r,skin,true,blocked);
    }
    static bool Sweep(float x,float y,float end,float other,float r,float skin,bool swap,HashSet<int> blocked){
        if(x==end)return true;
        int dir=end>x?1:-1;
        float front=x+dir*r;
        int first=dir>0?Mathf.CeilToInt(front):Mathf.FloorToInt(front);
        for(int edge=first;dir*(edge-end)<r;edge+=dir){
            float mid=y+(other-y)*((edge-front)/(end-x));
            int into=dir>0?edge:edge-1;
            for(int j=Mathf.FloorToInt(mid-r-skin);j<=Mathf.FloorToInt(mid+r+skin);j++){
                int u=swap?j:into,v=swap?into:j;
                if(blocked.Contains(u+256*v)||!World.CanStep(u-(swap?0:dir),v-(swap?dir:0),u,v))return false;
            }
        }
        return true;
    }

    // Wide routes normally use intersections. Mark an exact destination at
    // the clicked cell centre separately so it doesn't snap half a tile away.
    const int Exact=65536;
    public static Vector2 Point(int c,bool wide)=>wide&&c<Exact?Vertex(c):At(c&65535);
    public static Stack<int> Travel(Vector2 from,int end,HashSet<int> blocked,bool wide){
        Vector2 goal=At(end);
        if(!blocked.Contains(end)&&World.Walkable(end&255,end>>8)&&Clear(from,goal,wide,blocked)){
            var direct=new Stack<int>();
            if(from!=goal)direct.Push(wide?Exact+end:end);
            return direct;
        }
        var raw=wide?WidePath(from,end,blocked):GridPath(from,end,blocked);
        int count=0;
        Vector2 origin=from;
        while(raw.TryPop(out int step)){
            if(!Clear(origin,Point(step,wide),wide,blocked)){
                if(count==0){
                    int start=wide?VertexCell(from):Cell(from);
                    if(!Clear(from,Point(start,wide),wide,blocked))return new Stack<int>();
                    queue[count++]=start;
                }
                origin=Point(queue[count-1],wide);
                queue[count++]=step;
            }else if(count==0||origin==Point(queue[count-1],wide))queue[count++]=step;
            else queue[count-1]=step;
        }
        if(wide&&count>0&&Clear(Point(queue[count-1],true),goal,true,blocked)){
            if(Clear(origin,goal,true,blocked))count--;
            queue[count++]=Exact+end;
        }
        // Drop every corner that the finished line can pass straight by.
        for(int i=0;i+1<count;){
            Vector2 before=i==0?from:Point(queue[i-1],wide);
            if(!Clear(before,Point(queue[i+1],wide),wide,blocked)){i++;continue;}
            System.Array.Copy(queue,i+1,queue,i,--count-i);
            if(i>0)i--;
        }
        while(count>0)raw.Push(queue[--count]);
        return raw;
    }
    // Shortest way in steps of 10 and 14, with a guess of the rest. Whole numbers and a fixed order
    // of equal steps keep both peers on the same path.
    static readonly int[] cost=new int[65536];
    static long[] heap=new long[4096];static int heaped;
    static void Push(long key){
        if(heaped==heap.Length)System.Array.Resize(ref heap,2*heaped);
        int i=heaped++;
        while(i>0&&heap[(i-1)>>1]>key){heap[i]=heap[(i-1)>>1];i=(i-1)>>1;}
        heap[i]=key;
    }
    static long Pop(){
        long top=heap[0],last=heap[--heaped];int i=0;
        for(;;){
            int k=2*i+1;if(k>=heaped)break;
            if(k+1<heaped&&heap[k+1]<heap[k])k++;
            if(heap[k]>=last)break;
            heap[i]=heap[k];i=k;
        }
        heap[i]=last;return top;
    }
    static int Octile(int a,int b){
        int x=Mathf.Abs((a&255)-(b&255)),y=Mathf.Abs((a>>8)-(b>>8));
        return 10*(x+y)-6*Mathf.Min(x,y);
    }
    // The occupied cells as a plain table while a search runs: it asks for them millions of times.
    static readonly bool[] shut=new bool[65536];
    static void Mark(HashSet<int> blocked,bool on){foreach(int c in blocked)if((uint)c<65536)shut[c]=on;}
    static bool Roomy(int c){
        if((uint)c>=65536||(c&255)==0||c<256||shut[c]||shut[c-1]||shut[c-256]||shut[c-257])return false;
        if(vertices[c]==0)vertices[c]=(byte)(World.CanStep((c&255)-1,(c>>8)-1,c&255,c>>8)?1:2);
        return vertices[c]==1;
    }
    /// <summary>One step of a running search, by the table above. Same answers as WideStep for wide units.</summary>
    static bool Step(int a,int b,bool wide){
        if((uint)b>=65536||Mathf.Abs((a&255)-(b&255))>1||shut[b]&&!wide)return false;
        if(wide)return Roomy(b)&&((a&255)==(b&255)||(a>>8)==(b>>8)||Roomy((a&255)|(b&~255))&&Roomy((b&255)|(a&~255)));
        int x=a&255,z=a>>8,u=b&255,v=b>>8;
        if(x!=u&&z!=v&&(shut[x+256*v]||shut[u+256*z]||!World.CanStep(x,z,x,v)||!World.CanStep(x,z,u,z)))return false;
        return World.CanStep(x,z,u,v);
    }
    /// <summary>Searches from start until within reach (squared) of the goal and returns the last cell, or the closest one that can be reached.</summary>
    static int Search(int start,int end,float reach,HashSet<int> blocked,bool wide,bool jet=false){
        Mark(blocked,true);
        try{return Search(start,end,reach,wide,jet);}finally{Mark(blocked,false);}
    }
    static int Search(int start,int end,float reach,bool wide,bool jet){
        Vector2 goal=At(end);int slack=reach>0?14:0,best=start;float nearest=float.MaxValue;
        System.Array.Fill(previous,-1);System.Array.Fill(cost,int.MaxValue);
        heaped=0;previous[start]=start;cost[start]=0;Push(start);
        while(heaped>0){
            long key=Pop();int a=(int)(key&65535),g=cost[a];
            int rest=Mathf.Max(0,Octile(a,end)-slack);
            if(key>>34!=g+rest&&a!=start)continue;          // an older, longer entry
            float distance=((wide?Vertex(a):At(a))-goal).sqrMagnitude;
            if(distance<nearest||distance==nearest&&g<cost[best]){nearest=distance;best=a;}
            if(distance<=reach)return a;
            foreach(int offset in offsets){
                int b=a+offset;
                if((uint)b>=65536)continue;
                int n=g+(offset is 1 or -1 or 256 or -256?10:14);
                bool hop=false;
                if(jet&&!Step(a,b,wide)){
                    b=Over(a,offset,out int cells);
                    if(b<0)continue;
                    hop=true;n=g+cells*(offset is 1 or -1 or 256 or -256?10:14)+HopCost;
                }
                if(n>=cost[b]||!hop&&!Step(a,b,wide))continue;
                cost[b]=n;previous[b]=a;if(jet)flown[b]=hop;
                int left=Mathf.Max(0,Octile(b,end)-slack);
                Push((long)(n+left)<<34|(long)left<<17|(long)b);
            }
        }
        return best;
    }
    /// <summary>The door with the shortest way to the goal. One in a straight line wins, else one search backwards from the goal finds it.</summary>
    public static int Nearest(List<int> doors,int end,HashSet<int> blocked,bool wide){
        if(doors.Count==0)return -1;
        Vector2 goal=At(end);
        Vector2 Out(int door)=>wide?Vertex(door):At(door);
        int first=doors[0];
        foreach(int door in doors)if((Out(door)-goal).sqrMagnitude<(Out(first)-goal).sqrMagnitude)first=door;
        if(Clear(Out(first),goal,wide,blocked))return first;
        int start=wide?VertexCell(goal):end;
        System.Array.Fill(cost,int.MaxValue);
        heaped=0;cost[start]=0;Push(start);
        int found=-1;long limit=long.MaxValue;float near=0;
        Mark(blocked,true);
        try{while(heaped>0){
            long key=Pop();int a=(int)(key&65535);int g=(int)(key>>34);
            if(g>limit)break;
            if(g!=cost[a])continue;
            if(doors.Contains(a)){
                // Among doors that are practically as close, the one in line with the goal.
                float n=(Out(a)-goal).sqrMagnitude;
                if(found<0){found=a;near=n;limit=g+6;}else if(n<near){found=a;near=n;}
            }
            foreach(int offset in offsets){
                int b=a+offset;if((uint)b>=65536)continue;
                int next=g+(offset is 1 or -1 or 256 or -256?10:14);
                if(next>=cost[b]||!Step(a,b,wide))continue;
                cost[b]=next;Push((long)next<<34|(long)b);
            }
        }}finally{Mark(blocked,false);}
        return found<0?first:found;
    }
    public static Stack<int> WidePath(Vector2 from,int end,HashSet<int> blocked){
        int start=VertexCell(from);
        var result=new Stack<int>();
        for(int a=Search(start,end,.5f,blocked,true);a!=start;a=previous[a])result.Push(a);
        // Keep forward progress when a chase order is refreshed mid-edge.
        if((Vertex(start)-from).sqrMagnitude>.001f&&WideOpen(start,blocked)){
            if(!result.TryPeek(out int next)||Vector2.Dot(Vertex(next)-Vertex(start),from-Vertex(start))<0)result.Push(start);
        }
        return result;
    }
    // ---- jet pack
    /// <summary>Marks a waypoint that is reached through the air, from the waypoint before it.</summary>
    public const int Hop=131072;
    const int HopCost=5,HopCells=4;
    static readonly bool[] flown=new bool[65536];
    /// <summary>Where a jump from this cell in one of the eight directions lands: across the rim, exactly one cliff level up or down. -1 if nowhere.</summary>
    static int Over(int a,int offset,out int cells){
        int dx=((offset&255)+128&255)-128,dz=(offset-dx)/256,x=a&255,z=a>>8;cells=0;
        float from=World.Height(x+.5f,z+.5f);
        for(cells=1;cells<=HopCells;cells++){
            x+=dx;z+=dz;
            if(!World.Inside(x,z)||shut[x+256*z])return -1;
            if(World.Walkable(x,z)){float rise=Mathf.Abs(World.Height(x+.5f,z+.5f)-from);return rise>1.2f&&rise<2.1f?x+256*z:-1;}
            if(!World.Rim(x,z))return -1;
        }
        return -1;
    }
    /// <summary>The way of a unit with a jet pack: walks like others and jumps cliffs of one level where that is shorter.</summary>
    public static Stack<int> Fly(Vector2 from,int end,HashSet<int> blocked){
        bool open=!blocked.Contains(end)&&World.Walkable(end&255,end>>8);
        if(open&&Clear(from,At(end),false,blocked))return Travel(from,end,blocked,false);
        int start=Cell(from);
        var steps=new List<(int from,int to)>();int last=Search(start,end,open?0:1,blocked,false,true);
        for(int a=last;a!=start;a=previous[a])if(flown[a])steps.Add((previous[a],a));
        if(steps.Count==0)return Travel(from,end,blocked,false);
        steps.Reverse();
        var way=new List<int>();var at=from;
        void Walk(int to){foreach(int c in Travel(at,to,blocked,false))way.Add(c);at=At(to);}
        foreach(var (off,landing) in steps){Walk(off);way.Add(Hop|landing);at=At(landing);}
        if(last!=Cell(at))Walk(last);
        way.Reverse();return new Stack<int>(way);
    }
    public static Stack<int> Find(Vector2 from,int end,HashSet<int> blocked)=>Travel(from,end,blocked,false);
    static Stack<int> GridPath(Vector2 from,int end,HashSet<int> blocked)
    {
        var path=new Stack<int>();
        int start=Cell(from);
        // Stop beside an occupied destination, not after flooding the entire map.
        bool approach=blocked.Contains(end)||!World.Walkable(end&255,end>>8);
        for(int a=Search(start,end,approach?1:0,blocked,false);a!=start;a=previous[a])path.Push(a);
        return path;
    }
}
