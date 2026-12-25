using UnityEngine;
using System.Collections.Generic;

/// <summary>Build4's 256-square SC2 grid maps to positive world X/Z.</summary>
public static partial class World
{
    const int Area = 65536;
    // Three byte planes: t3SyncCliffLevel low bytes, Pnp, Pnb. Wall strips (254) and the statue (253) are baked into Pnp;
    // the strips carry the level of the deck they belong to.
    static byte[] grid;
    static Vector3[] minerals,single;
    // CTC swaps the gold bases of the small arenas for others: x, z, right, top. The first group turns blue, the second gold.
    static readonly float[] plain={33.5f,202,52,222.5f, 217,188.04f,246.03f,193.65f, 87.4f,200,100.6f,206, 75,190,80,200.63f, 74.5f,203.88f,80,226, 167.75f,191.5f,173.25f,216.5f, 140,178,160,181.75f, 139.1f,222.5f,160.5f,226.75f},
        golden={119.5f,192,134,226.27f, 115.66f,161.6f,148.34f,175.4f, 109.5f,232.5f,145,247};
    static bool Within(float[] areas,Vector3 m){for(int i=0;i<areas.Length;i+=4)if(m.x>=areas[i]&&m.x<=areas[i+2]&&m.z>=areas[i+1]&&m.z<=areas[i+3])return true;return false;}
    public static Vector3[] Minerals { get { Load(); return minerals; } }
    /// <summary>Unbroken rows of rock across the fourth arena: x, first and last z.</summary>
    public static readonly Vector3Int[] Barriers={new(157,8,24),new(157,32,61),new(156,71,94),new(156,123,149)};
    static readonly Vector2Int[] dirs = {Vector2Int.right, Vector2Int.up, Vector2Int.left, Vector2Int.down};
    static readonly Vector2Int[] slopes = new Vector2Int[Area];
    static readonly RectInt[] arenas = {
        new RectInt(0,0,256,256), new RectInt(8,160,72,88), new RectInt(88,160,72,88),
        new RectInt(168,160,80,88), new RectInt(8,5,240,147), new RectInt(96,96,64,64), new RectInt(8,160,240,88)
    };
    static RectInt bounds = arenas[0];
    static GameObject root;
    static int current,shown=-1;
    /// <summary>1 to 5 are the single arenas, 6 is the joined map, 0 none.</summary>
    public static int Arena=>current;
    static byte[] saved;
    static Vector3[] fields;
    static Vector2Int[] savedSlopes;
    public static void SetArena(int id){
        Load();
        bounds=arenas[id];Route.ResetClearance();
        if(single!=null){minerals=single;single=null;}
        if(id==5&&saved==null){
            saved=grid;fields=minerals;savedSlopes=(Vector2Int[])slopes.Clone();
            grid=new byte[Area*3];
            System.Array.Clear(slopes,0,Area);
            var nodes=new List<Vector3>();
            for(int z=96;z<160;z++)for(int x=96;x<160;x++){
                int i=x+256*z;
                bool lake=(x-110)*(x-110)+2*(z-121)*(z-121)<86;
                bool high=z>=141||x>=143&&z<=115;
                grid[i]=(byte)(lake?0:high?128:64);
                if(lake||x==96||x==159||z==96||z==159)grid[i+Area]=255;
                if(z>=138&&z<141&&(x>=106&&x<110||x>=144&&x<148)){
                    grid[i]=(byte)(72+16*(z-138));slopes[i]=Vector2Int.up;
                }
                if(z>=116&&z<119&&x>=148&&x<152){
                    grid[i]=(byte)(72+16*(118-z));slopes[i]=Vector2Int.down;
                }
            }
            void Row(int x,int z,int n,bool rich){
                for(int k=0;k<n;k++,x+=2){
                    nodes.Add(new Vector3(x,rich?1:0,z+.5f));
                    grid[2*Area+x+256*z]=grid[2*Area+x-1+256*z]=255;
                }
            }
            Row(100,157,9,false);Row(121,157,7,true);Row(139,157,9,false);
            Row(100,98,9,false);Row(145,98,6,true);Row(105,128,6,true);
            Row(105,114,6,false);Row(146,128,5,false);
            minerals=nodes.ToArray();
        }else if(id!=5&&saved!=null){
            grid=saved;saved=null;minerals=fields;savedSlopes.CopyTo(slopes,0);
        }
        if(id==6){
            single=minerals;minerals=(Vector3[])minerals.Clone();
            for(int i=0;i<minerals.Length;i++)if(Within(plain,minerals[i]))minerals[i].y=0;else if(Within(golden,minerals[i]))minerals[i].y=1;
        }
        current=id;Sort();CutCorners();Route.ResetClearance();
        if(root)Show();
    }

    static void Load()
    {
        if (grid != null) return;
        grid = Resources.Load<TextAsset>("Build4Deck").bytes;
        var records=Resources.Load<TextAsset>("Build4Fields").bytes;
        minerals=new Vector3[records.Length/3];
        for(int i=0;i<minerals.Length;i++)
        {
            minerals[i]=new Vector3(records[3*i],records[3*i+2],records[3*i+1]+.5f);
            // The SC2 object layer applies this 2x1 footprint separately from Pnb.
            int cell=2*Area+records[3*i]+256*records[3*i+1];
            grid[cell]=grid[cell-1]=255;
        }
        // Tree lines of the source map, one tree per cell without a gap: x, first and last z.
        foreach(var l in Barriers)for(int z=l.y;z<=l.z;z++)grid[Area+l.x+256*z]=255;
        // Each axis-aligned ramp has three stripes encoded 8,24,40 above the low plateau.
        for (int i=0;i<Area;i++)
        {
            int stripe = grid[i]&63;
            if (stripe==0) continue;
            foreach (var d in dirs)
            {
                int offset = d.x + 256*d.y;
                if ((stripe==40 && grid[i-offset]==grid[i]-16) ||
                    (stripe!=40 && grid[i+offset]==grid[i]+16))
                {
                    slopes[i]=d;
                    break;
                }
            }
        }
        Refine();
    }
    public static bool Walkable(int x, int z)
    {
        Load();
        if (!bounds.Contains(new Vector2Int(x,z))) return false;
        int i=x+256*z;
        // Each cell contains four subcells. As in the source map a cell with any of them blocked takes no
        // building and leaves no room to pass, so every choke needs exactly as many walls as there.
        return !closed[i] && grid[i]!=0 && grid[i+Area]==0;
    }
    public static bool Buildable(int x,int z) =>
        Walkable(x,z) && grid[2*Area+x+256*z]==0;

    static float Sample(int i,float u,float v)
    {
        int stripe=grid[i]&63;
        float h=((grid[i]>>6)-1)*2;
        if (stripe==0) return h;
        var d=slopes[i];
        return h+((stripe-8)/16+.5f+d.x*(u-.5f)+d.y*(v-.5f))*(2f/3f);
    }

    public static float Height(float x,float z)
    {
        Load();
        int a=Mathf.Clamp(Mathf.FloorToInt(x),0,255), b=Mathf.Clamp(Mathf.FloorToInt(z),0,255);
        return Sample(a+256*b,x-a,z-b);
    }

    static bool Across(int i,int dx,int dz)
    {
        int j=i+dx+256*dz;
        if (grid[i]==grid[j]) return true;
        return Mathf.Abs(Sample(i,.5f+.5f*dx,.5f+.5f*dz)-Sample(j,.5f-.5f*dx,.5f-.5f*dz))<.01f;
    }

    public static bool CanStep(int x,int z,int nx,int nz)
    {
        int dx=nx-x,dz=nz-z;
        if (Mathf.Abs(dx)>1 || Mathf.Abs(dz)>1 || !Walkable(x,z) || !Walkable(nx,nz)) return false;
        int i=x+256*z;
        if (dx==0 || dz==0) return Across(i,dx,dz);
        return Walkable(nx,z) && Walkable(x,nz) && Across(i,dx,0) && Across(i,0,dz)
            && Across(i+dx,0,dz) && Across(i+256*dz,dx,0);
    }

    /// <summary>Creates the visual world. Later SetArena calls swap its contents.</summary>
    public static GameObject Build()
    {
        Load();
        root=new GameObject("Battlefield");
        shown=-1;
        Show();
        return root;
    }

    // ---- read-only helpers for the visual builders ----
    public static RectInt Bounds=>bounds;
    public static float Corner(int x,int z,int u,int v)=>Sample(x+256*z,u,v);
    /// <summary>Encoded cliff level: 0 pit, 64 low ground, 128 and 192 decks. Values between are ramps.</summary>
    public static int Level(int x,int z)=>grid[x+256*z];
    public static Vector2Int Slope(int x,int z)=>slopes[x+256*z];
    public static bool Solid(int x,int z)=>grid[x+256*z+Area]==255;
    /// <summary>South-west cell of the statue beside the shop, three cells square, as in the source map.</summary>
    public static readonly Vector2Int Statue=new(117,209);
    public static bool HasStatue=>current==2||current==6;
    public static bool Inside(int x,int z)=>x>=bounds.xMin&&x<bounds.xMax&&z>=bounds.yMin&&z<bounds.yMax;
    public static Vector2Int Dir(int j)=>dirs[j];

    static Material deck;
    static void Show()
    {
        if(shown==current&&root.transform.childCount>0)return;
        shown=current;
        for(int i=root.transform.childCount-1;i>=0;i--)
        {
            var old=root.transform.GetChild(i).gameObject;
            foreach(var filter in old.GetComponentsInChildren<MeshFilter>(true))
                if(filter.sharedMesh&&filter.sharedMesh.name[0]=='~')Object.DestroyImmediate(filter.sharedMesh);
            Object.DestroyImmediate(old);
        }
        var place=new GameObject("Arena "+current).transform;
        place.SetParent(root.transform,false);
        int theme=current==6?1:Mathf.Max(0,current-1);
        Stage.Set(theme,place,current==6);
        if(deck)Object.DestroyImmediate(deck);
        var ground=deck=new Material(Resources.Load<Shader>("HuntDeck")){name="Ground"};
        Stage.Bind(ground);
        var plating=new DeckDetails(place);
        for(int z=bounds.yMin&~31;z<bounds.yMax;z+=32)
        for(int x=bounds.xMin&~31;x<bounds.xMax;x+=32)
            Chunk(place,ground,x,z);
        Parapets.Build(place,plating);
        plating.Build();
        Dressing.Build(place,theme);
        if(Stage.Calm&&current>0)Outlands.Build(place,current);
        if(current>0)Flora.Build(place);
    }

    // Half width and lateral centre of the ramp that a cell belongs to.
    static void Span(int x,int z,out float half,out float middle)
    {
        var s=slopes[x+256*z];var side=new Vector2Int(Mathf.Abs(s.y),Mathf.Abs(s.x));
        int a=0,b=0;
        while(Inside(x-side.x*(a+1),z-side.y*(a+1))&&slopes[x-side.x*(a+1)+256*(z-side.y*(a+1))]==s)a++;
        while(Inside(x+side.x*(b+1),z+side.y*(b+1))&&slopes[x+side.x*(b+1)+256*(z+side.y*(b+1))]==s)b++;
        half=(a+b+1)*.5f;middle=(side.x!=0?x:z)+(b-a+1)*.5f;
    }

    static void Chunk(Transform parent, Material material,int x0,int z0)
    {
        // The pointer surface keeps plain tops and sides. The visible ground carries tops only,
        // because DeckDetails gives every drop a modelled facade.
        var walk=new List<Vector3>(6000);
        var walkTriangles=new List<int>(9000);
        var vertices=new List<Vector3>(4096);
        var uv=new List<Vector2>(4096);
        var detail=new List<Vector4>(4096);
        var kinds=new List<Vector4>(4096);
        var triangles=new List<int>(6144);
        void Walk(Vector3 a,Vector3 b,Vector3 c,Vector3 d)
        {
            int k=walk.Count;
            walk.Add(a);walk.Add(b);walk.Add(c);walk.Add(d);
            walkTriangles.Add(k);walkTriangles.Add(k+1);walkTriangles.Add(k+2);
            walkTriangles.Add(k);walkTriangles.Add(k+2);walkTriangles.Add(k+3);
        }
        for (int z=Mathf.Max(z0,bounds.yMin);z<Mathf.Min(z0+32,bounds.yMax);z++)
        for (int x=Mathf.Max(x0,bounds.xMin);x<Mathf.Min(x0+32,bounds.xMax);x++)
        {
            int i=x+256*z, edges=0,occlusion=0,seams=0;
            Vector3 Point(int u,int v)=>new Vector3(x+u,Sample(i,u,v),z+v);
            int kind=Stage.Kind(x,z);
            for (int j=0;j<4;j++)
            {
                var dir=dirs[j];
                int dx=dir.x,dz=dir.y;
                int u=(1+dx+dz)/2,v=(1+dz-dx)/2;
                var a=Point(u,v);
                var b=Point(u-dz,v+dx);
                int n=i+dx+256*dz;
                bool outside=!Inside(x+dx,z+dz);
                var lowA=a; var lowB=b;
                lowA.y=outside?-5:Sample(n,u-dx,v-dz);
                lowB.y=outside?-5:Sample(n,u-dz-dx,v+dx-dz);
                if(!outside&&kind!=4&&Stage.Kind(x+dx,z+dz)!=kind)seams|=1<<j;
                if (a.y+b.y<lowA.y+lowB.y-.01f) occlusion |= 1<<j;
                if (a.y+b.y<=lowA.y+lowB.y+.01f) continue;
                edges |= 1<<j;
                Walk(a,b,lowB,lowA);
            }
            Walk(Point(0,0),Point(0,1),Point(1,1),Point(1,0));
            if(Stage.Calm&&IsRock(x,z))continue;       // the Outlands draw the rock
            var data=new Vector4(slopes[i].x,slopes[i].y,edges,occlusion+((Stage.Calm?Barred(x,z):Solid(x,z))?16:0));
            var family=new Vector4(kind,Stage.Seed(x,z),seams,0);
            if(kind==7)Span(x,z,out family.y,out family.w);
            if(Stage.Calm&&IsWall(x,z)){Foot(x,z);continue;} // Parapets lays the floor up to the rim
            var trimmed=CutsOf(x,z);if(Stage.Calm&&trimmed!=null&&trimmed.Exists(c=>DeckDetails.Walled(c.x,c.z)))trimmed=null;
            if(trimmed!=null)
            {
                Trim(x,z,trimmed,Sample(i,.5f,.5f),data,family);continue;
            }
            int k=vertices.Count;
            vertices.Add(Point(0,0));vertices.Add(Point(0,1));vertices.Add(Point(1,1));vertices.Add(Point(1,0));
            uv.Add(Vector2.zero);uv.Add(Vector2.up);uv.Add(Vector2.one);uv.Add(Vector2.right);
            for(int t=0;t<4;t++){detail.Add(data);kinds.Add(family);}
            triangles.Add(k);triangles.Add(k+1);triangles.Add(k+2);triangles.Add(k);triangles.Add(k+2);triangles.Add(k+3);
        }
        // Round the foot of a wall, and under every corner that is cut away, lies the ground below. A cut reaches two cells deep.
        void Foot(int x,int z)
        {
            int here=grid[x+256*z],best=0,bx=x,bz=z;bool drop=false;
            for(int far=1;far<3&&best==0;far++)for(int v=-far;v<=far;v++)for(int u=-far;u<=far;u++)
            {
                int a=x+u,b=z+v;if(!Inside(a,b)||IsRock(a,b)){drop=true;continue;}
                int level=grid[a+256*b];if((level&63)!=0){drop=true;continue;}
                if(level<here&&level>0&&(best==0||level<best)){best=level;bx=a;bz=b;}
            }
            if(best==0){if(!drop)return;best=Mathf.Max(64,here-64);}
            Fan(new List<Vector2>{new(x,z),new(x,z+1),new(x+1,z+1),new(x+1,z)},x,z,((best>>6)-1)*2,Vector4.zero,new Vector4(bx==x&&bz==z?4:Stage.Kind(bx,bz),Stage.Seed(bx,bz),0,0));
        }
        // A cell with cut corners: what is left of its own floor, then the neighbour's floor in each cut.
        void Trim(int x,int z,List<Cut> list,float floor,Vector4 data,Vector4 family)
        {
            var square=new List<Vector2>{new(x,z),new(x,z+1),new(x+1,z+1),new(x+1,z)};
            var rest=new List<Vector2>(square);
            foreach(var cut in list){Clip(rest,clipped,cut,true);rest.Clear();rest.AddRange(clipped);}
            Fan(rest,x,z,floor,data,family);
            foreach(var cut in list)
            {
                if(cut.isVoid)continue;
                Clip(square,shape,cut,false);
                int nx=cut.x+(cut.sx>0?-1:0),nz=cut.z+(cut.sz>0?-1:0);
                Fan(shape,x,z,cut.other,new Vector4(0,0,0,Barred(nx,nz)?16:0),new Vector4(Stage.Kind(nx,nz),Stage.Seed(nx,nz),0,0));
            }
        }
        void Fan(List<Vector2> points,int x,int z,float floor,Vector4 data,Vector4 family)
        {
            if(points.Count<3)return;
            int k=vertices.Count;
            foreach(var p in points)
            {
                vertices.Add(new Vector3(p.x,floor,p.y));uv.Add(new Vector2(p.x-x,p.y-z));detail.Add(data);kinds.Add(family);
            }
            for(int t=2;t<points.Count;t++){triangles.Add(k);triangles.Add(k+t-1);triangles.Add(k+t);}
        }
        if(vertices.Count==0)return;
        var mesh=new Mesh{name=$"~Ground {x0}/{z0}"};
        mesh.SetVertices(vertices);mesh.SetUVs(0,uv);mesh.SetUVs(1,detail);mesh.SetUVs(2,kinds);mesh.SetTriangles(triangles,0);
        mesh.RecalculateBounds();mesh.UploadMeshData(true);
        var surface=new Mesh{name=$"~Walk {x0}/{z0}"};
        surface.SetVertices(walk);surface.SetTriangles(walkTriangles,0);
        var tile=new GameObject($"Ground {x0}/{z0}");
        tile.transform.SetParent(parent,false);
        // The collider comes first: beside a filter it would start by cooking the drawn mesh.
        tile.AddComponent<MeshCollider>().sharedMesh=surface;
        tile.AddComponent<MeshFilter>().sharedMesh=mesh;
        tile.AddComponent<MeshRenderer>().sharedMaterial=material;
    }
}
