using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.TextCore.Text;
using UnityEngine.UIElements;

// The interface toolkit: theme, art lookup and the handful of controls every screen is built from.
// Art comes from ArtSource/hud (signed-distance icons and nine-slice metal, 2 px per HUD unit).

/// <summary>What a hovered control tells the tooltip.</summary>
public sealed class Tip {
    public string title,key,body,need,note;
    public double gas,ore,seconds;
    public readonly List<(string name,string from,string to)> rows=new();
    public void Clear(){title=key=body=need=note=null;gas=ore=seconds=0;rows.Clear();}
    public void Row(string name,string from,string to=null)=>rows.Add((name,from,to));
}

public static class Kit {
    static readonly Dictionary<string,Texture2D> cache=new();
    public static FontDefinition Head,Body;
    /// <summary>The narrow letters are set a little larger, so they read as big as the sizes given.</summary>
    public const float Narrow=1.14f;
    static bool ready;
    /// <summary>Loads Resources/path once. "Icons/x" is a painted tile, "Glyphs/x" a white symbol to tint.</summary>
    public static Texture2D Tex(string path){
        if(cache.TryGetValue(path,out var t)&&(t||t is null))return t;
        return cache[path]=Resources.Load<Texture2D>(path);
    }
    public static void Init(){
        if(ready&&Body.fontAsset)return;
        ready=true;
        // Two cuts of the game's own typeface (ArtSource/menu-ui/typeface.py). Inter only fills in letters they lack, such as those in foreign names.
        FontAsset Cut(string name){var f=Resources.Load<Font>("Fonts/"+name);if(!f)return null;try{return FontAsset.CreateFontAsset(f);}catch(Exception){return null;}}
        FontAsset head=Cut("NightfallHead"),body=Cut("NightfallText"),spare=Cut("Inter-SemiBold");
        foreach(var f in new[]{head,body})if(f&&spare)f.fallbackFontAssetTable=new List<FontAsset>{spare};
        Head=FontDefinition.FromSDFFont(head?head:spare);Body=FontDefinition.FromSDFFont(body?body:spare);
    }
    public static T At<T>(this T e,VisualElement parent,float x,float y,float w,float h)where T:VisualElement{
        var s=e.style;s.position=Position.Absolute;s.left=x;s.top=y;s.width=w;s.height=h;
        parent.Add(e);return e;
    }
    /// <summary>Absolute placement from any two edges. NaN leaves an edge free.</summary>
    public static T Pin<T>(this T e,VisualElement parent,float left,float top,float right,float bottom,float w=float.NaN,float h=float.NaN)where T:VisualElement{
        var s=e.style;s.position=Position.Absolute;
        if(!float.IsNaN(left))s.left=left;
        if(!float.IsNaN(top))s.top=top;
        if(!float.IsNaN(right))s.right=right;
        if(!float.IsNaN(bottom))s.bottom=bottom;
        if(!float.IsNaN(w))s.width=w;
        if(!float.IsNaN(h))s.height=h;
        parent.Add(e);return e;
    }
    public static T Fill<T>(this T e,VisualElement parent)where T:VisualElement=>e.Pin(parent,0,0,0,0);
    public static T Skin<T>(this T e,string panel,int slice,Color? tint=null)where T:VisualElement{
        var s=e.style;
        s.backgroundImage=Tex("Panels/"+panel);
        s.unitySliceLeft=s.unitySliceRight=s.unitySliceTop=s.unitySliceBottom=slice;
        s.unitySliceScale=.5f;
        if(tint.HasValue)s.unityBackgroundImageTintColor=tint.Value;
        return e;
    }
    public static T Image<T>(this T e,string path,Color? tint=null)where T:VisualElement{
        e.style.backgroundImage=Tex(path);
        e.style.unityBackgroundImageTintColor=tint??Color.white;
        return e;
    }
    public static T Ghost<T>(this T e)where T:VisualElement{e.pickingMode=PickingMode.Ignore;return e;}
    public static void Show(this VisualElement e,bool on){
        var want=on?DisplayStyle.Flex:DisplayStyle.None;
        if(e.style.display!=want)e.style.display=want;
    }
    public static bool Shown(this VisualElement e)=>e.style.display!=DisplayStyle.None;
    public static VisualElement Icon(VisualElement parent,string path,float x,float y,float size,Color? tint=null)=>
        new VisualElement().Ghost().Image(path,tint).At(parent,x,y,size,size);
    public static Txt Text(VisualElement parent,string text,float x,float y,float w,float size,Color color,TextAnchor align=TextAnchor.MiddleLeft,bool head=false,float h=0){
        var t=new Txt(size,color,align,head);
        t.At(parent,x,y,w,h>0?h:size*1.35f);t.Set(text);return t;
    }
    /// <summary>Stacks the window skin on itself, so bright scenery cannot disturb the text.</summary>
    public static T Solid<T>(this T e)where T:VisualElement{
        for(int i=0;i<2;i++)e.Insert(0,new VisualElement().Ghost().Skin("menu",56).Fill(e));
        return e;
    }
    /// <summary>A strip of colour that fades out at both ends.</summary>
    public static T Band<T>(this T e,Color c)where T:VisualElement{
        for(int i=0;i<2;i++){
            var half=new VisualElement().Ghost().Image("Panels/fade",c);var s=half.style;
            s.position=Position.Absolute;s.top=s.bottom=0;s.width=Length.Percent(50);
            if(i==0){s.left=0;s.scale=new Scale(new Vector2(-1,1));}else s.left=Length.Percent(50);
            e.Insert(0,half);
        }
        return e;
    }
    public static string Compact(double v){
        double a=Math.Abs(v);
        // Always down: 999,999 is not a million yet, and a price must not look affordable too early.
        string Cut(double unit,double part,string format,string mark)=>(Math.Truncate(v/unit*part+Math.Sign(v)*1e-7)/part).ToString(format)+mark;
        if(a>=1e9)return Cut(1e9,100,"0.##","B");
        if(a>=1e6)return Cut(1e6,100,"0.##","M");
        if(a>=1e5)return Cut(1e3,1,"0","k");
        if(a>=1e4)return Cut(1e3,10,"0.#","k");
        return Math.Floor(v).ToString("N0");
    }
    /// <summary>Small rates keep their decimals.</summary>
    public static string Rate(double v)=>Math.Abs(v)<100?v.ToString("0.##"):Compact(v);
    static readonly string[] clocks=new string[60*100];
    public static string Clock(double seconds){
        int s=Math.Max(0,(int)seconds);
        if(s>=clocks.Length)return s/60+":"+(s%60).ToString("00");
        return clocks[s]??=(s/60).ToString("0")+":"+(s%60).ToString("00");
    }
    static readonly string[] numbers=new string[1000];
    public static string Int(int n)=>(uint)n<1000?numbers[n]??=n.ToString():n.ToString("N0");
    public static Color Fade(this Color c,float a){c.a=a;return c;}
}

/// <summary>Label that only touches the text engine when its content changes.</summary>
public sealed class Txt:Label {
    string last;Color tone;double number=double.NaN;string suffix;
    public Txt(float size,Color color,TextAnchor align,bool head){
        pickingMode=PickingMode.Ignore;
        var s=style;
        s.unityFontDefinition=head?Kit.Head:Kit.Body;
        s.fontSize=size*Kit.Narrow;s.color=tone=color;s.unityTextAlign=align;
        s.marginLeft=s.marginRight=s.marginTop=s.marginBottom=s.paddingLeft=s.paddingRight=s.paddingTop=s.paddingBottom=0;
        s.whiteSpace=WhiteSpace.Pre;s.overflow=Overflow.Visible;
        s.textShadow=new TextShadow{offset=new Vector2(0,1.2f),blurRadius=1.5f,color=new Color(0,0,0,.75f)};
    }
    public void Set(string value){
        number=double.NaN;
        if(last==value)return;
        text=last=value;
    }
    public void Set(string value,Color color){Set(value);Tone(color);}
    public void Tone(Color color){if(tone!=color)style.color=tone=color;}
    /// <summary>Formats only when the shown whole number changes.</summary>
    public void Num(double value,string after="",string before=""){
        value=Math.Floor(value);
        if(number==value&&suffix==after)return;
        Set(before+Kit.Compact(value)+after);number=value;suffix=after;
    }
    public Txt Wrap(){style.whiteSpace=WhiteSpace.Normal;style.unityTextAlign=TextAnchor.UpperLeft;return this;}
}

/// <summary>Batched coloured quads and lines, redrawn when Commit is called.</summary>
public sealed class Quads:VisualElement {
    readonly List<Vector2> points=new(1024);
    readonly List<Color32> tints=new(256);
    bool drawn;
    public Quads(){pickingMode=PickingMode.Ignore;generateVisualContent+=Draw;}
    public void Clean(){points.Clear();tints.Clear();}
    public void Commit(){
        if(points.Count==0&&!drawn)return;
        drawn=points.Count>0;MarkDirtyRepaint();
    }
    public void Box(float x,float y,float w,float h,Color32 c){
        points.Add(new(x,y));points.Add(new(x+w,y));points.Add(new(x+w,y+h));points.Add(new(x,y+h));tints.Add(c);
    }
    public void Quad(Vector2 a,Vector2 b,Vector2 c,Vector2 e,Color32 tint){
        var u=b-a;var v=e-a;
        if(u.x*v.y-u.y*v.x<0)(b,e)=(e,b);
        points.Add(a);points.Add(b);points.Add(c);points.Add(e);tints.Add(tint);
    }
    public void Line(Vector2 a,Vector2 b,float width,Color32 c){
        var n=b-a;float l=n.magnitude;if(l<.01f)return;
        n=new Vector2(-n.y,n.x)*(width*.5f/l);
        Quad(a+n,b+n,b-n,a-n,c);
    }
    public void Ring(Vector2 at,float r,float width,Color32 c,int n=24){
        var a=at+new Vector2(r,0);
        for(int i=1;i<=n;i++){
            float q=i*Mathf.PI*2/n;var b=at+r*new Vector2(Mathf.Cos(q),Mathf.Sin(q));
            Line(a,b,width,c);a=b;
        }
    }
    public void Frame(Rect r,float w,Color32 c){
        Box(r.x,r.y,r.width,w,c);Box(r.x,r.yMax-w,r.width,w,c);Box(r.x,r.y+w,w,r.height-2*w,c);Box(r.xMax-w,r.y+w,w,r.height-2*w,c);
    }
    void Draw(MeshGenerationContext context){
        int left=tints.Count,at=0;
        while(left>0){
            int n=Mathf.Min(left,12000);
            var mesh=context.Allocate(n*4,n*6);
            for(int i=0;i<n;i++)for(int k=0;k<4;k++){
                var p=points[(at+i)*4+k];
                mesh.SetNextVertex(new Vertex{position=new Vector3(p.x,p.y,Vertex.nearZ),tint=tints[at+i]});
            }
            for(int i=0;i<n;i++){
                int b=i*4;
                mesh.SetNextIndex((ushort)b);mesh.SetNextIndex((ushort)(b+1));mesh.SetNextIndex((ushort)(b+2));
                mesh.SetNextIndex((ushort)b);mesh.SetNextIndex((ushort)(b+2));mesh.SetNextIndex((ushort)(b+3));
            }
            at+=n;left-=n;
        }
    }
}

/// <summary>Clockwise cooldown shade over a square icon.</summary>
public sealed class Sweep:VisualElement {
    float left;
    public Sweep(){pickingMode=PickingMode.Ignore;generateVisualContent+=Draw;}
    public void Set(float remaining){
        remaining=Mathf.Clamp01(remaining);
        if(Mathf.Abs(remaining-left)<.004f&&(remaining>0)==(left>0))return;
        left=remaining;MarkDirtyRepaint();
    }
    void Draw(MeshGenerationContext context){
        if(left<=0)return;
        var r=contentRect;var c=r.center;float h=r.width*.5f;
        const int n=32;
        var mesh=context.Allocate(n+2,n*3);
        var shade=new Color32(3,7,12,190);
        mesh.SetNextVertex(new Vertex{position=new Vector3(c.x,c.y,Vertex.nearZ),tint=shade});
        for(int i=0;i<=n;i++){
            float a=Mathf.PI*2*(1-left+left*i/n);
            var v=new Vector2(Mathf.Sin(a),-Mathf.Cos(a));
            v*=h/Mathf.Max(Mathf.Abs(v.x),Mathf.Abs(v.y));
            mesh.SetNextVertex(new Vertex{position=new Vector3(c.x+v.x,c.y+v.y,Vertex.nearZ),tint=shade});
        }
        for(int i=0;i<n;i++){mesh.SetNextIndex(0);mesh.SetNextIndex((ushort)(i+1));mesh.SetNextIndex((ushort)(i+2));}
    }
}

/// <summary>Recessed bar with a gloss fill, a slower trail that shows what was just lost, and text.</summary>
public sealed class Bar:VisualElement {
    readonly VisualElement fill,trail;
    public readonly Txt text;
    float shown=-1,ghost=-1;Color tone;
    public Bar(Color color,float size=14){
        pickingMode=PickingMode.Ignore;
        this.Skin("trough",8);
        var well=new VisualElement().Ghost().Pin(this,2,2,2,2);
        trail=new VisualElement().Ghost().Pin(well,0,0,float.NaN,0);trail.style.backgroundColor=new Color(1,.86f,.62f,.75f);
        fill=new VisualElement().Ghost().Image("Panels/fill",tone=color).Pin(well,0,0,float.NaN,0);
        text=new Txt(size,Color.white,TextAnchor.MiddleCenter,false).Fill(this);
        // Darker behind the number, so it reads over a bright bar and its cuts.
        text.style.textShadow=new TextShadow{offset=new Vector2(0,1),blurRadius=3,color=new Color(0,0,0,1)};
    }
    public void Set(float value,Color? color=null){
        value=float.IsNaN(value)?0:Mathf.Clamp01(value);
        if(color.HasValue&&color.Value!=tone)fill.style.unityBackgroundImageTintColor=tone=color.Value;
        if(Mathf.Abs(value-shown)>.0005f){fill.style.width=Length.Percent(value*100);shown=value;}
        float next=ghost<value?value:Mathf.MoveTowards(ghost,value,Mathf.Max(.12f,(ghost-value)*2.5f)*Time.unscaledDeltaTime);
        if(Mathf.Abs(next-ghost)>.0005f||next==value&&ghost!=value){trail.style.width=Length.Percent(next*100);ghost=next;}
    }
    public void Snap(){ghost=-1;}
}

/// <summary>Square command button: painted icon, hotkey, cooldown, charges and states.</summary>
public sealed class Tile:VisualElement {
    readonly VisualElement art,frame,glow;
    readonly Sweep sweep;
    readonly Txt key,count,wait,mark;
    public Action<Tile> click,alternate;
    /// <summary>Fills the tooltip while hovered.</summary>
    public Action<Tile,Tip> tip;
    public int index;
    public bool hot,down;
    bool empty=true,locked,on;
    string icon,skin;
    public static Tile Hovered;
    public Tile(float size){
        style.width=style.height=size;
        style.transitionProperty=new List<StylePropertyName>{new("scale")};style.transitionDuration=new List<TimeValue>{new(90,TimeUnit.Millisecond)};
        style.transitionTimingFunction=new List<EasingFunction>{new(EasingMode.EaseOutCubic)};
        glow=new VisualElement().Ghost().Image("Panels/glow",new Color(1,.75f,.3f,0)).Pin(this,-size*.28f,-size*.28f,-size*.28f,-size*.28f);
        art=new VisualElement().Ghost().Pin(this,1,1,1,1);
        sweep=new Sweep().Pin(this,2,2,2,2);
        frame=new VisualElement().Ghost().Pin(this,0,0,0,0);
        float s=size/76;
        key=new Txt(15*Mathf.Max(.95f,s),Color.white,TextAnchor.UpperLeft,true).Pin(this,3*s,3*s,float.NaN,float.NaN);
        key.style.paddingLeft=key.style.paddingRight=4*s;key.style.borderBottomRightRadius=5*s;
        count=new Txt(17*Mathf.Max(.9f,s),Color.white,TextAnchor.LowerRight,true).Pin(this,float.NaN,float.NaN,6*s,3*s);
        mark=new Txt(14*Mathf.Max(.9f,s),new Color(.8f,.9f,.95f),TextAnchor.LowerLeft,false).Pin(this,6*s,float.NaN,float.NaN,3*s);
        wait=new Txt(26*Mathf.Max(.8f,s),Color.white,TextAnchor.MiddleCenter,true).Fill(this);
        RegisterCallback<PointerEnterEvent>(e=>{hot=true;Hovered=this;if(!empty&&click!=null)HudCue.Hover();Restyle();});
        RegisterCallback<PointerLeaveEvent>(e=>{hot=down=false;if(Hovered==this)Hovered=null;Restyle();});
        RegisterCallback<PointerDownEvent>(e=>{if(empty)return;down=true;Restyle();e.StopPropagation();});
        RegisterCallback<PointerUpEvent>(e=>{
            bool was=down;down=false;Restyle();
            if(empty||!was)return;
            if(e.button==1)alternate?.Invoke(this);else if(e.button==0)Fire();
            e.StopPropagation();
        });
        RegisterCallback<DetachFromPanelEvent>(e=>{if(Hovered==this)Hovered=null;});
        Restyle();
    }
    public void Fire(){if(!empty)click?.Invoke(this);}
    public void Empty(){
        if(empty&&icon==null)return;
        empty=true;icon=null;locked=on=false;cooling=false;art.style.backgroundImage=StyleKeyword.None;
        key.style.backgroundColor=Color.clear;
        key.Set("");count.Set("");wait.Set("");mark.Set("");sweep.Set(0);Pulse(0);Restyle();
    }
    /// <summary>path is relative to Resources.</summary>
    public void Put(string path,string hotkey="",bool isLocked=false,bool active=false,string badge="",string corner=""){
        bool fresh=icon!=path;
        if(fresh){icon=path;cooling=false;art.Image(path);}
        key.Set(hotkey);count.Set(badge);mark.Set(corner);
        key.style.backgroundColor=hotkey==""?Color.clear:new Color(.01f,.03f,.04f,.78f);
        if(fresh||empty||locked!=isLocked||on!=active){empty=false;locked=isLocked;on=active;Restyle();}
    }
    bool cooling;VisualElement shine;
    public void Wait(float left,float total){
        if(left<=0&&cooling&&!empty){cooling=false;Shine();}
        if(left>.4f)cooling=true;
        sweep.Set(total>0?left/total:0);
        wait.Set(left>0?left<1?(Mathf.Ceil(left*10)*.1f).ToString("0.0"):Kit.Int(Mathf.CeilToInt(left)):"");
    }
    /// <summary>A bright blink that dies away: the ability is back.</summary>
    void Shine(){
        if(shine==null){shine=new VisualElement().Ghost().Pin(this,0,0,0,0);shine.Skin("slot_ready",20);}
        float born=Time.unscaledTime;shine.style.opacity=1;
        shine.schedule.Execute(()=>{float k=1-(Time.unscaledTime-born)/.55f;shine.style.opacity=k<=0?0:k*k;}).Every(16).Until(()=>Time.unscaledTime-born>.6f);
    }
    VisualElement lifeBed,life;
    /// <summary>Thin life strip along the bottom edge.</summary>
    public void Health(float part){
        if(life==null){
            lifeBed=new VisualElement().Ghost().Pin(this,5,float.NaN,5,4,float.NaN,5);lifeBed.style.backgroundColor=new Color(0,0,0,.8f);
            life=new VisualElement().Ghost().Pin(lifeBed,1,1,float.NaN,1);
        }
        lifeBed.Show(part>=0);
        part=Mathf.Clamp01(part);life.style.width=Length.Percent(part*97);
        life.style.backgroundColor=part<.28f?new Color(1,.25f,.15f):part<.6f?new Color(1,.75f,.25f):new Color(.3f,1,.6f);
    }
    /// <summary>Slides the picture into its frame. The button itself works all the while.</summary>
    public void Arrive(float wait,float dx,float dy){
        void At(float p){art.style.opacity=.15f+.85f*p;art.style.translate=new Translate(dx*(1-p),dy*(1-p));}
        At(0);Motion.Play(this,5,.13f,At,wait);
    }
    float pulse;
    public void Pulse(float amount){
        if(pulse==amount)return;
        pulse=amount;glow.style.unityBackgroundImageTintColor=new Color(1,.75f,.3f,amount);
    }
    void Restyle(){
        string want=empty?"slot_empty":down?"slot_down":on?"slot_on":locked?"slot_off":hot?"slot_hover":"slot";
        if(skin!=want)frame.Skin(skin=want,20);
        // What cannot be used now steps back as a grey picture.
        style.scale=new Scale(Vector2.one*(empty?1:down?.93f:hot?1.05f:1));
        art.style.unityBackgroundImageTintColor=locked&&!empty?new Color(.64f,.67f,.70f):Color.white;
        key.Tone(locked&&!empty?new Color(.55f,.6f,.65f):on?new Color(1,.85f,.5f):Color.white);
    }
}

/// <summary>Wide text button.</summary>
public sealed class Push:VisualElement {
    readonly Txt label,side;
    readonly VisualElement icon;
    public Action click;
    public Action<Tip> tip;
    public static Push Hovered;
    readonly bool red;
    bool hot,down,on,off;
    string skin;
    public Push(string text,Action click,float size=20,string glyph=null,bool danger=false){
        this.click=click;red=danger;
        float x=glyph!=null?52:22;
        label=new Txt(size,Color.white,TextAnchor.MiddleLeft,true).Pin(this,x,0,10,0);label.Set(text);
        side=new Txt(size*.8f,new Color(.6f,.72f,.8f),TextAnchor.MiddleRight,false).Pin(this,10,0,18,0);
        if(glyph!=null){
            icon=new VisualElement().Ghost().Image("Glyphs/"+glyph,new Color(.7f,.85f,.92f));
            icon.Pin(this,17,float.NaN,float.NaN,float.NaN,24,24);icon.style.top=Length.Percent(50);icon.style.marginTop=-12;
        }
        RegisterCallback<PointerEnterEvent>(e=>{hot=true;Hovered=this;if(!off)HudCue.Hover();Restyle();});
        RegisterCallback<PointerLeaveEvent>(e=>{hot=down=false;if(Hovered==this)Hovered=null;Restyle();});
        RegisterCallback<PointerDownEvent>(e=>{if(e.button!=0)return;down=true;Restyle();e.StopPropagation();});
        RegisterCallback<PointerUpEvent>(e=>{bool was=down;down=false;Restyle();if(was)Fire();e.StopPropagation();});
        RegisterCallback<DetachFromPanelEvent>(e=>{hot=down=false;if(Hovered==this)Hovered=null;Restyle();});
        Restyle();
    }
    public void Fire(){if(off){HudCue.Error();return;}HudCue.Click();click?.Invoke();}
    public Push Center(){label.style.left=10;label.style.unityTextAlign=TextAnchor.MiddleCenter;return this;}
    /// <summary>Moves the label up to make room for a second line.</summary>
    public void Lift(float by){label.style.bottom=by*2;}
    public void Set(string text,string right=null){label.Set(text);if(right!=null)side.Set(right);}
    public void On(bool value){if(on!=value){on=value;Restyle();}}
    public void Off(bool value){if(off!=value){off=value;Restyle();}}
    void Restyle(){
        string want=off?"btn_off":down?"btn_down":on?"btn_on":red?hot?"btn_red_hover":"btn_red":hot?"btn_hover":"btn";
        if(skin!=want)this.Skin(skin=want,24);
        label.Tone(off?new Color(.42f,.48f,.54f):on?new Color(1,.9f,.68f):Color.white);
        if(icon!=null)icon.style.unityBackgroundImageTintColor=off?new Color(.35f,.4f,.45f):on?new Color(1,.8f,.4f):hot?Color.white:new Color(.55f,.88f,.95f);
    }
}

/// <summary>Labelled 0..1 slider.</summary>
public sealed class Slide:VisualElement {
    readonly VisualElement fill,knob;readonly Txt value;
    readonly Action<float> changed;readonly Func<float,string> format;
    bool held;float at;
    public Slide(string name,float start,Action<float> changed,Func<float,string> format=null){
        this.changed=changed;this.format=format??(v=>Mathf.RoundToInt(v*100)+"%");
        Kit.Text(this,name,0,0,240,17,new Color(.8f,.87f,.91f),TextAnchor.MiddleLeft,false,34);
        var track=new VisualElement().Pin(this,230,7,76,float.NaN,float.NaN,20);
        var bed=new VisualElement().Ghost().Skin("trough",8).Pin(track,0,5,0,float.NaN,float.NaN,10);
        fill=new VisualElement().Ghost().Image("Panels/fill",new Color(.25f,.85f,.95f)).Pin(bed,2,2,float.NaN,2);
        knob=new VisualElement().Ghost().Skin("btn_hover",24).Pin(track,0,0,float.NaN,float.NaN,16,20);knob.style.marginLeft=-8;
        value=new Txt(16,new Color(.75f,.92f,1),TextAnchor.MiddleRight,false).Pin(this,float.NaN,0,0,float.NaN,68,34);
        void Move(float x){Put(x/Mathf.Max(1,track.layout.width));this.changed(at);}
        track.RegisterCallback<PointerDownEvent>(e=>{held=true;track.CapturePointer(e.pointerId);Move(e.localPosition.x);e.StopPropagation();});
        track.RegisterCallback<PointerMoveEvent>(e=>{if(held)Move(e.localPosition.x);});
        track.RegisterCallback<PointerUpEvent>(e=>{if(!held)return;held=false;track.ReleasePointer(e.pointerId);HudCue.Toggle();});
        Put(start);
    }
    public void Put(float v){
        at=Mathf.Clamp01(v);
        fill.style.width=Length.Percent(at*99);knob.style.left=Length.Percent(at*100);value.Set(format(at));
    }
}

/// <summary>One place for interface sounds.</summary>
public static class HudCue {
    public static void Hover()=>Sound.Hover();
    public static void Click()=>Sound.Click();
    public static void Error()=>Sound.Error();
    public static void Open()=>Sound.Open();
    public static void Close()=>Sound.Close();
    public static void Toggle()=>Sound.Toggle();
    public static void Mode()=>Sound.Mode();
    public static void Learn()=>Sound.Learn();
}
