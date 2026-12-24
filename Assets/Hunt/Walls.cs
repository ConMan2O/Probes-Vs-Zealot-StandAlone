using System.Collections.Generic;
using UnityEngine;

// The wall is the barrier. Every blocked cell of a deck is part of a raised wall that can be seen, or of the rock around the
// arena; everything inside the walls is floor. The grid is refined once at load, the same way for every arena and player.
public static partial class World
{
    const byte WallPart=1,RockPart=2;
    static byte[] parts=new byte[Area];
    /// <summary>A cell filled by the raised wall round a deck.</summary>
    public static bool IsWall(int x,int z)=>Inside(x,z)&&parts[x+256*z]==WallPart;
    /// <summary>A cell of the rock between and around the bases. Outlands draws it.</summary>
    public static bool IsRock(int x,int z)=>Inside(x,z)&&parts[x+256*z]==RockPart;
    static readonly int[] ring={1,-1,256,-256,257,255,-255,-257};
    static bool OnMap(int i)=>i>=257&&i<Area-257;
    static bool Deck(int i)=>grid[i]==128||grid[i]==192;

    static HashSet<int> OreCells()
    {
        var ore=new HashSet<int>();
        foreach(var m in minerals){int c=Mathf.FloorToInt(m.x)+256*Mathf.FloorToInt(m.z);ore.Add(c);ore.Add(c-1);}
        if(saved==null)foreach(var l in Barriers)for(int z=l.y;z<=l.z;z++)ore.Add(l.x+256*z);
        return ore;
    }
    static List<List<int>> Groups(System.Predicate<int> member,bool diagonal)
    {
        var all=new List<List<int>>();var seen=new bool[Area];
        for(int s=257;s<Area-257;s++)
        {
            if(seen[s]||!member(s))continue;
            var q=new List<int>{s};seen[s]=true;
            for(int k=0;k<q.Count;k++)for(int j=0;j<(diagonal?8:4);j++)
            {
                int n=q[k]+ring[j];if(OnMap(n)&&!seen[n]&&member(n)&&grid[n]==grid[s]){seen[n]=true;q.Add(n);}
            }
            all.Add(q);
        }
        return all;
    }
    static bool Any(int i,System.Predicate<int> test){for(int j=0;j<8;j++)if(OnMap(i+ring[j])&&test(i+ring[j]))return true;return false;}

    /// <summary>Opens blocked floor inside the bases and squares up what is left, so that only real walls block.</summary>
    static void Refine()
    {
        var ore=OreCells();
        bool Shut(int i)=>grid[i+Area]!=0&&!ore.Contains(i)&&grid[i+Area]!=253;
        bool Solid(int i)=>Deck(i)&&Shut(i);
        bool Floor(int i)=>Deck(i)&&!Shut(i);
        for(int i=257;i<Area-257;i++)
        {
            if(ore.Contains(i))continue;
            if(grid[i+Area]==253&&((i&255)-Statue.x is <0 or >2||(i>>8)-Statue.y is <0 or >2))grid[i+Area]=254; // no statue there
            grid[i+2*Area]=0;                                                       // floor that refuses buildings without a reason
            if((grid[i]&63)!=0)grid[i+Area]=0;                                       // half a cell missing from a ramp
        }
        // Single blocked cells at the foot of a wall or beside a ramp become part of that wall.
        foreach(var g in Groups(i=>grid[i]==64&&Shut(i),true))
        {
            if(g.Count>3)continue;
            foreach(int i in g)
            {
                byte level=0;foreach(int c in g)for(int j=0;j<4;j++)if(Solid(c+ring[j]))level=(byte)Mathf.Max(level,grid[c+ring[j]]);
                if(level>0){grid[i]=level;grid[i+Area]=254;}
            }
        }
        bool Core(int i)=>Solid(i)&&!Any(i,n=>Floor(n)&&grid[n]==grid[i]);
        // A ramp counts as a drop only straight beside a cell: past the corner of its upper end the next wall already stands.
        bool Drop(int i){for(int j=0;j<8;j++){int n=i+ring[j];if(grid[n]<grid[i]&&(j<4||(grid[n]&63)==0))return true;}return false;}
        bool Mass(int i)=>Core(i)&&!Drop(i);
        // A blocked cell with neither a drop nor rock beside it holds nothing back: it is floor, unless it parts two bases.
        bool Spare(int i)=>Solid(i)&&!Drop(i)&&!Any(i,Mass)&&Any(i,n=>Floor(n)&&!ore.Contains(n)&&grid[n]==grid[i]);
        foreach(var g in Groups(Spare,false))
        {
            int level=grid[g[0]],x0=255,x1=0,z0=255,z1=0;
            var near=new HashSet<int>();
            foreach(int i in g)
            {
                x0=Mathf.Min(x0,i&255);x1=Mathf.Max(x1,i&255);z0=Mathf.Min(z0,i>>8);z1=Mathf.Max(z1,i>>8);
                for(int j=0;j<8;j++)if(Floor(i+ring[j])&&grid[i+ring[j]]==level&&!ore.Contains(i+ring[j]))near.Add(i+ring[j]);
            }
            // All floor round the group must hang together close by, without the group itself.
            var seen=new HashSet<int>();var q=new List<int>();
            foreach(int s in near){q.Add(s);seen.Add(s);break;}
            for(int k=0;k<q.Count;k++)for(int j=0;j<4;j++)
            {
                int n=q[k]+ring[j],x=n&255,z=n>>8;
                if(x<x0-2||x>x1+2||z<z0-2||z>z1+2||!Floor(n)||grid[n]!=level||!seen.Add(n))continue;
                q.Add(n);
            }
            // Every opened cell must lie in a clear block of two by two, or the Zealot could not come near it.
            bool Clear(int i){bool F(int n)=>(Floor(n)||g.Contains(n))&&grid[n]==level&&!ore.Contains(n);foreach(int a in new[]{1,-1})foreach(int b in new[]{256,-256})if(F(i+a)&&F(i+b)&&F(i+a+b))return true;return false;}
            if(near.IsSubsetOf(seen)&&g.TrueForAll(Clear))foreach(int i in g)grid[i+Area]=0;
        }
        // Where a deck runs straight into higher rock it gets its own wall in front of the rock.
        var lowered=new List<(int,byte)>();
        for(int i=257;i<Area-257;i++)
        {
            if(!Core(i))continue;byte level=0;bool own=false;
            for(int j=0;j<4;j++){int n=Mathf.Clamp(i+2*ring[j],0,Area-1);own|=Floor(n)&&grid[n]==grid[i];}
            if(own)continue;                                                        // the outer half of a thick wall
            for(int j=0;j<8;j++)if(Floor(i+ring[j]))level=(byte)Mathf.Max(level,grid[i+ring[j]]);
            if(level>0)lowered.Add((i,level));
        }
        // A deck that ends at an open pit gets its wall on the pit's side; no floor is lost.
        for(int i=257;i<Area-257;i++)
        {
            if(grid[i]!=0)continue;byte level=0;
            for(int j=0;j<8;j++)if(Floor(i+ring[j]))level=(byte)Mathf.Max(level,grid[i+ring[j]]);
            if(level>0)lowered.Add((i,level));
        }
        foreach(var (i,level) in lowered){grid[i]=level;grid[i+Area]=254;}
    }

    /// <summary>Tells walls from rock.</summary>
    static void Sort()
    {
        System.Array.Clear(parts,0,Area);
        var ore=OreCells();
        bool Shut(int i)=>grid[i+Area]!=0&&!ore.Contains(i)&&grid[i+Area]!=253;
        for(int i=257;i<Area-257;i++)
        {
            if((grid[i]&63)!=0||!Shut(i)||grid[i]==0)continue;
            parts[i]=Deck(i)&&Any(i,n=>grid[n]==grid[i]&&!Shut(n))?WallPart:RockPart;
        }
        // Short spurs that touch no floor belong to the wall they stand on.
        foreach(var g in Groups(i=>parts[i]==RockPart&&Deck(i),true))
        {
            if(g.Count>5)continue;bool rock=false;
            foreach(int i in g)rock|=Any(i,n=>parts[n]==RockPart&&!g.Contains(n));
            if(!rock)foreach(int i in g)parts[i]=WallPart;
        }
        foreach(var g in Groups(i=>grid[i]==0,true))if(g.Count<=60)foreach(int i in g)parts[i]=RockPart; // pits between the bases are filled with rock
    }
}
