using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Random=UnityEngine.Random;

// The living backdrop of the title screen: a broken gate over a night foundry, with the two rivals on its deck.
// It stands far below the battlefield, where the match's own fog has no say, and gives back every setting it borrows.
public partial class Hunt {
    static readonly Vector3 stageOrigin=new(0,-1000,0);
    const int StageLayer=28,StageFloor=29;
    const float StageAirHeight=1/26f;
    /// <summary>True while the first-launch camera move runs. Set it to false to skip the rest.</summary>
    public bool StageIntro{get=>stageIntro>=0;set{if(!value&&stageIntro>=0&&stageIntro<IntroTime-.45f)stageIntro=IntroTime-.45f;}}
    const float IntroTime=3.4f,LaunchTime=2.1f;

    struct StagePose{
        public Vector3 at;public float yaw,pitch,fov,focus;
        public StagePose(float x,float y,float z,float yaw,float pitch,float fov,float focus){at=new(x,y,z);this.yaw=yaw;this.pitch=pitch;this.fov=fov;this.focus=focus;}
        public static StagePose Mix(in StagePose a,in StagePose b,float k)=>new(){at=Vector3.LerpUnclamped(a.at,b.at,k),yaw=Mathf.LerpUnclamped(a.yaw,b.yaw,k),pitch=Mathf.LerpUnclamped(a.pitch,b.pitch,k),fov=Mathf.LerpUnclamped(a.fov,b.fov,k),focus=Mathf.LerpUnclamped(a.focus,b.focus,k)};
    }
    // Pitch counts upwards. The first of each pair serves the Zealot, the second the Probe.
    static StagePose Framing(string shot,bool hunter)=>shot switch{
        "play"=>new(0,1.12f,-11.2f,0,1.5f,30,hunter?6.6f:4.6f),
        "host"=>hunter?new(-4.6f,1.15f,-10.6f,5.5f,3.6f,31,7.3f):new(-3.75f,1.0f,-10.4f,5.0f,3.6f,30,4.2f),
        "join"=>hunter?new(-4.0f,.50f,-8.3f,8,7.4f,33,5.0f):new(-3.18f,.36f,-8.8f,6,7.4f,31,2.6f),
        "options"=>hunter?new(-2.6f,1.45f,-9.0f,-14.5f,3.8f,32,5.3f):new(-2.62f,1.05f,-9.3f,-14.5f,4.0f,30,3.0f),
        "help"=>hunter?new(-4.4f,2.2f,-5.6f,-3,-1.0f,31,9):new(-2.86f,1.45f,-8.9f,-3,-2.0f,31,2.7f),
        "hangar"=>hunter?new(-3.15f,1.34f,-9.7f,-4.2f,-.7f,33,5.6f):new(-2.98f,1.05f,-11.2f,-4.4f,-3.3f,30,4.9f),
        "career"=>hunter?new(-2.9f,1.35f,-9.6f,-13.5f,2.6f,31,6):new(-2.9f,1.05f,-9.9f,-13.5f,1.0f,30,3.6f),
        "quit"=>hunter?new(-3.4f,2.4f,-12.8f,-6.6f,3.0f,33,9.2f):new(-3.24f,2.0f,-12.6f,-7,2.6f,31,6.3f),
        _=>hunter?new(-3.05f,1.12f,-11.1f,-7.0f,1.5f,30,7.6f):new(-3.0f,1.66f,-9.8f,-6.4f,-2.3f,29,3.9f)
    };
    // Marks on the deck: position, facing.
    static readonly Vector4 zealotFront=new(-2.07f,0,-3.65f,-153),zealotBack=new(-2.0f,0,-3.0f,194);
    static readonly Vector4 probeFront=new(-2.42f,.24f,-6.35f,-146),probeBack=new(-4.5f,.83f,2.4f,118);
    static readonly Vector4 truckFront=new(.35f,0,-1.5f,-158),truckBack=new(-6.65f,0,14.8f,146);

    // Side by side while a side is chosen: the Probe left, the Zealot right, the gate between them.
    static readonly Vector4 zealotPair=new(1.72f,.22f,-4.5f,194),probePair=new(-1.22f,.78f,-6.3f,160);

    bool stageOn,stageHunter=true,stageSeen,launching;
    string stageShot="home";
    GameObject stage;
    Material stageSky,stageKit,stageGate,stageCards,stageDust,stageHalos,stageShafts,stageBurst,stageImpact;
    Light moonLight,emberLight,tealLight,faceLight,probeLight,headLight,burstLight,stormLight;
    ModelRig zealotRig,probeRig,truckRig;
    Transform shipAt,rockA,rockB;
    readonly Transform[] chunks=new Transform[5];
    readonly Vector3[] chunkHome=new Vector3[5];
    Camera mirror;RenderTexture mirrorImage;
    Volume stageVolume;ColorAdjustments stageGrade;DepthOfField stageFocus;ChromaticAberration stageFringe;Vignette stageEdge;
    Cubemap stageStudio;
    StagePose poseFrom,poseTo,poseNow;
    float cast,poseTime=9,poseLength=1.7f,stageIntro=-1,launchTime,charge,flash,stormTime=5,stormSide,stormPower,sideTime=9,stageClock,flourish=6;
    bool landing,landed,stagePair;float impact=9,quake,pairTime=9,pairMix;Vector4 pairZealot,pairProbe;
    Light zealotKey,probeKey,showKey;float showMix;
    Vector2 glance;
    Action launched;

    // ---- borrowed settings
    struct Borrowed{
        public Material sky;public Light sun;public AmbientMode mode;public SphericalHarmonicsL2 probe;public DefaultReflectionMode reflection;public Texture studio;public float power;
        public bool fog;
    }
    Borrowed lent;float lentNear,lentFar,lentFov;int lentMask;bool camLent;
    readonly List<Light> lentLights=new();
    readonly List<Volume> lentVolumes=new();
    void StageBorrow(){
        lent=new Borrowed{sky=RenderSettings.skybox,sun=RenderSettings.sun,mode=RenderSettings.ambientMode,probe=RenderSettings.ambientProbe,reflection=RenderSettings.defaultReflectionMode,studio=RenderSettings.customReflectionTexture,power=RenderSettings.reflectionIntensity,fog=RenderSettings.fog};
        if(!camLent){lentNear=cam.nearClipPlane;lentFar=cam.farClipPlane;lentFov=cam.fieldOfView;lentMask=cam.cullingMask;camLent=true;}
        // The arena's sun and rim would light the whole world, this stage included.
        foreach(var l in FindObjectsByType<Light>(FindObjectsInactive.Exclude))if(l.type==LightType.Directional&&l.enabled&&!l.transform.IsChildOf(stage.transform)){l.enabled=false;lentLights.Add(l);}
        foreach(var v in FindObjectsByType<Volume>(FindObjectsInactive.Exclude))if(v.enabled&&v!=stageVolume){v.enabled=false;lentVolumes.Add(v);}
        RenderSettings.skybox=stageSky;RenderSettings.sun=moonLight;RenderSettings.fog=false;
        StageFill();
        RenderSettings.defaultReflectionMode=DefaultReflectionMode.Custom;RenderSettings.customReflectionTexture=stageStudio;RenderSettings.reflectionIntensity=1;
        cam.nearClipPlane=.12f;cam.farClipPlane=1100;cam.cullingMask=1<<StageLayer|1<<StageFloor;
        cam.clearFlags=CameraClearFlags.Skybox;
    }
    void StageReturn(){
        // An arena set up in the meantime has already written its own light, so only what is still ours goes back.
        if(RenderSettings.skybox==stageSky){
            RenderSettings.skybox=lent.sky;RenderSettings.sun=lent.sun;RenderSettings.ambientMode=lent.mode;RenderSettings.ambientProbe=lent.probe;RenderSettings.fog=lent.fog;
            RenderSettings.defaultReflectionMode=lent.reflection;RenderSettings.customReflectionTexture=lent.studio;RenderSettings.reflectionIntensity=lent.power;
        }
        foreach(var l in lentLights)if(l)l.enabled=true;
        foreach(var v in lentVolumes)if(v)v.enabled=true;
        lentLights.Clear();lentVolumes.Clear();
        if(camLent&&cam){cam.nearClipPlane=lentNear;cam.farClipPlane=lentFar;cam.fieldOfView=lentFov;cam.cullingMask=lentMask;camLent=false;}
    }

    // ---- interface
    /// <summary>Shows or hides the title backdrop. It is built on first use and only sleeps when hidden.</summary>
    void StageShow(bool on){
        if(on==stageOn)return;
        if(on){
            if(!stage)StageBuild();
            stage.SetActive(true);stageOn=true;launching=false;launched=null;charge=flash=0;
            StageMirror(true);StageBorrow();
            StagePlace();
            poseTo=poseNow=Framing(stageShot,stageHunter);poseTime=9;
            if(!stageSeen){stageSeen=true;stageIntro=0;}
        }else{
            stageOn=stagePair=false;stageIntro=-1;StageReturn();StageMirror(false);
            stage.SetActive(false);
        }
    }
    /// <summary>Glides to the view that belongs to a menu page.</summary>
    void StageShot(string shot){
        if(shot==stageShot)return;
        stageShot=shot;StageGlide(1.75f);
    }
    /// <summary>Brings one of the rivals to the front.</summary>
    void StageSide(bool hunter){
        if(hunter==stageHunter)return;
        stageHunter=hunter;stageSpin=stageSpinGoal=0;
        if(!stageOn)return;
        if(stagePair||pairTime<PairTime){
            StageGlide(1.1f);if(!stagePair){PairFrom();return;}
            // A move that still runs is not started over: that would throw the arms back in one frame.
            var rig=hunter?zealotRig:probeRig;var move=hunter?Clip.Show:Clip.Cast;
            if(rig.Shot!=move)rig.Fire(move);
            flourish=9;return;
        }
        // Quick changes of mind: everybody sets off from where he is right now.
        probeFrom=StageMark(probeRig);truckFrom=StageMark(truckRig);phaseFrom=phaseNow;
        var stood=StageMark(zealotRig);atBack=Mathf.Abs(stood.z-zealotBack.z)<.1f;
        zealotFrom=atBack?zealotBack:zealotFront;zealotFrom.y=stood.y;
        stays=hunter&&!atBack&&stood.y<20;
        sideTime=0;flourish=9;StageGlide(1.9f);
        landing=landed=stays;impact=9;quake=0;
        if(probeRig.Shot!=Clip.Cast)probeRig.Fire(Clip.Cast);
    }
    Vector4 zealotFrom,probeFrom,truckFrom;
    float phaseFrom,phaseNow;
    bool atBack,stays;
    Vector4 StageMark(ModelRig rig){Vector4 v=rig.transform.position-stageOrigin;v.w=rig.transform.eulerAngles.y;return v;}
    /// <summary>Sets both rivals side by side, or sends them back to their places on the title.</summary>
    void StagePair(bool on){
        if(on==stagePair)return;
        stagePair=on;if(stageOn)PairFrom();
    }
    // They set off from where they stand now.
    void PairFrom(){
        pairZealot=StageMark(zealotRig);if(pairZealot.y>5)pairZealot=zealotFront;pairProbe=StageMark(probeRig);
        pairTime=0;sideTime=9;landing=landed=false;impact=9;quake=0;
    }
    const float PairTime=2;
    void StagePairing(){
        float mine=Smoother(cast);
        var zealot=stagePair?zealotPair+new Vector4(0,0,-.45f*(1-mine),0):stageHunter?zealotFront:zealotBack;
        var probe=stagePair?probePair+new Vector4(0,0,-.40f*mine,0):stageHunter?probeBack:probeFront;
        bool there=pairTime>PhaseOut+.2f;
        Set(zealotRig,there?zealot:pairZealot);
        if(there&&!landing){landing=true;Sound.Play("blink",.35f);}
        StagePhase(there?1-Smoother((pairTime-PhaseOut-.2f)/PhaseIn):Smoother(pairTime/PhaseOut));
        float fly=Smoother(pairTime/1.7f),bow=Mathf.Sin(fly*Mathf.PI);var at=Travel(pairProbe,probe,fly);at.y+=bow*.4f;
        Set(probeRig,at);probeRig.lean=Quaternion.Euler(bow*16,0,bow*(stagePair?-12:12));
        Set(truckRig,stagePair||stageHunter?truckBack:truckFront);
    }
    /// <summary>The gate wakes and the camera dives through it. Calls back when the picture has gone dark.</summary>
    void StageLaunch(Action done){
        if(launching)return;
        if(!stageOn){done?.Invoke();return;}
        stageIntro=-1;launching=true;launchTime=0;launched=done;poseFrom=poseNow;
        zealotRig.Fire(Clip.Show);probeRig.Fire(Clip.Cast);
    }
    void StageGlide(float time){poseFrom=poseNow;poseTo=Framing(stageShot,stageHunter);poseTime=0;poseLength=time;}

    // ---- every frame
    static float Smoother(float t){t=Mathf.Clamp01(t);return t*t*t*(t*(t*6-15)+10);}
    static float Wave(float t,float seed)=>Mathf.Sin(t+seed)*.6f+Mathf.Sin(t*1.73f+seed*2.1f)*.4f;
    void StageTick(){
        if(!stageOn)return;
        // A new arena behind the title (an invitation, a finished match) rewrites the light: take it back.
        if(RenderSettings.skybox!=stageSky||!cam.clearFlags.Equals(CameraClearFlags.Skybox))StageBorrow();
        float dt=Mathf.Min(.05f,Time.unscaledDeltaTime);stageClock+=dt;float t=stageClock;
        StageActors(dt,t);StageScenery(dt,t);StageWeather(dt,t);
        // camera
        poseTime+=dt;
        var pose=poseTime<poseLength?StagePose.Mix(poseFrom,poseTo,Smoother(poseTime/poseLength)):poseTo;
        float exposure=0,fringe=0,sway=1;
        if(stageIntro>=0){
            stageIntro+=dt;
            float k=Mathf.Clamp01(stageIntro/IntroTime);
            var close=stageHunter?new StagePose(-3.3f,1.62f,-5.0f,14,-1.5f,27,1.9f):new StagePose(-3.1f,.62f,-7.8f,14,2,27,1.6f);
            pose=StagePose.Mix(close,pose,Smoother(k*1.12f-.12f));
            exposure=-9*Mathf.Pow(1-Mathf.Clamp01(k*1.7f),2);
            if(stageIntro>=IntroTime)stageIntro=-1;
        }
        if(launching){
            launchTime+=dt;float k=Mathf.Clamp01(launchTime/LaunchTime);
            charge=Mathf.Pow(Mathf.Clamp01(k/.55f),1.6f)+Mathf.Pow(k,5)*.45f;
            float go=Mathf.Pow(Mathf.Clamp01((k-.10f)/.90f),2.7f),back=Mathf.Sin(Mathf.Clamp01(k/.34f)*Mathf.PI)*.35f;
            Vector3 a=poseFrom.at,b=new(-1.2f,3.4f,18),c=new(0,9,80),d2=new(0,20,157);float u=1-go;
            pose=poseFrom;pose.at=u*u*u*a+3*u*u*go*b+3*u*go*go*c+go*go*go*d2;pose.at.z-=back;
            float turn=Smoother(k*1.5f);pose.yaw=Mathf.Lerp(poseFrom.yaw,0,turn);pose.pitch=Mathf.Lerp(poseFrom.pitch,7.5f*(1-go),turn);
            pose.fov=Mathf.Lerp(poseFrom.fov,74,Mathf.Pow(go,.8f));pose.focus=Mathf.Lerp(poseFrom.focus,120,turn);
            fringe=go*.16f;sway=1-go;exposure=-10*Mathf.Pow(Mathf.InverseLerp(.74f,1,k),2);
            pose.yaw+=Wave(t*37,1)*.35f*go;pose.pitch+=Wave(t*41,5)*.35f*go;
            if(launchTime>=LaunchTime&&launched!=null){var call=launched;launched=null;call();if(!stageOn)return;}
        }else charge=Mathf.MoveTowards(charge,.08f+.04f*Mathf.Sin(t*.37f),dt*.5f);
        poseNow=pose;
        if(quake>0){float q=quake*quake;pose.pitch+=Mathf.Sin(t*71)*q*.55f;pose.yaw+=Mathf.Sin(t*53+1)*q*.35f;pose.at.y-=Mathf.Sin(t*47)*q*.045f;}
        var mouse=UnityEngine.InputSystem.Mouse.current;Vector2 aim=default;
        if(mouse!=null&&Application.isFocused){aim=mouse.position.ReadValue();aim=new(Mathf.Clamp(aim.x/Screen.width*2-1,-1,1),Mathf.Clamp(aim.y/Screen.height*2-1,-1,1));}
        glance=Vector2.Lerp(glance,aim,1-Mathf.Exp(-dt*2.6f));
        float aspect=Mathf.Max(.8f,cam.aspect),drift=.16f*sway;
        var turnBy=Quaternion.Euler(-pose.pitch,pose.yaw,0);
        Vector3 shift=turnBy*new Vector3(Wave(t*.21f,0)*drift+glance.x*.20f*sway,Wave(t*.17f,3)*drift*.45f+glance.y*.08f*sway,0);
        var eye=pose.at+shift;eye.y=Mathf.Max(.22f,eye.y);
        // Parallax turns the camera back towards its subject, so the cast stays put while the depths slide.
        float yaw=pose.yaw-(shift.x/Mathf.Max(3,pose.focus))*30*sway,pitch=pose.pitch-(shift.y/Mathf.Max(3,pose.focus))*30*sway;
        cam.transform.SetPositionAndRotation(stageOrigin+eye,Quaternion.Euler(-pitch,yaw,0));
        // Narrow windows open the lens, so the picture keeps its width.
        cam.fieldOfView=aspect<1.777f?2*Mathf.Atan(Mathf.Tan(pose.fov*.5f*Mathf.Deg2Rad)*1.777f/aspect)*Mathf.Rad2Deg:pose.fov;
        stageGrade.postExposure.value=exposure+stormPower*.10f;
        stageFringe.intensity.value=.05f+fringe;stageEdge.intensity.value=.36f*(1-Mathf.Clamp01(exposure));
        stageFocus.active=quality>0&&!launching;stageFocus.focusDistance.value=Mathf.Max(.8f,pose.focus);
        Shader.SetGlobalVector("_MFog",new Vector4(.0052f,1,t,0));
        Shader.SetGlobalVector("_MGate",new Vector4(stageOrigin.x,stageOrigin.y+22,stageOrigin.z+150,charge));
        Shader.SetGlobalVector("_MLight",new Vector4(1,.92f+.08f*Wave(t*.9f,2),stormSide<0?stormPower:stormPower*.12f,stormSide<0?stormPower*.12f:stormPower));
        if(mirror){
            // The same eye below the floor. The floor shader looks its own points up in this picture.
            var m=mirror.transform;m.SetPositionAndRotation(new Vector3(stageOrigin.x+eye.x,stageOrigin.y-eye.y,stageOrigin.z+eye.z),Quaternion.Euler(pitch,yaw,0));
            mirror.fieldOfView=cam.fieldOfView;mirror.aspect=cam.aspect;
            Shader.SetGlobalMatrix("_MMirrorVP",mirror.projectionMatrix*mirror.worldToCameraMatrix);
        }
    }
    void StagePlace(){
        sideTime=9;cast=stageHunter?0:1;phaseFrom=0;StagePhase(0);
        pairTime=9;pairMix=stagePair?1:0;
        Set(zealotRig,stageHunter?zealotFront:zealotBack);Set(probeRig,stageHunter?probeBack:probeFront);Set(truckRig,stageHunter?truckBack:truckFront);
        zealotRig.Revive();probeRig.Revive();
    }
    static void Set(ModelRig rig,Vector4 mark)=>rig.transform.SetPositionAndRotation(stageOrigin+(Vector3)mark,Quaternion.Euler(0,mark.w,0));
    static Vector4 Travel(in Vector4 a,in Vector4 b,float k)=>new(Mathf.Lerp(a.x,b.x,k),Mathf.Lerp(a.y,b.y,k),Mathf.Lerp(a.z,b.z,k),Mathf.LerpAngle(a.w,b.w,k));
    void StageActors(float dt,float t){
        sideTime+=dt;pairTime+=dt;
        if(stagePair||pairTime<PairTime)StagePairing();
        else if(sideTime<4){
            // The Zealot crashes down on his mark or teleports back, the Probe swoops and the truck rolls up.
            StageLeap();
            float fly=Smoother(sideTime/1.7f),roll=Smoother((sideTime-.1f)/2.6f);
            var from=probeFrom;var to=stageHunter?probeBack:probeFront;
            float whole=Mathf.Clamp01(Vector3.Distance(from,to)/Vector3.Distance(probeFront,probeBack));
            var at=Travel(from,to,fly);float bow=Mathf.Sin(fly*Mathf.PI)*whole;at.x-=bow*(stageHunter?1.6f:1.1f);at.y+=bow*.75f;
            float ahead=Mathf.Atan2(to.x-from.x,to.z-from.z)*Mathf.Rad2Deg;at.w=Mathf.LerpAngle(at.w,ahead,Mathf.Clamp01(bow*1.4f));
            Set(probeRig,at);probeRig.lean=Quaternion.Slerp(probeRig.lean,Quaternion.Euler(bow*20,0,bow*(stageHunter?-16:16)),1-Mathf.Exp(-dt*12));
            var before=truckRig.transform.position;Set(truckRig,Travel(truckFrom,stageHunter?truckBack:truckFront,roll));
            truckRig.Roll(Vector3.Distance(before,truckRig.transform.position)*(stageHunter?-1:1));
        }
        StageTurn(dt);
        // The hunter stays on watch. Only the Probe breaks its idle loop.
        flourish-=dt;
        if(flourish<0&&!launching){
            flourish=Random.Range(11f,17f);
            if(!stageHunter||stagePair)probeRig.Fire(Random.value<.5f?Clip.Cast:Clip.Build,.8f);
        }
        zealotRig.Loop(Clip.Stalk,.8f);probeRig.Loop(Clip.Idle);truckRig.Loop(sideTime<2.7f?Clip.Move:Clip.Idle);
        probeRig.offset=new Vector3(Wave(t*.8f,1)*.05f,Wave(t*1.1f,4)*.05f,0);
        zealotRig.Tick(dt);probeRig.Tick(dt);truckRig.Tick(dt);
        zealotRig.Pose();probeRig.Pose();truckRig.Pose();
    }
    const float LeapTime=.34f,DropAt=.62f,FallTime=.40f,PhaseOut=.60f,PhaseGap=.60f,PhaseIn=.80f;
    Material phaseSkin;
    /// <summary>How much of the title's Zealot has dissolved: 0 is all there, 1 is gone.</summary>
    void StagePhase(float gone){
        phaseNow=gone;
        if(gone<.002f){zealotRig.Override(null);return;}
        if(!phaseSkin){
            zealotRig.Override(null);phaseSkin=new Material(Resources.Load<Shader>("Menu/MenuPhase")){name="Zealot teleport"};
            var own=zealotRig.GetComponentInChildren<Renderer>().sharedMaterial;
            foreach(string map in new[]{"_BaseMap","_BumpMap","_MetallicGlossMap","_EmissionMap"})phaseSkin.SetTexture(map,own.GetTexture(map));
            phaseSkin.SetColor("_BaseColor",own.GetColor("_BaseColor"));phaseSkin.SetColor("_EmissionColor",own.GetColor("_EmissionColor"));
        }
        phaseSkin.SetFloat("_Phase",gone);phaseSkin.SetFloat("_Low",zealotRig.transform.position.y);phaseSkin.SetFloat("_Tall",zealotRig.height);
        zealotRig.Override(phaseSkin);
    }
    void StageLeap(){
        if(!stageHunter){
            // Probe picked: the Zealot teleports. He fades out where he stands and fades in again behind it.
            var held=zealotFrom;if(held.y<20)held.y=Mathf.Max(0,held.y-22.5f*sideTime);
            // Still at the back, hardly off the ground: he only drops back onto his feet.
            if(atBack){Set(zealotRig,held);StagePhase(phaseFrom*(1-Smoother(sideTime/PhaseIn)));return;}
            bool there=sideTime>PhaseOut+PhaseGap;
            Set(zealotRig,there?zealotBack:held);
            if(there&&!landing){landing=true;Sound.Play("blink",.45f);}
            StagePhase(there?1-Smoother((sideTime-PhaseOut-PhaseGap)/PhaseIn):Mathf.Max(phaseFrom,Smoother(sideTime/PhaseOut)));
            return;
        }
        StagePhase(phaseFrom*(1-Smoother(sideTime/LeapTime)));
        // Called back before he was gone: he gathers again on the spot.
        if(stays){var held=zealotFrom;held.y=Mathf.Max(0,held.y-22.5f*sideTime);Set(zealotRig,held);return;}
        if(sideTime<LeapTime){
            float k=sideTime/LeapTime;var from=zealotBack;from.y=Mathf.Max(0,zealotFrom.y)+26*k*k;Set(zealotRig,from);return;
        }
        if(sideTime<DropAt){Set(zealotRig,zealotFront+new Vector4(0,60,0,0));return;}
        // The clip drops from four metres and touches the ground on its ninth frame: Harrow at 30 frames a second, the others at 24. The rest of the height is added here.
        if(!landing){landing=true;zealotRig.Fire(Clip.Spawn,(Skins.Suit(stageWorn[1])=="Hunter_Harrow"?.30f:.375f)/FallTime);StageImpact(zealotFront,1,-FallTime);Sound.Play("hunter_land",.9f);}
        float left=1-(sideTime-DropAt)/FallTime;
        Set(zealotRig,zealotFront+new Vector4(0,9*Mathf.Max(0,left),0,0));
        if(!landed&&left<=0){landed=true;quake=1;StageBurst(zealotFront+new Vector4(-.2f,-.7f,-.4f,0));}
    }
    Transform stageImpactAt;
    void StageImpact(Vector4 mark,float size,float from){stageImpactAt.localPosition=new Vector3(mark.x,0,mark.z);stageImpactAt.localScale=Vector3.one*size;impact=from;}
    void StageBurst(Vector4 mark){
        flash=1;var p=stageOrigin+(Vector3)mark+Vector3.up*1.1f;burstLight.transform.position=p;stageBurstAt.position=p-stageOrigin;
    }
    Transform stageBurstAt;
    void StageScenery(float dt,float t){
        for(int i=0;i<chunks.Length;i++)if(chunks[i]){
            chunks[i].localPosition=chunkHome[i]+new Vector3(Wave(t*.09f,i*2)*.7f,Wave(t*.12f,i*3+1)*1.0f,Wave(t*.07f,i)*.7f);
            chunks[i].localRotation=chunkTurn[i]*Quaternion.Euler(Wave(t*.05f,i)*4,Wave(t*.06f,i+4)*4,Wave(t*.045f,i+2)*3);
        }
        rockA.localPosition=new Vector3(-39,19+Wave(t*.10f,2)*.8f,122);rockA.localRotation=Quaternion.Euler(0,40+t*.35f,6);
        rockB.localPosition=new Vector3(-26,11+Wave(t*.13f,6)*.6f,132);rockB.localRotation=Quaternion.Euler(10,200-t*.5f,-8);
        // A ship crosses the far sky about twice a minute, in alternating directions.
        float lap=(t+9)/34,way=((int)lap&1)==0?1:-1,x=Mathf.Lerp(-250,250,lap-Mathf.Floor(lap))*way;
        shipAt.localPosition=new Vector3(x,58+x*way*.03f,292);shipAt.localRotation=Quaternion.Euler(0,way>0?0:180,Wave(t*.2f,0)*1.5f);
        impact+=dt;quake=Mathf.Max(0,quake-dt*1.9f);stageImpact.SetFloat("_Power",impact);stageImpactAt.gameObject.SetActive(impact<4);
        flash=Mathf.Max(0,flash-dt*3.4f);burstLight.intensity=flash*flash*46;stageBurst.SetFloat("_Power",flash*flash*1.6f);
        // The key light belongs to whoever stands in front: embers for the Zealot, clear white for the Probe.
        cast=Mathf.MoveTowards(cast,stageHunter?0:1,dt/1.1f);float mine=Smoother(cast);
        emberLight.intensity=Mathf.Lerp(44,17,mine);faceLight.intensity=Mathf.Lerp(10f,9,mine);faceLight.color=Color.Lerp(new Color(1,.74f,.56f),new Color(.86f,.95f,1),mine);
        faceLight.transform.localPosition=Vector3.Lerp(new Vector3(-4.2f,2.3f,-6.4f),new Vector3(-3.9f,1.7f,-8.6f),mine);
        // Side by side each has a lamp of his own, and only the chosen one stands in the light.
        pairMix=Mathf.MoveTowards(pairMix,stagePair?1:0,dt/1.1f);float pair=Smoother(pairMix);
        zealotKey.enabled=probeKey.enabled=pair>0;
        if(pair>0){
            faceLight.intensity*=1-pair;emberLight.intensity=Mathf.Lerp(emberLight.intensity,Mathf.Lerp(46,20,mine),pair);
            zealotKey.intensity=pair*Mathf.Lerp(150,12,mine);probeKey.intensity=pair*Mathf.Lerp(5,55,mine);
        }
        // In the hangar a white lamp shows the armour as it is, a locked one stays dark.
        showMix=Mathf.MoveTowards(showMix,stageShot=="hangar"&&!stagePair?1:0,dt/.9f);float show=Smoother(showMix)*(1-.96f*Smoother(stageDim));
        showKey.enabled=show>.01f;
        if(showKey.enabled){
            var to=Vector3.Lerp(new Vector3(-2.07f,1.3f,-3.65f),new Vector3(-2.42f,.5f,-6.35f),mine);var from=Vector3.Lerp(new Vector3(-.2f,3.3f,-8.1f),new Vector3(-.9f,2.7f,-10.2f),mine);
            showKey.transform.localPosition=from;showKey.transform.localRotation=Quaternion.LookRotation(to-from);showKey.intensity=show*Mathf.Lerp(130,40,mine);
        }
        float idle=.9f+.1f*Wave(t*1.3f,0);
        probeLight.transform.position=probeRig.transform.position+Vector3.up*.35f;probeLight.intensity=7*idle;
        var h=truckRig.transform;headLight.transform.SetPositionAndRotation(h.position+h.forward*1.25f+Vector3.up*.55f,h.rotation*Quaternion.Euler(7,0,0));
        moonLight.intensity=3.1f+charge*3;
        // A locked skin stands a little back in the dark, but can be looked at.
        if(stageDim>0){float k=1-.42f*Smoother(stageDim);emberLight.intensity*=k;faceLight.intensity*=k;tealLight.intensity=26*k;probeLight.intensity*=k;}else tealLight.intensity=26;
        gateGlow.intensity=charge*charge*160;
    }
    readonly Quaternion[] chunkTurn=new Quaternion[5];
    Light gateGlow;
    void StageWeather(float dt,float t){
        // Sheet lightning: two or three quick beats inside the clouds, long pauses between.
        stormTime-=dt;
        if(stormTime<0){stormTime=Random.Range(6.5f,15f);stormSide=Random.value<.6f?-1:1;stormStart=t;stormSeed=Random.value*50;}
        float s=t-stormStart;stormPower=s<1.1f&&stormStart>0?Mathf.Exp(-s*2.8f)*(.25f+Mathf.Pow(Mathf.PerlinNoise(s*13,stormSeed),1.4f)*2):0;
        stormLight.intensity=stormPower*.55f;stormLight.transform.rotation=Quaternion.Euler(28,stormSide<0?125:-125,0);
    }
    float stormStart,stormSeed;

    // ---- construction
    void StageMirror(bool on){
        if(!on){
            if(mirror)mirror.targetTexture=null;
            if(mirrorImage){mirrorImage.Release();Destroy(mirrorImage);mirrorImage=null;}
            Shader.SetGlobalVector("_MMirrorOn",Vector4.zero);return;
        }
        int h=quality==0?270:quality==1?432:540;
        mirrorImage=new RenderTexture(h*16/9,h,24,RenderTextureFormat.DefaultHDR){name="Floor mirror",useMipMap=true,autoGenerateMips=true,filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp,hideFlags=HideFlags.DontSave};
        mirror.targetTexture=mirrorImage;Shader.SetGlobalTexture("_MMirror",mirrorImage);Shader.SetGlobalVector("_MMirrorOn",Vector4.one);
    }
    static void Layer(Transform t,int layer){t.gameObject.layer=layer;for(int i=0;i<t.childCount;i++)Layer(t.GetChild(i),layer);}
    void StageBuild(){
        stage=new GameObject("Title stage");stage.transform.position=stageOrigin;var root=stage.transform;
        Material Make(string shader,string name,float mode=-1,float power=1){var m=new Material(Resources.Load<Shader>("Menu/"+shader)){name=name};if(mode>=0){m.SetFloat("_Mode",mode);m.SetFloat("_Power",power);}return m;}
        stageSky=Make("MenuSky","Title sky");stageSky.SetTexture("_Clouds",Resources.Load<Texture2D>("Menu/MenuSky"));
        stageKit=Make("MenuStage","Title scenery");global::Stage.Bind(stageKit);
        stageCards=Make("MenuFx","Fog cards",0);stageHalos=Make("MenuFx","Lamp halos",1);stageGate=Make("MenuFx","Gate surface",2);
        stageDust=Make("MenuFx","Dust",3);stageShafts=Make("MenuFx","Light shafts",4,.20f);stageBurst=Make("MenuFx","Blink flash",5,0);stageImpact=Make("MenuFx","Landing",6,9);
        Shader.SetGlobalTexture("_HuntNoise",Resources.Load<Texture2D>("HuntNoise"));
        Vector3 moon=Quaternion.Euler(-10.2f,-1.6f,0)*Vector3.forward;
        Shader.SetGlobalVector("_MOrigin",new Vector4(stageOrigin.x,stageOrigin.y,stageOrigin.z,StageAirHeight));
        Shader.SetGlobalVector("_MMoon",new Vector4(moon.x,moon.y,moon.z,Mathf.Sin(3.15f*Mathf.Deg2Rad)));

        // scenery
        var kit=Instantiate(Resources.Load<GameObject>("Menu/MenuKit"),root,false);kit.name="Kit";kit.transform.localRotation=HuntArt.Facing;
        var pieces=new List<Transform>();foreach(Transform c in kit.transform)pieces.Add(c);
        foreach(var c in pieces){
            c.SetParent(root,true);
            foreach(var r in c.GetComponentsInChildren<MeshRenderer>()){
                r.sharedMaterial=stageKit;r.lightProbeUsage=LightProbeUsage.Off;r.reflectionProbeUsage=ReflectionProbeUsage.Off;
                bool close=c.name=="Rails"||c.name=="Deck";r.shadowCastingMode=close?ShadowCastingMode.On:ShadowCastingMode.Off;
            }
            Layer(c,c.name=="Deck"?StageFloor:StageLayer);
            if(c.name=="Ship")shipAt=Holder(c);
            else if(c.name=="Rock"){
                rockA=Holder(c);rockB=Instantiate(rockA.gameObject,root).transform;rockB.localScale=Vector3.one*.45f;
            }
            else if(c.name.StartsWith("Chunk")){int i=c.name[5]-'0';chunks[i]=c;chunkHome[i]=c.localPosition;chunkTurn[i]=c.localRotation;}
        }
        Destroy(kit);
        Transform Holder(Transform c){var h=new GameObject(c.name+" pivot").transform;h.SetParent(root,false);c.SetParent(h,false);c.localPosition=Vector3.zero;return h;}
        shipAt.localScale=Vector3.one*1.25f;

        // the cast
        stageWorn[1]=Skins.Model(true,Profile.Mine.hunterSkin,Profile.Mine.glow);stageWorn[0]=Skins.Model(false,Profile.Mine.runnerSkin);
        zealotRig=StageCast(stageWorn[1]);probeRig=StageCast(stageWorn[0]);truckRig=StageCast("TransportTruck");

        // light
        Light Lamp(string name,LightType type,Vector3 at,Color color,float power,float range=10){
            var l=new GameObject(name).AddComponent<Light>();l.transform.SetParent(root,false);l.transform.localPosition=at;l.type=type;l.color=color;l.intensity=power;l.range=range;l.shadows=LightShadows.None;return l;
        }
        moonLight=Lamp("Corona",LightType.Directional,Vector3.zero,new Color(.60f,.92f,1),3.1f);moonLight.transform.rotation=Quaternion.Euler(17,176,0);moonLight.shadows=LightShadows.Soft;moonLight.shadowStrength=1;
        emberLight=Lamp("Foundry",LightType.Point,new Vector3(1.7f,2.5f,-2.7f),new Color(1,.40f,.12f),58,17);
        tealLight=Lamp("Crystal",LightType.Point,new Vector3(-5.6f,3.1f,-1.6f),new Color(.24f,.80f,.95f),26,15);
        faceLight=Lamp("Face",LightType.Point,new Vector3(-4.2f,2.3f,-6.4f),new Color(1,.74f,.56f),4.5f,7);
        probeLight=Lamp("Probe glow",LightType.Point,Vector3.zero,new Color(.2f,.9f,1),9,9);
        headLight=Lamp("Headlights",LightType.Spot,Vector3.zero,new Color(.75f,.95f,1),60,15);headLight.spotAngle=62;headLight.innerSpotAngle=18;
        Light Key(string name,Vector3 at,Vector3 to,Color c,float cone){var l=Lamp(name,LightType.Spot,at,c,0,12);l.transform.rotation=Quaternion.LookRotation(to-at);l.spotAngle=cone;l.innerSpotAngle=cone*.5f;l.enabled=false;return l;}
        zealotKey=Key("Zealot key",new Vector3(3.9f,3.3f,-8.9f),new Vector3(1.72f,1.35f,-4.7f),new Color(1,.86f,.74f),34);
        probeKey=Key("Probe key",new Vector3(-2.7f,2.5f,-8.9f),new Vector3(-1.22f,.9f,-6.5f),new Color(.86f,.95f,1),36);
        showKey=Key("Hangar key",Vector3.up,Vector3.zero,new Color(1,.95f,.88f),38);
        burstLight=Lamp("Blink",LightType.Point,Vector3.zero,new Color(1,.38f,.16f),0,14);
        stormLight=Lamp("Lightning",LightType.Directional,Vector3.zero,new Color(.65f,.82f,1),0);
        gateGlow=Lamp("Gate glow",LightType.Point,new Vector3(0,12,60),new Color(.3f,.95f,1),0,110);

        // picture
        stageVolume=stage.AddComponent<Volume>();stageVolume.isGlobal=true;stageVolume.priority=50;
        var look=ScriptableObject.CreateInstance<VolumeProfile>();look.name="Title";look.hideFlags=HideFlags.DontSave;stageVolume.sharedProfile=look;
        var tone=look.Add<Tonemapping>(true);tone.mode.value=TonemappingMode.ACES;
        var bloom=look.Add<Bloom>(true);bloom.threshold.value=1.05f;bloom.intensity.value=.42f;bloom.scatter.value=.62f;bloom.clamp.value=14;bloom.highQualityFiltering.value=true;
        stageGrade=look.Add<ColorAdjustments>(true);stageGrade.contrast.value=20;stageGrade.saturation.value=-6;stageGrade.colorFilter.value=Color.white;stageGrade.hueShift.value=0;
        stageEdge=look.Add<Vignette>(true);stageEdge.intensity.value=.30f;stageEdge.smoothness.value=.5f;stageEdge.color.value=Color.black;stageEdge.center.value=new Vector2(.56f,.5f);
        stageFringe=look.Add<ChromaticAberration>(true);
        var grain=look.Add<FilmGrain>(true);grain.type.value=FilmGrainLookup.Thin1;grain.intensity.value=.12f;grain.response.value=.8f;
        stageFocus=look.Add<DepthOfField>(true);stageFocus.mode.value=DepthOfFieldMode.Bokeh;stageFocus.focalLength.value=62;stageFocus.aperture.value=6.5f;stageFocus.bladeCount.value=7;
        StageStudio();

        // mirror
        mirror=new GameObject("Floor mirror").AddComponent<Camera>();mirror.transform.SetParent(root,false);
        mirror.depth=cam.depth-2;mirror.cullingMask=1<<StageLayer;mirror.nearClipPlane=.12f;mirror.farClipPlane=1100;mirror.clearFlags=CameraClearFlags.Skybox;mirror.allowMSAA=false;mirror.allowHDR=true;
        var data=mirror.GetUniversalAdditionalCameraData();data.renderPostProcessing=false;data.renderShadows=false;data.antialiasing=AntialiasingMode.None;Plainly(data);
        StageAir(root);
    }
    /// <summary>One mesh of quads that the shader moves. Corner, size and phase travel with each vertex.</summary>
    sealed class StageQuads{
        readonly List<Vector3> at=new();readonly List<Color> tint=new();readonly List<Vector4> a=new(),b=new();readonly List<int> face=new();
        public void Add(Vector3 p,Color c,float size,float phase,Vector4 more){
            int n=at.Count;
            for(int i=0;i<4;i++){at.Add(p);tint.Add(c);a.Add(new Vector4((i&1)*2-1,(i>>1)*2-1,size,phase));b.Add(more);}
            face.Add(n);face.Add(n+2);face.Add(n+1);face.Add(n+1);face.Add(n+2);face.Add(n+3);
        }
        public void Put(string name,Transform root,Material m){
            var mesh=new Mesh{name=name,hideFlags=HideFlags.DontSave};mesh.SetVertices(at);mesh.SetColors(tint);mesh.SetUVs(0,a);mesh.SetUVs(1,b);mesh.SetTriangles(face,0);mesh.bounds=new Bounds(Vector3.zero,Vector3.one*3000);mesh.UploadMeshData(true);
            var o=new GameObject(name){layer=StageLayer};o.transform.SetParent(root,false);o.AddComponent<MeshFilter>().sharedMesh=mesh;
            var r=o.AddComponent<MeshRenderer>();r.sharedMaterial=m;r.shadowCastingMode=ShadowCastingMode.Off;r.lightProbeUsage=LightProbeUsage.Off;r.reflectionProbeUsage=ReflectionProbeUsage.Off;
        }
    }
    void StageAir(Transform root){
        var old=Random.state;Random.InitState(77);
        Color teal=new(.16f,.95f,1.1f,1),ember=new(1.5f,.42f,.08f,1),none=new(0,0,0,1);
        // Fog banks between the depth layers, far to near.
        var fog=new StageQuads();
        for(int i=0;i<7;i++)fog.Add(new Vector3(-190+i*66,6+Random.Range(-6f,8f),236+Random.Range(-14f,14f)),new Color(0,0,0,.62f),Random.Range(80f,120f),i*.137f,new Vector4(0,Random.Range(17f,30f),0,0));
        for(int i=0;i<6;i++)fog.Add(new Vector3(-86+i*36,-6+Random.Range(-4f,5f),128+Random.Range(-8f,12f)),new Color(0,0,0,.50f),Random.Range(44f,66f),.4f+i*.171f,new Vector4(0,Random.Range(9f,17f),0,0));
        for(int i=0;i<6;i++)fog.Add(new Vector3(-42+i*17,-4.5f+Random.Range(-1f,2f),50+Random.Range(-10f,12f)),new Color(0,0,0,.40f),Random.Range(20f,30f),.7f+i*.113f,new Vector4(0,Random.Range(4f,7f),0,0));
        for(int i=0;i<5;i++)fog.Add(new Vector3(-13+i*6.5f,.5f,15+i%2*7),new Color(.002f,.006f,.008f,.20f),Random.Range(8f,12f),.2f+i*.191f,new Vector4(0,Random.Range(1.0f,1.8f),0,0));
        fog.Put("Fog",root,stageCards);
        // Lamps on the skyline, the bridge and the gate.
        var halo=new StageQuads();
        foreach(string line in Resources.Load<TextAsset>("Menu/MenuLamps").text.Split('\n')){
            var n=line.Split(' ');if(n.Length<5)continue;
            float F(int i)=>float.Parse(n[i],System.Globalization.CultureInfo.InvariantCulture);
            bool warm=n[3]=="1";float far=F(1)/150;
            if(n[3]=="2"){halo.Add(new Vector3(F(0),F(2),F(1)),new Color(.02f,.20f,.24f,1),F(4)*6,Random.value,default);continue;} // breath of a crystal burst
            halo.Add(new Vector3(F(0),F(2),F(1)),(warm?ember:teal)*1.3f,F(4)*5+1.5f*far,Random.value,new Vector4(Random.value<.55f?1:0,0,0,0));
        }
        for(int i=0;i<9;i++)for(int s=-1;s<=1;s+=2){float z=-10+i*4;halo.Add(new Vector3(s*(z>23?4.73f:11.1f),1.2f,z),(s<0?teal:ember)*.55f,.42f,Random.value,default);}
        for(int i=0;i<5;i++)for(int s=-1;s<=1;s+=2)halo.Add(new Vector3(s*4.8f,3.2f,32+i*20),(s<0?teal:ember)*.8f,1.5f,Random.value,default);
        foreach(float a in new[]{100f,130,160,190,215,325,350}){float r=a*Mathf.Deg2Rad;halo.Add(new Vector3(Mathf.Cos(r)*35.6f,22+Mathf.Sin(r)*35.6f,143.5f),teal*.9f,6,Random.value,default);}
        halo.Add(new Vector3(-31,32.6f,94),new Color(2,.25f,.05f,1),3.2f,.31f,new Vector4(1,0,0,0));halo.Add(new Vector3(46.5f,37.6f,148),new Color(2,.25f,.05f,1),4,.77f,new Vector4(1,0,0,0));
        halo.Put("Lamps",root,stageHalos);
        // Dust in the light and embers off the foundry side.
        var dust=new StageQuads();
        for(int i=0;i<420;i++)dust.Add(new Vector3(Random.value*26,Random.value*8,Random.value*40),new Color(.16f,.30f,.34f,Random.Range(.25f,1f)),Random.Range(.004f,.011f),Random.value,new Vector4(Random.Range(-.12f,.04f),Random.Range(-.05f,.04f),Random.Range(-.08f,.08f),0));
        for(int i=0;i<150;i++)dust.Add(new Vector3(Random.value*26,Random.value*8,Random.value*40),new Color(3.2f,.95f,.20f,Random.Range(.4f,1f)),Random.Range(.006f,.014f),Random.value,new Vector4(Random.Range(-.75f,-.25f),Random.Range(.18f,.6f),Random.Range(-.2f,.2f),1));
        dust.Put("Dust",root,stageDust);
        var shaft=new StageQuads();shaft.Add(new Vector3(-4.4f,28.5f,146),none,105,0,default);shaft.Put("Shafts",root,stageShafts);
        var burst=new StageQuads();burst.Add(Vector3.zero,new Color(3.2f,.9f,.3f,1),2.6f,0,default);burst.Put("Burst",root,stageBurst);
        stageBurstAt=root.Find("Burst");
        // The landing: smoke that rolls out along the floor, sparks, a shock ring, the streak of the fall and cracks that cool down.
        var hit=new StageQuads();
        hit.Add(Vector3.zero,new Color(2.6f,.62f,.12f,1),1.9f,0,new Vector4(0,0,0,4));hit.Add(Vector3.zero,new Color(1.7f,.55f,.18f,1),4.6f,0,new Vector4(0,0,0,2));hit.Add(Vector3.zero,new Color(2.2f,.55f,.12f,1),1,0,new Vector4(0,0,0,3));
        for(int i=0;i<40;i++){
            float a=Random.value*6.283f,out1=i<30?Random.Range(2.4f,6.8f):Random.Range(.4f,1.6f),up=i<30?Random.Range(.03f,.45f):Random.Range(.6f,1.7f);var way=new Vector3(Mathf.Cos(a),0,Mathf.Sin(a));float tone=Random.Range(.20f,.34f);
            hit.Add(way*Random.Range(.1f,.5f),new Color(tone,tone*.94f,tone*.90f,Random.Range(.36f,.62f)),Random.Range(.34f,.72f),Random.value,new Vector4(way.x*out1,up,way.z*out1,0));
        }
        for(int i=0;i<95;i++){
            float a=Random.value*6.283f,out1=Random.Range(.8f,5.5f);
            hit.Add(new Vector3(0,.08f,0),new Color(4.5f,1.5f,.35f,1),Random.Range(.007f,.018f),Random.value,new Vector4(Mathf.Cos(a)*out1,Random.Range(1f,5.6f),Mathf.Sin(a)*out1,1));
        }
        hit.Put("Landing",root,stageImpact);stageImpactAt=root.Find("Landing");
        var disc=new Mesh{name="Gate surface",hideFlags=HideFlags.DontSave};
        disc.SetVertices(new[]{new Vector3(-34,-34,0),new Vector3(34,-34,0),new Vector3(-34,34,0),new Vector3(34,34,0)});disc.SetUVs(0,new[]{new Vector4(-1,-1,0,0),new Vector4(1,-1,0,0),new Vector4(-1,1,0,0),new Vector4(1,1,0,0)});disc.SetTriangles(new[]{0,2,1,1,2,3},0);
        var plane=new GameObject("Gate surface"){layer=StageLayer};plane.transform.SetParent(root,false);plane.transform.localPosition=new Vector3(0,22,150);plane.AddComponent<MeshFilter>().sharedMesh=disc;plane.AddComponent<MeshRenderer>().sharedMaterial=stageGate;
        Random.state=old;
    }
    // Soft light from the sky: cool above and left, embers from the right and below.
    void StageFill(){
        var p=new SphericalHarmonicsL2();
        p.AddDirectionalLight(Vector3.up,new Color(.020f,.036f,.055f),1);p.AddDirectionalLight(Vector3.left,new Color(.014f,.052f,.066f),1);
        p.AddDirectionalLight(Vector3.right,new Color(.110f,.036f,.012f),1);p.AddDirectionalLight(Vector3.down,new Color(.030f,.014f,.010f),1);p.AddDirectionalLight(Vector3.forward,new Color(.024f,.060f,.072f),1);
        RenderSettings.ambientMode=AmbientMode.Custom;RenderSettings.ambientProbe=p;
    }
    // What polished armour sees: dark night, the corona, a teal bank, an ember bank and two thin strips.
    void StageStudio(){
        const int size=64;stageStudio=new Cubemap(size,TextureFormat.RGBAHalf,true){name="Title studio",hideFlags=HideFlags.DontSave};
        Vector3 moon=new Vector3(0,.24f,1).normalized,left=new Vector3(-1,.25f,-.35f).normalized,right=new Vector3(1,.18f,-.25f).normalized;
        for(int mip=0;mip<stageStudio.mipmapCount;mip++){
            int n=Mathf.Max(1,size>>mip);float blur=Mathf.Sqrt(mip/6f);var px=new Color[n*n];
            for(int f=0;f<6;f++){
                for(int y=0;y<n;y++)for(int x=0;x<n;x++){
                    float u=(x+.5f)/n*2-1,v=1-(y+.5f)/n*2;
                    Vector3 d=(f switch{0=>new Vector3(1,v,-u),1=>new Vector3(-1,v,u),2=>new Vector3(u,1,-v),3=>new Vector3(u,-1,v),4=>new Vector3(u,v,1),_=>new Vector3(-u,v,-1)}).normalized;
                    Color c=Color.Lerp(new Color(.012f,.018f,.026f),new Color(.020f,.040f,.060f),Mathf.Clamp01(d.y+.5f));
                    float Spot(Vector3 to,float tight,float power)=>Mathf.Exp((Vector3.Dot(d,to)-1)*Mathf.Lerp(tight,2,blur))*Mathf.Lerp(power,power*.22f,blur);
                    float slats=Mathf.Lerp(.35f+.65f*Mathf.SmoothStep(0,1,Mathf.Abs(Mathf.Repeat(d.y*3.1f,1)-.5f)*4-.6f),.8f,blur);
                    c+=new Color(.55f,.95f,1)*Spot(moon,34,2.6f)+new Color(.10f,.42f,.52f)*(Spot(left,7,1.25f)*slats)+new Color(1,.30f,.07f)*(Spot(right,8,1.35f)*slats);
                    c.a=1;px[y*n+x]=c;
                }
                stageStudio.SetPixels(px,(CubemapFace)f,mip);
            }
        }
        stageStudio.Apply(false,true);
    }
}
