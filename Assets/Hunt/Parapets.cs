using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>The edge of every deck: the floor runs out over the blocked cells as a border of plain slabs and ends in one thin dark rim
/// at the drop, unbroken round every corner and cut at 45 degrees.</summary>
static class Parapets
{
    const float Flush=.015f,Divider=.42f;
    const int Side=12,Coping=13,Top=14,Light=15;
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

    // Everything lies on a grid of quarter cells.
    static Vector2Int Q(Vector2 p)=>new(Mathf.RoundToInt(p.x*4),Mathf.RoundToInt(p.y*4));
    /// <summary>Floor corner filled at 45 degrees where the wall turns round a base.</summary>
    const float Fillet=.5f;

    public static void Build(Transform parent)
    {
        batches.Clear();
        foreach(int level in new[]{128,192})Deck(level);
        Pylons();
        foreach(var pair in batches)
        {
            var b=pair.Value;var mesh=new Mesh{name="~Wall "+pair.Key,indexFormat=b.p.Count>65000?IndexFormat.UInt32:IndexFormat.UInt16};
            mesh.SetVertices(b.p);mesh.SetNormals(b.n);mesh.SetColors(b.c);mesh.SetTriangles(b.t,0);mesh.UploadMeshData(true);
            var go=new GameObject(mesh.name);go.transform.SetParent(parent,false);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;go.AddComponent<MeshRenderer>().sharedMaterial=DeckDetails.Material;
        }
        batches.Clear();
    }

    static void Deck(int level)
    {
        var area=World.Bounds;float y=((level>>6)-1)*2,top=Flush;
        bool Wall(int x,int z)=>World.IsWall(x,z)&&World.Level(x,z)==level;
        var edges=new HashSet<(Vector2Int a,Vector2Int b)>();
        // Outline with the wall on its left. Shared edges of neighbouring pieces cancel out.
        void Piece(List<Vector2> shape,float run=.5f)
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
            var mid=shape[0];var batch=At(mid.x,mid.y);int first=batch.p.Count;
            foreach(var p in shape){batch.p.Add(new Vector3(p.x,y+top,p.y));batch.n.Add(Vector3.up);batch.c.Add(Paint(Top,1,run));}
            for(int i=2;i<shape.Count;i++){batch.t.Add(first);batch.t.Add(first+i);batch.t.Add(first+i-1);}
        }
        for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
        {
            if(Wall(x,z))
            {
                bool w=Wall(x-1,z),e=Wall(x+1,z),s=Wall(x,z-1),n=Wall(x,z+1);var shape=World.Outline(x,z);
                // Corners that point into the base are cut like the outer ones, so a step in the wall is one clean slant.
                if(w!=e&&s!=n&&World.CutFree(x,z))
                {
                    int sx=w?1:-1,sz=s?1:-1;bool Open(int a,int b)=>World.Level(a,b)==level&&!World.IsWall(a,b)&&!World.IsRock(a,b);
                    if(Open(x+sx,z)&&Open(x,z+sz)&&Open(x+sx,z+sz))
                    {
                        var c=new Vector2(x+(sx>0?1:0),z+(sz>0?1:0));shape=new List<Vector2>();
                        foreach(var p in new[]{new Vector2(x,z),new Vector2(x,z+1),new Vector2(x+1,z+1),new Vector2(x+1,z)})
                        {
                            if(p!=c){shape.Add(p);continue;}
                            Vector2 a=c-new Vector2(sx*Fillet,0),b=c-new Vector2(0,sz*Fillet);
                            if(sx==sz){shape.Add(a);shape.Add(b);}else{shape.Add(b);shape.Add(a);}
                        }
                    }
                }
                Piece(shape,(w||e)&&!s&&!n?1:(s||n)&&!w&&!e?0:.5f);
            }
            // Corner of the floor between two walls.
            else if(World.Level(x,z)==level&&!World.IsRock(x,z)&&World.CutFree(x,z))
                for(int sz=-1;sz<2;sz+=2)for(int sx=-1;sx<2;sx+=2)
                {
                    if(!Wall(x+sx,z)||!Wall(x,z+sz)||!Wall(x+sx,z+sz))continue;
                    var c=new Vector2(x+(sx>0?1:0),z+(sz>0?1:0));
                    Piece(new List<Vector2>{c,c-new Vector2(sx*Fillet,0),c-new Vector2(0,sz*Fillet)});
                }
        }
        // Where a low corner is cut the deck reaches out over it, and its wall with it.
        foreach(var cut in World.Cuts)
        {
            if(cut.isVoid||cut.Outward||cut.other!=y)continue;
            int walls=0;for(int v=-1;v<1;v++)for(int u=-1;u<1;u++)if(Wall(cut.x+u,cut.z+v))walls++;
            if(walls>1)
                Piece(new List<Vector2>{new(cut.x,cut.z),new(cut.x+cut.sx*cut.size,cut.z),new(cut.x,cut.z+cut.sz*cut.size)});
        }
        Trace(edges,y,false);
        // A wall between two halves on one level has no drop to show it, so it stands up as a low ridge from rim to rim.
        edges.Clear();
        bool Bare(int x,int z){if(!Wall(x,z))return false;for(int v=-1;v<2;v++)for(int u=-1;u<2;u++)if((u!=0||v!=0)&&World.Falls(new Vector2(x+u+.5f,z+v+.5f),y))return false;return Parts(x,z,1,0)||Parts(x,z,0,1);}
        // Floor on both sides, at most three cells of wall between.
        bool Parts(int x,int z,int u,int v){int a=1,b=1;while(a<4&&Wall(x+a*u,z+a*v))a++;while(b<4&&Wall(x-b*u,z-b*v))b++;return a+b<5&&Clear(x+a*u,z+a*v)&&Clear(x-b*u,z-b*v);}
        bool Clear(int x,int z)=>World.Walkable(x,z)&&World.Level(x,z)==level;
        top=Divider-.04f;
        for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
            if(Wall(x,z)&&(Bare(x,z)||Bare(x-1,z)||Bare(x+1,z)||Bare(x,z-1)||Bare(x,z+1)))Piece(World.Outline(x,z),Wall(x-1,z)||Wall(x+1,z)?1:0);
        Trace(edges,y,true);
    }

    // Offset from the outline, height above the deck, paint and shade.
    static readonly (float o,float h,int id,float s)[] rim=
    {
        (-.05f,-.24f,Coping,.55f),(-.05f,.15f,Coping,.95f),(.01f,.21f,Coping,1.45f),(.25f,.21f,Coping,1),(.31f,.15f,Coping,.8f),(.31f,0,Coping,.45f)
    },
    ridge={(.02f,-.02f,Side,.5f),(.02f,Divider-.10f,Side,.9f),(-.02f,Divider-.10f,Coping,.55f),(-.02f,Divider-.03f,Coping,.95f),(.04f,Divider,Coping,1.35f),(.22f,Divider,Coping,1),(.22f,Divider-.05f,Coping,.6f)};
    /// <summary>Closes the outlines and lays the rim along every stretch that ends at a drop. Towards its own floor there is no edge to see.</summary>
    static void Trace(HashSet<(Vector2Int a,Vector2Int b)> edges,float y,bool divider)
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
                // Where two outlines touch in a point, the sharpest left turn keeps each piece whole.
                if(list.Count>1&&way!=Vector2Int.zero){float best=-9;for(int i=0;i<list.Count;i++){float turn=Vector2.SignedAngle(way,list[i]-at);if(turn>179)turn=-181;if(turn>best){best=turn;pick=i;}}}
                var to=list[pick];list.RemoveAt(pick);if(list.Count==0)next.Remove(at);
                loop.Add(at);way=to-at;at=to;
            }while(at!=start&&next.ContainsKey(at));
            int n=loop.Count;if(n<3)continue;
            if(divider){Sweep(loop,true,y,ridge);continue;}
            var outer=new bool[n];int first=-1;
            for(int i=0;i<n;i++)
            {
                Vector2 a=loop[i],b=loop[(i+1)%n],d=(b-a).normalized;outer[i]=World.Falls((a+b)*.125f+new Vector2(d.y,-d.x)*.2f,y);
            }
            for(int i=0;i<n;i++)if(outer[i]&&!outer[(i+n-1)%n]){first=i;break;}
            if(first<0){if(outer[0])Sweep(loop,true,y,rim);else Joint(loop,0,n,y);continue;}
            for(int k=0;k<n;)
            {
                int s=(first+k)%n,m=1;while(k+m<n&&outer[(s+m)%n]==outer[s])m++;
                if(outer[s]){var part=new List<Vector2Int>();for(int i=0;i<=m;i++)part.Add(loop[(s+i)%n]);Sweep(part,false,y,rim);}
                else Joint(loop,s,m,y);
                k+=m;
            }
        }
    }
    static void Joint(List<Vector2Int> loop,int from,int count,float y)
    {
        for(int i=0;i<count;i++)
        {
            Vector2 a=(Vector2)loop[(from+i)%loop.Count]*.25f,b=(Vector2)loop[(from+i+1)%loop.Count]*.25f;
            Quad(At(a.x,a.y),new Vector3(a.x,y-.02f,a.y),new Vector3(b.x,y-.02f,b.y),new Vector3(b.x,y+Flush,b.y),new Vector3(a.x,y+Flush,a.y),Paint(Top,1),Paint(Top,1));
        }
    }
    static void Sweep(List<Vector2Int> path,bool closed,float y,(float o,float h,int id,float s)[] profile)
    {
        // Straight stretches become one piece.
        var line=new List<Vector2>();int n=path.Count;
        for(int i=0;i<n;i++)
        {
            bool end=!closed&&(i==0||i==n-1);
            if(end||path[i]-path[(i+n-1)%n]!=path[(i+1)%n]-path[i])line.Add((Vector2)path[i]*.25f);
        }
        n=line.Count;int spans=closed?n:n-1;if(closed?n<3:n<2)return;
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

    /// <summary>A slim upright on both sides of every way into a base, with a lit slit: ramps are found at once.</summary>
    static void Pylons()
    {
        var area=World.Bounds;
        for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
        {
            if(!World.IsWall(x,z))continue;float y=World.Height(x+.5f,z+.5f);
            for(int j=0;j<4;j++)
            {
                var d=World.Dir(j);int u=x+d.x,v=z+d.y;
                if(!World.Inside(u,v))continue;var s=World.Slope(u,v);
                // The upper row of a ramp, seen from the side.
                if(s==Vector2Int.zero||s==d||s==-d||y-World.Height(u+.5f,v+.5f)>.5f||World.Inside(u+s.x,v+s.y)&&World.Slope(u+s.x,v+s.y)!=Vector2Int.zero)continue;
                Pylon(new Vector3(x+.5f+d.x*.08f,y,z+.5f+d.y*.08f));break;
            }
        }
    }
    static void Pylon(Vector3 at)
    {
        var b=At(at.x,at.z);
        // Eight sided shaft: half width, height, paint, shade.
        (float r,float h,int id,float s)[] rings={(.40f,.3f,Side,.7f),(.40f,.86f,Side,1),(.44f,.86f,Coping,.7f),(.44f,.98f,Coping,1),(.30f,1.10f,Coping,1),(.24f,1.10f,Light,1),(.24f,1.24f,Light,1),(.31f,1.24f,Coping,.8f),(.31f,1.32f,Coping,1),(.20f,1.42f,Coping,1)};
        Vector3 P(int i,float r,float h){const float cut=.42f;i&=7;int q=i>>1;float a=(i&1)==0?1:cut,c=(i&1)==0?cut:1;var p=new Vector2(a,c);if((q&1)!=0)p=new Vector2(-c,a);if((q&2)!=0)p=-p;return at+new Vector3(p.x*r,h,p.y*r);}
        for(int k=1;k<rings.Length;k++)
        {
            var a=rings[k-1];var c=rings[k];
            for(int i=0;i<8;i++)Quad(b,P(i,a.r,a.h),P(i+1,a.r,a.h),P(i+1,c.r,c.h),P(i,c.r,c.h),Paint(c.id,a.id==c.id?a.s:c.s),Paint(c.id,c.s));
        }
        var last=rings[rings.Length-1];int first=b.p.Count;
        for(int i=0;i<8;i++){b.p.Add(P(i,last.r,last.h));b.n.Add(Vector3.up);b.c.Add(Paint(Light,1));}
        for(int i=2;i<8;i++){b.t.Add(first);b.t.Add(first+i);b.t.Add(first+i-1);}
    }
}
