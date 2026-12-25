using UnityEngine;
using System.Collections.Generic;

public partial class Hunt {
    Texture2D fog;
    // Visibility per cell: 255 now, 55 remembered, 6 never seen. The fog pass eases and blurs it.
    Color32[] pixels=new Color32[65536];
    readonly byte[] veil=new byte[65536];
    // Structures never move, so the cells each one sees are computed once.
    readonly Dictionary<Duel.Unit,int[]> outlooks=new();
    readonly List<int> outlook=new();
    readonly Dictionary<Duel.Unit,GameObject> models=new();
    readonly List<GameObject> props=new();
    GameObject shop;
    ModelRig shopRig;
    float nextFog;
    bool scanning;
    void InitView(){
        fog=new Texture2D(256,256,TextureFormat.R8,false,true);
        fog.wrapMode=TextureWrapMode.Clamp;
        Shader.SetGlobalTexture("_HuntVision",fog);
    }
    void ResetView(){
        orders.Clear();
        ResetEffects();
        Survey();
        foreach(var p in props)Destroy(p);
        props.Clear();
        if(shop)Destroy(shop);
        Shader.SetGlobalVector("_DockOrigin",new Vector4(d.home.x,d.home.y,0,0));
        shop=HuntArt.Spawn("Shop",Pos(d.home));shopRig=shop.GetComponent<ModelRig>();
        // The title has its own stage, see MenuStage.
        shop.SetActive(playing);
        for(int i=0;i<4;i++){
            var p=d.home+new Vector2(i%2==0?2:-2,i<2?2:-2);
            props.Add(HuntArt.Spawn("Beacon",Pos(p)));
        }
        System.Array.Clear(pixels,0,pixels.Length);global::Stage.Snap();
        nextFog=-1;outlooks.Clear();
        ResetUnits();
        ApplyFinish();
    }
    int finish;bool large;
    readonly string[] styles={"Standard","Biomass","Cybros","Hologram","Sepia","Highlight","Mineral","Psionic","Redstone","Jade","Solarite","Void","Shadow","Snow"};
    readonly string[] colors={"ffffff","8ccc4c","ffd35e","3effff","c99463","fbff55","338aff","ac75ff","ff502d","22dfa8","ff9d21","652aac","30384a","eefaff"};
    void ApplyFinish(){
        if(!views.TryGetValue(me,out var v))return;
        ColorUtility.TryParseHtmlString("#"+colors[finish],out Color tint);
        v.rig.size=SizeOf(v.unit)*(large?1.3f:1);
        v.rig.Look(0,finish==0?Color.white:tint);
    }
    void Reveal(Vector2 p,float r,bool aerial=false){
        for(int z=Mathf.Max(0,(int)(p.y-r));z<=Mathf.Min(255,p.y+r);z++)
        for(int x=Mathf.Max(0,(int)(p.x-r));x<=Mathf.Min(255,p.x+r);x++){
            int i=x+256*z;
            if(pixels[i].r!=255&&(aerial?Vector2.Distance(p,Route.At(i))<=r:Duel.Sight(p,Route.At(i),r)))pixels[i]=new Color32(255,255,255,255);
        }
    }
    void Watch(Duel.Unit b){
        if(b.kind==6&&b.build>0){Reveal(b.p,7);return;}      // a tower sees far only once it stands
        if(!outlooks.TryGetValue(b,out var cells)){
            outlook.Clear();
            float r=d.Vision(b);bool aerial=b.kind==6;
            for(int z=Mathf.Max(0,(int)(b.p.y-r));z<=Mathf.Min(255,b.p.y+r);z++)
            for(int x=Mathf.Max(0,(int)(b.p.x-r));x<=Mathf.Min(255,b.p.x+r);x++){
                int i=x+256*z;
                if(aerial?Vector2.Distance(b.p,Route.At(i))<=r:Duel.Sight(b.p,Route.At(i),r))outlook.Add(i);
            }
            outlooks[b]=cells=outlook.ToArray();
        }
        foreach(int i in cells)pixels[i].r=255;
    }
    const byte ShopLight=95;
    float heading, tilt=53, distance;
    // Impact shake: squared trauma through smooth noise, scaled by the player's setting.
    static float shakeSetting=-1;
    float trauma;
    public static float ShakeSetting{
        get=>shakeSetting<0?shakeSetting=PlayerPrefs.GetFloat("Nightfall.Shake",.7f):shakeSetting;
        set{shakeSetting=Mathf.Clamp01(value);PlayerPrefs.SetFloat("Nightfall.Shake",shakeSetting);}
    }
    /// <summary>Kicks the camera, 0..1. Fades with distance from the view centre.</summary>
    public void Shake(float amount,Vector3 where){
        if(!playing||ShakeSetting<=0)return;
        float near=Mathf.Clamp01(1.25f-Vector2.Distance(new(where.x,where.z),cameraCenter)/22);
        amount*=near;
        trauma=Mathf.Clamp01(Mathf.Max(trauma,amount)+amount*.2f);
    }
    void ApplyShake(){
        if(trauma<=.001f)return;
        float k=trauma*trauma*ShakeSetting,t=Time.unscaledTime*21;
        float N(float row)=>Mathf.PerlinNoise(t,row)*2-1;
        var c=cam.transform;
        c.position+=(c.right*N(1.3f)+c.up*N(7.7f))*(k*.045f*distance);
        c.rotation*=Quaternion.Euler(0,0,N(13.1f)*k*1.6f);
        trauma=Mathf.Max(0,trauma-Time.unscaledDeltaTime*1.9f);
    }
    const float VistaHeading=268;
    Vector2 cameraCenter,lockOffset;
    float lockHeight;
    void SetLock(bool enabled){
        if(follow==enabled)return;
        follow=enabled;
        focus=cameraCenter;
        lockOffset=cameraCenter-Smooth(me);
        trackingMap=false;dragging=false;
    }
    int lastFogCount=-1;
    int lastStructure;
    float lastSight;
    Vector2 lastEye;
    bool wasReleased;
    Vector2 CameraAxes(Vector2 input){
        var v=Quaternion.Euler(0,heading,0)*new Vector3(input.x,0,input.y);
        return new(v.x,v.z);
    }
    void Display(){
        cam.orthographic=false;
        if(!playing){
            focus=d.home;zoom=5.4f;
            StageTick();
        }else{
            if(follow)focus=Smooth(me);
            var mouse=UnityEngine.InputSystem.Mouse.current;
            var keyboard=UnityEngine.InputSystem.Keyboard.current;
            if(mouse!=null&&keyboard!=null&&keyboard.altKey.isPressed&&mouse.middleButton.isPressed){
                Vector2 drag=mouse.delta.ReadValue();
                heading+=drag.x*.25f;
                tilt=Mathf.Clamp(tilt-drag.y*.2f,32,78);
            }
            if(Keys.Down("reset")){heading=0;tilt=53;zoom=FarView;}
            focus.x=Mathf.Clamp(focus.x,Sector.xMin+.5f,Sector.xMax-.5f);
            focus.y=Mathf.Clamp(focus.y,Sector.yMin+.5f,Sector.yMax-.5f);
            float t=1-Mathf.Exp(-Time.unscaledDeltaTime*11);
            float delta=Mathf.Min(.05f,Time.unscaledDeltaTime);
            // Once the initial catch-up has settled the unit and the camera
            // use the same sub-tick location, including on ramps.
            if(follow){
                lockOffset*=Mathf.Exp(-delta*13);
                cameraCenter=focus+lockOffset;
            }else{
                float blend=1-Mathf.Exp(-delta*24);
                cameraCenter=trackingMap?focus:Vector2.Lerp(cameraCenter,focus,blend);
            }
            lockHeight=Mathf.Lerp(lockHeight,follow?Duel.H(focus):1.55f,1-Mathf.Exp(-delta*12));
            distance=Mathf.Lerp(distance,zoom,t);
            cam.fieldOfView=40;
            // Lower and more cinematic up close, more tactical from high up.
            float pitch=tilt+(distance<10?-11*Mathf.InverseLerp(10,4,distance):6*Mathf.InverseLerp(10,22,distance));
            cam.transform.rotation=Quaternion.Euler(Mathf.Clamp(pitch,28,80),heading,0);
            cam.transform.position=new Vector3(cameraCenter.x,lockHeight,cameraCenter.y)-cam.transform.forward*(distance*2.74f)-cam.transform.up*(distance*BarHigh*scale/Screen.height);
            DirectCamera();
            ApplyShake();
        }
        if(nextFog<0||playing&&Time.unscaledTime>=nextFog&&
           (scanning!=(d.scanTime>0||d.scan2Time>0)||d.workers.Count>0||d.forces.Count>0||lastEye!=me.p||lastFogCount!=d.buildings.Count||wasReleased!=d.active||lastSight!=d.rules.Sight||lastStructure!=d.structureVersion)){
            nextFog=Time.unscaledTime+.08f;
            scanning=d.scanTime>0||d.scan2Time>0;
            lastEye=me.p;lastFogCount=d.buildings.Count;wasReleased=d.active;
            lastSight=d.rules.Sight;lastStructure=d.structureVersion;
            for(int i=0;i<pixels.Length;i++)pixels[i].r=(byte)(!playing||Revealed?255:pixels[i].r>8?55:6);
            if(playing){
                if(red){
                    Reveal(d.hunter.p,d.active?d.rules.Sight:5);
                    if(d.scanTime>0)Reveal(d.sweep,d.rules.ScanRadius,true);
                    if(d.scan2Time>0)Reveal(d.sweep2,d.Sweep2Radius,true);
                }else{
                    if(d.runner.hp>0)Reveal(d.runner.p,11);
                    foreach(var w in d.workers)if(w.carrier==null)Reveal(w.p,4);
                    foreach(var f in d.forces)Reveal(f.p,Duel.SightOf(f));
                    foreach(var b in d.buildings.Values)Watch(b);
                }
            }
            // The shop is public knowledge: the ground round it is never quite dark.
            if(playing)for(int z=-6;z<=6;z++)for(int x=-6;x<=6;x++)
            {
                int i=Route.Cell(d.home+new Vector2(x,z));
                if(x*x+z*z<38&&pixels[i].r<ShopLight)pixels[i].r=ShopLight;
            }
            for(int i=0;i<veil.Length;i++)veil[i]=pixels[i].r;
            fog.SetPixelData(veil,0);fog.Apply(false);
            if(playing)Scan();
            foreach(var o in props){
                var p=o.transform.position;
                o.SetActive(pixels[Route.Cell(new(p.x,p.z))].r>=ShopLight);
            }
            shop.SetActive(true);
        }
        SyncUnits();
        if(shop.activeSelf){shopRig.Loop(Clip.Idle);shopRig.Tick(Time.deltaTime);}
        Effects();
    }
}
