using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>Trees, undergrowth and blue lamps. Presentation only: nothing here changes where anyone can walk or build.
/// Trees and rocks stand on ground that is blocked already, so a closed cell finally looks closed.</summary>
public static class Flora
{
    // Trees of the source map, on cells that block the way there too.
    static readonly Vector2[] Planted={
        new(89.5f,164.5f),new(79.5f,178.5f),new(78.5f,214.5f),new(79.5f,170.5f),new(89.5f,172.5f),new(50.5f,231.5f),new(79.5f,164.5f),new(89.5f,165.5f),
        new(78.5f,208.5f),new(79.5f,163.5f),new(50.5f,232.5f),new(89.5f,167.5f),new(78.5f,216.5f),new(89.5f,173.5f),new(79.5f,172.5f),new(78.5f,222.5f),
        new(78.5f,218.5f),new(89.5f,170.5f),new(79.5f,174.5f),new(78.5f,224.5f),new(79.5f,168.5f),new(78.5f,212.5f),new(78.5f,206.5f),new(79.5f,166.5f),
        new(89.5f,162.5f),new(89.5f,169.5f),new(78.5f,210.5f),new(78.5f,220.5f),new(78.5f,205.5f),new(79.5f,176.5f)};
    sealed class Part{public Vector3[] p,n;public Color[] c;public int[] t;public float tall;}
    static readonly Dictionary<string,Part> kit=new();
    static Material material;
    static Color L(string hex){ColorUtility.TryParseHtmlString("#"+hex,out var c);return c.linear;}
    /// <summary>What grows in each arena: trees, bushes, and the colours of leaf, second leaf, bark and light.</summary>
    sealed class Wood{public string[] trees,low;public Color leaf,leaf2,bark,glow;public float dense=1;}
    static readonly Color blue=L("3aa8ff");
    static readonly Wood[] Woods={
        new(){trees=new[]{"PineA","PineB","PineB","PineC","PineA","BroadA"},low=new[]{"FernA","ShrubA","FernB","ShrubB","LanternA"},leaf=L("50704a"),leaf2=L("66784a"),bark=L("6b5c4e"),glow=blue},
        new(){trees=new[]{"DeadA","BroadB","DeadB","BroadA"},low=new[]{"ShrubA","ShrubB","FernB"},leaf=L("7d7446"),leaf2=L("8f7a48"),bark=L("7a6650"),glow=blue,dense=.8f},
        new(){trees=new[]{"DeadA","DeadB"},low=new[]{"LanternA","LanternB","FernB"},leaf=L("50484c"),leaf2=L("5a4a4c"),bark=L("5c5555"),glow=blue,dense=.7f},
        new(){trees=new[]{"PineB","PineA","DeadB","PineC"},low=new[]{"FernB","ShrubB","LanternB"},leaf=L("5f7f88"),leaf2=L("7893a0"),bark=L("625f62"),glow=blue},
        new(){trees=new[]{"BroadA","BroadB","DeadA","BroadA"},low=new[]{"LanternA","FernA","LanternB","ShrubA"},leaf=L("5f4f8e"),leaf2=L("47718a"),bark=L("5a4f66"),glow=L("38e0d8")}};
    static uint seed;
    static float R(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return (seed&0xffffff)/16777216f;}
    static Wood At(float x)=>World.Bounds.width>200&&World.Bounds.yMin>=160?Woods[x<84?0:x<164?1:2]:Woods[Stage.Theme];

    static void Load()
    {
        if(kit.Count>0)return;
        using var r=new System.IO.BinaryReader(new System.IO.MemoryStream(Resources.Load<TextAsset>("FloraKit").bytes));
        for(int m=r.ReadInt32();m>0;m--)
        {
            string id=System.Text.Encoding.ASCII.GetString(r.ReadBytes(r.ReadInt32()));int n=r.ReadInt32(),k=r.ReadInt32();
            var q=new Part{p=new Vector3[n],n=new Vector3[n],c=new Color[n],t=new int[k]};
            for(int i=0;i<n;i++)
            {
                q.p[i]=new(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());q.n[i]=new(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
                q.c[i]=new(r.ReadSingle(),r.ReadSingle(),r.ReadSingle(),r.ReadSingle());q.tall=Mathf.Max(q.tall,q.p[i].y);
            }
            for(int i=0;i<k;i++)q.t[i]=r.ReadInt32();
            kit[id]=q;
        }
    }
    sealed class Patch{public readonly List<Vector3> p=new(),n=new();public readonly List<Color> c=new();public readonly List<Vector4> b=new();public readonly List<int> t=new();}
    static readonly Dictionary<(int,int,bool),Patch> patches=new();
    static void Put(string name,Vector3 at,Quaternion turn,float size,Wood wood,bool soft,bool shade)
    {
        var m=kit[name];var key=((int)at.x>>5,(int)at.z>>5,shade);
        if(!patches.TryGetValue(key,out var q))patches[key]=q=new Patch();
        int k=q.p.Count;float phase=R(),mix=R(),light=.90f+.20f*R();if(tone>=0)mix=tone;var leaf=Quiet(Color.Lerp(wood.leaf,wood.leaf2,mix)*light);
        bool still=name is "WallLight" or "Post";var hard=L("66727a");
        for(int i=0;i<m.p.Length;i++)
        {
            var v=m.p[i];var c=m.c[i];float up=Mathf.Clamp01(v.y/m.tall);
            q.p.Add(at+turn*(v*size));q.n.Add(turn*m.n[i]);
            var tint=c.a>.5f?wood.glow:c.a>.2f?leaf:still?hard:wood.bark;
            q.c.Add(new Color(c.r*tint.r,c.g*tint.g,c.b*tint.b,c.a));
            q.b.Add(new Vector4(still?0:up*up*size*Mathf.Min(1,m.tall*.45f),phase,soft?1:0,v.y*size));
        }
        foreach(int i in m.t)q.t.Add(k+i);
    }
    /// <summary>One full bush: a big plant with two smaller ones grown into its sides, all in one colour.</summary>
    static void Bush(Vector3 at,float size,Wood wood,bool soft)
    {
        string kind=R()<.12f?Pick(wood.low):wood==Woods[2]?"FernB":R()<.6f?"ShrubA":"ShrubB";float turn=R()*6.283f;tone=R();
        Put(kind,at,Any,size,wood,soft,size>1.1f);
        for(int i=0;i<2;i++){float a=turn+i*(2.2f+R());Put(kind,at+new Vector3(Mathf.Cos(a),0,Mathf.Sin(a))*size*.36f,Any,size*(.55f+.2f*R()),wood,soft,false);}
        tone=-1;
    }
    static float tone=-1;
    /// <summary>Plants stay behind the units and buildings: less colour, a little darker.</summary>
    static Color Quiet(Color c){float g=c.r*.3f+c.g*.59f+c.b*.11f;return Color.Lerp(c,new Color(g,g,g),.24f)*.90f;}
    static Quaternion Any=>Quaternion.Euler((R()-.5f)*7,R()*360,(R()-.5f)*7);
    static string Pick(string[] from)=>from[(int)(R()*from.Length)];
    static void Lamp(Transform root,Vector3 at,Color c,float range,float power)
    {
        var l=new GameObject("Lamp").AddComponent<Light>();l.transform.SetParent(root,false);l.transform.position=at;
        l.type=LightType.Point;l.range=range;l.intensity=power;l.color=(c/c.maxColorComponent).gamma;l.shadows=LightShadows.None;
    }

    public static void Build(Transform parent)
    {
        Load();patches.Clear();
        var root=new GameObject("Flora").transform;root.SetParent(parent,false);
        var area=World.Bounds;seed=(uint)(area.xMin*7919+area.yMin*104729+31);R();
        var ore=new HashSet<int>();
        foreach(var m in World.Minerals){int c=(int)m.x+256*(int)m.z;ore.Add(c);ore.Add(c-1);}
        foreach(var l in World.Barriers)for(int z=l.y;z<=l.z;z++)ore.Add(l.x+256*z);
        var statue=World.HasStatue?new RectInt(World.Statue.x,World.Statue.y,3,3):default;
        bool Shut(int x,int z)=>World.Inside(x,z)&&World.Level(x,z)>0&&!World.Walkable(x,z)&&World.Slope(x,z)==Vector2Int.zero&&!World.Rim(x,z)&&!statue.Contains(new Vector2Int(x,z))&&!ore.Contains(x+256*z);
        // How far a blocked cell is from the nearest open one: trees may grow tall only where they cover nothing.
        float Room(int x,int z)
        {
            for(int r=1;r<4;r++)for(int j=-r;j<=r;j++)for(int i=-r;i<=r;i++)if(World.Walkable(x+i,z+j))return r;
            return 4;
        }
        Vector3 On(float x,float z)=>new(x,World.Height(x,z)-.02f,z);
        var trees=new List<Vector2>();
        bool Free(Vector2 p,float gap){foreach(var t in trees)if((t-p).sqrMagnitude<gap*gap)return false;return true;}
        // Wall tops keep their own spacing: what grows in the trench below them does not count.
        var tops=new List<Vector2>();
        bool Clear(Vector2 p,float gap){foreach(var t in tops)if((t-p).sqrMagnitude<gap*gap)return false;return true;}
        foreach(var p in Planted)
        {
            if(!Shut((int)p.x,(int)p.y))continue;
            var wood=At(p.x);Put(Pick(wood.trees),On(p.x,p.y),Any,.66f+.14f*R(),wood,false,true);trees.Add(p);
        }
        for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
        {
            if(!Shut(x,z))continue;
            var wood=At(x);float room=Room(x,z);var p=new Vector2(x+.5f+(R()-.5f)*.3f,z+.5f+(R()-.5f)*.3f);bool deck=World.Level(x,z)>=128;
            if(!deck&&R()<.16f*wood.dense&&Free(p,room>1?3.4f:3.8f)){Put(Pick(wood.trees),On(p.x,p.y),Any,(room>1?.72f:.56f)+.16f*R(),wood,false,true);trees.Add(p);}
        }
        // A few full bushes with air between them, the widest ones first. Wall tops stay almost bare.
        for(int ring=4;ring>0;ring--)for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
        {
            if(!Shut(x,z)||Mathf.Min(4,(int)Room(x,z))!=ring)continue;
            var wood=At(x);bool deck=World.Level(x,z)>=128;var p=new Vector2(x+.5f+(R()-.5f)*.4f,z+.5f+(R()-.5f)*.4f);
            if(deck)
            {
                if(R()<.12f&&Clear(p,11)){Put("Post",On(x+.5f,z+.5f),Quaternion.Euler(0,45,0),1.05f,wood,false,true);tops.Add(p);Lamp(root,On(x+.5f,z+.5f)+Vector3.up*.9f,wood.glow,3.4f,2.4f);}
                else
                {
                    // Wall tops inside the arena carry a loose row of big bushes, the border only a small one here and there.
                    int around=0;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++)if(Shut(x+i,z+j))around++;
                    bool inner=x>area.xMin+2&&x<area.xMax-3&&z>area.yMin+2&&z<area.yMax-3,broad=around>5||inner&&around>2;if(R()<(broad?.5f:.10f)&&Clear(p,broad?2.9f+2.4f*R():7)){Bush(On(p.x,p.y),(around>7?1.55f:broad?1.25f:.95f)+.4f*R(),wood,false);tops.Add(p);}
                }
                continue;
            }
            float size=(ring>2?1.75f:ring>1?1.5f:1.2f)*(.88f+.24f*R());
            if(!Free(p,size*1.75f))continue;
            Bush(On(p.x,p.y),size,wood,false);trees.Add(p);
        }
        // Small plants at the foot of cliffs. They part for units and vanish under buildings.
        for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
        {
            if(!World.Walkable(x,z)||World.Level(x,z)!=64||ore.Contains(x+256*z))continue;
            bool foot=false;Vector2 wall=default;
            for(int j=0;j<4;j++){var d=World.Dir(j);if(World.Inside(x+d.x,z+d.y)&&World.Level(x+d.x,z+d.y)>=128&&World.Slope(x+d.x,z+d.y)==Vector2Int.zero){foot=true;wall+=d;}}
            var wood=At(x);if(!foot||Mathf.PerlinNoise(x*.21f+9,z*.21f+4)<.50f||R()>.30f*wood.dense)continue;
            var p=new Vector2(x+.5f+wall.x*.22f+(R()-.5f)*.3f,z+.5f+wall.y*.22f+(R()-.5f)*.3f);
            if(!Free(p,4.2f))continue;
            Bush(On(p.x,p.y),.62f+.2f*R(),wood,true);trees.Add(p);
        }
        // The forest goes on outside the arena.
        if(Stage.Calm)
        {
            float edge=2*(area.width+area.height);
            for(float s=0;s<edge;s+=.8f)
            {
                float d=1.2f+26*R()*R();int w=area.width,h=area.height;
                var p=s<w?new Vector2(area.xMin+s,area.yMin-d):s<w+h?new(area.xMax+d,area.yMin+s-w):s<2*w+h?new(area.xMax-(s-w-h),area.yMax+d):new(area.xMin-d,area.yMax-(s-2*w-h));
                var wood=At(p.x);if(Mathf.PerlinNoise(p.x*.07f+3,p.y*.07f+8)<.56f-.16f*wood.dense)continue;
                float size=.8f+.55f*R();if(s<w&&d<3.5f*size)continue;       // nothing in front of the camera's side
                float y=Outlands.Height(p.x,p.y);
                if(Mathf.Abs(Outlands.Height(p.x+.5f,p.y)-Outlands.Height(p.x-.5f,p.y))+Mathf.Abs(Outlands.Height(p.x,p.y+.5f)-Outlands.Height(p.x,p.y-.5f))>1.1f)continue;
                if(R()<.62f){if(!Free(p,2.6f))continue;trees.Add(p);Put(Pick(wood.trees),new(p.x,y-.12f,p.y),Any,size,wood,false,d<12);}
                else if(Free(p,3)){trees.Add(p);Bush(new(p.x,y-.04f,p.y),1.3f+.6f*R(),wood,false);}
            }
        }
        // Blue lamps along the walls that face the camera.
        int lamps=0;var lit=new List<Vector2>();
        foreach(var (at,turn) in DeckDetails.Lamps)
        {
            var here=new Vector2(at.x,at.z);if(lit.Exists(l=>(l-here).sqrMagnitude<11*11))continue;lit.Add(here);
            var wood=At(at.x);Put("WallLight",at,turn,1,wood,false,false);
            if(lamps++<90)Lamp(root,at+turn*Vector3.forward*.75f-Vector3.up*.35f,wood.glow,3.7f,4.4f);
        }
        if(!material){material=new Material(Resources.Load<Shader>("HuntFlora")){name="Flora"};}
        Stage.Bind(material);
        foreach(var pair in patches)
        {
            var q=pair.Value;var mesh=new Mesh{name="~Flora",indexFormat=q.p.Count>65000?IndexFormat.UInt32:IndexFormat.UInt16};
            mesh.SetVertices(q.p);mesh.SetNormals(q.n);mesh.SetColors(q.c);mesh.SetUVs(0,q.b);mesh.SetTriangles(q.t,0);
            var box=mesh.bounds;box.Expand(1);mesh.bounds=box;mesh.UploadMeshData(true);
            var go=new GameObject(mesh.name);go.transform.SetParent(root,false);go.AddComponent<MeshFilter>().sharedMesh=mesh;
            var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=material;r.shadowCastingMode=pair.Key.Item3?ShadowCastingMode.On:ShadowCastingMode.Off;
        }
        patches.Clear();
    }
}
