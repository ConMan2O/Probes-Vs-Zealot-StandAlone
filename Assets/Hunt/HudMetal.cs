using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;

// Live 3D portrait: a copy of the selected unit's model on a lit stage far above the map.
public partial class Hunt {
    const int PortraitLayer=31;
    // High above the map: the haze pass drowns everything far below the decks.
    static readonly Vector3 stageAt=new(500,600,500);
    Camera portraitCamera;
    RenderTexture portraitView;
    Transform portraitStage;
    GameObject portraitModel;
    ModelRig portraitRig;
    string portraitName="",portraitState="";
    float portraitNext,portraitSpan=1,portraitSince,portraitJolt,portraitLife=1;
    Vector3 portraitCenter;
    static readonly int fogField=Shader.PropertyToID("_HuntFog"),fogHaze=Shader.PropertyToID("_HHaze");
    void InitPortrait(){
        portraitView=new RenderTexture(512,512,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name="Portrait",antiAliasing=4};
        portraitStage=new GameObject("Portrait stage").transform;
        portraitStage.SetParent(transform);portraitStage.position=stageAt;
        var eye=new GameObject("Portrait camera");eye.transform.SetParent(portraitStage,false);
        portraitCamera=eye.AddComponent<Camera>();
        portraitCamera.enabled=false;
        portraitCamera.targetTexture=portraitView;
        portraitCamera.clearFlags=CameraClearFlags.SolidColor;
        // Clear glass: the backdrop is drawn by the panel behind the picture.
        portraitCamera.backgroundColor=Color.clear;
        portraitCamera.cullingMask=1<<PortraitLayer;
        portraitCamera.fieldOfView=24;portraitCamera.nearClipPlane=.1f;portraitCamera.farClipPlane=60;
        portraitCamera.allowHDR=false;
        var data=portraitCamera.GetUniversalAdditionalCameraData();
        data.renderPostProcessing=false;data.renderShadows=false;Plainly(data);
        cam.cullingMask&=~(1<<PortraitLayer);
        Light Lamp(Vector3 at,Color c,float power){
            var l=new GameObject("Portrait lamp").AddComponent<Light>();
            l.transform.SetParent(portraitStage,false);l.transform.localPosition=at;
            l.type=LightType.Point;l.range=16;l.color=c;l.intensity=power;l.shadows=LightShadows.None;
            return l;
        }
        // Warm key from the upper left, a soft fill from the front, and two strong rims that cut the shape out of the dark.
        keyLamp=Lamp(new(-2.6f,3.4f,-3.6f),new Color(1,.95f,.88f),25);
        fillLamp=Lamp(new(2.4f,.9f,-4.2f),new Color(.55f,.72f,.85f),13);
        rimRight=Lamp(new(3.6f,2.2f,2.6f),Color.white,36);rimLeft=Lamp(new(-3.4f,1.6f,2.8f),Color.white,22);
    }
    Light rimRight,rimLeft,keyLamp,fillLamp;
    /// <summary>The rims carry the colour of the side being played.</summary>
    void TintLamps(){
        if(!rimRight)return;
        // Whatever stands in a place is lit by the lamps of that place: one soft light from above, little from the front, quiet edges.
        bool stands=portraitName!=null&&Stands(portraitName);
        var air=!stands?new Color(1,.95f,.88f):Place(portraitName) switch{"garage_truck"=>new Color(.95f,.97f,1),"yard_build"=>new Color(.70f,.82f,1),"cavern_mineral"=>new Color(.78f,.89f,1),_=>new Color(1,.93f,.84f)};
        keyLamp.color=air;keyLamp.intensity=stands?24:25;keyLamp.transform.localPosition=stands?new(-2.4f,5.0f,-3.4f):new(-2.6f,3.4f,-3.6f);
        fillLamp.intensity=stands?6:13;rimRight.intensity=stands?15:36;rimLeft.intensity=stands?10:22;
        if(stands){rimRight.color=rimLeft.color=Color.Lerp(air,Color.white,.3f);return;}
        rimRight.color=red?new Color(1,.45f,.25f):new Color(.35f,.85f,1);rimLeft.color=red?new Color(1,.62f,.4f):new Color(.45f,.7f,1);
    }
    void SetPortrait(string model,string state){
        if(model!=portraitName||!portraitModel){
            portraitName=model;
            if(portraitModel)Destroy(portraitModel);
            portraitModel=HuntArt.Spawn(model,stageAt);
            portraitModel.transform.SetParent(portraitStage,true);
            portraitRig=portraitModel.GetComponent<ModelRig>();
            foreach(var t in portraitModel.GetComponentsInChildren<Transform>(true))t.gameObject.layer=PortraitLayer;
            foreach(var a in portraitModel.GetComponentsInChildren<Animation>())a.cullingType=AnimationCullingType.AlwaysAnimate;
            var b=Tight(portraitModel);
            // Tall figures are framed on head and shoulders, structures whole.
            bool figure=model.StartsWith("Hunter")||model.StartsWith("Merc")&&model!="MercCenter";
            portraitSpan=figure?b.size.y*.37f:Mathf.Max(b.size.y,Mathf.Max(b.size.x,b.size.z)*.86f)*(model.StartsWith("Runner")?.90f:1.02f);
            portraitSince=Time.unscaledTime;
            portraitCenter=figure?new Vector3(b.center.x,b.max.y-b.size.y*.180f,b.center.z):b.center;
            // Zealots with a scythe, a pole or chimneys: measured by the head, not by what sticks out.
            var (tall,view)=Skins.Suit(model) switch{"Hunter_Anvil"=>(2.0f,.43f),"Hunter_Harrow"=>(2.12f,.38f),"Hunter_Oni"=>(2.2f,.38f),_=>(0,0)};
            if(tall>0){var foot=portraitModel.transform.position;portraitSpan=tall*view;portraitCenter=foot+Vector3.up*(tall*.81f);}
            PutOnFloor(b);
            if(portraitRig&&!Acts)portraitRig.Fire(Clip.Spawn,1.5f);
            Cast();
            portraitNext=0;portraitState="";
        }
        if(state!=portraitState){
            portraitState=state;
            if(portraitRig&&System.Enum.TryParse(state,out Clip clip)){
                if(clip==Clip.Idle||clip==Clip.Work||clip==Clip.Move)portraitRig.Loop(clip==Clip.Move&&!portraitRig.Has(clip)?Clip.Idle:clip);
                else if(clip!=Clip.None&&clip!=Clip.Spawn)portraitRig.Fire(clip);
            }
        }
    }
    /// <summary>World bounds of the visible surface. Renderer bounds are padded against culling, too loose to frame a picture.</summary>
    public static Bounds Tight(GameObject model){
        Bounds all=default;bool any=false;
        void Add(Bounds b){if(any)all.Encapsulate(b);else{all=b;any=true;}}
        var shape=new Mesh();var points=new List<Vector3>();
        foreach(var part in model.GetComponentsInChildren<Renderer>()){
            if(!part.enabled||part is ParticleSystemRenderer)continue;
            if(part is SkinnedMeshRenderer skin&&skin.sharedMesh){
                skin.BakeMesh(shape,true);shape.GetVertices(points);
                if(points.Count==0){Add(new Bounds(part.bounds.center,part.bounds.size/1.6f));continue;}
                var place=skin.transform.localToWorldMatrix;
                var b=new Bounds(place.MultiplyPoint3x4(points[0]),Vector3.zero);
                foreach(var p in points)b.Encapsulate(place.MultiplyPoint3x4(p));
                Add(b);
            }else Add(part.bounds);
        }
        if(Application.isPlaying)Destroy(shape);else DestroyImmediate(shape);
        return any?all:new Bounds(model.transform.position+Vector3.up*.5f,Vector3.one*.5f);
    }
    /// <summary>The place that belongs to whoever stands in the picture. Rendered in Blender, see ArtSource/backdrops.</summary>
    static string Place(string model)=>model.StartsWith("Hunter")?"hall_zealot":model.StartsWith("Runner")?"bay_probe":model.StartsWith("Miner")||model.StartsWith("Constructor")?"mine_worker":
        model.StartsWith("Crystal")?"cavern_mineral":model.StartsWith("Transport")?"garage_truck":model.StartsWith("Merc")&&model!="MercCenter"?"armory_merc":"yard_build";
    // ---- things that stand on the floor of their picture
    /// <summary>Vehicles, buildings, workers and minerals are shown whole, on the floor of a place that Blender filmed with this very camera.</summary>
    static bool Stands(string model)=>Place(model) is "garage_truck" or "yard_build" or "cavern_mineral" or "mine_worker";
    // The camera of ArtSource/backdrops, stand() in kit.py: 12.5 back, 2.9 up, 7 degrees down, for a model about 5 across.
    const float StandBack=12.5f,StandUp=2.9f,StandDown=7,StandYaw=22;
    float standSize;Vector3 standFoot;GameObject foot;Material footMat;RenderTexture footMap;
    void PutOnFloor(Bounds b){
        TintLamps();bool on=Stands(portraitName);if(foot)foot.SetActive(on);if(!on)return;
        float yaw=StandYaw*Mathf.Deg2Rad;
        standFoot=new Vector3(b.center.x,Mathf.Min(portraitModel.transform.position.y,b.min.y+.03f*b.size.y),b.center.z);
        standSize=Mathf.Max((b.max.y-standFoot.y)/3.35f,(b.size.x*Mathf.Cos(yaw)+b.size.z*Mathf.Sin(yaw))/4.45f);
        if(SystemInfo.graphicsDeviceType==UnityEngine.Rendering.GraphicsDeviceType.Null)return;
        if(!foot){
            foot=GameObject.CreatePrimitive(PrimitiveType.Quad);foot.name="Portrait shadow";Destroy(foot.GetComponent<Collider>());foot.layer=PortraitLayer;foot.transform.SetParent(portraitStage,true);
            footMat=new Material(Resources.Load<Shader>("HuntFoot"));var r=foot.GetComponent<MeshRenderer>();r.sharedMaterial=footMat;r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;r.receiveShadows=false;
            footMap=new RenderTexture(256,256,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear){name="Portrait shadow",useMipMap=true,autoGenerateMips=false,wrapMode=TextureWrapMode.Clamp};footMat.SetTexture("_Foot",footMap);
        }
        float half=Mathf.Max(b.extents.x,b.extents.z)*1.45f;
        foot.transform.SetPositionAndRotation(standFoot+Vector3.up*(.004f*standSize),Quaternion.Euler(90,0,0));foot.transform.localScale=new Vector3(half*2,half*2,1);
        // The model as it stands, drawn from straight above.
        var list=new UnityEngine.Rendering.CommandBuffer{name="Portrait shadow"};var baked=new List<Mesh>();
        list.SetRenderTarget(footMap);list.ClearRenderTarget(false,true,Color.clear);
        var view=Matrix4x4.TRS(standFoot+Vector3.up*50,Quaternion.Euler(90,0,0),new Vector3(1,1,-1)).inverse;
        list.SetViewProjectionMatrices(view,Matrix4x4.Ortho(-half,half,-half,half,.1f,100));
        footMat.SetVector("_Ground",new Vector4(standFoot.y,1/Mathf.Max(.1f,standSize*2.6f),0,0));
        foreach(var part in portraitModel.GetComponentsInChildren<Renderer>()){
            if(!part.enabled||part is ParticleSystemRenderer)continue;Mesh mesh;
            if(part is SkinnedMeshRenderer skin&&skin.sharedMesh){mesh=new Mesh();skin.BakeMesh(mesh,true);baked.Add(mesh);}else mesh=part.GetComponent<MeshFilter>()?part.GetComponent<MeshFilter>().sharedMesh:null;
            if(mesh)for(int i=0;i<mesh.subMeshCount;i++)list.DrawMesh(mesh,part.transform.localToWorldMatrix,footMat,i,0);
        }
        var last=RenderTexture.active;Graphics.ExecuteCommandBuffer(list);footMap.GenerateMips();RenderTexture.active=last;list.Release();foreach(var m in baked)Destroy(m);
    }
    void SetWall(){
        string place=Place(portraitName);if(portraitWall==null||wallFor==place)return;
        wallFor=place;var picture=Kit.Tex("Backdrops/"+place);portraitWall.style.backgroundImage=picture?picture:studioWall;
    }
    VisualElement portraitShade;
    // Backdrop and glass of the portrait, painted once: light falls from above onto a dark wall, and the edges fall off.
    static Texture2D Studio(bool warm,bool glass){
        const int n=128;var image=new Texture2D(n,n,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp,name=glass?"Portrait glass":"Portrait wall"};
        var c=new Color[n*n];
        for(int y=0;y<n;y++)for(int x=0;x<n;x++){
            float u=(x+.5f)/n*2-1,v=(y+.5f)/n*2-1;
            if(glass){
                float edge=Mathf.Max(Mathf.Abs(u),Mathf.Abs(v)),round=Mathf.Sqrt(u*u+v*v);
                float dim=.75f*Mathf.SmoothStep(0,1,Mathf.InverseLerp(.72f,1.35f,round))+.35f*Mathf.InverseLerp(.93f,1,edge);
                c[x+n*y]=new Color(0,.01f,.015f,Mathf.Clamp01(dim));
            }else{
                float halo=Mathf.Exp(-(u*u*1.5f+(v-.15f)*(v-.15f)*1.7f)*1.5f),floor=Mathf.Exp(-(v+.72f)*(v+.72f)*22)*Mathf.Exp(-u*u*1.8f);
                var deep=warm?new Color(.050f,.022f,.018f):new Color(.012f,.032f,.044f);var lit=warm?new Color(.42f,.15f,.08f):new Color(.07f,.31f,.38f);
                var t=Color.Lerp(deep,lit,.95f*halo+.45f*floor);t.a=1;c[x+n*y]=t;
            }
        }
        image.SetPixels(c);image.Apply(false,true);return image;
    }
    /// <summary>For the small side cameras: a renderer without occlusion and fog of war, and no copies of colour and depth.</summary>
    static void Plainly(UniversalAdditionalCameraData data){
        data.requiresDepthOption=data.requiresColorOption=CameraOverrideOption.Off;
        if(UniversalRenderPipeline.asset is {} pipe&&pipe.rendererDataList.Length>1)data.SetRenderer(1);
    }
    Duel.Unit portraitOf;
    void DrawPortrait(){
        if(SystemInfo.graphicsDeviceType==UnityEngine.Rendering.GraphicsDeviceType.Null)return;
        if(!portraitModel||Time.unscaledTime<portraitNext)return;
        float dt=Mathf.Min(.1f,Time.unscaledTime-portraitNext+.03f);
        portraitNext=Time.unscaledTime+.03f;
        if(portraitRig){portraitRig.Tick(dt);portraitRig.Pose();Perform(dt);}
        // The camera breathes: a slow arc, a small rise and fall, and a short push in when the picture changes. A hit shakes it.
        float now=Time.unscaledTime,close=Mathf.Clamp01((now-portraitSince)/.45f);close=1-(1-close)*(1-close);
        // Living units are filmed by a camera that stands still, so that it is they who move. Buildings turn slowly.
        float yaw=Acts?20+1.6f*Mathf.Sin(now*.23f):24+13*Mathf.Sin(now*.42f)+3*Mathf.Sin(now*.97f),rise=Acts?9+.7f*Mathf.Sin(now*.31f+1):13+3*Mathf.Sin(now*.31f+1);
        var shown=Shown;float life=shown==null?1:shown.hp/Mathf.Max(1,MaxHealth(shown));
        if(shown!=portraitOf){portraitOf=shown;portraitLife=life;}
        if(life<portraitLife-.002f)portraitJolt=1;portraitLife=life;
        portraitJolt=Mathf.MoveTowards(portraitJolt,0,dt*2.6f);
        var look=Quaternion.Euler(rise,yaw+(1-close)*-34,portraitJolt*portraitJolt*3*Mathf.Sin(now*47));
        SetWall();
        bool stands=Stands(portraitName);
        if(portraitWall!=null&&wallStands!=stands){wallStands=stands;float d=stands?0:-14;portraitWall.style.left=portraitWall.style.right=portraitWall.style.top=portraitWall.style.bottom=d;}
        // The far wall slides a little against the camera, so the place has depth.
        if(portraitWall!=null)portraitWall.style.translate=new Translate(Mathf.Clamp((yaw-22)*-.5f,-12,12)-6*(1-close),Mathf.Clamp((rise-11)*.8f,-6,6));
        portraitCamera.transform.rotation=look;
        portraitCamera.transform.position=portraitCenter-look*Vector3.forward*(portraitSpan*(.5f+.10f*(1-close))/Mathf.Tan(12*Mathf.Deg2Rad)+.6f)
            +look*new Vector3(Mathf.Sin(now*53),Mathf.Cos(now*61),0)*(portraitJolt*portraitJolt*portraitSpan*.02f);
        if(stands){
            // Filmed from a tripod: model and floor share one perspective, so nothing may slide between them.
            if(portraitWall!=null)portraitWall.style.translate=new Translate(0,0);
            var turn=Quaternion.Euler(0,StandYaw,0);float k=standSize;
            portraitCamera.transform.SetPositionAndRotation(standFoot-turn*Vector3.forward*(StandBack*k)+Vector3.up*(StandUp*k),turn*Quaternion.Euler(StandDown,0,portraitJolt*portraitJolt*1.4f*Mathf.Sin(now*47)));
            if(footMat)footMat.SetFloat("_Dark",close*close);
        }
        // The renderer draws the fog of war over every camera, so the stage is declared fully seen for this one.
        Texture seen=Shader.GetGlobalTexture(fogField);Vector4 haze=Shader.GetGlobalVector(fogHaze);
        Shader.SetGlobalTexture(fogField,Texture2D.whiteTexture);Shader.SetGlobalVector(fogHaze,Vector4.zero);
        portraitCamera.Render();
        if(portraitShade!=null)portraitShade.style.unityBackgroundImageTintColor=Color.Lerp(Color.white,new Color(1,.25f,.15f),portraitJolt*.8f);
        if(seen)Shader.SetGlobalTexture(fogField,seen);
        Shader.SetGlobalVector(fogHaze,haze);
    }
}
