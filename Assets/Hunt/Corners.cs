using System.Collections.Generic;
using UnityEngine;

// Cliffs meet at 45 degrees. Wherever one cell of four differs in height, the corner is cut:
// one cell deep on long walls, less on short ones. Floor that the source map leaves open always stays open:
// there the cut only trims the tip of one cell, so every gap, lane and building site is as wide as in the source.
public static partial class World
{
    public struct Cut
    {
        public int x,z,sx,sz;      // corner point and the direction from it into the odd cell
        public float size;         // length of both legs
        public float odd,other;    // floor of the odd cell and of the three others
        public bool isVoid;        // the three others lie outside the arena
        public bool Outward=>isVoid||odd>other;
        /// <summary>Distance of a point past the cut line, negative inside the cut.</summary>
        public float Past(Vector2 p)=>((p.x-x)*sx+(p.y-z)*sz-size)*.70710678f;
    }
    static readonly Dictionary<int,Cut> cuts=new();
    static readonly Dictionary<int,List<Cut>> cutCells=new();
    static readonly bool[] closed=new bool[Area];
    /// <summary>For tests: keep the square cells of the source map.</summary>
    public static bool SquareCorners;
    public static IEnumerable<Cut> Cuts=>cuts.Values;
    public static bool CutAt(int x,int z,out Cut cut)=>cuts.TryGetValue(x+257*z,out cut);
    static List<Cut> CutsOf(int x,int z)=>cutCells.TryGetValue(x+256*z,out var list)?list:null;

    static void CutCorners()
    {
        cuts.Clear();cutCells.Clear();System.Array.Clear(closed,0,Area);
        if(SquareCorners)return;
        const int none=-1,ramp=-2;
        int Floor(int x,int z)=>!Inside(x,z)||IsRock(x,z)?none:(grid[x+256*z]&63)!=0?ramp:grid[x+256*z];
        float High(int level)=>level<0?-2:((level>>6)-1)*2;
        var ore=new HashSet<int>();
        foreach(var m in minerals){int c=Mathf.FloorToInt(m.x)+256*Mathf.FloorToInt(m.z);ore.Add(c);ore.Add(c-1);}
        var open=new List<int>();
        for(int z=bounds.yMin;z<=bounds.yMax;z++)for(int x=bounds.xMin;x<=bounds.xMax;x++)
        {
            int a=Floor(x-1,z-1),b=Floor(x,z-1),c=Floor(x-1,z),d=Floor(x,z);
            if(a==ramp||b==ramp||c==ramp||d==ramp)continue;
            int sx,sz,odd,other;
            if(a==b&&b==c&&d!=a){sx=1;sz=1;odd=d;other=a;}
            else if(a==b&&b==d&&c!=a){sx=-1;sz=1;odd=c;other=a;}
            else if(a==c&&c==d&&b!=a){sx=1;sz=-1;odd=b;other=a;}
            else if(b==c&&c==d&&a!=b){sx=-1;sz=-1;odd=a;other=b;}
            else continue;
            // Rock shapes itself. Only walls are cut against it.
            if(odd==none||other==none&&!IsWall(sx>0?x:x-1,sz>0?z:z-1))continue;
            int Cx(int i)=>x+(sx>0?i:-1-i);
            int Cz(int j)=>z+(sz>0?j:-1-j);
            // Straight wall on both sides of the corner.
            int run=0,rise=0;
            while(run<8&&Floor(Cx(run),Cz(0))==odd&&Floor(Cx(run),Cz(-1))==other)run++;
            while(rise<8&&Floor(Cx(0),Cz(rise))==odd&&Floor(Cx(-1),Cz(rise))==other)rise++;
            int room=Mathf.Min(run,rise);
            float size=room>=2?.75f:.5f;
            for(int want=1;want>0;want--)
            {
                if(room<2*want)continue;
                bool fits=true,used=false;
                for(int j=0;j<want;j++)for(int i=0;i+j<want;i++)
                {
                    int u=Cx(i),v=Cz(j);
                    fits&=Floor(u,v)==odd&&!ore.Contains(u+256*v);used|=Walkable(u,v);
                }
                if(!fits||used)continue;
                size=want;break;
            }
            var cut=new Cut{x=x,z=z,sx=sx,sz=sz,size=size,odd=High(odd),other=High(other),isVoid=other==none};
            cuts[x+257*z]=cut;
            int cells=Mathf.CeilToInt(size);
            for(int j=0;j<cells;j++)for(int i=0;i+j<cells;i++)
            {
                int at=Cx(i)+256*Cz(j);
                if(!cutCells.TryGetValue(at,out var list))cutCells[at]=list=new List<Cut>();
                list.Add(cut);
                if(size>=1)open.Add(at);
            }
        }
        // Closed only now, so the result does not depend on the order of the scan.
        foreach(int at in open)closed[at]=true;
    }
    /// <summary>What the cuts leave of a cell, as an outline.</summary>
    public static List<Vector2> Outline(int x,int z)
    {
        var rest=new List<Vector2>{new(x,z),new(x,z+1),new(x+1,z+1),new(x+1,z)};
        if(CutsOf(x,z) is {} list)foreach(var cut in list){Clip(rest,clipped,cut,true);rest.Clear();rest.AddRange(clipped);}
        return rest;
    }
    /// <summary>Does a deck of this height end here: lower ground, a ramp, rock or the border?</summary>
    public static bool Falls(Vector2 p,float deck)
    {
        int x=Mathf.FloorToInt(p.x),z=Mathf.FloorToInt(p.y);
        if(!Inside(x,z)||IsRock(x,z)||slopes[x+256*z]!=Vector2Int.zero)return true;
        float floor=Sample(x+256*z,.5f,.5f);
        if(CutsOf(x,z) is {} list)foreach(var cut in list)if(cut.Past(p)<0){if(cut.isVoid)return true;floor=cut.other;}
        return floor<deck-.5f;
    }
    /// <summary>Does a cut open this cell to the land outside?</summary>
    public static bool CutToRock(int x,int z){if(CutsOf(x,z) is {} list)foreach(var cut in list)if(cut.isVoid)return true;return false;}
    /// <summary>The rim of a cliff: a jet pack passes over it, nothing else does.</summary>
    public static bool Rim(int x,int z)=>IsWall(x,z)||Inside(x,z)&&closed[x+256*z]&&!IsRock(x,z);
    /// <summary>Not walkable in the source map. Cells closed by a cut corner do not count.</summary>
    static bool Barred(int x,int z)=>!closed[x+256*z]&&!Walkable(x,z);

    static readonly List<Vector2> shape=new(),clipped=new();
    /// <summary>Part of the unit cell on one side of a cut, in the winding of the ground quads.</summary>
    static void Clip(List<Vector2> from,List<Vector2> to,Cut cut,bool keep)
    {
        to.Clear();
        for(int i=0;i<from.Count;i++)
        {
            var p=from[i];var q=from[(i+1)%from.Count];
            float a=cut.Past(p),b=cut.Past(q);if(!keep){a=-a;b=-b;}
            if(a>=-1e-4f)to.Add(p);
            if(a>1e-4f&&b<-1e-4f||a<-1e-4f&&b>1e-4f)to.Add(Vector2.Lerp(p,q,a/(a-b)));
        }
    }
}
