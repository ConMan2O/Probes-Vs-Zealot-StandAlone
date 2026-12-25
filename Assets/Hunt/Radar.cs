using UnityEngine;
using UnityEngine.UIElements;

// Minimap: a drawn chart of the arena, fog, marks and the camera frame.
public partial class Hunt {
    static readonly Rect[] sectors={new(8,160,72,88),new(88,160,72,88),new(168,160,80,88),new(8,5,240,147),new(96,96,64,64),new(8,160,240,88)};
    Rect Sector=>sectors[arena];
    Texture2D radarImage,radarFog;
    Color32[] scan;
    bool trackingMap;
    VisualElement radarBox,radarMap;
    Quads radarMarks;
    Push heroButton,lockButton,idleButton;
    const float RadarTall=BarHigh-2*BarRim-10;
    VisualElement barBox;
    /// <summary>One metal bar from edge to edge. The map, the selection and the commands are windows cut into it, all of one height.</summary>
    void BuildBar(){barBox=new VisualElement().Skin("bar_"+Faction,24).Pin(matchLayer,0,float.NaN,0,0,float.NaN,BarHigh);barBox.name=Dock;}
    bool OverRadar(Vector2 cursor)=>radarBox!=null&&radarBox.worldBound.Contains(new Vector2(cursor.x,Screen.height-cursor.y)/scale);
    static Texture2D Paint(Rect sector,int grain)=>Chart.Draw(sector,(int)sector.width*grain,(int)sector.height*grain);
    RenderTexture radarView;Material radarInk;
    void Survey(){
        trackingMap=false;
        if(radarFog)Destroy(radarFog);
        int w=(int)Sector.width,h=(int)Sector.height;
        radarFog=new Texture2D(w,h,TextureFormat.RGBA32,false,true){filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};
        scan=new Color32[w*h];chartFor=default;
        FitRadar();
    }
    (Rect,Vector2Int) chartFor;
    void Scan(){
        int start=(int)Sector.x+256*(int)Sector.y,w=radarFog.width;
        for(int j=0;j<scan.Length;j++){
            int vis=pixels[start+(j/w)*256+j%w].r;
            scan[j]=new Color32((byte)(vis<100?0:255),(byte)(vis<10?0:255),0,255);
        }
        radarFog.SetPixels32(scan);radarFog.Apply(false);
        Develop();
    }
    void Develop(){
        if(!radarView||!radarImage)return;
        if(!radarInk)radarInk=new Material(Resources.Load<Shader>("HuntRadar"));
        radarInk.SetTexture("_Sight",radarFog);
        var held=RenderTexture.active;Graphics.Blit(radarImage,radarView,radarInk,0);RenderTexture.active=held;
    }
    void BuildRadar(){
        radarBox=new VisualElement().Skin("inset_"+Faction,32).Pin(barBox,BarRim,BarRim,float.NaN,BarRim,RadarTall+10);
        radarBox.name=Dock;
        radarMap=new VisualElement();radarBox.Add(radarMap);radarMap.style.position=Position.Absolute;
        radarMarks=new Quads().Fill(radarMap);radarMap.style.overflow=Overflow.Hidden;
        radarMap.RegisterCallback<PointerDownEvent>(e=>{
            int cell=RadarCell(e.localPosition,out var point);
            // As in the world, the right button calls off an armed order.
            if(e.button==1&&mode!=0){mode=0;dirty=true;Sound.Close();}
            else if(e.button==1||e.button==0&&mode!=0&&!Duel.Planned(mode)){GroundOrder(cell);dirty=true;}
            else if(e.button==0){trackingMap=true;radarMap.CapturePointer(e.pointerId);follow=false;focus=point;mode=0;}
            e.StopPropagation();
        });
        radarMap.RegisterCallback<PointerMoveEvent>(e=>{if(!trackingMap)return;RadarCell(e.localPosition,out var point);focus=point;});
        radarMap.RegisterCallback<PointerUpEvent>(e=>{if(!trackingMap)return;trackingMap=false;radarMap.ReleasePointer(e.pointerId);});
        radarMap.RegisterCallback<PointerCaptureOutEvent>(e=>trackingMap=false);
        // Three small keys above the map: your unit, the camera, and workers with nothing to do.
        heroButton=new Push("",()=>SelectHero(true),16,red?"hunter":"runner").Pin(matchLayer,8,float.NaN,float.NaN,BarHigh,86,32);
        heroButton.name=Dock;heroButton.Set("",Keys.Name("hero"));
        heroButton.tip=t=>{t.title="Select "+(red?HunterName:ProbeName);t.key=Keys.Name("hero");t.body="Selects your main unit and centres the camera on it.";};
        lockButton=new Push("",()=>ToggleLock(),16,"camera").Pin(matchLayer,98,float.NaN,float.NaN,BarHigh,82,32);
        lockButton.name=Dock;lockButton.Set("",Keys.Name("follow"));
        lockButton.tip=t=>{t.title=follow?"Camera follows":"Camera free";t.key=Keys.Name("follow");t.body=chasing?"Riding along with the vehicle. Pan to look around, "+Keys.Name("center")+" comes back. Press to lock it on.":"Keeps the camera on your main unit.";};
        idleButton=new Push("",()=>NextIdle(Ctrl),16,"miner").Pin(matchLayer,184,float.NaN,float.NaN,BarHigh,112,32);
        idleButton.name=Dock;idleButton.Set("",Keys.Name("idle"));idleButton.Show(false);
        idleButton.tip=t=>{
            int crews=0;foreach(var u in idlers)if(u.kind==Duel.Constructor)crews++;
            t.title="Idle workers";t.key=Keys.Name("idle");t.body="Selects the next worker that has nothing to do. Ctrl selects all of a kind.";
            if(crews>0)t.Row("Automated Miners",crews.ToString());if(idlers.Count>crews)t.Row("Miners",(idlers.Count-crews).ToString());
        };
        FitRadar();
    }
    void FitRadar(){
        if(radarMap==null||!playing)return;
        float ratio=Mathf.Min((W-4*BarRim-CardWide-InfoWide-10)/Sector.width,RadarTall/Sector.height);
        // Whole screen pixels, so that every line of the chart stays sharp.
        var dots=new Vector2Int(Mathf.Max(8,Mathf.RoundToInt(Sector.width*ratio*scale)),Mathf.Max(8,Mathf.RoundToInt(Sector.height*ratio*scale)));
        var size=(Vector2)dots/scale;
        var s=radarMap.style;s.width=size.x;s.height=size.y;s.left=5;s.top=5+Mathf.Round((RadarTall-size.y)/2*scale)/scale;
        radarBox.style.width=size.x+10;
        if(infoBox!=null)infoBox.style.left=2*BarRim+size.x+10;
        if(chartFor!=(Sector,dots)||!radarView||!radarImage){
            chartFor=(Sector,dots);
            if(radarImage)Destroy(radarImage);if(radarView){radarView.Release();Destroy(radarView);}
            radarImage=Chart.Draw(Sector,dots.x,dots.y);
            radarView=new RenderTexture(dots.x,dots.y,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){filterMode=FilterMode.Bilinear,name="Minimap"};
        }
        Develop();
        s.backgroundImage=Background.FromRenderTexture(radarView);chartScale=scale;
    }
    float chartScale;
    int RadarCell(Vector2 local,out Vector2 point){
        var size=radarMap.layout.size;
        point=Sector.position+new Vector2(Mathf.Clamp01(local.x/size.x)*Sector.width,Mathf.Clamp01(1-local.y/size.y)*Sector.height);
        return Route.Cell(new(Mathf.Min(point.x,Sector.xMax-.01f),Mathf.Min(point.y,Sector.yMax-.01f)));
    }
    Vector2 ChartPoint(Vector2 p){
        Vector2 uv=(p-Sector.position)/Sector.size,size=radarMap.layout.size;
        return new(uv.x*size.x,(1-uv.y)*size.y);
    }
    Vector2 RadarCorner(float x,float y){
        Ray ray=cam.ViewportPointToRay(new Vector3(x,y,0));
        float t=ray.direction.y>=-.01f?400:(lockHeight-ray.origin.y)/ray.direction.y;
        Vector3 v=ray.GetPoint(Mathf.Min(t,400));
        return ChartPoint(new(v.x,v.z));
    }
    static readonly Color32 dark=new(0,0,0,220);
    void Blip(Vector2 p,float r,Color32 c){radarMarks.Box(p.x-r-1,p.y-r-1,2*r+2,2*r+2,dark);radarMarks.Box(p.x-r,p.y-r,2*r,2*r,c);}
    void Diamond(Vector2 p,float r,Color32 c)=>radarMarks.Quad(p+new Vector2(0,-r),p+new Vector2(r,0),p+new Vector2(0,r),p+new Vector2(-r,0),c);
    /// <summary>A main unit: a bright arrow in a dark plate, turned the way it faces. Drawn last, so nothing covers it.</summary>
    void Hero(Vector2 p,Vector2 way,Color32 c){
        if(way.sqrMagnitude<.01f)way=Vector2.up;
        way=new Vector2(way.x,-way.y).normalized;var side=new Vector2(-way.y,way.x);
        void Arrow(float r,Color32 tone)=>radarMarks.Quad(p+way*r*1.25f,p+side*r-way*r*.85f,p-way*r*.4f,p-side*r-way*r*.85f,tone);
        Arrow(6.6f,new Color32(0,0,0,235));Arrow(4.5f,c);
    }
    // One flat green block with a black edge per building. Walls are darker, guns amber, the Generator is the brightest.
    static readonly Color32 heart=new(150,255,90,255),wallTone=new(34,128,30,255),gunTone=new(255,196,60,255),workTone=new(44,196,36,255),mineTone=new(30,150,44,255),hurtTone=new(255,60,36,255);
    /// <summary>Drawing order: mines, walls, other buildings, guns, then the Generator on top.</summary>
    static int Layer(int kind)=>kind switch{9=>0,1=>1,2=>3,0=>4,_=>2};
    void Plot(Duel.Unit u,Vector2 p,float cell,bool old=false){
        var c=radarMarks;float r=Duel.Width(u.plan)*cell*.5f,dot=1/scale;
        float Snap(float v)=>Mathf.Round(v*scale)/scale;
        // Snapped to pixels: neighbours touch without gaps and edges stay sharp.
        float x=Snap(p.x-r),y=Snap(p.y-r),w=Mathf.Max(2*dot,Snap(p.x+r)-Snap(p.x-r));
        var tone=red?u.kind switch{0=>new Color32(255,140,70,255),1=>new Color32(168,64,48,255),9=>new Color32(150,60,44,255),_=>new Color32(255,84,52,255)}:
            u.kind switch{0=>heart,1=>wallTone,2=>gunTone,9=>mineTone,_=>workTone};
        if(!red&&d.time-u.lastHurt<4)tone=hurtTone;
        if(old)tone=Color32.Lerp(tone,new Color32(70,66,66,255),.6f); // only remembered
        if(u.build>0)tone.a=130;
        if(u.kind is 1 or 9){c.Box(x,y,w,w,tone);return;}
        c.Box(x-dot,y-dot,w+2*dot,w+2*dot,dark);
        c.Box(x,y,w,w,tone);
    }
    void TickRadar(){
        lockButton.On(follow);heroButton.On(selection.Count==1&&(selected==me||selected!=null&&selected==d.ride));
        if(slow&&!red){FindIdle();idleButton.Show(idlers.Count>0);if(idlers.Count>0)idleButton.Set(Kit.Int(idlers.Count));}
        if(chartScale!=scale)FitRadar();
        if(float.IsNaN(radarMap.layout.width)||radarMap.layout.width<1)return;
        var c=radarMarks;c.Clean();
        float cell=radarMap.layout.width/Sector.width,time=Time.unscaledTime;
        Color32 own=new(80,255,150,255),foe=new(255,62,36,255);
        // The shop is public knowledge.
        var home=ChartPoint(d.home);Diamond(home,6,dark);Diamond(home,4.5f,new Color32(200,150,255,255));
        foreach(var g in ghosts.Values)Plot(g.unit,ChartPoint(g.unit.p),cell,true);
        for(int layer=0;layer<5;layer++)foreach(var v in views.Values){
            if(!v.visible||v.unit.hp<=0||v.unit.kind<0||Layer(v.unit.kind)!=layer)continue;
            Plot(v.unit,ChartPoint(v.unit.p),cell);
        }
        foreach(var v in views.Values){
            var u=v.unit;
            if(!v.visible||u.hp<=0||u.kind>=0||u==d.runner||u==d.hunter)continue;
            // Miners at work belong to their field and are not worth a mark. Selected ones are.
            if(u.kind==Duel.Miner&&!red&&d.Digging(u)&&!selection.Contains(u))continue;
            Blip(ChartPoint(Smooth(u)),u.kind is Duel.Transport or Duel.Merc?2.6f:1.4f,red?foe:selection.Contains(u)?new Color32(255,255,255,255):new Color32(120,255,170,255));
        }
        if(rockPicked>=0)c.Ring(ChartPoint(Duel.Rock(rockPicked)),Mathf.Max(5,cell*1.8f),1.6f,new Color32(255,255,255,235),20);
        if(red&&d.time<surgeUntil){
            // The region where a Generator is being raised, not its place.
            Vector2 low=ChartPoint(surge+new Vector2(-.5f,-.5f)*Duel.RegionSize),high=ChartPoint(surge+new Vector2(.5f,.5f)*Duel.RegionSize);
            float x0=Mathf.Min(low.x,high.x),y0=Mathf.Min(low.y,high.y),w=Mathf.Abs(low.x-high.x),h=Mathf.Abs(low.y-high.y);
            var tone=new Color32(90,255,190,(byte)(150+100*Mathf.Sin(Time.time*6)));
            radarMarks.Box(x0,y0,w,2,tone);radarMarks.Box(x0,y0+h-2,w,2,tone);radarMarks.Box(x0,y0,2,h,tone);radarMarks.Box(x0+w-2,y0,2,h,tone);
        }
        foreach(var drop in d.drops)if(d.Seen(drop.p,red))Blip(ChartPoint(drop.p),2.6f,new Color32(255,190,60,255));
        if(red&&trail.HasValue&&d.time-trailTime>.5f){
            // Where the prey was last seen. The mark cools down over a minute.
            float cool=Mathf.Clamp01((d.time-trailTime)/60);var p=ChartPoint(trail.Value);
            var tone=Color.Lerp(new Color(1,.35f,.2f),new Color(.6f,.6f,.62f),cool);
            c.Ring(p,7,2,tone,20);Diamond(p,3.4f,dark);Diamond(p,2.4f,tone);
        }
        if(red){
            if(d.scanTime>0)c.Ring(ChartPoint(d.sweep),d.rules.ScanRadius*cell,1.4f,new Color32(90,220,255,200),40);
            if(d.scan2Time>0)c.Ring(ChartPoint(d.sweep2),d.Sweep2Radius*cell,1.4f,new Color32(90,220,255,200),40);
        }
        // Where a scan would reach, also while the pointer is on the map itself.
        if(ScanAim(out var spot,out float wide)){
            var at=ChartPoint(spot);var gold=new Color32(255,196,84,255);
            c.Ring(at,wide*cell,1.6f,gold,48);Diamond(at,2.2f,gold);
        }
        if(lastAlertAt.HasValue&&time-lastAlertTime<4){
            float q=(time-lastAlertTime)*1.4f%1;
            c.Ring(ChartPoint(lastAlertAt.Value),4+18*q,2.4f,new Color32((byte)(lastAlertBad?255:255),(byte)(lastAlertBad?70:200),40,(byte)(255*(1-q))),24);
        }
        float lo=BarHigh*scale/Screen.height;
        var a=RadarCorner(0,lo);var b=RadarCorner(1,lo);var e=RadarCorner(1,1);var f=RadarCorner(0,1);
        var white=new Color32(255,255,255,225);
        c.Line(a,b,1.5f,white);c.Line(b,e,1.5f,white);c.Line(e,f,1.5f,white);c.Line(f,a,1.5f,white);
        // The two main units last, on top of everything.
        foreach(var v in views.Values){
            var u=v.unit;if(!v.visible||u.hp<=0||u!=d.runner&&u!=d.hunter)continue;
            Hero(ChartPoint(Smooth(u)),new Vector2(Mathf.Sin(v.yaw*Mathf.Deg2Rad),Mathf.Cos(v.yaw*Mathf.Deg2Rad)),u==me?new Color32(255,255,255,255):foe);
        }
        c.Commit();
    }
}
