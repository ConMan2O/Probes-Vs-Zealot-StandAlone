using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// <summary>Mood of each arena: palette, key light, sky, reflections, post profile and the smooth fog of war field.</summary>
public static class Stage
{
    public sealed class Look
    {
        public string name;
        public Color paint,glow1,glow2,deckA,deckB,moss,soil,rock,hull,panel,trim,pipe;
        public Vector4 ground;          // bare soil bias, rock bias, wetness, water tint
        public Vector2 sun; public Color sunColor; public float sunPower;
        public Color sky,horizon,floor; public Color rim; public float rimPower;
        public Color veil,haze; public float density,overgrowth,grass;
        public Color land,land2,sea,cloud,air,fire,nebula; public Vector4 shape;
    }
    static Color C(string hex,float k=1){ColorUtility.TryParseHtmlString("#"+hex,out var c);c=c.linear*k;c.a=1;return c;}
    public static readonly Look[] Looks={
        new Look{ // Camping Trip: overgrown terraces in a warm, low morning sun
            name="Verdant",paint=C("e8a13a"),glow1=C("4fe8ff",2.2f),glow2=C("ffb347",2.4f),deckA=C("c9cfcf"),deckB=C("eceae2"),
            moss=C("c6c4a0",.80f),soil=C("e8d2b4"),rock=C("d8d4c8"),hull=C("4e5a60"),panel=C("a9aca4"),trim=C("8f979a"),pipe=C("9a5f3c"),
            ground=new(.12f,.03f,.05f,1),sun=new(43,-38),sunColor=C("ffe2b8"),sunPower=2.7f,sky=C("8fb4d8",.62f),horizon=C("7f9688",.42f),floor=C("4a4a38",.35f),
            rim=C("7fd0ff"),rimPower=.75f,veil=C("16303a"),haze=C("2a4a55"),density=.09f,overgrowth=.9f,grass=1,
            land=C("4f6b34"),land2=C("8f8455"),sea=C("0d2f4c"),cloud=C("fff1df"),air=C("6fc0ff"),fire=new Color(1,.75f,.4f,0),nebula=C("22364f"),shape=new(0,.50f,.52f,.20f)},
        new Look{ // Temple Ruins: bronze and sandstone under a hard desert light
            name="Dunes",paint=C("1f9c97"),glow1=C("37ffd2",1.9f),glow2=C("ff9440",2.4f),deckA=C("e0cba6"),deckB=C("f3e2c2"),
            moss=C("d9b777",1.2f),soil=C("ffd9a0",1.25f),rock=C("f0c394"),hull=C("6e563e"),panel=C("c4a679"),trim=C("a98f66"),pipe=C("2f7f7b"),
            ground=new(.42f,.12f,-.25f,.8f),sun=new(37,28),sunColor=C("ffd09a"),sunPower=3.1f,sky=C("b5a48e",.55f),horizon=C("a5835e",.42f),floor=C("6a4a30",.35f),
            rim=C("8fb6ff"),rimPower=.7f,veil=C("3a2618"),haze=C("6a4a33"),density=.14f,overgrowth=.15f,grass=.28f,
            land=C("c8925a"),land2=C("7a4a2e"),sea=C("8a5a38"),cloud=C("ffe9cf"),air=C("ffb67a"),fire=new Color(1,.6f,.3f,0),nebula=C("3f2a24"),shape=new(1,.3f,.16f,.22f)},
        new Look{ // Close Quarters: wet foundry at night over a burning world
            name="Foundry",paint=C("d8421f"),glow1=C("ff5a24",2.6f),glow2=C("ffc04a",2.3f),deckA=C("a8b0bd"),deckB=C("c2c8d2"),
            moss=C("8a9080",1.5f),soil=C("a8968c",1.5f),rock=C("9a9aa4",1.35f),hull=C("3b4048"),panel=C("7c848e"),trim=C("8c939b"),pipe=C("8a4a2a"),
            ground=new(.35f,.10f,.22f,.7f),sun=new(52,-62),sunColor=C("a9c6ff"),sunPower=2.9f,sky=C("51688f",.62f),horizon=C("6a4a44",.42f),floor=C("8a3a1c",.42f),
            rim=C("ff7a3c"),rimPower=1.2f,veil=C("1c1a26"),haze=C("4a2018"),density=.12f,overgrowth=.1f,grass=.22f,
            land=C("2a2224"),land2=C("44342f"),sea=C("120d0f"),cloud=C("6a5450"),air=C("ff6a34"),fire=new Color(1,.26f,.05f,1.7f),nebula=C("2c1a24"),shape=new(0,.34f,.30f,.30f)},
        new Look{ // Triplefield: frozen high orbit, white light and deep blue shade
            name="Frost",paint=C("2f78d8"),glow1=C("58c8ff",2.4f),glow2=C("ffc66a",2.2f),deckA=C("c2cedb"),deckB=C("e6eef5"),
            moss=C("dff0ff",1.9f),soil=C("cfe2f6",1.55f),rock=C("b9cbe0",1.15f),hull=C("475566"),panel=C("b4c0cc"),trim=C("98a6b4"),pipe=C("3f6488"),
            ground=new(.10f,.06f,.08f,1.6f),sun=new(40,-24),sunColor=C("fff4e4"),sunPower=2.6f,sky=C("86aee0",.66f),horizon=C("7f9cc0",.44f),floor=C("41526a",.36f),
            rim=C("5fa8ff"),rimPower=.85f,veil=C("152c48"),haze=C("30507a"),density=.10f,overgrowth=.75f,grass=.5f,
            land=C("a9c0d4"),land2=C("e2ecf4"),sea=C("123a5e"),cloud=C("ffffff"),air=C("7cc8ff"),fire=new Color(.5f,.8f,1,0),nebula=C("1c3252"),shape=new(0,.46f,.48f,.17f)},
        new Look{ // Aetherfall: violet dusk, luminous flora
            name="Aether",paint=C("c04ad8"),glow1=C("b46aff",2.8f),glow2=C("38f0c8",2.0f),deckA=C("b7b2cc"),deckB=C("d6d0e4"),
            moss=C("a68ae0",1.35f),soil=C("b79ac8"),rock=C("a69cc4"),hull=C("463f5c"),panel=C("978fae"),trim=C("9b93b4"),pipe=C("2f8f88"),
            ground=new(0,.05f,.12f,1.4f),sun=new(44,42),sunColor=C("ffc4e6"),sunPower=2.3f,sky=C("7a72c4",.66f),horizon=C("8a5a9c",.42f),floor=C("3a2a55",.4f),
            rim=C("46e0ff"),rimPower=1.05f,veil=C("261a40"),haze=C("46307a"),density=.13f,overgrowth=.85f,grass=1.1f,
            land=C("5a3c86"),land2=C("2f6a8a"),sea=C("1a1240"),cloud=C("e6b8ff"),air=C("a878ff"),fire=new Color(.4f,1,.85f,.5f),nebula=C("5a2f86"),shape=new(.55f,.5f,.40f,.22f)},
    };
    /// <summary>Simple, instantly readable battlefield: flat ground in three values, plain cliffs, no dressing, few effects.
    /// The shaders carry the same switch as HUNT_CALM in HuntLit.hlsl and HuntFog.shader; change all three together.</summary>
    public static readonly bool Calm=true;
    // Calm ground per arena: blocked ground, low ground, high ground, ramps, edge line, bare earth.
    static readonly string[][] Flats={
        new[]{"1a1d1c","2b3b1c","464641","6b6a62","8fa9ad","39352a"},   // turf under cracked stone
        new[]{"1f1b16","4b3f2b","5a5146","80766a","b79f82","3c3224"},   // sand under cracked sandstone
        new[]{"17181b","292a2e","34383c","5c6268","a39ea6","242325"},   // cinder under steel plates
        new[]{"191d21","323b41","4a5258","78828a","a9c4dc","30363b"},   // frosted turf under steel plates
        new[]{"18161d","2b2835","464450","6e6a7a","a39cb8","2c2833"}};  // violet turf under cracked stone
    // Low ground texture layer (6 turf, 5 soil), high ground pattern (0 cracked stone, 1 plates).
    static readonly Vector4[] Styles={new(6,0),new(5,0),new(5,1),new(6,1),new(6,0)};
    // Walls share one dark steel with a hint of the arena's own metal.
    static Color Steel(Color c){if(!Calm)return c;var s=Color.Lerp(c,C("56686a"),.8f)*.62f;s.a=c.a;return s;}
    public static Look Now{get;private set;}=Looks[0];
    public static int Theme{get;private set;}
    static Texture2DArray color,normal,mask;
    static Texture2D fields,blocks,veins;
    /// <summary>Marks crystal cells for the fog pass: red common, green rich.</summary>
    internal static void Ore(Color32[] cells)
    {
        if(!veins)veins=new Texture2D(256,256,TextureFormat.RGBA32,false,true){wrapMode=TextureWrapMode.Clamp,name="Ore cells",hideFlags=HideFlags.DontSave};
        veins.SetPixels32(cells);veins.Apply(false);Shader.SetGlobalTexture("_HuntOre",veins);
    }
    static readonly Color32[] occupied=new Color32[65536];
    static RenderTexture veil,veilNext;
    static Material ease,sky,cover;
    static Cubemap studio;
    static Light sun,rim;
    static Volume volume;
    static bool snap;
    static byte[] kinds=new byte[65536];
    static readonly float[] foot=new float[65536],gate=new float[65536],brink=new float[65536];

    public static void Bind(Material m)
    {
        if(!color){color=Resources.Load<Texture2DArray>("Ground/DeckC");normal=Resources.Load<Texture2DArray>("Ground/DeckN");mask=Resources.Load<Texture2DArray>("Ground/DeckM");}
        m.SetTexture("_DeckC",color);m.SetTexture("_DeckN",normal);m.SetTexture("_DeckM",mask);
    }
    static uint Hash(int a,int b,int c){uint h=(uint)(a*374761393+b*668265263+c*1274126177);h=(h^(h>>13))*1274126177;return h^(h>>16);}
    public static float Seed(int x,int z)=>(Hash(x>>2,z>>2,17)&255)/255f;
    /// <summary>Ground family: 0 armour, 1 machinery, 2 grating, 3 landing slab, 4 living ground, 7 ramp tread.</summary>
    public static int Kind(int x,int z)=>kinds[x+256*z];
    public static float Foot(int x,int z)=>foot[x+256*z];
    public static float Gate(int x,int z)=>gate[x+256*z];
    public static float Brink(int x,int z)=>brink[x+256*z];

    static void Spread(float[] f)
    {
        // Two pass chamfer distance in cells.
        for(int z=0;z<256;z++)for(int x=0;x<256;x++){
            int i=x+256*z;float d=f[i];
            if(x>0)d=Mathf.Min(d,f[i-1]+1);
            if(z>0){d=Mathf.Min(d,f[i-256]+1);if(x>0)d=Mathf.Min(d,f[i-257]+1.414f);if(x<255)d=Mathf.Min(d,f[i-255]+1.414f);}
            f[i]=d;
        }
        for(int z=255;z>=0;z--)for(int x=255;x>=0;x--){
            int i=x+256*z;float d=f[i];
            if(x<255)d=Mathf.Min(d,f[i+1]+1);
            if(z<255){d=Mathf.Min(d,f[i+256]+1);if(x<255)d=Mathf.Min(d,f[i+257]+1.414f);if(x>0)d=Mathf.Min(d,f[i+255]+1.414f);}
            f[i]=d;
        }
    }
    /// <summary>Wall tops and everything outside them. The ground shader rounds the border between this and the deck to 45 degrees.</summary>
    static bool Wall(int x,int z)=>!World.Inside(x,z)||World.Slope(x,z)==Vector2Int.zero&&(World.Rim(x,z)||World.Level(x,z)>=128&&!World.Walkable(x,z)||World.Level(x,z)==64&&Beside(x,z));
    static bool Beside(int x,int z)
    {
        for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)if(World.Rim(x+i,z+j)&&World.Level(x+i,z+j)>=128)return true;
        return false;
    }
    // Centre and pointing direction along x.
    static readonly Vector4[] joinedSigns={new(84.6f,221.6f,1,0),new(84.4f,198,1,0),new(164.8f,219.1f,-1,0),new(164.2f,189.1f,-1,0)},signs=new Vector4[4];
    static void Survey()
    {
        var ore=new bool[65536];
        foreach(var m in World.Minerals)
            for(int z=-1;z<=1;z++)for(int x=-2;x<=1;x++){
                int a=(int)m.x+x,b=(int)m.z+z;if(World.Inside(a,b))ore[a+256*b]=true;
            }
        for(int z=0;z<256;z++)for(int x=0;x<256;x++)
        {
            int i=x+256*z;foot[i]=gate[i]=brink[i]=99;
            if(!World.Inside(x,z)){kinds[i]=0;continue;}
            float h=World.Height(x+.5f,z+.5f);bool ramp=World.Slope(x,z)!=Vector2Int.zero;
            if(ramp)gate[i]=-1;
            for(int j=0;j<4;j++)
            {
                var d=World.Dir(j);bool gone=!World.Inside(x+d.x,z+d.y);
                float n=gone?-9:World.Height(x+d.x+.5f,z+d.y+.5f);
                if(ramp||!gone&&World.Slope(x+d.x,z+d.y)!=Vector2Int.zero)continue;
                if(n>h+.6f)foot[i]=.5f;
                if(n<h-.6f)brink[i]=.5f;
            }
            int bx=x>>2,bz=z>>2;
            float big=Mathf.PerlinNoise(bx*.33f+Theme*9.1f,bz*.33f+4.7f),r=(Hash(bx,bz,Theme+3)&1023)/1023f;
            int kind=big>.62f?3:big<.34f?1:r<.14f?2:r<.27f?1:r>.86f?3:0;
            if(ore[i])kind=2;
            kinds[i]=(byte)(ramp?7:h<.6f?4:kind);
        }
        Spread(foot);Spread(gate);Spread(brink);
        var px=new Color32[65536];
        for(int i=0;i<65536;i++)
        {
            // A machinery walkway frames each deck, except where slabs reach the lip.
            if(kinds[i]<4&&kinds[i]!=2&&brink[i]<1&&kinds[i]!=3)kinds[i]=1;
            px[i]=new Color32((byte)(Mathf.Clamp01(foot[i]/6)*255),(byte)(Mathf.Clamp01(gate[i]/8)*255),(byte)(Mathf.Clamp01(brink[i]/6)*255),(byte)(Wall(i&255,i>>8)?255:0));
        }
        if(!fields)fields=new Texture2D(256,256,TextureFormat.RGBA32,false,true){wrapMode=TextureWrapMode.Clamp,name="Ground fields",hideFlags=HideFlags.DontSave};
        fields.SetPixels32(px);fields.Apply(false);
        Shader.SetGlobalTexture("_HuntMask",fields);
        // Old paving lies broken around the shop. On the joined map worn arrows on the outer lanes point to it.
        int plan=World.Arena-1;bool joined=World.Arena==6;
        var shop=plan>=0&&plan!=4?Duel.centers[joined?5:plan]:default;
        Shader.SetGlobalVector("_HuntShop",new Vector4(shop.x,shop.y,shop.x>0?8.5f:0,0));
        for(int k=0;k<4;k++)signs[k]=joined?joinedSigns[k]:Vector4.zero;
        Shader.SetGlobalVectorArray("_HuntSigns",signs);
        Occupy(null,Vector2.zero);
    }
    /// <summary>Marks cells covered by structures: grass folds away and contact shade appears.</summary>
    public static void Occupy(System.Collections.Generic.Dictionary<int,Duel.Unit> buildings,Vector2 home)
    {
        System.Array.Clear(occupied,0,occupied.Length);
        if(buildings!=null)
        {
            foreach(var pair in buildings){
                int size=Duel.Width(pair.Value.plan),start=Duel.Corner(pair.Key,size);
                for(int y=0;y<size;y++)for(int x=0;x<size;x++)occupied[start+x+256*y].r=255;
            }
            for(int z=-2;z<2;z++)for(int x=-2;x<2;x++)occupied[Mathf.RoundToInt(home.x)+x+256*(Mathf.RoundToInt(home.y)+z)].r=255;
        }
        if(!blocks)blocks=new Texture2D(256,256,TextureFormat.RGBA32,false,true){wrapMode=TextureWrapMode.Clamp,name="Structures",hideFlags=HideFlags.DontSave};
        blocks.SetPixels32(occupied);blocks.Apply(false);
        Shader.SetGlobalTexture("_HuntBlocks",blocks);
    }

    public static void Set(int theme,Transform parent,bool joined=false)
    {
        Theme=Mathf.Clamp(theme,0,Looks.Length-1);
        var k=Now=Looks[Theme];
        Shader.SetGlobalTexture("_HuntNoise",Resources.Load<Texture2D>("HuntNoise"));
        Survey();
        void G(string n,Vector4 v)=>Shader.SetGlobalVector(n,v);
        G("_HPaint",k.paint);G("_HGlow1",k.glow1);G("_HGlow2",k.glow2);G("_HDeckA",k.deckA);G("_HDeckB",k.deckB);
        G("_HMoss",new Vector4(k.moss.r,k.moss.g,k.moss.b,k.overgrowth));G("_HSoil",k.soil);G("_HRock",k.rock);G("_HGround",k.ground);
        Vector4 K(Color c,float metal)=>new(c.r,c.g,c.b,metal);
        Shader.SetGlobalVectorArray("_HKit",new[]{K(Steel(k.hull),.75f),K(Steel(k.panel),.45f),K(new Color(.018f,.02f,.024f),.3f),K(Steel(k.paint),.2f),K(Steel(k.trim),.85f),K(Steel(k.pipe),.8f),
            K(new Color(.02f,.02f,.022f),0),K(Color.black,0),K(Color.black,0),K(Steel(k.paint),.1f),K(k.rock,0),Vector4.zero,Vector4.zero,Vector4.zero,Vector4.zero,Vector4.zero});
        G("_HFogColor",k.veil);G("_HFogEdge",Color.Lerp(k.air,Color.white,.15f));G("_HHaze",new Vector4(k.haze.r*.35f,k.haze.g*.35f,k.haze.b*.35f,k.density));
        var b=World.Bounds;G("_HSector",new Vector4(b.xMin,b.yMin,b.xMax,b.yMax));
        var flat=Flats[Theme];
        G("_HBlocked",C(flat[0]));G("_HLow",C(flat[1]));G("_HHigh",C(flat[2]));G("_HRamp",C(flat[3]));G("_HLine",C(flat[4]));G("_HEarth",C(flat[5]));G("_HStyle",Styles[Theme]);
        // Three ground palettes side by side. Only the joined arena uses different ones.
        var zones=new Vector4[21];
        for(int z=0;z<3;z++){int t=joined?z:Theme;for(int i=0;i<6;i++)zones[7*z+i]=C(Flats[t][i]);zones[7*z+6]=Styles[t];}
        // The far haze outside follows the neighbouring palette too.
        var hazes=new Vector4[3];for(int z=0;z<3;z++)hazes[z]=Looks[joined?z:Theme].haze*.35f;
        Shader.SetGlobalVectorArray("_HHazes",hazes);
        Shader.SetGlobalVectorArray("_HZones",zones);G("_HSeams",new Vector4(84,164,5,0));
        Lights(k,parent);Sky(k);
        snap=true;
        if(Application.isPlaying)
        {
            var pump=new GameObject("Atmosphere");pump.transform.SetParent(parent,false);pump.AddComponent<Atmosphere>();
        }
    }
    static void Lights(Look k,Transform parent)
    {
        if(!sun)foreach(var l in Object.FindObjectsByType<Light>(FindObjectsInactive.Exclude))if(l.type==LightType.Directional){sun=l;break;}
        if(sun)
        {
            if(Application.isPlaying)
            {
                sun.useColorTemperature=false;
                sun.transform.rotation=Quaternion.Euler(k.sun.x,k.sun.y,0);
                sun.color=Plain(k.sunColor).gamma;sun.intensity=Calm?Mathf.Min(k.sunPower,2.5f):k.sunPower;sun.shadows=LightShadows.Soft;sun.shadowStrength=Calm?.5f:.94f; // cast shade must not pass for blocked ground
            }
        }
        // Shadowless rim from the far side separates silhouettes from the deck.
        rim=new GameObject("Rim light").AddComponent<Light>();
        rim.transform.SetParent(parent,false);
        rim.type=LightType.Directional;rim.shadows=LightShadows.None;
        rim.transform.rotation=Quaternion.Euler(24,k.sun.y+168,0);
        rim.color=Plain(k.rim).gamma;rim.intensity=k.rimPower;
        if(!Application.isPlaying)return;
        RenderSettings.fog=false;
        RenderSettings.sun=sun;
        Ambient(k);
        RenderSettings.ambientSkyColor=k.sky.gamma;RenderSettings.ambientEquatorColor=k.horizon.gamma;RenderSettings.ambientGroundColor=k.floor.gamma;
        if(!volume)volume=Object.FindAnyObjectByType<Volume>();
        var profile=Resources.Load<VolumeProfile>("Volumes/"+k.name);
        if(volume&&profile)volume.sharedProfile=Calm?Crisp(profile):profile;
        var cam=Camera.main;
        if(!cam)return;
        cam.clearFlags=CameraClearFlags.Skybox;cam.allowHDR=true;cam.nearClipPlane=1;cam.farClipPlane=400;
        var data=cam.GetUniversalAdditionalCameraData();
        data.renderPostProcessing=true;data.dithering=true;
        data.antialiasing=AntialiasingMode.SubpixelMorphologicalAntiAliasing;data.antialiasingQuality=AntialiasingQuality.High;
    }
    // A quieter copy of the arena's grading, made at runtime so the asset keeps its own values.
    static readonly System.Collections.Generic.Dictionary<string,VolumeProfile> crisp=new();
    static VolumeProfile Crisp(VolumeProfile from)
    {
        if(crisp.TryGetValue(from.name,out var own)&&own)return own;
        own=ScriptableObject.CreateInstance<VolumeProfile>();own.name=from.name+" crisp";own.hideFlags=HideFlags.DontSave;
        foreach(var part in from.components)
        {
            var c=Object.Instantiate(part);c.hideFlags=HideFlags.DontSave;own.components.Add(c);
            if(c is Bloom b){b.intensity.value=.22f;b.scatter.value=.45f;b.threshold.value=1.35f;}
            else if(c is Vignette v)v.intensity.value=.06f;
            else if(c is FilmGrain g)g.intensity.value=0;
            else if(c is ColorAdjustments a){a.contrast.value=8;a.colorFilter.value=Plain(a.colorFilter.value);a.saturation.value=Mathf.Min(a.saturation.value,0);a.hueShift.value=0;}
            else if(c is WhiteBalance w){w.temperature.value*=.25f;w.tint.value*=.25f;}
            else if(c is SplitToning||c is LiftGammaGain||c is ShadowsMidtonesHighlights||c is ColorCurves||c is ChannelMixer)c.active=false;
        }
        return crisp[from.name]=own;
    }
    // The probe that every URP Lit material reads, written directly so units and ground share one fill light.
    // Calm arenas are lit almost white, so the ground keeps its own quiet colour and every unit reads the same.
    static Color Plain(Color c)
    {
        if(!Calm)return c;
        float l=c.r*.3f+c.g*.59f+c.b*.11f;return Color.Lerp(new Color(l,l,l,c.a),c,.22f);
    }
    static void Ambient(Look k)
    {
        const float fill=1.35f;
        var unit=new SphericalHarmonicsL2();var probe=new SphericalHarmonicsL2();
        var dirs=new[]{Vector3.up,Vector3.down,Vector3.left,Vector3.right,Vector3.forward,Vector3.back};
        foreach(var d in dirs)unit.AddDirectionalLight(d,Color.white,1);
        var at=new[]{Vector3.up};var got=new Color[1];unit.Evaluate(at,got);
        float scale=fill/Mathf.Max(.01f,got[0].r);
        for(int i=0;i<dirs.Length;i++)probe.AddDirectionalLight(dirs[i],Plain(i==0?k.sky:i==1?k.floor:k.horizon),scale);
        RenderSettings.ambientMode=AmbientMode.Custom;RenderSettings.ambientProbe=probe;
    }
    static void Sky(Look k)
    {
        if(!sky)sky=new Material(Resources.Load<Shader>("HuntSky")){name="Orbit"};
        sky.SetVector("_SkyLand",k.land);sky.SetVector("_SkyLand2",k.land2);sky.SetVector("_SkySea",k.sea);sky.SetVector("_SkyCloud",k.cloud);
        sky.SetVector("_SkyAir",k.air);sky.SetVector("_SkyFire",k.fire);sky.SetVector("_SkyNebula",k.nebula);sky.SetVector("_SkyShape",k.shape);
        Vector3 to=Quaternion.Euler(k.sun.x,k.sun.y,0)*Vector3.back;
        sky.SetVector("_SkySun",to);
        if(!Application.isPlaying)return;
        RenderSettings.skybox=sky;
        // Reflections: a small light studio in the arena's colours, already blurred per mip.
        const int size=64;
        if(!studio)studio=new Cubemap(size,TextureFormat.RGBAHalf,true){name="Studio",hideFlags=HideFlags.DontSave};
        Vector3 back=Quaternion.Euler(24,k.sun.y+168,0)*Vector3.back;
        for(int mip=0;mip<studio.mipmapCount;mip++)
        {
            int n=Mathf.Max(1,size>>mip);float blur=mip/6f;
            float tight=Mathf.Lerp(60,1.5f,Mathf.Sqrt(blur)),power=Mathf.Lerp(7,.9f,Mathf.Sqrt(blur));
            var px=new Color[n*n];
            for(int f=0;f<6;f++)
            {
                for(int y=0;y<n;y++)for(int x=0;x<n;x++)
                {
                    float u=(x+.5f)/n*2-1,v=1-(y+.5f)/n*2;
                    Vector3 d=(f switch{0=>new Vector3(1,v,-u),1=>new Vector3(-1,v,u),2=>new Vector3(u,1,-v),3=>new Vector3(u,-1,v),4=>new Vector3(u,v,1),_=>new Vector3(-u,v,-1)}).normalized;
                    float up=Mathf.SmoothStep(0,1,(d.y/(1+blur)+.12f)*1.4f),low=Mathf.SmoothStep(0,1,-d.y*1.6f/(1+blur));
                    Color c=Color.Lerp(k.horizon*1.5f,k.sky*1.55f,up);c=Color.Lerp(c,k.floor*1.1f,low);
                    // Overhead strip lights give plating its long highlights.
                    float strip=Mathf.Exp(-Mathf.Pow(Mathf.Repeat(d.x*2.2f+d.z*.7f+8,1)-.5f,2)*Mathf.Lerp(70,4,blur))*Mathf.Clamp01(d.y*2-.5f)*(1-blur*.6f);
                    c+=k.sky*strip*1.5f;
                    c+=k.sunColor*(Mathf.Exp((Vector3.Dot(d,to)-1)*tight)*power*.45f);
                    c+=k.rim*(Mathf.Exp((Vector3.Dot(d,back)-1)*tight*.6f)*power*.4f);
                    c.a=1;px[y*n+x]=c;
                }
                studio.SetPixels(px,(CubemapFace)f,mip);
            }
        }
        studio.Apply(false);
        RenderSettings.defaultReflectionMode=DefaultReflectionMode.Custom;
        RenderSettings.customReflectionTexture=studio;
        RenderSettings.reflectionIntensity=1;
    }
    /// <summary>Once per frame: eases the vision grid towards its target.</summary>
    internal static void Flow()
    {
        if(SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null)return;
        if(!ease)ease=new Material(Resources.Load<Shader>("HuntFog")){name="Fog ease"};
        if(!veil)
        {
            veil=Field();veilNext=Field();
        }
        ease.SetFloat("_Ease",snap?1:1-Mathf.Exp(-Time.unscaledDeltaTime*8));
        // Sight arrives quickly and leaves slowly; slower still where a lookout has just been lost.
        dusk=Mathf.Max(0,dusk-Time.unscaledDeltaTime);
        ease.SetFloat("_Fall",snap?1:1-Mathf.Exp(-Time.unscaledDeltaTime*(dusk>0?1.5f:4.5f)));snap=false;
        Graphics.Blit(veil,veilNext,ease,1);
        (veil,veilNext)=(veilNext,veil);
        Shader.SetGlobalTexture("_HuntFog",veil);
    }
    static RenderTexture Field()=>new(512,512,0,RenderTextureFormat.RGHalf,RenderTextureReadWrite.Linear){filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp,name="Fog field",hideFlags=HideFlags.DontSave};
    public static void Snap()=>snap=true;
    static float dusk;
    /// <summary>A lookout died: the dark takes its time to close in.</summary>
    public static void Darken()=>dusk=2.6f;
}
/// <summary>Drives per-frame environment work after the view has updated.</summary>
[DefaultExecutionOrder(500)]
public sealed class Atmosphere:MonoBehaviour
{
    void LateUpdate()=>Stage.Flow();
}
