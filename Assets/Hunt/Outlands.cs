using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>The dark country around an arena. Presentation only: no colliders, nothing the simulation reads.
/// A dark rampart of broken rock rises round the arena and between its bases, always behind a ditch where it meets a base wall.
/// Past the rampart the land breaks into terraces, ravines and crags, and sinks into the haze that HuntFog draws.</summary>
public static class Outlands
{
    const float Reach=125,Fine=14;    // how far the land goes, and how far it keeps small triangles
    const int Tile=56;                // grid cells per side of one culled mesh
    static Material material;
    public static float BuildTime;    // ms, for tests

    static RectInt area;
    static float[] rim;               // land height along the border, one value per cell, counter-clockwise from the lower left corner
    static float level;               // where the land settles away from the border
    static Vector2 salt;

    sealed class Patch{public readonly List<Vector3> p=new(),n=new();public readonly List<Color32> c=new();public readonly List<int> t=new();}

    public static void Build(Transform parent,int arena)
    {
        var clock=System.Diagnostics.Stopwatch.StartNew();
        area=World.Bounds;salt=new Vector2(137.3f+arena*61.7f,411.9f+arena*23.1f);
        Border();
        float[] xs=Lines(area.xMin,area.xMax),zs=Lines(area.yMin,area.yMax);
        int w=xs.Length,h=zs.Length;var land=new float[w*h];
        Parallel.For(0,h,z=>{for(int x=0;x<w;x++)if(!Covered(xs[x],zs[z],.01f))land[x+w*z]=Height(xs[x],zs[z]);});
        // One light blur: broken edges lose the saw teeth of the grid. The row along the border stays exact.
        var raw=land;land=(float[])raw.Clone();
        Parallel.For(1,h-1,z=>
        {
            for(int x=1;x<w-1;x++)
            {
                if(Away(xs[x],zs[z])<3)continue;
                int i=x+w*z;land[i]=.7f*raw[i]+.075f*(raw[i-1]+raw[i+1]+raw[i-w]+raw[i+w]);
            }
        });
        // Normals, and shade from the walls around each point, close by and wider.
        var normals=new Vector3[w*h];var tints=new Color32[w*h];
        Parallel.For(0,h,z=>
        {
            for(int x=0;x<w;x++)
            {
                if(Covered(xs[x],zs[z],.01f))continue;
                float y=land[x+w*z];
                float H(int a,int b){int c=Mathf.Clamp(x+a,0,w-1),e=Mathf.Clamp(z+b,0,h-1);return Covered(xs[c],zs[e],.01f)?y:land[c+w*e];}
                float X(int a)=>xs[Mathf.Clamp(x+a,0,w-1)];float Z(int b)=>zs[Mathf.Clamp(z+b,0,h-1)];
                float shade=0;
                for(int s=2;s<=6;s+=4)
                {
                    // Hollows only: an open slope keeps its light.
                    shade+=Mathf.Clamp01((H(s,0)+H(-s,0)-2*y)/(X(s)-X(-s)+.01f)*1.3f)+Mathf.Clamp01((H(0,s)+H(0,-s)-2*y)/(Z(s)-Z(-s)+.01f)*1.3f);
                }
                normals[x+w*z]=new Vector3(-(H(1,0)-H(-1,0))/(X(1)-X(-1)),1,-(H(0,1)-H(0,-1))/(Z(1)-Z(-1))).normalized;
                // Worn, paler lips make the broken plates read from high up.
                float lip=Mathf.Clamp01((y-.25f*(H(1,0)+H(-1,0)+H(0,1)+H(0,-1)))*1.3f);
                tints[x+w*z]=Tint(xs[x],zs[z],(.72f*(1-shade*.20f)+.28f*lip)*Ditch(xs[x],zs[z],y),false);
            }
        });
        var root=new GameObject("Outlands").transform;root.SetParent(parent,false);
        var patches=new Dictionary<Vector2Int,Patch>();
        Patch At(Vector3 p){var key=new Vector2Int(Slot(xs,p.x)/Tile,Slot(zs,p.z)/Tile);if(!patches.TryGetValue(key,out var patch))patches[key]=patch=new Patch();return patch;}
        for(int tz=0;tz<h-1;tz+=Tile)for(int tx=0;tx<w-1;tx+=Tile)Ground(tx,tz);
        Scatter(At);
        if(!material)material=new Material(Resources.Load<Shader>("HuntOutland")){name="Outland"};
        Stage.Bind(material);
        foreach(var pair in patches)
        {
            var q=pair.Value;if(q.t.Count==0)continue;
            var mesh=new Mesh{name="~Outland "+pair.Key,indexFormat=q.p.Count>65000?IndexFormat.UInt32:IndexFormat.UInt16};
            mesh.SetVertices(q.p);mesh.SetNormals(q.n);mesh.SetColors(q.c);mesh.SetTriangles(q.t,0);mesh.UploadMeshData(true);
            var go=new GameObject(mesh.name);go.transform.SetParent(root,false);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;
            var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=material;r.shadowCastingMode=ShadowCastingMode.Off;
        }
        BuildTime=(float)clock.Elapsed.TotalMilliseconds;

        void Ground(int tx,int tz)
        {
            Patch q=null;var map=new int[(Tile+1)*(Tile+1)]; // vertex number + 1
            int Vertex(int x,int z)
            {
                int i=x+w*z,m=x-tx+(Tile+1)*(z-tz),k=map[m]-1;if(k>=0)return k;
                k=q.p.Count;map[m]=k+1;
                q.p.Add(new Vector3(xs[x],land[i],zs[z]));q.n.Add(normals[i]);q.c.Add(tints[i]);return k;
            }
            for(int z=tz;z<Mathf.Min(tz+Tile,h-1);z++)for(int x=tx;x<Mathf.Min(tx+Tile,w-1);x++)
            {
                if(Covered((xs[x]+xs[x+1])*.5f,(zs[z]+zs[z+1])*.5f,0))continue;
                q??=At(new Vector3(xs[tx]+.01f,0,zs[tz]+.01f));
                int a=Vertex(x,z),b=Vertex(x,z+1),c=Vertex(x+1,z+1),d=Vertex(x+1,z);
                // The flatter diagonal keeps cliff edges clean.
                if(Mathf.Abs(q.p[a].y-q.p[c].y)<Mathf.Abs(q.p[b].y-q.p[d].y)){q.t.Add(a);q.t.Add(b);q.t.Add(c);q.t.Add(a);q.t.Add(c);q.t.Add(d);}
                else{q.t.Add(a);q.t.Add(b);q.t.Add(d);q.t.Add(b);q.t.Add(c);q.t.Add(d);}
            }
        }
    }
    static int Slot(float[] lines,float v){int i=System.Array.BinarySearch(lines,v);return Mathf.Clamp(i<0?~i-1:i,0,lines.Length-2);}
    // The arena hides its own floor and walls. The rock inside its rectangle and what lies under cut wall corners belongs to the land.
    static bool Hidden(int x,int z)=>World.Inside(x,z)&&!World.IsRock(x,z)&&!World.CutToRock(x,z);
    static bool Covered(float x,float z,float slack)
    {
        if(slack<=0)return Hidden(Mathf.FloorToInt(x),Mathf.FloorToInt(z));
        int a=Mathf.FloorToInt(x-slack),b=Mathf.FloorToInt(x+slack),c=Mathf.FloorToInt(z-slack),d=Mathf.FloorToInt(z+slack);
        return Hidden(a,c)&&Hidden(b,c)&&Hidden(a,d)&&Hidden(b,d);
    }
    static float[] Lines(int from,int to)
    {
        var far=new List<float>();float step=.5f;
        for(float d=step;d<Reach;d+=step){far.Add(d);if(d>Fine)step*=1.06f;}
        far.Add(Reach);
        int n=(to-from)*2;var all=new List<float>(far.Count*2+n);
        for(int i=far.Count-1;i>=0;i--)all.Add(from-far[i]);
        for(int i=0;i<=n;i++)all.Add(from+(to-from)*(i/(float)n));
        foreach(float d in far)all.Add(to+d);
        return all.ToArray();
    }

    // Lowest lip nearby, then smoothed: the land never stands above the floor it touches, and never leaves a gap.
    static void Border()
    {
        int w=area.width,h=area.height,n=2*(w+h);const int r=3;
        var lip=new float[n];
        for(int i=0;i<n;i++)
        {
            int x,z,j;
            if(i<w){x=i;z=0;j=3;}else if(i<w+h){x=w-1;z=i-w;j=0;}else if(i<2*w+h){x=2*w+h-1-i;z=h-1;j=1;}else{x=0;z=n-1-i;j=2;}
            var d=World.Dir(j);int u=(1+d.x+d.y)/2,v=(1+d.y-d.x)/2;
            lip[i]=Mathf.Min(World.Corner(area.xMin+x,area.yMin+z,u,v),World.Corner(area.xMin+x,area.yMin+z,u-d.y,v+d.x));
        }
        var low=new float[n];rim=new float[n];level=0;
        for(int i=0;i<n;i++){low[i]=99;for(int k=-r;k<=r;k++)low[i]=Mathf.Min(low[i],lip[(i+k+n)%n]);}
        for(int i=0;i<n;i++){float s=0;for(int k=1-r;k<r;k++)s+=low[(i+k+n)%n];rim[i]=s/(2*r-1);level+=rim[i]/n;}
    }
    static float Away(float x,float z)
    {
        float a=Mathf.Max(0,Mathf.Max(area.xMin-x,x-area.xMax)),b=Mathf.Max(0,Mathf.Max(area.yMin-z,z-area.yMax));
        return Mathf.Sqrt(a*a+b*b);
    }
    static float Rim(float x,float z)
    {
        int w=area.width,h=area.height,n=rim.Length;
        float a=Mathf.Clamp(x-area.xMin,0,w),b=Mathf.Clamp(z-area.yMin,0,h),s;
        float l=a,r=w-a,d=b,u=h-b,m=Mathf.Min(Mathf.Min(l,r),Mathf.Min(d,u));
        s=m==d?a:m==r?w+b:m==u?w+h+w-a:n-b;
        s-=.5f;int i=Mathf.FloorToInt(s);return Mathf.Lerp(rim[(i+n)%n],rim[(i+1+n)%n],s-i);
    }
    static float Noise(float x,float z,float k,float o)=>Mathf.PerlinNoise((x+salt.x)*k+o,(z+salt.y)*k+o*1.7f);
    static float Step(float a,float b,float v){v=Mathf.Clamp01((v-a)/(b-a));return v*v*(3-2*v);}
    static uint Hash(int a,int b,int c){uint h=(uint)(a*374761393+b*668265263+c*1274126177);h=(h^(h>>13))*1274126177;return h^(h>>16);}
    static float Rand(int a,int b,int c)=>(Hash(a,b,c)&0xffff)/65536f;

    const int Look=6;
    /// <summary>Distance to the nearest low ground and to the nearest deck, the height of that deck, and whether play lies on the far side from the camera.</summary>
    static void Near(float x,float z,out float low,out float deck,out float top,out bool front)
    {
        low=deck=99;top=0;front=false;float ahead=0;int cx=Mathf.FloorToInt(x),cz=Mathf.FloorToInt(z);
        for(int b=cz-Look;b<=cz+Look;b++)for(int a=cx-Look;a<=cx+Look;a++)
        {
            if(!World.Inside(a,b)||World.IsRock(a,b))continue;
            float u=Mathf.Clamp(x,a,a+1)-x,v=Mathf.Clamp(z,b,b+1)-z,d=Mathf.Sqrt(u*u+v*v);
            if(d<Mathf.Min(low,deck)-.001f)ahead=v/(d+.001f);
            if(World.IsWall(a,b)){float h=World.Height(a+.5f,b+.5f);if(d<deck-.001f){deck=d;top=h;}else if(d<deck+.001f)top=Mathf.Min(top,h);}
            else low=Mathf.Min(low,d);
        }
        front=ahead>.5f;
    }
    // The ditch in front of a base wall is dark, so the wall stands out.
    static float Ditch(float x,float z,float y)
    {
        if(Away(x,z)>Look)return 1;Near(x,z,out float low,out float deck,out float top,out _);
        float open=low<2&&deck>1?1.25f:1;               // ridges between lanes are plain grey rock, never a black strip
        return deck>3?open:open*Mathf.Lerp(low<2?.75f:.30f,1,Mathf.Max(Step(.6f,2.2f,deck),Step(top-1.2f,top+.3f,y)));
    }
    internal static float Height(float x,float z)
    {
        float away=Away(x,z);if(away>8)return Country(x,z);
        Near(x,z,out float low,out float deck,out float top,out bool front);
        float edge=Mathf.Min(Mathf.Min(x-area.xMin,area.xMax-x),Mathf.Min(z-area.yMin,area.yMax-z));
        bool inner=edge>5;                                    // rock between two bases stays below their walls
        float mid=Noise(x,z,.13f,17),grit=Noise(x,z,.9f,7);
        Slab(x+(mid-.5f)*2,z+(grit-.5f)*.6f,2.3f,1,out float own,out _);Slab(x+(grit-.5f)*.5f,z+(mid-.5f)*2,5.5f,2,out float wide,out _);
        float rough=(own-.5f)*1.1f+(wide-.5f)*1.3f+(grit-.5f)*.45f;
        float crest=(inner?1.35f:front?1.7f:3.3f)+rough*(front&&!inner?.45f:1);
        float y=99;
        if(low<9)y=crest*Step(-.02f,.95f,low+(low>.1f&&inner?(grit-.5f)*.5f:0))-.03f;
        if(deck<9)
        {
            float high=inner?Mathf.Min(crest,top-.7f):Mathf.Max(crest,top+(front?-.7f:1.1f)+rough*(front?.35f:1)),foot=top-1.55f;
            // Beside low ground the ditch runs out level with it.
            if(low<9)foot=Mathf.Max(foot,.2f);
            y=Mathf.Min(y,Mathf.Lerp(foot+(grit-.5f)*.2f,high,Step(.9f,2.7f,deck)));
        }
        if(y>90)y=crest;
        // Broken faces: every grid point of a slope is knocked about a little.
        float free=Mathf.Min(low,deck);if(free>.3f)y+=(Rand(Mathf.RoundToInt(x*2),Mathf.RoundToInt(z*2),9)-.5f)*(inner?.75f:.45f)*Step(.3f,1,free);
        return away<=3?y:Mathf.Lerp(y,Country(x,z),Step(3,8,away));
    }
    static float Country(float x,float z)
    {
        float d=Away(x,z),big=Noise(x,z,.031f,3),mid=Noise(x,z,.10f,17),small=Noise(x,z,.31f,41),grit=Noise(x,z,.9f,7);
        float start=Mathf.Lerp(Rim(x,z),level,Step(2,26,d));
        float shelf=1.2f+(4+1.5f*start)*Step(.3f,.75f,Noise(x,z,.055f,29)),past=Mathf.Max(0,d-shelf);
        // Broken plates: every slab sits at its own height, so the terraces break along angular lines.
        float rx=x+(small-.5f)*2.2f+(grit-.5f)*.5f,rz=z+(mid-.5f)*3+(grit-.5f)*.5f;
        Slab(rx,rz,4.6f,1,out float own,out _);Slab(rx,rz,11.5f,2,out float wide,out _);
        float f=past*(.07f+.10f*big)+((mid-.5f)*.9f+(own-.5f)*.75f+(wide-.5f)*1.5f)*Mathf.Clamp01(past*.3f);f=Mathf.Max(0,f);
        float tread=f-Mathf.Floor(f),riser=Step(.74f,.92f,tread);
        float y=start-.14f-3.1f*(Mathf.Floor(f)+riser*.72f+tread*.28f);
        // Deep fractures between the largest plates.
        Slab(rx+(big-.5f)*14,rz+(mid-.5f)*5,27,3,out _,out float gap);
        y-=9*Step(1.5f+2.2f*big,.5f,gap)*Step(2,9,d);
        // Crags stand up out of the drop, never much above the arena's own floor.
        float crag=0;int cx=Mathf.FloorToInt(x/13),cz=Mathf.FloorToInt(z/13);
        for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)
        {
            int a=cx+i,b=cz+j;if(Rand(a,b,5)>.5f)continue;
            float px=(a+.15f+.7f*Rand(a,b,6))*13-x,pz=(b+.15f+.7f*Rand(a,b,7))*13-z,size=2.6f+3.6f*Rand(a,b,8);
            float q=Mathf.Sqrt(px*px+pz*pz)/size*(1+(small-.5f)*.9f+(grit-.5f)*.25f);
            if(q<1)crag=Mathf.Max(crag,Mathf.Pow(1-q,.8f)*(4+7*Rand(a,b,9)));
        }
        y+=crag*Step(6,14,d);
        y+=((small-.55f)*.7f+(grit-.5f)*.28f)*Mathf.Clamp01(d*.35f)-.10f*grit;
        float top=start+.2f+d*.03f;return y>top-1?top-1/(1+(y-top+1)):y;
    }
    // Irregular slabs: a random value per slab and the distance to the nearest joint.
    static void Slab(float x,float z,float size,int seed,out float id,out float edge)
    {
        x/=size;z/=size;int cx=Mathf.FloorToInt(x),cz=Mathf.FloorToInt(z);float a=99,b=99,ax=0,az=0,bx=0,bz=0;id=0;
        for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)
        {
            int u=cx+i,v=cz+j;float px=u+.1f+.8f*Rand(u,v,seed*10+1)-x,pz=v+.1f+.8f*Rand(u,v,seed*10+2)-z,r=px*px+pz*pz;
            if(r<a){b=a;bx=ax;bz=az;a=r;ax=px;az=pz;id=Rand(u,v,seed*10+3);}else if(r<b){b=r;bx=px;bz=pz;}
        }
        float dx=bx-ax,dz=bz-az;edge=(b-a)*.5f/Mathf.Sqrt(dx*dx+dz*dz+1e-6f)*size;
    }
    static Color32 Tint(float x,float z,float light,bool metal)=>
        new((byte)(Mathf.Clamp01(light)*255),(byte)(Step(.2f,1.6f,Rim(x,z))*Step(16,4,Away(x,z))*255),(byte)(Mathf.Clamp01(Away(x,z)/64)*255),(byte)(metal?255:0));

    // ---- loose pieces ----
    static readonly List<(Vector3[] p,Vector3[] n,int[] t)> stones=new();
    static void Stones()
    {
        if(stones.Count>0)return;
        float g=(1+Mathf.Sqrt(5))/2;
        var seed=new[]{new Vector3(-1,g,0),new(1,g,0),new(-1,-g,0),new(1,-g,0),new(0,-1,g),new(0,1,g),new(0,-1,-g),new(0,1,-g),new(g,0,-1),new(g,0,1),new(-g,0,-1),new(-g,0,1)};
        int[] face={0,11,5,0,5,1,0,1,7,0,7,10,0,10,11,1,5,9,5,11,4,11,10,2,10,7,6,7,1,8,3,9,4,3,4,2,3,2,6,3,6,8,3,8,9,4,9,5,2,4,11,6,2,10,8,6,7,9,8,1};
        for(int k=0;k<12;k++) // six plain ones for rubble, six finer ones for crags
        {
            var p=new List<Vector3>();foreach(var v in seed)p.Add(v.normalized);
            var t=new List<int>(face);var mid=new Dictionary<int,int>();
            for(int pass=0;pass<(k<6?1:2);pass++)
            {
                var next=new List<int>();mid.Clear();
                int Half(int a,int b){int key=Mathf.Min(a,b)*1000+Mathf.Max(a,b);if(!mid.TryGetValue(key,out int m)){m=p.Count;p.Add((p[a]+p[b]).normalized);mid[key]=m;}return m;}
                for(int i=0;i<t.Count;i+=3){int a=t[i],b=t[i+1],c=t[i+2],ab=Half(a,b),bc=Half(b,c),ca=Half(c,a);next.AddRange(new[]{a,ab,ca,b,bc,ab,c,ca,bc,ab,bc,ca});}
                t=next;
            }
            // Planes sliced off a ball leave broad broken faces.
            for(int cut=0;cut<11;cut++)
            {
                var way=new Vector3(Rand(k,cut,1)-.5f,Rand(k,cut,2)-.5f,Rand(k,cut,3)-.5f).normalized;float at=.50f+.28f*Rand(k,cut,4);
                for(int i=0;i<p.Count;i++){float o=Vector3.Dot(p[i],way)-at;if(o>0)p[i]-=way*o;}
            }
            // Split vertices, so every facet stays crisp.
            var fp=new Vector3[t.Count];var fn=new Vector3[t.Count];var ft=new int[t.Count];
            for(int i=0;i<t.Count;i+=3)
            {
                Vector3 a=p[t[i]],b=p[t[i+1]],c=p[t[i+2]],n=Vector3.Cross(b-a,c-a).normalized;bool flip=Vector3.Dot(n,a+b+c)<0;if(flip)(b,c,n)=(c,b,-n);
                fp[i]=a;fp[i+1]=b;fp[i+2]=c;for(int q=0;q<3;q++){fn[i+q]=n;ft[i+q]=i+q;}
            }
            stones.Add((fp,fn,ft));
        }
    }
    static void Scatter(System.Func<Vector3,Patch> at)
    {
        Stones();
        int n=0;float R()=>Rand(++n,area.xMin*7+area.yMin,area.width);
        void Stone(Vector3 p,Quaternion turn,Vector3 size,int kind)
        {
            var (sp,sn,st)=stones[kind+(int)(R()*6)];var q=at(p);var tint=Tint(p.x,p.z,1,false);int k=q.p.Count;var shrink=new Vector3(1/size.x,1/size.y,1/size.z);
            for(int i=0;i<sp.Length;i++)
            {
                q.p.Add(p+turn*Vector3.Scale(sp[i],size));q.n.Add((turn*Vector3.Scale(sn[i],shrink)).normalized);
                tint.r=(byte)(255*(.42f+.40f*Mathf.Clamp01(sp[i].y*1.2f+.5f)));q.c.Add(tint);
            }
            foreach(int i in st)q.t.Add(k+i);
        }
        void Beam(Vector3 a,Vector3 b,Vector3 up,float wide,float tall)
        {
            var q=at((a+b)*.5f);var z=(b-a)*.5f;var x=Vector3.Cross(up,z).normalized*wide*.5f;var y=Vector3.Cross(z,x).normalized*tall*.5f;var mid=(a+b)*.5f;
            void Side(Vector3 o,Vector3 u,Vector3 v)
            {
                int k=q.p.Count;var m=o.normalized;if(Vector3.Dot(Vector3.Cross(v,u),m)<0)u=-u;
                q.p.Add(mid+o-u-v);q.p.Add(mid+o-u+v);q.p.Add(mid+o+u+v);q.p.Add(mid+o+u-v);
                for(int i=0;i<4;i++){q.n.Add(m);q.c.Add(Tint(mid.x,mid.z,.6f+.4f*Mathf.Clamp01(m.y+.4f),true));}
                q.t.Add(k);q.t.Add(k+1);q.t.Add(k+2);q.t.Add(k);q.t.Add(k+2);q.t.Add(k+3);
            }
            Side(x,y,z);Side(-x,y,z);Side(y,x,z);Side(-y,x,z);Side(z,x,y);Side(-z,x,y);
        }
        Vector3 Spot(float s,float d)
        {
            // A point at distance d from the border, s along it.
            int w=area.width,h=area.height;s=Mathf.Repeat(s,2*(w+h));
            Vector2 p=s<w?new(area.xMin+s,area.yMin-d):s<w+h?new(area.xMax+d,area.yMin+s-w):s<2*w+h?new(area.xMax-(s-w-h),area.yMax+d):new(area.xMin-d,area.yMax-(s-2*w-h));
            return new Vector3(p.x,Height(p.x,p.y),p.y);
        }
        float round=2*(area.width+area.height);
        // Rubble in loose groups against the border, larger blocks further down.
        for(float s=0;s<round;s+=5+16*R())for(int k=0,m=2+(int)(R()*4);k<m;k++)
        {
            float b=.22f+.60f*R()*R();var p=Spot(s+(R()-.5f)*4,2.2f+b+3.5f*R()*R());
            Stone(p+Vector3.down*b*.15f,Quaternion.Euler(R()*40,R()*360,R()*40),new Vector3(b,b*(.55f+.4f*R()),b*(.7f+.5f*R())),0);
        }
        for(float s=0;s<round;s+=4+6*R())
        {
            float b=.7f+1.5f*R();var p=Spot(s,8+30*R());bool shard=R()<.45f;
            Stone(p+Vector3.down*b*.25f,Quaternion.Euler((R()-.5f)*44,R()*360,(R()-.5f)*44),shard?new Vector3(b*.55f,b*2.1f,b*.65f):new Vector3(b,b*.7f,b*1.2f),6);
        }
        // Dead machinery: broken rings and leaning girders, half buried.
        int count=0;
        for(float s=round*.04f;s<round;s+=26+22*R(),count++)
        {
            var p=Spot(s,13+13*R());var turn=Quaternion.Euler((R()-.5f)*36,R()*360,(R()-.5f)*30);
            if(count%2==0)
            {
                float r=4.5f+4*R();int parts=22,gap=3+(int)(R()*5);p.y-=r*.35f;
                Vector3 On(float i,float q){float a=i/parts*6.2832f;return p+turn*new Vector3(Mathf.Cos(a)*q,Mathf.Sin(a)*q,0);}
                var axis=turn*Vector3.forward;
                for(int i=0;i<parts-gap;i++)
                {
                    Beam(On(i,r),On(i+1.02f,r),axis,.42f,.9f);
                    if(i%2==0)Beam(On(i+.5f,r-.2f),On(i+.5f,r-1.5f),axis,.3f,.5f);
                    if(i%7<5)Beam(On(i,r-1.5f),On(i+1.02f,r-1.5f),axis,.22f,.35f);
                }
            }
            else
            {
                float tall=8+6*R(),k=.85f;var lean=Quaternion.Euler(48+30*R(),R()*360,0);p.y-=1.2f;
                Vector3 C(int i,float y)=>p+lean*new Vector3((i==0||i==3?-1:1)*k,y,(i<2?-1:1)*k);
                for(int i=0;i<4;i++)
                {
                    float own=tall*(.7f+.3f*R());Beam(C(i,0),C(i,own),lean*Vector3.right,.2f,.2f);
                    for(float y=0;y+1.7f<tall*.8f;y+=1.7f)if(R()<.85f)Beam(C(i,y),C((i+1)&3,y+1.7f),lean*Vector3.up,.12f,.12f);
                }
            }
        }
    }
}
