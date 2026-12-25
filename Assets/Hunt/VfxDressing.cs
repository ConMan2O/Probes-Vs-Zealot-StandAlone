using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>Set dressing: crystals, rocks, machinery, lamps and grass. Nothing solid ever stands on a usable cell.</summary>
public static class Dressing
{
    static Material grass,blue,gold;
    static Mesh[] shards;
    static uint seed;
    static float Rand(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return (seed&0xffffff)/16777216f;}

    static Material Crystal(bool rich)
    {
        ref Material m=ref rich?ref gold:ref blue;
        if(m)return m;
        m=new Material(Resources.Load<Shader>("HuntCrystal")){name=rich?"Rich crystal":"Crystal",enableInstancing=true};
        Stage.Bind(m);
        m.SetVector("_Core",rich?new Vector4(.74f,.21f,.012f,1):new Vector4(.015f,.17f,.78f,1));
        m.SetVector("_Tip",rich?new Vector4(.52f,.24f,.055f,1):new Vector4(.22f,.50f,.70f,1));
        return m;
    }
    // Hexagonal shard clusters with chamfered, off-centre points.
    static Mesh[] Shards()
    {
        if(shards!=null&&shards[0])return shards;
        shards=new Mesh[5];
        for(int k=0;k<shards.Length;k++)
        {
            seed=(uint)(7919*(k+3));
            var p=new List<Vector3>();var n=new List<Vector3>();var c=new List<Color>();var t=new List<int>();
            void Tri(Vector3 a,Vector3 b,Vector3 d,float ha,float hb,float hd,float r)
            {
                var m=Vector3.Cross(b-a,d-a).normalized;int i=p.Count;
                p.Add(a);p.Add(b);p.Add(d);n.Add(m);n.Add(m);n.Add(m);
                c.Add(new Color(ha,r,0));c.Add(new Color(hb,r,0));c.Add(new Color(hd,r,0));t.Add(i);t.Add(i+1);t.Add(i+2);
            }
            int count=9+k%3;
            for(int s=0;s<count;s++)
            {
                bool main=s<3;float a=s*2.4f+Rand();
                Vector3 root=main?new Vector3((s-1)*.52f+(Rand()-.5f)*.2f,-.06f,(Rand()-.5f)*.18f):new Vector3(Mathf.Cos(a)*(.45f+.42f*Rand()),-.05f,Mathf.Sin(a)*(.16f+.20f*Rand()));
                float height=main?.85f+.55f*Rand():.22f+.42f*Rand(),radius=main?.15f+.05f*Rand():.06f+.06f*Rand();
                var axis=new Vector3(root.x*.42f+(Rand()-.5f)*.35f,1,root.z*.9f+(Rand()-.5f)*.3f).normalized;
                var x=Vector3.Cross(axis,Vector3.forward).normalized;var z=Vector3.Cross(x,axis);
                float spin=Rand()*6.28f,r=Rand();var tip=root+axis*height+x*(Rand()-.5f)*radius*.7f+z*(Rand()-.5f)*radius*.7f;
                for(int q=0;q<6;q++)
                {
                    Vector3 V(int i,float rad){float g=spin+i*Mathf.PI/3;return (x*Mathf.Cos(g)+z*Mathf.Sin(g))*rad*(.82f+.36f*((i*5+s)%6)/6f);}
                    float cut0=.66f+.13f*((q*3+s)%6)/6f,cut1=.66f+.13f*(((q+1)%6*3+s)%6)/6f;
                    Vector3 a0=root+V(q,radius*.82f),b0=root+V((q+1)%6,radius*.82f),a1=root+axis*height*cut0+V(q,radius),b1=root+axis*height*cut1+V((q+1)%6,radius);
                    Tri(a0,a1,b0,0,cut0,0,r);Tri(b0,a1,b1,0,cut0,cut1,r);Tri(a1,tip,b1,cut0,1,cut1,r);
                }
            }
            var mesh=new Mesh{name="Shards "+k,hideFlags=HideFlags.DontSave};
            mesh.SetVertices(p);mesh.SetNormals(n);mesh.SetColors(c);mesh.SetTriangles(t,0);mesh.RecalculateBounds();
            // Face outwards whatever the construction order was.
            var tri=mesh.triangles;var pv=p;var center=mesh.bounds.center;int inward=0;
            for(int i=0;i<tri.Length;i+=3)if(Vector3.Dot(n[i],new Vector3(pv[i].x-center.x,0,pv[i].z-center.z))<0)inward++;
            if(inward>tri.Length/6){for(int i=0;i<tri.Length;i+=3)(tri[i],tri[i+1])=(tri[i+1],tri[i]);for(int i=0;i<n.Count;i++)n[i]=-n[i];mesh.triangles=tri;mesh.SetNormals(n);}
            shards[k]=mesh;
        }
        return shards;
    }
    static GameObject Object3(Transform parent,string name,Mesh mesh,Material mat,Vector3 p,Quaternion q,Vector3 s)
    {
        var go=new GameObject(name);go.transform.SetParent(parent,false);
        go.transform.SetPositionAndRotation(p,q);go.transform.localScale=s;
        go.AddComponent<MeshFilter>().sharedMesh=mesh;go.AddComponent<MeshRenderer>().sharedMaterial=mat;return go;
    }

    static readonly Dictionary<string,GameObject> models=new();
    static GameObject Model(string name)
    {
        if(models.TryGetValue(name,out var m)&&m)return m;
        m=Resources.Load<GameObject>(name);if(m)models[name]=m;return m;
    }
    // Picks among <name>, <name>_B and <name>_C, whichever exist.
    static string Variant(string name)
    {
        int k=(int)(Rand()*3);string pick=k==0?name:name+(k==1?"_B":"_C");
        return Model(pick)?pick:name;
    }
    static readonly Dictionary<string,Material> finishes=new();
    static Material Finish(string name,string family)
    {
        if(finishes.TryGetValue(name,out var m)&&m)return m;
        m=Resources.Load<Material>("Mat/"+name+"_Lit");
        if(!m)m=Resources.Load<Material>("Mat/"+family+"_Lit");
        if(!m)
        {
            var map=Resources.Load<Texture2D>("Tex/"+name+"_BaseColor");string set=map?name:family;
            map=Resources.Load<Texture2D>("Tex/"+set+"_BaseColor");if(!map)return null;
            m=new Material(Shader.Find("Universal Render Pipeline/Lit")){name=set};
            HuntArt.Dress(m,map,Resources.Load<Texture2D>("Tex/"+set+"_Normal"),Resources.Load<Texture2D>("Tex/"+set+"_Mask"),Resources.Load<Texture2D>("Tex/"+set+"_Emission"));
        }
        if(name.StartsWith("Crystal"))
        {
            // A faint light from within. More would wash out the dark cores and pale veins of the texture.
            bool rich=name.StartsWith("CrystalRich");m=new Material(m){name=name+" lit"};
            m.SetColor("_BaseColor",rich?new Color(.86f,.74f,.60f):new Color(.80f,.86f,.92f));
            m.SetColor("_EmissionColor",rich?new Color(.62f,.48f,.30f):new Color(.70f,.85f,1.05f));m.EnableKeyword("_EMISSION");
        }
        return finishes[name]=m;
    }
    /// <summary>Static scenery from the model library. Returns false while the model or its textures are missing.</summary>
    static bool Prop(Transform parent,string name,string family,Vector3 at,Quaternion turn,Vector3 scale)
    {
        var prefab=Model(name);if(!prefab)return false;
        var material=Finish(name,family);if(!material)return false;
        var go=new GameObject(name);go.transform.SetParent(parent,false);
        go.transform.SetPositionAndRotation(at,turn);go.transform.localScale=scale;
        Object.Instantiate(prefab,go.transform,false);
        foreach(var r in go.GetComponentsInChildren<Renderer>())r.sharedMaterial=material;
        return true;
    }

    public static void Build(Transform parent,int theme)
    {
        var look=Stage.Now;var area=World.Bounds;
        // Minerals
        var ore=new HashSet<int>();
        var clusters=Shards();
        var mask=new Color32[65536];
        var fields=new GameObject("Minerals").transform;fields.SetParent(parent,false);
        foreach(var m in World.Minerals)
        {
            int x=(int)m.x,z=(int)m.z;if(!World.Inside(x,z))continue;
            ore.Add(x+256*z);ore.Add(x-1+256*z);
            seed=(uint)(x*7349+z*9151+1);Rand();
            // Triplefield's four gold bases are rich although the map data does not flag them (see Duel.RichField).
            bool rich=m.y>.5f;
            if(theme==3)foreach(var gold in Duel.GoldBases)rich|=gold.Contains(new Vector2(m.x,m.z));
            for(int k=-1;k<=0;k++)mask[x+k+256*z]=rich?new Color32(0,255,0,255):new Color32(255,0,0,255);
            string kind=rich?"CrystalRich":"Crystal";
            if(Prop(fields,Variant(kind),kind,new Vector3(m.x,World.Height(m.x,m.z),m.z),Quaternion.Euler(0,(Rand()<.5f?0:180)+(Rand()-.5f)*14,0),new Vector3(1.08f,.95f+.35f*Rand(),1.08f)))continue;
            Object3(fields,"Crystal",clusters[(int)(Rand()*clusters.Length)],Crystal(rich),new Vector3(m.x,World.Height(m.x,m.z),m.z),
                Quaternion.Euler(0,Rand()<.5f?0:180,0),new Vector3(1.02f,.85f+.35f*Rand(),1.02f));
        }
        // Ground height goes one cell beyond the crystals, so filtering never mixes in the lower level.
        foreach(int i in ore)
        {
            byte high=(byte)Mathf.Clamp(Mathf.RoundToInt(World.Height((i&255)+.5f,(i>>8)+.5f)*20),0,255);
            for(int b=-1;b<=1;b++)for(int a=-1;a<=1;a++)mask[Mathf.Clamp(i+a+256*b,0,65535)].b=high;
        }
        Stage.Ore(mask);
        foreach(var line in World.Barriers)for(int z=line.y;z<=line.z;z++)
        {
            int x=line.x;if(!World.Inside(x,z)||!World.Solid(x,z))continue;
            seed=(uint)(x*911+z*6151+5);Rand();
            float big=.78f+.22f*Rand();
            Prop(fields,Rand()<.5f?"RockA":"RockB","RockA",new Vector3(x+.5f+(Rand()-.5f)*.16f,World.Height(x+.5f,z+.5f)-.06f,z+.5f),Quaternion.Euler(0,Rand()*360,0),new Vector3(big,big*(1.25f+.5f*Rand()),big));
        }
        if(World.HasStatue)
        {
            var foot=World.Statue+Vector2.one*1.5f;
            Prop(parent,"Statue","Statue",new Vector3(foot.x,World.Height(foot.x,foot.y)-.03f,foot.y),Quaternion.Euler(0,180,0),Vector3.one);
        }
        // Rocks and hardware on blocked cells only.
        var stones=new Dictionary<Vector2Int,List<CombineInstance>>();
        for(int z=area.yMin;z<area.yMax;z++)for(int x=area.xMin;x<area.xMax;x++)
        {
            int i=x+256*z;
            if(Stage.Calm||World.Walkable(x,z)||ore.Contains(i)||World.Level(x,z)==0||World.Slope(x,z)!=Vector2Int.zero)continue;
            seed=(uint)(i*2654435+77);Rand();
            float h=World.Height(x+.5f,z+.5f);bool wild=Stage.Kind(x,z)==4;
            int pieces=wild?1+(int)(Rand()*2.2f):Rand()<.35f?1:0;
            for(int k=0;k<pieces;k++)
            {
                float s=wild?.34f+.34f*Rand():.22f+.2f*Rand();
                var at=new Vector3(x+.5f+(Rand()-.5f)*.5f,h-.10f*s,z+.5f+(Rand()-.5f)*.5f);
                var key=new Vector2Int(x>>5,z>>5);if(!stones.TryGetValue(key,out var list))stones[key]=list=new();
                list.Add(new CombineInstance{mesh=DeckDetails.Module("Rock"+(int)(Rand()*4)),transform=Matrix4x4.TRS(at,Quaternion.Euler((Rand()-.5f)*16,Rand()*360,(Rand()-.5f)*16),new Vector3(s,s*(.7f+.7f*Rand()),s))});
            }
        }
        foreach(var pair in stones)
        {
            var mesh=new Mesh{name="~Rocks",indexFormat=IndexFormat.UInt32};mesh.CombineMeshes(pair.Value.ToArray(),true,true);mesh.UploadMeshData(true);
            Object3(parent,mesh.name,mesh,DeckDetails.Material,Vector3.zero,Quaternion.identity,Vector3.one);
        }
        // Entrance lamps
        foreach(var p in DeckDetails.Gates)
        {
            var l=new GameObject("Gate lamp").AddComponent<Light>();l.transform.SetParent(parent,false);l.transform.position=p+Vector3.up*.35f;
            l.type=LightType.Point;l.range=5.5f;l.intensity=9;l.color=look.glow2.gamma/look.glow2.gamma.maxColorComponent;l.shadows=LightShadows.None;
        }
        Grass(parent,look);
        // Calm arenas lie in the Outlands instead of a void.
        if(!Stage.Calm)Vista(parent);
    }
    // Sister platforms and a dock ring hang in the void around the arena, built from the same modules as the decks.
    static readonly string[] skin={"Panel2","Pipes2","Panel2","Vent2","Machine2","Tubes2","Panel2"};
    static void Vista(Transform parent)
    {
        var parts=new List<CombineInstance>();
        void Put(string module,Vector3 at,Quaternion turn,Vector3 size)=>parts.Add(new CombineInstance{mesh=DeckDetails.Module(module),transform=Matrix4x4.TRS(at,turn,size)});
        void Slab(Vector3 at,Quaternion turn,Vector3 size,int mat,float ao=.8f)=>parts.Add(new CombineInstance{mesh=Block(mat,ao),transform=Matrix4x4.TRS(at,turn,size)});
        void Close(string name)
        {
            var mesh=new Mesh{name=name,indexFormat=IndexFormat.UInt32};mesh.CombineMeshes(parts.ToArray(),true,true);parts.Clear();
            Object3(parent,name,mesh,DeckDetails.Material,Vector3.zero,Quaternion.identity,Vector3.one).GetComponent<MeshRenderer>().shadowCastingMode=ShadowCastingMode.Off;
        }
        // One storeyed block, n modules wide and m deep, its roof at the given point.
        void Tower(Vector3 roof,Quaternion turn,int n,int m,int storeys,float k)
        {
            for(int side=0;side<4;side++)
            {
                int across=side%2==0?n:m,depth=side%2==0?m:n;var face=turn*Quaternion.Euler(0,90*side,0);
                var right=face*Vector3.right;var lip=roof+face*Vector3.forward*(depth*k);
                for(int i=0;i<across;i++)
                {
                    var at=lip+right*((2*i-across)*k);
                    // Modules run towards their own right, which is the viewer's left.
                    Put("Cap2",at,face,Vector3.one*k);
                    for(int y=0;y<storeys;y++)Put(skin[(int)(Rand()*skin.Length)],at+Vector3.down*(2*k*y),face,Vector3.one*k);
                }
                for(int y=0;y<storeys;y++)Put("Post",lip-right*(across*k)+Vector3.down*(2*k*y),turn,Vector3.one*k);
                Put("PostHead",lip-right*(across*k),turn,Vector3.one*k);
            }
            Slab(roof+Vector3.down*.1f,turn,new Vector3(2*n*k,.2f,2*m*k),2,.55f);
            Slab(roof+Vector3.down*(2*k*storeys-.2f),turn,new Vector3(2*n*k,.4f,2*m*k),2,.4f);
        }
        var area=World.Bounds;var mid=new Vector3(area.center.x,0,area.center.y);float wide=area.width*.5f,deep=area.height*.5f;
        seed=(uint)(area.xMin*31+area.yMin*17+977);Rand();
        for(int i=0;!Stage.Calm&&i<18;i++)
        {
            float a=(i+.6f*Rand())/18*6.283f,off=i%3==0?22+8*Rand():45+75*Rand();
            var way=new Vector3(Mathf.Cos(a),0,Mathf.Sin(a));float edge=Mathf.Min(wide/Mathf.Max(.01f,Mathf.Abs(way.x)),deep/Mathf.Max(.01f,Mathf.Abs(way.z)));
            float k=i%3==0?1.5f:2.4f;int n=2+(int)(Rand()*3),m=2+(int)(Rand()*2);
            var roof=mid+way*(edge+off);roof.y=i%3==0?-8-8*Rand():-14+22*Rand();
            var turn=Quaternion.Euler(0,90*(int)(Rand()*4),0);
            int storeys=3+(int)(Rand()*3);Tower(roof,turn,n,m,storeys,k);
            // A smaller block and a mast on the roof, a tapering keel below.
            var upper=roof+turn*new Vector3((n-1.4f)*k*(Rand()-.5f),0,(m-1.4f)*k*(Rand()-.5f))+Vector3.up*2*k;
            Tower(upper,turn,1,1,1,k);
            Slab(upper+Vector3.up*1.6f*k,turn,new Vector3(.12f*k,3.2f*k,.12f*k),4);Slab(upper+Vector3.up*3.2f*k,turn,Vector3.one*.24f*k,8);
            float under=roof.y-(2*storeys-.3f)*k;Slab(new Vector3(roof.x,under-6*k,roof.z),turn,new Vector3(n*.8f*k,14*k,m*.8f*k),2,.5f);
            Close("~Sister "+i);
        }
        // The dock ring, far out on the title camera's side.
        var hub=mid+Quaternion.Euler(0,268,0)*Vector3.forward*(wide+150)+new Vector3(0,-6,34);const int arcs=44;const float radius=52;
        for(int i=0;i<arcs;i++)
        {
            float a=i/(float)arcs*6.283f,k=3.72f;var out1=new Vector3(0,Mathf.Sin(a),Mathf.Cos(a));var turn=Quaternion.LookRotation(Vector3.right,out1);
            var side=turn*Vector3.right;var lip=hub+out1*radius+Vector3.right*5-side*k;
            Put("Cap2",lip,turn,Vector3.one*k);Put(skin[(int)(Rand()*skin.Length)],lip,turn,Vector3.one*k);
            Slab(hub+out1*(radius-k)+Vector3.right*.5f,turn,new Vector3(2*k,2*k,8.6f),2,.5f);
            if(i%11==0)
            {
                for(int y=1;y<7;y++)Put("Pipes2",hub+out1*(radius-2*k*y)+Vector3.right*3-side*k*.5f,turn,new Vector3(k*.5f,k,k*.5f));
                Slab(hub+out1*radius*.5f,turn,new Vector3(3.4f,radius,4),2,.5f);
            }
        }
        for(int i=0;i<8;i++)
        {
            float a=i/8f*6.283f;var out1=new Vector3(0,Mathf.Sin(a),Mathf.Cos(a));var turn=Quaternion.LookRotation(Vector3.right,out1);
            Put("Machine2",hub+out1*9+Vector3.right*6-turn*Vector3.right*3.72f,turn,Vector3.one*3.72f);
        }
        Slab(hub,Quaternion.identity,new Vector3(11,12,12),2,.6f);Close("~Dock ring");
    }
    // A unit cube carrying one kit material in its vertex colours.
    static readonly Dictionary<int,Mesh> blocks=new();
    static Mesh Block(int mat,float ao)
    {
        int key=mat*100+(int)(ao*99);if(blocks.TryGetValue(key,out var mesh)&&mesh)return mesh;
        var v=new List<Vector3>();var n=new List<Vector3>();var c=new List<Color>();var t=new List<int>();
        for(int f=0;f<6;f++)
        {
            Vector3 a=f<2?Vector3.right:f<4?Vector3.up:Vector3.forward,b=f<2?Vector3.up:f<4?Vector3.forward:Vector3.right;if((f&1)!=0)a=-a;
            var o=Vector3.Cross(a,b);int k=v.Count;
            for(int q=0;q<4;q++){v.Add((o+a*(q==0||q==3?-1:1)+b*(q<2?-1:1))*.5f);n.Add(o);c.Add(new Color(mat/16f,ao,.3f,.5f));}
            t.Add(k);t.Add(k+1);t.Add(k+2);t.Add(k);t.Add(k+2);t.Add(k+3);
        }
        mesh=new Mesh{name="Kit block",hideFlags=HideFlags.DontSave};mesh.SetVertices(v);mesh.SetNormals(n);mesh.SetColors(c);mesh.SetTriangles(t,0);return blocks[key]=mesh;
    }
    static void Grass(Transform parent,Stage.Look look)
    {
        if(Stage.Calm||look.grass<=0)return;
        if(!grass){grass=new Material(Resources.Load<Shader>("HuntGrass")){name="Grass"};Stage.Bind(grass);}
        var area=World.Bounds;
        var v=new List<Vector3>();var b=new List<Vector4>();var t=new List<int>();
        for(int z0=area.yMin;z0<area.yMax;z0+=16)for(int x0=area.xMin;x0<area.xMax;x0+=16)
        {
            v.Clear();b.Clear();t.Clear();
            for(int z=z0;z<Mathf.Min(z0+16,area.yMax);z++)for(int x=x0;x<Mathf.Min(x0+16,area.xMax);x++)
            {
                if(Stage.Kind(x,z)!=4||World.Level(x,z)==0)continue;
                float near=Stage.Gate(x,z);if(near<2.2f)continue;
                seed=(uint)(x*92821+z*68917+5);Rand();
                float n=Mathf.PerlinNoise(x*.19f+31,z*.19f+7)*.65f+Mathf.PerlinNoise(x*.47f,z*.47f+90)*.35f;
                float wall=Stage.Foot(x,z)<1?.25f:0;
                float amount=Mathf.Clamp01((n-.40f-wall)*4.2f)*look.grass*Mathf.Clamp01((near-2)*.5f);
                int tufts=(int)(amount*amount*3.2f+Rand()*.75f);
                for(int k=0;k<tufts;k++)
                {
                    float px=x+Rand(),pz=z+Rand(),size=.65f+.7f*Rand(),hue=Rand(),own=Rand();
                    for(int j=0;j<7;j++)
                    {
                        float a=Rand()*6.283f,r=Rand()*.13f,lean=.05f+.13f*Rand(),h=(.10f+.16f*Rand())*size,w=.017f+.012f*Rand();
                        var root=new Vector3(px+Mathf.Cos(a)*r,-.01f,pz+Mathf.Sin(a)*r);
                        var side=new Vector3(-Mathf.Sin(a),0,Mathf.Cos(a))*w;var bend=new Vector3(Mathf.Cos(a),0,Mathf.Sin(a))*lean;
                        int q=v.Count;
                        v.Add(root-side);v.Add(root+side);v.Add(root+bend*.35f+Vector3.up*h*.62f-side*.7f);v.Add(root+bend*.35f+Vector3.up*h*.62f+side*.7f);v.Add(root+bend+Vector3.up*h);
                        b.Add(new(0,hue,own,h));b.Add(new(0,hue,own,h));b.Add(new(.6f,hue,own,h));b.Add(new(.6f,hue,own,h));b.Add(new(1,hue,own,h));
                        t.Add(q);t.Add(q+2);t.Add(q+1);t.Add(q+1);t.Add(q+2);t.Add(q+3);t.Add(q+2);t.Add(q+4);t.Add(q+3);
                    }
                }
            }
            if(v.Count==0)continue;
            var mesh=new Mesh{name="~Grass",indexFormat=IndexFormat.UInt32};
            mesh.SetVertices(v);mesh.SetUVs(0,b);mesh.SetTriangles(t,0);mesh.RecalculateBounds();mesh.UploadMeshData(true);
            var go=Object3(parent,mesh.name,mesh,grass,Vector3.zero,Quaternion.identity,Vector3.one);
            go.GetComponent<MeshRenderer>().shadowCastingMode=ShadowCastingMode.Off;
        }
    }
}
