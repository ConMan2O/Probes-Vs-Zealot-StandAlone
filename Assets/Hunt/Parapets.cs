using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>The edge of every deck. The blocked strip round a base is its cliff: one square kerb runs close along the minerals,
/// every corner is one straight cut, and an upright panelled wall falls from it.</summary>
static class Parapets
{
    const float Flush=0,Divider=.42f;
    const int Side=12,Coping=13,Top=14,Arrow=15;
    sealed class Batch{public readonly List<Vector3> p=new(),n=new();public readonly List<Color> c=new();public readonly List<int> t=new();}
    static readonly Dictionary<Vector2Int,Batch> batches=new();
    static Batch At(float x,float z)
    {
        var key=new Vector2Int(Mathf.FloorToInt(x/32),Mathf.FloorToInt(z/32));
        if(!batches.TryGetValue(key,out var b))batches[key]=b=new Batch();return b;
    }
    /// <summary>Kind of surface, shade, and which way the wall runs: 1 along x, 0 along z, half neither.</summary>
    static Color Paint(int id,float shade,float run=.5f)=>new(id/16f,shade,run,.5f);
    static void Quad(Batch b,Vector3 p,Vector3 q,Vector3 r,Vector3 s,Color low,Color high)
    {
        // p and q below, r and s above them, seen from outside in clockwise order p s r q.
        var n=Vector3.Cross(s-p,q-p).normalized;int k=b.p.Count;
        b.p.Add(p);b.p.Add(s);b.p.Add(r);b.p.Add(q);b.c.Add(low);b.c.Add(high);b.c.Add(high);b.c.Add(low);
        for(int i=0;i<4;i++)b.n.Add(n);
        b.t.Add(k);b.t.Add(k+1);b.t.Add(k+2);b.t.Add(k);b.t.Add(k+2);b.t.Add(k+3);
    }

    static Vector2Int Q(Vector2 p)=>new(Mathf.RoundToInt(p.x*4),Mathf.RoundToInt(p.y*4)); // ridges lie on a grid of quarter cells

    static DeckDetails walls;
    public static void Build(Transform parent,DeckDetails plating)
    {
        walls=plating;
        batches.Clear();
        foreach(int level in new[]{128,192}){Deck(level);Ridges(level);}
        Kerbs();
        Platforms();
        foreach(var pair in batches)
        {
            var b=pair.Value;var mesh=new Mesh{name="~Wall "+pair.Key,indexFormat=b.p.Count>65000?IndexFormat.UInt32:IndexFormat.UInt16};
            mesh.SetVertices(b.p);mesh.SetNormals(b.n);mesh.SetColors(b.c);mesh.SetTriangles(b.t,0);mesh.UploadMeshData(true);
            var go=new GameObject(mesh.name);go.transform.SetParent(parent,false);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;go.AddComponent<MeshRenderer>().sharedMaterial=DeckDetails.Material;
        }
        batches.Clear();
    }

    // How far the rim stands inside the blocked strip, and how far beside a ramp, where it stays close to it. How deep corners are cut that point out and in:
    // twice the inset and one outer cut make two cells, so the slant ends exactly at the first cell of the floor and never crosses it.
    const float Inset=.56f,Beside=.17f,Outer=2-2*Inset,Inner=Outer;
    const int Rows=8;                 // the floor under the rim is laid in rows of an eighth of a cell
    static readonly Vector2Int[] around={new(1,0),new(0,1),new(-1,0),new(0,-1)};

    static void Deck(int level)
    {
        var area=World.Bounds;float y=((level>>6)-1)*2;
        bool In(int x,int z)=>World.Inside(x,z)&&World.Level(x,z)==level&&!World.IsRock(x,z);
        // Unit edges with the deck on their left. Only the ones where a wall ends at a drop carry a rim.
        var next=new Dictionary<Vector2Int,List<(Vector2Int to,float rim)>>();
        for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
        {
            if(!In(x,z))continue;bool wall=World.IsWall(x,z);
            for(int j=0;j<4;j++)
            {
                var d=around[j];int u=x+d.x,v=z+d.y;if(In(u,v))continue;
                var a=j switch{0=>new Vector2Int(x+1,z),1=>new(x+1,z+1),2=>new(x,z+1),_=>new(x,z)};
                bool drop=!World.Inside(u,v)||World.IsRock(u,v)||(World.Slope(u,v)==Vector2Int.zero?World.Level(u,v)<level:World.Height(u+.5f-.49f*d.x,v+.5f-.49f*d.y)<y-.1f);
                if(!next.TryGetValue(a,out var list))next[a]=list=new();
                list.Add((a+new Vector2Int(-d.y,d.x),!wall||!drop?0:World.Inside(u,v)&&World.Slope(u,v)!=Vector2Int.zero?Beside:Inset));
            }
        }
        var rows=new Dictionary<int,List<float>>();
        while(next.Count>0)
        {
            Vector2Int start=default;foreach(var k in next.Keys){start=k;break;}
            var runs=new List<(Vector2Int from,Vector2Int way,float rim)>();var at=start;var way=Vector2Int.zero;
            do
            {
                var list=next[at];int pick=0;
                // Where two outlines touch in a point, the sharpest left turn keeps each piece whole.
                if(list.Count>1&&way!=Vector2Int.zero){float best=-9;for(int i=0;i<list.Count;i++){float turn=Vector2.SignedAngle(way,list[i].to-at);if(turn>best){best=turn;pick=i;}}}
                var (to,rimmed)=list[pick];list.RemoveAt(pick);if(list.Count==0)next.Remove(at);
                way=to-at;if(runs.Count==0||runs[^1].way!=way||runs[^1].rim!=rimmed)runs.Add((at,way,rimmed));
                at=to;
            }while(at!=start&&next.ContainsKey(at));
            if(runs.Count>1&&runs[0].way==runs[^1].way&&runs[0].rim==runs[^1].rim)runs.RemoveAt(0);
            Close(runs,y,level,rows);
        }
        // The floor runs on under the rim, in the very stone of the deck.
        foreach(var row in rows.Values)row.Sort();
        for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
        {
            if(!World.IsWall(x,z)||World.Level(x,z)!=level)continue;
            // A corner cut reaches two cells deep.
            bool edge=false;for(int v=-2;v<3;v++)for(int u=-2;u<3;u++)edge|=!In(x+u,z+v);
            if(!edge){Flat(x,z,x+1,z+1,y+Flush);continue;}
            for(int k=0;k<Rows;k++)
            {
                if(!rows.TryGetValue(z*Rows+k,out var cross))continue;
                for(int i=0;i+1<cross.Count;i+=2)
                {
                    float a=Mathf.Max(x,cross[i]),b=Mathf.Min(x+1,cross[i+1]);
                    if(b-a>.001f)Flat(a,z+k/(float)Rows,b,z+(k+1)/(float)Rows,y+Flush);
                }
            }
        }
    }
    static void Flat(float x0,float z0,float x1,float z1,float y)
    {
        var b=At((x0+x1)*.5f,(z0+z1)*.5f);int k=b.p.Count;
        b.p.Add(new Vector3(x0,y,z0));b.p.Add(new Vector3(x0,y,z1));b.p.Add(new Vector3(x1,y,z1));b.p.Add(new Vector3(x1,y,z0));
        for(int i=0;i<4;i++){b.n.Add(Vector3.up);b.c.Add(Paint(Top,1));}
        b.t.Add(k);b.t.Add(k+1);b.t.Add(k+2);b.t.Add(k);b.t.Add(k+2);b.t.Add(k+3);
    }
    /// <summary>One closed outline: pulled in where it carries a rim, its corners cut, then walled. Fills the crossings of every floor row.</summary>
    static void Close(List<(Vector2Int from,Vector2Int way,float rim)> runs,float y,int level,Dictionary<int,List<float>> rows)
    {
        var line=new List<Vector2>();var lit=new List<bool>();int n=runs.Count; // lit[i]: the piece from point i to the next has a rim
        static Vector2 Left(Vector2Int d)=>new(-d.y,d.x);
        for(int i=0;i<n;i++)
        {
            var p=runs[(i+n-1)%n];var q=runs[i];Vector2 c=q.from,a=Left(p.way)*p.rim,b=Left(q.way)*q.rim;
            if(p.way==q.way){line.Add(c+a);lit.Add(true);line.Add(c+b);lit.Add(q.rim>0);}
            else{line.Add(c+a+b);lit.Add(q.rim>0);}
        }
        Tidy(line,lit);
        Slant(line,lit);Tidy(line,lit);
        Round(line,lit,Outer,Inner,.5f);Tidy(line,lit);
        n=line.Count;if(n<3)return;
        Cross(line,rows);
        // Upright panelled walls with a square kerb, mitred at every corner.
        float Turn(int i)
        {
            if(!lit[i]||!lit[(i+n-1)%n])return 0;
            Vector2 a=line[i]-line[(i+n-1)%n],b=line[(i+1)%n]-line[i];
            return Mathf.Tan(Mathf.Clamp(Vector2.SignedAngle(a,b),-100,100)*.5f*Mathf.Deg2Rad);
        }
        for(int i=0;i<n;i++)
        {
            if(!lit[i])continue;
            int j=(i+1)%n;var d=(line[j]-line[i]).normalized;var outward=new Vector3(d.y,0,-d.x);
            walls.Strip(new Vector3(line[j].x,0,line[j].y),new Vector3(-d.x,0,-d.y),Quaternion.LookRotation(outward),(line[j]-line[i]).magnitude,y,y-(level==192?4:2),true,Turn(j),Turn(i));
        }
    }
    /// <summary>Notes where an outline crosses each floor row.</summary>
    static void Cross(List<Vector2> line,Dictionary<int,List<float>> rows)
    {
        int n=line.Count;
        for(int i=0;i<n;i++)
        {
            var a=line[i];var b=line[(i+1)%n];if(Mathf.Abs(a.y-b.y)<1e-5f)continue;
            float lo=Mathf.Min(a.y,b.y),hi=Mathf.Max(a.y,b.y);
            for(int k=Mathf.CeilToInt(lo*Rows-.5f);(k+.5f)/Rows<hi;k++)
            {
                float z=(k+.5f)/Rows;if(z<lo)continue;
                if(!rows.TryGetValue(k,out var row))rows[k]=row=new();
                row.Add(a.x+(b.x-a.x)*(z-a.y)/(b.y-a.y));
            }
        }
    }
    static void Tidy(List<Vector2> line,List<bool> lit)
    {
        for(int i=line.Count-1;i>=0&&line.Count>2;i--)
        {
            int j=(i+1)%line.Count,h=(i+line.Count-1)%line.Count;
            if((line[i]-line[j]).sqrMagnitude<1e-6f){line.RemoveAt(i);lit.RemoveAt(i);continue;}
            Vector2 a=(line[i]-line[h]).normalized,b=(line[j]-line[i]).normalized;
            if(lit[i]==lit[h]&&Vector2.Dot(a,b)>.99999f){line.RemoveAt(i);lit.RemoveAt(i);}
        }
    }
    /// <summary>Where the wall climbs in steps of one cell it stands for a slanting one: a single straight piece takes their place,
    /// exactly along the corners of the floor behind it.</summary>
    static void Slant(List<Vector2> line,List<bool> lit)
    {
        static Vector2 Left(Vector2 d)=>new(-d.y,d.x);
        static float Turn(Vector2 a,Vector2 b)=>a.x*b.y-a.y*b.x;
        bool Unit(int i){int n=line.Count;return lit[i%n]&&Mathf.Abs((line[(i+1)%n]-line[i%n]).magnitude-1)<.01f;}
        Vector2 Way(int i){int n=line.Count;return (line[(i+1)%n]-line[i%n]).normalized;}
        for(int start=0;start<line.Count;start++)
        {
            int n=line.Count;if(n<6)return;
            if(!lit[(start+n-1)%n]||!Unit(start)||Turn(Way(start+n-1),Way(start))*Turn(Way(start),Way(start+1))>-.9f)continue;
            // Begin at the foot of the flight, not in the middle of it.
            if(Unit(start+n-1)&&Turn(Way(start+n-2),Way(start+n-1))*Turn(Way(start+n-1),Way(start))<-.9f)continue;
            int last=start+1;
            while(last-start<n-3&&Unit(last)&&Turn(Way(last-1),Way(last))*Turn(Way(last),Way(last+1))<-.9f)last++;
            if(!lit[last%n])continue;
            Vector2 on=default;bool found=false;
            for(int i=start;i<=last&&!found;i++)
            {
                Vector2 a=Way(i+n-1),b=Way(i);if(Turn(a,b)>=0)continue;
                var q=line[i%n]-(Left(a)+Left(b))*Inset;var cell=q+(Left(a)+Left(b))*.5f;
                if(!World.IsWall(Mathf.FloorToInt(cell.x),Mathf.FloorToInt(cell.y))){on=q;found=true;}
            }
            if(!found)continue;
            Vector2 into=Way(start+n-1),off=Way(last),normal=Left(into+Way(start));
            Vector2 p=line[start],r=line[last%n];
            p+=into*(Vector2.Dot(on-p,normal)/Vector2.Dot(into,normal));r+=off*(Vector2.Dot(on-r,normal)/Vector2.Dot(off,normal));
            line[start]=p;line[last%n]=r;
            var gone=new List<int>();for(int i=start+1;i<last;i++)gone.Add(i%n);gone.Sort();
            for(int i=gone.Count-1;i>=0;i--){line.RemoveAt(gone[i]);lit.RemoveAt(gone[i]);if(gone[i]<start)start--;}
        }
    }
    static void Round(List<Vector2> line,List<bool> lit,float outward,float inward,float part)
    {
        int n=line.Count;var p=new List<Vector2>();var l=new List<bool>();
        for(int i=0;i<n;i++)
        {
            int h=(i+n-1)%n;var q=line[i];
            if(!lit[h]||!lit[i]){p.Add(q);l.Add(lit[i]);continue;}
            Vector2 a=q-line[h],b=line[(i+1)%n]-q;float turn=a.x*b.y-a.y*b.x;
            if(Mathf.Abs(turn)<.9f*a.magnitude*b.magnitude){p.Add(q);l.Add(true);continue;} // slants stay as they are
            float t=Mathf.Min(turn>0?outward:inward,part*Mathf.Min(a.magnitude,b.magnitude));
            p.Add(q-a.normalized*t);l.Add(true);p.Add(q+b.normalized*t);l.Add(true);
        }
        line.Clear();line.AddRange(p);lit.Clear();lit.AddRange(l);
    }

    /// <summary>A wall between two halves on one level has no drop to show it, so it stands up as a low ridge.</summary>
    static void Ridges(int level)
    {
        var area=World.Bounds;float y=((level>>6)-1)*2,top=Divider-.04f;
        bool Wall(int x,int z)=>World.IsWall(x,z)&&World.Level(x,z)==level;
        var edges=new HashSet<(Vector2Int a,Vector2Int b)>();
        // Outline with the wall on its left. Shared edges of neighbouring pieces cancel out.
        void Piece(List<Vector2> shape)
        {
            if(shape.Count<3)return;
            float turn=0;for(int i=0;i<shape.Count;i++){var a=shape[i];var b=shape[(i+1)%shape.Count];turn+=a.x*b.y-b.x*a.y;}
            if(turn<0)shape.Reverse();
            for(int i=0;i<shape.Count;i++)
            {
                var a=Q(shape[i]);var b=Q(shape[(i+1)%shape.Count]);if(a==b)continue;
                int n=Mathf.Max(Mathf.Abs(b.x-a.x),Mathf.Abs(b.y-a.y));var d=new Vector2Int((b.x-a.x)/n,(b.y-a.y)/n);
                for(int k=0;k<n;k++){var p=a+d*k;var q=p+d;if(!edges.Remove((q,p)))edges.Add((p,q));}
            }
        }
        bool Bare(int x,int z){if(!Wall(x,z))return false;for(int v=-1;v<2;v++)for(int u=-1;u<2;u++)if((u!=0||v!=0)&&World.Falls(new Vector2(x+u+.5f,z+v+.5f),y))return false;return Parts(x,z,1,0)||Parts(x,z,0,1);}
        // Floor on both sides, at most three cells of wall between.
        bool Parts(int x,int z,int u,int v){int a=1,b=1;while(a<4&&Wall(x+a*u,z+a*v))a++;while(b<4&&Wall(x-b*u,z-b*v))b++;return a+b<5&&Clear(x+a*u,z+a*v)&&Clear(x-b*u,z-b*v);}
        bool Clear(int x,int z)=>World.Walkable(x,z)&&World.Level(x,z)==level;
        for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
            if(Bare(x,z))Piece(World.Outline(x,z));
        var rows=new Dictionary<int,List<float>>();
        Trace(edges,y,rows);
        foreach(var row in rows)
        {
            row.Value.Sort();
            for(int i=0;i+1<row.Value.Count;i+=2)Flat(row.Value[i],row.Key/(float)Rows,row.Value[i+1],(row.Key+1)/(float)Rows,y+top);
        }
    }

    // Offset from the outline, height above the deck, paint and shade.
    static readonly (float o,float h,int id,float s)[]
    ridge={(.02f,-.02f,Side,.5f),(.02f,Divider-.10f,Side,.9f),(-.02f,Divider-.10f,Coping,.55f),(-.02f,Divider-.03f,Coping,.95f),(.04f,Divider,Coping,2),(.22f,Divider,Coping,1),(.22f,Divider-.05f,Coping,.6f)};
    static void Trace(HashSet<(Vector2Int a,Vector2Int b)> edges,float y,Dictionary<int,List<float>> rows)
    {
        var next=new Dictionary<Vector2Int,List<Vector2Int>>();
        foreach(var (a,b) in edges){if(!next.TryGetValue(a,out var list))next[a]=list=new();list.Add(b);}
        while(next.Count>0)
        {
            Vector2Int start=default;foreach(var k in next.Keys){start=k;break;}
            var loop=new List<Vector2Int>();var at=start;var way=Vector2Int.zero;
            do
            {
                var list=next[at];int pick=0;
                if(list.Count>1&&way!=Vector2Int.zero){float best=-9;for(int i=0;i<list.Count;i++){float turn=Vector2.SignedAngle(way,list[i]-at);if(turn>179)turn=-181;if(turn>best){best=turn;pick=i;}}}
                var to=list[pick];list.RemoveAt(pick);if(list.Count==0)next.Remove(at);
                loop.Add(at);way=to-at;at=to;
            }while(at!=start&&next.ContainsKey(at));
            int n=loop.Count;if(n<3)continue;
            // Straight stretches become one piece.
            var line=new List<Vector2>();
            for(int i=0;i<n;i++)if(loop[i]-loop[(i+n-1)%n]!=loop[(i+1)%n]-loop[i])line.Add((Vector2)loop[i]*.25f);
            // A slanting wall is a flight of steps on the grid. It is drawn as the straight wall that it stands for.
            line=Straight(line,.62f);if(line.Count<3)continue;
            var lit=new List<bool>();foreach(var _ in line)lit.Add(true);
            Cross(line,rows);Sweep(line,true,y,ridge);
        }
    }
    /// <summary>A closed outline with every corner left out that lies closer than this to the line without it.</summary>
    static List<Vector2> Straight(List<Vector2> line,float near)
    {
        int n=line.Count,a=0,b=0;
        for(int i=1;i<n;i++)if((line[i]-line[0]).sqrMagnitude>(line[a]-line[0]).sqrMagnitude)a=i;
        for(int i=0;i<n;i++)if((line[i]-line[a]).sqrMagnitude>(line[b]-line[a]).sqrMagnitude)b=i;
        var keep=new bool[n];keep[a]=keep[b]=true;
        void Split(int from,int to)
        {
            int count=(to-from+n)%n,far=-1;float best=near;Vector2 p=line[from],d=(line[to]-p).normalized;
            for(int k=1;k<count;k++){var q=line[(from+k)%n]-p;float off=Mathf.Abs(q.x*d.y-q.y*d.x);if(off>best){best=off;far=(from+k)%n;}}
            if(far<0)return;keep[far]=true;Split(from,far);Split(far,to);
        }
        Split(a,b);Split(b,a);
        var left=new List<Vector2>();for(int i=0;i<n;i++)if(keep[i])left.Add(line[i]);return left;
    }

    // ---- ramps: a slim kerb follows the slope on every open side
    static readonly (float o,float h,int id,float s)[] kerb={(-.03f,-2.05f,Side,.45f),(-.03f,.04f,Side,.85f),(.02f,.10f,Coping,2),(.20f,.10f,Coping,1),(.24f,.05f,Coping,.8f),(.24f,-.04f,Coping,.45f)};
    static void Kerbs()
    {
        var area=World.Bounds;
        for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
        {
            if(!World.Inside(x,z)||World.IsRock(x,z))continue;
            var slope=World.Slope(x,z);if(slope==Vector2Int.zero)continue;
            for(int j=0;j<4;j++)
            {
                var d=around[j];if(d.x*slope.x+d.y*slope.y!=0)continue; // only the two sides along the slope
                int u=x+d.x,v=z+d.y;if(World.Inside(u,v)&&World.Slope(u,v)!=Vector2Int.zero)continue;
                Vector2 mid=new(x+.5f,z+.5f),way=new(-d.y,d.x),a=mid+(Vector2)d*.5f-way*.5f,b=a+way;
                float low=World.Height(mid.x-way.x*.4f,mid.y-way.y*.4f),high=World.Height(mid.x+way.x*.4f,mid.y+way.y*.4f),step=(high-low)*.125f;
                float ya=low-step,yb=high+step;
                if(World.Inside(u,v)&&!World.IsRock(u,v)&&World.Height(u+.5f,v+.5f)>=Mathf.Max(ya,yb)-.05f)continue; // the wall beside it has its own rim
                Vector3 P(bool end,int k){var g=(end?b:a)-(Vector2)d*kerb[k].o;return new Vector3(g.x,(end?yb:ya)+kerb[k].h,g.y);}
                var batch=At(mid.x,mid.y);float run=Mathf.Abs(way.x);
                for(int k=1;k<kerb.Length;k++)Quad(batch,P(false,k-1),P(true,k-1),P(true,k),P(false,k),Paint(kerb[k].id,kerb[k-1].s,run),Paint(kerb[k].id,kerb[k].s,run));
                for(int e=0;e<2;e++)
                {
                    int t=e==0?-1:1,p=x+Mathf.RoundToInt(way.x)*t,q=z+Mathf.RoundToInt(way.y)*t;if(World.Inside(p,q)&&World.Slope(p,q)!=Vector2Int.zero)continue;
                    int first=batch.p.Count;for(int k=0;k<kerb.Length;k++){batch.p.Add(P(e==1,k));batch.n.Add(new Vector3(way.x*t,0,way.y*t));batch.c.Add(Paint(Coping,.8f));}
                    for(int k=2;k<kerb.Length;k++){batch.t.Add(first);batch.t.Add(first+(e==0?k-1:k));batch.t.Add(first+(e==0?k:k-1));}
                }
            }
        }
    }
    static void Sweep(List<Vector2> line,bool closed,float y,(float o,float h,int id,float s)[] profile)
    {
        int n=line.Count;int spans=closed?n:n-1;if(closed?n<3:n<2)return;
        var side=new Vector2[spans];var miter=new Vector2[n];
        for(int i=0;i<spans;i++){var d=(line[(i+1)%n]-line[i]).normalized;side[i]=new Vector2(-d.y,d.x);}
        for(int i=0;i<n;i++)
        {
            var p=side[closed?(i+n-1)%n:Mathf.Max(0,i-1)];var q=side[closed?i:Mathf.Min(spans-1,i)];miter[i]=(p+q)/Mathf.Max(.35f,1+Vector2.Dot(p,q));
        }
        Vector3 P(int v,float o,float h){var g=line[v]+miter[v]*o;return new Vector3(g.x,y+h,g.y);}
        for(int i=0;i<spans;i++)
        {
            int j=(i+1)%n;var d=line[j]-line[i];float run=Mathf.Abs(d.y)<.01f?1:Mathf.Abs(d.x)<.01f?0:.5f;var batch=At((line[i].x+line[j].x)*.5f,(line[i].y+line[j].y)*.5f);
            for(int k=1;k<profile.Length;k++)
            {
                var a=profile[k-1];var b=profile[k];
                Quad(batch,P(i,a.o,a.h),P(j,a.o,a.h),P(j,b.o,b.h),P(i,b.o,b.h),Paint(b.id,a.s,run),Paint(b.id,b.s,run));
            }
        }
        if(closed)return;
        // Ends beside a ramp are closed with a flat face.
        for(int e=0;e<2;e++)
        {
            int v=e==0?0:n-1;var way=e==0?line[0]-line[1]:line[n-1]-line[n-2];var b=At(line[v].x,line[v].y);int first=b.p.Count;
            foreach(var p in profile){b.p.Add(P(v,p.o,p.h));b.n.Add(new Vector3(way.x,0,way.y).normalized);b.c.Add(Paint(Coping,.8f));}
            for(int i=2;i<profile.Length;i++){b.t.Add(first);b.t.Add(first+(e==0?i-1:i));b.t.Add(first+(e==0?i:i-1));}
        }
    }

    // ---- speed arrows: small plates that lie on the ground, just as large as the arrows on them, pointing to the shop
    const float Plate=.17f;
    static readonly List<Rect> plates=new();
    /// <summary>How far a plate lifts whatever stands on it. Looks only.</summary>
    public static float Lift(Vector2 p)
    {
        for(int i=0;i<plates.Count;i++)
        {
            var r=plates[i];float e=Mathf.Min(Mathf.Min(p.x-r.xMin,r.xMax-p.x),Mathf.Min(p.y-r.yMin,r.yMax-p.y));
            if(e>-.25f)return Plate*Mathf.Clamp01((e+.25f)/.4f);
        }
        return 0;
    }
    static void Platforms()
    {
        plates.Clear();int arena=World.Arena-1;if(arena<0||arena>=Duel.centers.Length)return;
        foreach(var area in Duel.Arrows(arena))
        {
            var open=Open(area);if(open.width<3||open.height<3)continue;
            float y=World.Height(open.center.x,open.center.y);
            // Long lanes point along themselves, square ones straight at the shop.
            Vector2 to=Duel.centers[arena]-open.center;bool alongX=open.width>open.height*1.5f||open.height<=open.width*1.5f&&Mathf.Abs(to.x)>Mathf.Abs(to.y);
            var way=alongX?new Vector2(to.x<0?-1:1,0):new Vector2(0,to.y<0?-1:1);var side=new Vector2(-way.y,way.x);
            float length=alongX?open.width:open.height,half=Mathf.Min((alongX?open.height:open.width)*.5f-.8f,1.15f);
            const float thick=.40f,gap=.95f,edge=.32f,cut=.4f;const int n=3;
            float reach=half+thick+(n-1)*gap;                       // from the tail of the first arrow to the tip of the last
            int sets=Mathf.Max(1,Mathf.RoundToInt(length/11));
            for(int k=0;k<sets;k++)
            {
                var mid=open.center+way*((k-(sets-1)*.5f)*length/sets);
                var size=(alongX?new Vector2(reach,2*half):new Vector2(2*half,reach))+Vector2.one*2*edge;var r=new Rect(mid-size*.5f,size);plates.Add(r);
                var line=new List<Vector2>{new(r.xMin+cut,r.yMin),new(r.xMax-cut,r.yMin),new(r.xMax,r.yMin+cut),new(r.xMax,r.yMax-cut),new(r.xMax-cut,r.yMax),new(r.xMin+cut,r.yMax),new(r.xMin,r.yMax-cut),new(r.xMin,r.yMin+cut)};
                Sweep(line,true,y,plate);Fill(line,y+Plate-.03f,Side,.55f);
                for(int i=0;i<n;i++)
                {
                    var tip=mid+way*(reach*.5f-(n-1-i)*gap);
                    for(int s=-1;s<2;s+=2)
                    {
                        var end=tip-way*half+side*(half*s);
                        var arm=new List<Vector2>{tip,tip-way*thick,end-way*thick,end};if(s>0)arm.Reverse();
                        Fill(arm,y+Plate+.02f,Arrow,1);
                        for(int q=0;q<4;q++){var a=arm[q];var b=arm[(q+1)%4];Quad(At(a.x,a.y),new Vector3(a.x,y+Plate-.04f,a.y),new Vector3(b.x,y+Plate-.04f,b.y),new Vector3(b.x,y+Plate+.02f,b.y),new Vector3(a.x,y+Plate+.02f,a.y),Paint(Arrow,.5f),Paint(Arrow,.6f));}
                    }
                }
            }
        }
    }
    static readonly (float o,float h,int id,float s)[] plate={(0,-.05f,Coping,.6f),(0,.08f,Coping,.9f),(.05f,Plate,Coping,1.6f),(.15f,Plate,Coping,1),(.17f,Plate-.03f,Coping,.5f)};
    /// <summary>A flat convex shape, given counter-clockwise.</summary>
    static void Fill(List<Vector2> shape,float y,int id,float shade)
    {
        float turn=0;for(int i=0;i<shape.Count;i++){var a=shape[i];var c=shape[(i+1)%shape.Count];turn+=a.x*c.y-c.x*a.y;}
        var b=At(shape[0].x,shape[0].y);int k=b.p.Count;
        foreach(var p in shape){b.p.Add(new Vector3(p.x,y,p.y));b.n.Add(Vector3.up);b.c.Add(Paint(id,shade));}
        for(int i=2;i<shape.Count;i++){b.t.Add(k);b.t.Add(k+(turn>0?i:i-1));b.t.Add(k+(turn>0?i-1:i));}
    }
    /// <summary>The largest open and level part of a region.</summary>
    static Rect Open(Rect area)
    {
        int x0=Mathf.RoundToInt(area.xMin),x1=Mathf.RoundToInt(area.xMax),z0=Mathf.RoundToInt(area.yMin),z1=Mathf.RoundToInt(area.yMax);
        int level=World.Level(Mathf.FloorToInt(area.center.x),Mathf.FloorToInt(area.center.y)),best=0;var found=new Rect();
        var high=new int[x1-x0];
        for(int z=z0;z<z1;z++)
        {
            for(int x=x0;x<x1;x++)high[x-x0]=World.Walkable(x,z)&&World.Level(x,z)==level?high[x-x0]+1:0;
            for(int a=0;a<high.Length;a++)
            {
                int low=999;
                for(int b=a;b<high.Length&&(low=Mathf.Min(low,high[b]))>0;b++)
                    if(low*(b-a+1)>best){best=low*(b-a+1);found=new Rect(x0+a,z+1-low,b-a+1,low);}
            }
        }
        return found;
    }
}
