using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>Assembles cliff facades, parapets and the hull underside from the modules in DeckKit.bytes.</summary>
sealed class DeckDetails
{
    static readonly Dictionary<string,Mesh> kit=new();
    static readonly string[] wide={"Panel2","Pipes2","Panel2","Vent2","Machine2","Tubes2","Panel2"};
    static readonly string[] narrow={"Panel1","Vent1","Pipes1","Tubes1"};
    readonly Transform parent;
    readonly Dictionary<Vector2Int,List<CombineInstance>> chunks=new();
    readonly HashSet<Vector3Int> posts=new();
    public static readonly List<Vector3> Gates=new();
    /// <summary>Places for lamps on the walls that face the camera.</summary>
    public static readonly List<(Vector3 at,Quaternion turn)> Lamps=new();
    static Material material;

    public DeckDetails(Transform parent){this.parent=parent;Gates.Clear();Lamps.Clear();}

    public static Material Material
    {
        get
        {
            if(!material){material=new Material(Resources.Load<Shader>("HuntKit")){name="Structure"};Stage.Bind(material);}
            return material;
        }
    }
    public static Mesh Module(string name)
    {
        if(kit.TryGetValue(name,out var found)&&found)return found;
        if(name.StartsWith("Curb"))return kit[name]=Curb(name[4]-'0');
        using var r=new System.IO.BinaryReader(new System.IO.MemoryStream(Resources.Load<TextAsset>("DeckKit").bytes));
        int count=r.ReadInt32();
        for(int m=0;m<count;m++)
        {
            string id=System.Text.Encoding.ASCII.GetString(r.ReadBytes(r.ReadInt32()));
            int n=r.ReadInt32(),k=r.ReadInt32();
            var p=new Vector3[n];var nn=new Vector3[n];var c=new Color32[n];var t=new int[k];
            for(int i=0;i<n;i++)
            {
                p[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
                nn[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
                c[i]=new Color(r.ReadSingle(),r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
            }
            for(int i=0;i<k;i++)t[i]=r.ReadInt32();
            var mesh=new Mesh{name="Kit "+id,hideFlags=HideFlags.DontSave};
            mesh.SetVertices(p);mesh.SetNormals(nn);mesh.SetColors(c);mesh.SetTriangles(t,0);mesh.RecalculateBounds();
            kit[id]=mesh;
        }
        return kit[name];
    }

    // A low kerb along an open edge, x to the right and z outwards like the other modules.
    static Mesh Curb(float width)
    {
        var line=new[]{new Vector2(.12f,-.12f),new(.12f,.15f),new(.07f,.20f),new(-.16f,.20f),new(-.16f,0)};
        var p=new List<Vector3>();var c=new List<Color>();var t=new List<int>();
        for(int i=1;i<line.Length;i++)
        {
            int k=p.Count;
            foreach(var (v,x) in new[]{(line[i-1],0f),(line[i],0f),(line[i],width),(line[i-1],width)}){p.Add(new Vector3(x,v.y,v.x));c.Add(new Color(13/16f,i==1||i==4?.6f:1,0,.5f));}
            t.AddRange(new[]{k,k+2,k+1,k,k+3,k+2});
        }
        var mesh=new Mesh{name="Kit Curb",hideFlags=HideFlags.DontSave};
        mesh.SetVertices(p);mesh.SetColors(c);mesh.SetTriangles(t,0);mesh.RecalculateNormals();mesh.RecalculateBounds();return mesh;
    }

    public void Put(string module,Matrix4x4 at)=>Put(Module(module),at);
    void Put(Mesh module,Matrix4x4 at)
    {
        var key=new Vector2Int(Mathf.FloorToInt(at.m03/16),Mathf.FloorToInt(at.m23/16));
        if(!chunks.TryGetValue(key,out var list))chunks[key]=list=new List<CombineInstance>();
        list.Add(new CombineInstance{mesh=module,transform=at});
    }
    static float Rand(int a,int b,int c){uint h=(uint)(a*374761393+b*668265263+c*1274126177);h=(h^(h>>13))*1274126177;return ((h^(h>>16))&0xffff)/65536f;}

    struct Edge { public bool any,flat,isVoid,bare; public float top,end,low; }
    static Edge Look(int x,int z,int j)
    {
        var e=new Edge();
        if(!World.Inside(x,z)||World.IsRock(x,z))return e;
        var d=World.Dir(j);int dx=d.x,dz=d.y;
        // a is the left lip corner and b the right one when looking outwards from the deck.
        int u=(1+dx+dz)/2,v=(1+dz-dx)/2;
        float b=World.Corner(x,z,u,v),a=World.Corner(x,z,u-dz,v+dx);
        e.isVoid=!World.Inside(x+dx,z+dz)||World.IsRock(x+dx,z+dz);e.bare=!World.IsWall(x,z);
        if(e.isVoid&&e.bare)return e;       // rock rises straight from low ground
        float la=e.isVoid?-5:World.Corner(x+dx,z+dz,u-dx,v-dz),lb=e.isVoid?-5:World.Corner(x+dx,z+dz,u-dz-dx,v+dx-dz);
        if(a+b<=la+lb+.01f)return e;
        e.any=true;e.flat=Mathf.Abs(a-b)<.01f;e.top=a;e.end=b;e.low=Mathf.Min(la,lb);
        return e;
    }

    public void Build()
    {
        var area=World.Bounds;
        for(int j=0;j<4;j++)
        {
            var d=World.Dir(j);
            // Module x runs right when looking outwards: right = up x outward.
            var right=new Vector2Int(d.y,-d.x);
            var turn=Quaternion.LookRotation(new Vector3(d.x,0,d.y));
            bool alongX=right.x!=0;
            int rows=alongX?area.height:area.width,length=alongX?area.width:area.height;
            for(int row=0;row<rows;row++)
            for(int i=0;i<length;)
            {
                Vector2Int Cell(int k)
                {
                    int s=(right.x+right.y>0)?k:length-1-k;
                    return alongX?new(area.xMin+s,area.yMin+row):new(area.xMin+row,area.yMin+s);
                }
                var c=Cell(i);var e=Look(c.x,c.y,j);
                if(!e.any){i++;continue;}
                int n=1;
                if(e.flat)while(i+n<length){var q=Cell(i+n);var f=Look(q.x,q.y,j);if(!f.any||!f.flat||f.top!=e.top||f.isVoid!=e.isVoid||f.bare!=e.bare)break;e.low=Mathf.Min(e.low,f.low);n++;}
                // Left end of the run at the lip.
                var start=new Vector3(c.x+.5f+.5f*d.x-.5f*right.x,0,c.y+.5f+.5f*d.y-.5f*right.y);
                Run(start,new Vector3(right.x,0,right.y),turn,e,n,j*1000+row,i);
                i+=n;
            }
        }
        // Walls across the cut corners.
        foreach(var cut in World.Cuts)
        {
            Vector2 p=new(cut.x+cut.sx*cut.size,cut.z),q=new(cut.x,cut.z+cut.sz*cut.size);
            var outward=new Vector3(cut.sx,0,cut.sz)*(cut.Outward?-.70710678f:.70710678f);
            var along=new Vector3(outward.z,0,-outward.x);
            if(Vector2.Dot(q-p,new Vector2(along.x,along.z))<0)(p,q)=(q,p);
            float bend=cut.Outward?Bend:-Bend;
            Strip(new Vector3(p.x,0,p.y),along,Quaternion.LookRotation(outward),(q-p).magnitude,Mathf.Max(cut.odd,cut.other),cut.isVoid?cut.odd-2:Mathf.Min(cut.odd,cut.other),!Walled(cut.x,cut.z),bend,bend);
        }
        foreach(var pair in chunks)
        {
            var mesh=new Mesh{name=$"~Facade {pair.Key.x}/{pair.Key.y}",indexFormat=IndexFormat.UInt32};
            mesh.CombineMeshes(pair.Value.ToArray(),true,true);
            var go=new GameObject(mesh.name);
            go.transform.SetParent(parent,false);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial=Material;
        }
    }

    void Run(Vector3 start,Vector3 along,Quaternion turn,Edge e,int n,int line,int at)
    {
        if(!e.flat)
        {
            // Ramp flank: shear the cap and a panel to follow the slope. The ground hides their lower part.
            var shear=Matrix4x4.identity;shear.m10=e.end-e.top;
            var m=Matrix4x4.TRS(start+Vector3.up*e.top,turn,Vector3.one)*shear;
            Put("Curb1",m);Put("Panel1",m);
            return;
        }
        // The Outlands cover the foot of the walls that face rock.
        float bottom=e.isVoid?e.top-2:e.low;
        if(Stage.Calm)
        {
            var end=start+along*n;float left=0,right=0,bendLeft=0,bendRight=0;
            if(World.CutAt(Mathf.RoundToInt(start.x),Mathf.RoundToInt(start.z),out var a)){left=a.size;bendLeft=a.Outward?Bend:-Bend;}
            else Post(start,e.top,bottom);
            if(World.CutAt(Mathf.RoundToInt(end.x),Mathf.RoundToInt(end.z),out var b)){right=b.size;bendRight=b.Outward?Bend:-Bend;}
            else Post(end,e.top,bottom);
            Strip(start+along*left,along,turn,n-left-right,e.top,bottom,e.bare,bendLeft,bendRight);
            // One lamp every nine cells or so, never close to a corner.
            var outward=turn*Vector3.forward;int count=n<5?0:Mathf.Max(1,Mathf.RoundToInt(n/9f));
            if(!e.isVoid&&outward.z<.5f&&e.top-bottom>1.5f)for(int i=0;i<count;i++)Lamps.Add((start+along*Mathf.Round((i+.5f)*n/count)+outward*.10f+Vector3.up*(e.top-1.0f),turn));
            return;
        }
        for(int i=0;i<n;)
        {
            int w=n-i>=2?2:1;
            Put("Cap"+w,Matrix4x4.TRS(start+along*i+Vector3.up*e.top,turn,Vector3.one));i+=w;
        }
        int storey=0;
        for(float y=e.top;y>bottom+.05f;y-=2,storey++)
        {
            for(int i=0;i<n;)
            {
                int left=n-i;float r=Rand(line,at+i,storey+7*World.Bounds.x);
                string module=left==1?(n==1?narrow[(int)(r*4)]:"Rib1"):left==2||i%5<4&&left>=2?wide[(int)(r*wide.Length)]:"Rib1";
                Put(module,Matrix4x4.TRS(start+along*i+Vector3.up*y,turn,Vector3.one));
                i+=module[module.Length-1]-'0';
            }
        }
        if(e.isVoid)for(int i=0;i<n;i+=4)
        {
            int w=Mathf.Min(4,n-i);
            Put("Hull4",Matrix4x4.TRS(start+along*i,turn,new Vector3(w/4f,1,1)));
        }
        Post(start,e.top,bottom);Post(start+along*n,e.top,bottom);
    }
    // Half of a 45 degree turn: neighbouring walls are mitred on this slope and close without a gap.
    const float Bend=.41421356f;
    static readonly Dictionary<(string,int,int,int),Mesh> mitred=new();
    /// <summary>A module stretched to a width, with its ends slanted to meet the next wall.</summary>
    static Mesh Mitre(string name,float stretch,float left,float right)
    {
        var key=(name,Mathf.RoundToInt(stretch*1000),Mathf.RoundToInt(left*100),Mathf.RoundToInt(right*100));
        if(mitred.TryGetValue(key,out var found)&&found)return found;
        var mesh=Object.Instantiate(Module(name));mesh.name="Kit "+name+" mitred";mesh.hideFlags=HideFlags.DontSave;
        float width=name[name.Length-1]-'0';
        var points=mesh.vertices;
        for(int i=0;i<points.Length;i++)
        {
            float t=points[i].x/width;
            points[i].x=points[i].x*stretch+points[i].z*(right*t-left*(1-t));
        }
        mesh.vertices=points;mesh.RecalculateBounds();
        return mitred[key]=mesh;
    }
    static bool Walled(int x,int z)=>World.IsWall(x,z)||World.IsWall(x-1,z)||World.IsWall(x,z-1)||World.IsWall(x-1,z-1);
    /// <summary>One straight cliff of any length: a panel per storey, and a low kerb where no wall stands on it.</summary>
    void Strip(Vector3 start,Vector3 along,Quaternion turn,float length,float top,float bottom,bool kerb,float left,float right)
    {
        if(length<.01f)return;
        int n=Mathf.Max(1,Mathf.RoundToInt(length/2));
        float width=length/n;string size=width<1.3f?"1":"2";float stretch=width/(size=="1"?1:2);
        for(int i=0;i<n;i++)
        {
            float a=i==0?left:0,b=i==n-1?right:0;
            void Piece(string name,float y)=>Put(Mitre(name+size,stretch,a,b),Matrix4x4.TRS(start+along*(i*width)+Vector3.up*y,turn,Vector3.one));
            if(kerb)Piece("Curb",top);
            for(float y=top;y>bottom+.05f;y-=2)Piece("Panel",y);
        }
    }
    void Post(Vector3 p,float top,float bottom)
    {
        var key=new Vector3Int(Mathf.RoundToInt(p.x),Mathf.RoundToInt(top*4),Mathf.RoundToInt(p.z));
        if(!posts.Add(key))return;
        p.x=key.x;p.z=key.z;
        if(!Walled(key.x,key.z))Put("PostHead",Matrix4x4.TRS(p+Vector3.up*top,Quaternion.identity,Vector3.one));
        for(float y=top;y>bottom+.05f;y-=2)Put("Post",Matrix4x4.TRS(p+Vector3.up*y,Quaternion.identity,Vector3.one));
        // A lit marker on both sides of every ramp mouth.
        for(int z=-1;z<=0;z++)for(int x=-1;x<=0;x++)
        {
            int a=key.x+x,b=key.z+z;
            if(!World.Inside(a,b)||World.Slope(a,b)==Vector2Int.zero)continue;
            if(Mathf.Abs(World.Height(a+.5f+x*.001f,b+.5f)-top)>.5f)continue;
            if(Stage.Calm)return;
            Put("Gate",Matrix4x4.TRS(p+Vector3.up*(top+.12f),Quaternion.identity,Vector3.one));
            Gates.Add(p+Vector3.up*(top+1.1f));return;
        }
    }
}
