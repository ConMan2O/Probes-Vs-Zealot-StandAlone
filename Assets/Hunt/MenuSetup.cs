using System;
using System.Collections.Generic;
using System.Net;
using System.Net.Sockets;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;

// Match setup, the network pages and the two hero portraits they share with the launch card.
public partial class Hunt {
    Btn startButton;
    static Color SideTone(bool hunter)=>hunter?Ink.ember:Ink.teal;
    void Head(VisualElement to,string text,float x,float y)=>Rise(Ink.Caps(to,text,x,y,400,14,Ink.dim,TextAnchor.MiddleLeft,20,.20f),.012f);

    /// <summary>Side, arena, difficulty and speed. Hosting drops the difficulty.</summary>
    void Setup(bool host){
        const float w=960;
        var box=Sheet(host?"Multiplayer":"Against the computer",host?"Host a match":"Choose your battle",w,780);
        OpenBooths();
        Head(box,"Your side",0,96);
        var sides=new Pick[2];
        void Side(int i,string name,string role,string note){
            bool hunter=i==1;var tone=SideTone(hunter);
            var card=sides[i]=new Pick(tone).At(box,i*(w/2+8),122,w/2-8,190);
            card.click=()=>{
                pickHunter=hunter;PlayerPrefs.SetInt("Nightfall.Side",i);StageSide(hunter);
                for(int k=0;k<2;k++){sides[k].On(k==i);booths[k]?.Choose(k==i);}Sound.Select(hunter);
            };
            var clip=new VisualElement().Ghost().Pin(card,1,1,1,1);clip.style.overflow=Overflow.Hidden;card.Insert(3,clip);
            new Grad(false,(0,tone.Fade(0)),(.45f,tone.Fade(.01f)),(1,tone.Fade(.10f))).Fill(clip);
            if(booths[i]!=null){
                var art=new VisualElement().Ghost().At(clip,hunter?206:228,hunter?-14:-32,hunter?280:252,hunter?280:252);art.style.backgroundImage=Background.FromRenderTexture(booths[i].view);
                card.hover=on=>booths[i].Notice(on);
            }
            Ink.Caps(card,name,24,24,260,30,Color.white,TextAnchor.MiddleLeft,40,.10f);
            Ink.Say(card,role,25,66,260,16,Color.Lerp(tone,Color.white,.25f),TextAnchor.MiddleLeft,24);
            Ink.Tell(card,note,25,98,204,80,15,Ink.text);
            card.On(pickHunter==hunter,true);Rise(card);
        }
        Side(0,ProbeName,"The builder","Stay mobile. Build depots, mine out of sight and fortify a choke point.");
        Side(1,HunterName,"The hunter","Scan for the Probe. Strike buildings for minerals and buy gear at the shop.");
        for(int k=0;k<2;k++)booths[k]?.Choose(pickHunter==(k==1),true);
        StageSide(pickHunter);

        Head(box,"Battlefield",0,332);
        int n=arenas.Length;float gap=10,cell=Mathf.Min(230,(w-gap*(n-1))/n);const float tall=148;
        var cards=new Pick[n];Txt title=null,about=null;
        for(int i=0;i<n;i++){
            int a=i;
            var card=cards[i]=new Pick(Ink.teal).At(box,i*(cell+gap),358,cell,tall);
            card.hover=over=>{
                if(title==null||about==null)return;
                int preview=over?a:arena;
                title.Set(arenas[preview],over?Ink.gold:Color.white);
                about.Set(ArenaNote(preview));
            };
            card.click=()=>{
                if(arena!=a){arena=a;PlayerPrefs.SetInt("Nightfall.Arena",a);ResetField();}
                for(int k=0;k<n;k++)cards[k].On(k==a);
                title.Set(arenas[a],Color.white);about.Set(ArenaNote(a));title.Enter(0,12,0,.18f);about.Enter(.03f,12,0,.18f);
            };
            var map=Kit.Tex("Icons/arena"+(i+1));
            if(map){
                float r=Mathf.Min((cell-26)/map.width,(tall-52)/map.height),mw=map.width*r,mh=map.height*r;
                new VisualElement().Ghost().Image("Icons/arena"+(i+1)).At(card,(cell-mw)/2,12+(tall-52-mh)/2,mw,mh);
            }
            Ink.Say(card,arenas[i],0,tall-33,cell,14,Color.white,TextAnchor.MiddleCenter,24);
            card.On(i==arena,true);Rise(card,.018f);
        }
        title=Ink.Say(box,arenas[arena],0,516,200,18,Color.white,TextAnchor.MiddleLeft,28);about=Ink.Say(box,ArenaNote(arena),170,516,w-170,16,Ink.text,TextAnchor.MiddleLeft,28);
        title.style.unityFontDefinition=Kit.Head;Rise(title,0);Rise(about);

        void Line(float x,string head,string[] words,Func<int> get,Action<int> set,Func<string> note){
            Head(box,head,x,566);Txt text=null;
            Rise(new Segs(words,get,i=>{set(i);text.Set(note());text.Enter(0,8,0,.16f);},Ink.teal,17).At(box,x,592,w/2-8,48));
            text=Rise(Ink.Say(box,note(),x,646,w/2-8,15,Ink.dim,TextAnchor.MiddleLeft,24));
        }
        if(!host)Line(0,"Computer",levels,()=>level,i=>{level=i;PlayerPrefs.SetInt("Nightfall.Level",i);},()=>levelNotes[level]);
        Line(host?0:w/2+8,"Match speed",speeds,()=>speed,i=>{speed=i;PlayerPrefs.SetInt("Nightfall.Speed",i);},()=>speedNotes[speed].Replace("hunter",HunterName));
        BackButton(box,()=>Show(host?Form.Multi:Form.Home));
        startButton=Rise(new Btn(host?"Open the match":"Start",()=>{
            if(host){hostRed=pickHunter;waitNote="";Connect(false);if(link!=null)Show(Form.Waiting);}else Launch(pickHunter);
        },true,null,22).Pin(box,float.NaN,float.NaN,0,0,320,62));
    }
    // Decorative trace illustrates outgoing and incoming invitations.
    sealed class RelayTrace:VisualElement{
        readonly bool reverse;
        float emphasis;
        public RelayTrace(bool join){
            reverse=join;pickingMode=PickingMode.Ignore;
            generateVisualContent+=Draw;
            schedule.Execute(MarkDirtyRepaint).Every(40);
        }
        public void Emphasize(bool on){
            float from=emphasis;
            Motion.Play(this,8,.22f,k=>emphasis=Mathf.Lerp(from,on?1:0,k));
        }
        void Draw(MeshGenerationContext context){
            var pen=context.painter2D;
            float w=contentRect.width;
            if(w<100)return;
            Vector2 AtPoint(float u){
                float x=reverse?1-u:u;
                return new Vector2(8+x*(w-16),42-26*Mathf.Clamp01((x-.39f)/.13f));
            }
            pen.lineWidth=1.6f;pen.strokeColor=Ink.teal.Fade(.35f+.35f*emphasis);
            pen.BeginPath();pen.MoveTo(AtPoint(0));pen.LineTo(AtPoint(reverse?.48f:.39f));pen.LineTo(AtPoint(reverse?.61f:.52f));pen.LineTo(AtPoint(1));pen.Stroke();
            void Dot(float at,float radius,Color tint){
                pen.fillColor=tint;pen.BeginPath();pen.Arc(AtPoint(at),radius,0,360);pen.Fill();
            }
            Dot(0,5,Ink.teal);Dot(1,5,Ink.gold);
            float pulse=Mathf.Repeat(Time.unscaledTime*.38f,1);
            for(int i=7;i>=0;i--)Dot(Mathf.Max(0,pulse-.012f*i),3.3f-i*.27f,Ink.teal.Fade(1-i*.115f));
        }
    }
    void Multi(){
        var box=Sheet("Local network","Multiplayer",900,470);
        void Way(int i,string name,string glyph,string note,Form to){
            var card=Rise(new Pick(Ink.teal,()=>Show(to)).At(box,i*458,112,442,232),.05f);
            Kit.Icon(card,"Glyphs/"+glyph,28,28,52,Ink.teal);
            var signal=new RelayTrace(i==1).At(card,136,26,274,58);
            card.hover=over=>signal.Emphasize(over);
            Ink.Caps(card,name,28,98,390,26,Color.white,TextAnchor.MiddleLeft,36,.10f);
            Ink.Tell(card,note,28,140,380,70,17,Ink.text);
        }
        Way(0,"Host","network","Choose your side, arena and speed. Share your address with one opponent.",Form.Host);
        Way(1,"Join","next","Pick an open match on your network, or enter the host’s address.",Form.Join);
        if(notice!="")Rise(Ink.Say(box,notice,0,356,900,17,Ink.gold,TextAnchor.MiddleLeft,28));
        BackButton(box,()=>{notice="";Show(Form.Home);});
    }
    void JoinForm(){
        var box=Sheet("Multiplayer","Join a match",660,600);
        Head(box,"Open matches on your network",0,96);
        radarPulse=new Quads().At(box,4,130,40,40);waitText=Ink.Say(box,"",60,128,600,17,Ink.text,TextAnchor.MiddleLeft,44);
        matchList=new VisualElement().Ghost().At(box,0,127,660,248);listed="";known.Clear();
        Head(box,"Or enter the address shown on the host's screen",0,384);
        var bed=Rise(new Pick(Ink.teal){body=.85f,line=.5f}.At(box,0,410,660,60));
        var field=new TextField{maxLength=15,value=ip};field.Pin(bed,6,6,6,6);
        var input=field.Q(className:"unity-base-text-field__input")??field;
        var s=input.style;s.backgroundColor=Color.clear;s.color=Color.white;s.fontSize=28;s.unityFontDefinition=Kit.Body;s.paddingLeft=16;s.letterSpacing=2;
        s.borderTopWidth=s.borderBottomWidth=s.borderLeftWidth=s.borderRightWidth=0;s.marginTop=s.marginBottom=s.marginLeft=s.marginRight=0;
        s.unityTextAlign=TextAnchor.MiddleLeft;
        field.RegisterValueChangedCallback(e=>ip=e.newValue.Trim());
        field.RegisterCallback<KeyDownEvent>(e=>{if(e.keyCode is KeyCode.Return or KeyCode.KeypadEnter)Join();},TrickleDown.TrickleDown);
        Rise(Ink.Say(box,notice!=""?notice:"Both players need the same version and the same network.",0,478,660,notice!=""?17:15,notice!=""?Ink.gold:Ink.dim,TextAnchor.MiddleLeft,26));
        BackButton(box,()=>{notice="";Show(Form.Multi);});
        startButton=Rise(new Btn("Connect",Join,true,null,20).Pin(box,float.NaN,float.NaN,0,0,280,62));
        field.schedule.Execute(()=>field.Focus());
    }
    void Join(){PlayerPrefs.SetString("Nightfall.Address",ip);Connect(true);if(link!=null)Show(Form.Waiting);}
    VisualElement matchList;string listed="";
    readonly HashSet<int> known=new();
    const int MostRows=4;
    void TickJoin(){
        var found=beacon==null||beacon.Hosting?null:beacon.matches;int n=found?.Count??0;
        radarPulse.Show(n==0);waitText.Show(n==0);
        if(n==0){
            if(slow)waitText.Set(beaconFailed?"The list is not available. Enter the address below.":beacon==null||beacon.Age<4?"Looking for open matches":"None open yet. Ask the host to press “Open the match”.");
            DrawSearch(20);
        }
        // Rows are rebuilt only when something changed, so a click never lands on a row that just moved.
        string now="";for(int i=0;i<n&&i<MostRows;i++)now+=found[i].id+","+found[i].terms+","+found[i].address+";";
        if(now==listed)return;
        listed=now;matchList.Clear();
        for(int i=0;i<n&&i<MostRows;i++)MatchRow(found[i],i*62);
    }
    void MatchRow(Beacon.Match m,float y){
        int map=m.terms&7,pace=m.terms>>4&3;bool same=(m.terms&~63)==Protocol&&map<arenas.Length&&pace<speeds.Length;
        bool hunter=(m.terms&8)==0;string address=m.address;
        var row=new Pick(Ink.teal,()=>{ip=address;Join();}).At(matchList,0,y,660,56);
        if(known.Add(m.id)){row.Enter(0,20);Sound.Ping();}
        if(same){
            var tex=Kit.Tex("Icons/arena"+(map+1));
            if(tex){float r=Mathf.Min(62f/tex.width,44f/tex.height);new VisualElement().Ghost().Image("Icons/arena"+(map+1)).At(row,14+(62-tex.width*r)/2,28-tex.height*r/2,tex.width*r,tex.height*r);}
            Ink.Say(row,arenas[map],92,0,170,18,Color.white,TextAnchor.MiddleLeft,56).style.unityFontDefinition=Kit.Head;
            Ink.Say(row,"You play the "+(hunter?HunterName:ProbeName),262,0,180,16,Color.Lerp(SideTone(hunter),Color.white,.25f),TextAnchor.MiddleLeft,56);
            Ink.Say(row,speeds[pace],446,0,50,16,Ink.text,TextAnchor.MiddleLeft,56);
        }else{Ink.Say(row,"Different version, cannot join",20,0,420,16,Ink.dim,TextAnchor.MiddleLeft,56);row.Off(true);}
        Ink.Say(row,address,480,0,160,15,Ink.dim,TextAnchor.MiddleRight,56);
    }
    /// <summary>Addresses of this computer that others can reach. Virtual adapters have no gateway and would only mislead.</summary>
    static string Addresses(){
        var found=new List<string>();
        try{
            foreach(var card in System.Net.NetworkInformation.NetworkInterface.GetAllNetworkInterfaces()){
                if(card.OperationalStatus!=System.Net.NetworkInformation.OperationalStatus.Up)continue;
                var facts=card.GetIPProperties();bool routed=false;
                foreach(var g in facts.GatewayAddresses)routed|=g.Address.AddressFamily==AddressFamily.InterNetwork&&!g.Address.Equals(IPAddress.Any);
                if(routed)foreach(var a in facts.UnicastAddresses)if(a.Address.AddressFamily==AddressFamily.InterNetwork&&!IPAddress.IsLoopback(a.Address))found.Add(a.Address.ToString());
            }
        }catch(Exception){}
        if(found.Count==0)try{foreach(var a in Dns.GetHostAddresses(Dns.GetHostName()))if(a.AddressFamily==AddressFamily.InterNetwork&&!IPAddress.IsLoopback(a))found.Add(a.ToString());}catch(Exception){}
        return found.Count==0?"unknown":string.Join("    ",found);
    }
    Txt waitText;Quads radarPulse;
    /// <summary>One line of a fact sheet: name left, value right of it.</summary>
    void Fact(VisualElement box,float y,string name,string value,Color? tone=null){
        var row=Rise(new VisualElement().Ghost().At(box,0,y,660,40));
        Ink.Say(row,name,0,0,180,16,Ink.dim,TextAnchor.MiddleLeft,40);
        var t=Ink.Say(row,value,180,0,480,20,tone??Color.white,TextAnchor.MiddleLeft,40);t.style.unityFontDefinition=Kit.Head;
        new Grad(false,(0,Ink.teal.Fade(.25f)),(1,Ink.teal.Fade(0))).At(row,0,39,660,1);
    }
    void Waiting(){
        bool guest=link!=null&&link.guest;
        var box=Sheet("Multiplayer",guest?"Connecting":"Waiting for an opponent",900,guest?290:560);
        radarPulse=Rise(new Quads().At(box,0,96,52,52));
        waitText=Rise(Ink.Say(box,"",70,96,580,18,Ink.text,TextAnchor.MiddleLeft,52));
        if(!guest){
            Fact(box,162,"Your address",Addresses(),Ink.gold);Fact(box,204,"Arena",arenas[arena]);Fact(box,246,"Match speed",speeds[speed]);
            Fact(box,288,"You play the",hostRed?HunterName:ProbeName,Color.Lerp(SideTone(hostRed),Color.white,.2f));
        }
        Rise(new Btn("Cancel",Withdraw,false,"cancel",18,Ink.red).Pin(box,0,float.NaN,float.NaN,0,190,54));
        metAt=null;
    }
    VisualElement metAt;
    /// <summary>Both players side by side as soon as they know each other. The host sees it while waiting, the guest on the invitation.</summary>
    void Versus(VisualElement box,float y,bool mine){
        metAt=new VisualElement().Ghost().At(box,0,y,900,112);
        Rise(Plate(Card.Of(Profile.Mine),mine,"You",406).At(metAt,0,0,406,112));
        Rise(Ink.Caps(metAt,"vs",406,0,88,22,Ink.dim,TextAnchor.MiddleCenter,112));
        Rise(Plate(rival.Value,!mine,"Opponent",406).At(metAt,494,0,406,112));
    }
    /// <summary>Back to the page the connection was started from.</summary>
    void Withdraw(){Exit("",link!=null&&!link.guest?Form.Host:Form.Join);}
    void TickWaiting(){
        if(slow)waitText.Set((link.guest?"Trying "+ip:offered?"Opponent found, waiting for them to accept":waitNote!=""?waitNote+". Still open":"Open on your local network")+new string('.',1+(int)(Time.unscaledTime*2)%3));
        DrawSearch(26);
        if(!link.guest&&offered&&greeted==Card.Words&&metAt==null){wave=0;Versus(leaf,352,hostRed);Sound.Ping();}
        else if(metAt!=null&&!offered){metAt.Leave(0,8);metAt=null;}
    }
    void DrawSearch(float mid){
        radarPulse.Clean();var c=new Vector2(mid,mid);
        for(int i=0;i<3;i++){float p=(Time.unscaledTime*.45f+i/3f)%1;radarPulse.Ring(c,3+(mid-5)*p,1.8f,Ink.teal.Fade((1-p)*.9f),40);}
        radarPulse.Ring(c,2,3,Ink.teal,12);radarPulse.Commit();
    }
    void Invite(){
        var box=Sheet("Multiplayer","Match found",900,480);
        if(rival!=null)Versus(box,98,!hostRed);
        Fact(box,232,"You play the",hostRed?ProbeName:HunterName,Color.Lerp(SideTone(!hostRed),Color.white,.2f));Fact(box,274,"Arena",arenas[arena]);Fact(box,316,"Match speed",speeds[speed]);
        Rise(new Btn("Decline",Withdraw,false,"cancel",18,Ink.red).Pin(box,0,float.NaN,float.NaN,0,190,54));
        startButton=Rise(new Btn("Accept",()=>{accepted=true;},true,null,22).Pin(box,float.NaN,float.NaN,0,0,300,62));
    }

    // ---- hero portraits
    /// <summary>A small lit studio with one hero, drawn into a transparent picture.</summary>
    sealed class Booth {
        public RenderTexture view;public Camera eye;public Transform root;public ModelRig rig;
        public float lit=.55f,goal=.55f,yaw,turnTo;public Vector3 centre;public float span;
        readonly List<(Light lamp,float power)> lamps=new();
        readonly bool hunter;
        public Booth(Transform parent,bool hunter,Vector3 at){
            this.hunter=hunter;
            view=new RenderTexture(760,760,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name="Hero",antiAliasing=4};
            root=new GameObject("Hero studio").transform;root.SetParent(parent);root.position=at;
            eye=new GameObject("Hero camera").AddComponent<Camera>();eye.transform.SetParent(root,false);eye.enabled=false;eye.targetTexture=view;
            eye.clearFlags=CameraClearFlags.SolidColor;eye.backgroundColor=Color.clear;eye.cullingMask=1<<PortraitLayer;eye.fieldOfView=22;eye.nearClipPlane=.1f;eye.farClipPlane=60;eye.allowHDR=false;
            var data=eye.GetUniversalAdditionalCameraData();data.renderPostProcessing=false;data.renderShadows=false;Plainly(data);
            var model=HuntArt.Spawn(Skins.Model(hunter,hunter?Profile.Mine.hunterSkin:Profile.Mine.runnerSkin),at);model.transform.SetParent(root,true);rig=model.GetComponent<ModelRig>();
            foreach(var t in model.GetComponentsInChildren<Transform>(true))t.gameObject.layer=PortraitLayer;
            foreach(var a in model.GetComponentsInChildren<Animation>())a.cullingType=AnimationCullingType.AlwaysAnimate;
            var b=Tight(model);span=hunter?b.size.y*.84f:Mathf.Max(b.size.x,b.size.z)*1.06f;centre=hunter?new Vector3(b.center.x,b.max.y-b.size.y*.38f,b.center.z):b.center;
            float r=Mathf.Max(b.size.x,b.size.y);
            void Lamp(Vector3 p,Color c,float power){
                var l=new GameObject("Lamp").AddComponent<Light>();l.transform.SetParent(root,false);l.transform.position=b.center+p*r;l.type=LightType.Point;l.range=r*9;l.color=c;l.intensity=0;l.shadows=LightShadows.None;lamps.Add((l,power*r*r));
            }
            Lamp(new(-1.1f,1.3f,-1.5f),new Color(1,.96f,.9f),3.0f);
            Lamp(new(1.5f,.7f,.9f),hunter?new Color(1,.42f,.16f):new Color(.25f,.88f,1),10);
            Lamp(new(-1.4f,.3f,1.1f),hunter?new Color(1,.25f,.12f):new Color(.2f,.6f,1),6);
        }
        public void Choose(bool on,bool quick=false){goal=on?1:.42f;if(quick)lit=goal;else if(on&&rig)rig.Fire(hunter?Clip.Attack:rig.Has(Clip.Cast)?Clip.Cast:Clip.Work);}
        public void Notice(bool on)=>turnTo=on?1:0;
        public void Draw(){
            float dt=Mathf.Min(.05f,Time.unscaledDeltaTime);
            lit=Mathf.MoveTowards(lit,goal,dt*2.5f);yaw=Mathf.Lerp(yaw,turnTo,1-Mathf.Exp(-dt*6));
            foreach(var (lamp,power) in lamps)lamp.intensity=power*lit;
            if(rig){rig.Tick(dt);rig.Pose();}
            var look=Quaternion.Euler(hunter?5:15,(hunter?-26:28)+(hunter?16:-20)*yaw+4*Mathf.Sin(Time.unscaledTime*.45f),0);
            eye.transform.rotation=look;eye.transform.position=centre-look*Vector3.forward*(span*.5f/Mathf.Tan(11*Mathf.Deg2Rad)+.5f);
            eye.Render();
        }
        public void Close(){Destroy(root.gameObject);eye.targetTexture=null;view.Release();Destroy(view);}
    }
    readonly Booth[] booths=new Booth[2];
    void OpenBooths(){
        if(SystemInfo.graphicsDeviceType==UnityEngine.Rendering.GraphicsDeviceType.Null)return;
        for(int i=0;i<2;i++)booths[i]??=new Booth(transform,i==1,stageAt+new Vector3(200+200*i,0,0));
    }
    void CloseBooths(){for(int i=0;i<2;i++){booths[i]?.Close();booths[i]=null;}}
    /// <summary>Draws the heroes while a page or the launch card shows them.</summary>
    void TickBooths(){
        if(booths[0]==null)return;
        if(!leaving&&coverBox==null&&form is not (Form.Practice or Form.Host or Form.Multi)){CloseBooths();return;}
        if(!leaving&&coverBox==null&&form==Form.Multi)return;
        // The fog of war covers every camera, so the studio is declared fully seen for a moment.
        Texture seen=Shader.GetGlobalTexture(fogField);Vector4 haze=Shader.GetGlobalVector(fogHaze);
        Shader.SetGlobalTexture(fogField,Texture2D.whiteTexture);Shader.SetGlobalVector(fogHaze,Vector4.zero);
        foreach(var b in booths)b.Draw();
        if(seen)Shader.SetGlobalTexture(fogField,seen);
        Shader.SetGlobalVector(fogHaze,haze);
    }
}
