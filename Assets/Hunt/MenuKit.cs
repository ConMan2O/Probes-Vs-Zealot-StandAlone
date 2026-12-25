using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

// Motion, light and the controls of the menu screens. White nine-slice parts (ArtSource/menu-ui) are tinted and
// layered here, so every state is a blend and nothing jumps from one picture to the next.

/// <summary>Short eased movements. One element can run several lanes; a new move on a lane replaces the old one.</summary>
public static class Motion {
    sealed class Run { public VisualElement who;public int lane;public float wait,time,at;public Action<float> step;public Action done;public bool ease; }
    static readonly List<Run> runs=new();
    public static void Play(VisualElement who,int lane,float time,Action<float> step,float wait=0,Action done=null,bool ease=true){
        Stop(who,lane);
        runs.Add(new Run{who=who,lane=lane,time=Mathf.Max(.001f,time),wait=wait,step=step,done=done,ease=ease});
    }
    public static void Stop(VisualElement who,int lane){
        for(int i=runs.Count-1;i>=0;i--)if(runs[i].who==who&&runs[i].lane==lane)runs.RemoveAt(i);
    }
    /// <summary>Long frames count as short ones, so a hitch never swallows a movement.</summary>
    public static void Tick(){
        float dt=Mathf.Min(Time.unscaledDeltaTime,.04f);
        for(int i=0;i<runs.Count;i++){
            var r=runs[i];
            if(r.who.panel==null){runs.RemoveAt(i--);continue;}
            r.at+=dt;if(r.at<r.wait)continue;
            float p=Mathf.Clamp01((r.at-r.wait)/r.time);
            if(p>=1)runs.RemoveAt(i--);
            r.step(r.ease?1-(1-p)*(1-p)*(1-p):p);
            if(p>=1)r.done?.Invoke();
        }
    }
    public static T Enter<T>(this T e,float wait=0,float dx=26,float dy=0,float time=.24f)where T:VisualElement{
        e.style.opacity=0;e.style.translate=new Translate(dx,dy);
        Play(e,0,time,p=>{e.style.opacity=p;e.style.translate=new Translate(dx*(1-p),dy*(1-p));},wait);
        return e;
    }
    /// <summary>Fades out from wherever it is, takes no more clicks and removes itself.</summary>
    public static void Leave(this VisualElement e,float dx=-22,float dy=0,float time=.14f){
        var wall=new VisualElement();wall.style.position=Position.Absolute;wall.style.left=wall.style.top=wall.style.right=wall.style.bottom=0;e.Add(wall);
        float from=e.style.opacity.keyword==StyleKeyword.Undefined?e.style.opacity.value:1;
        Play(e,0,time,p=>{e.style.opacity=from*(1-p);e.style.translate=new Translate(dx*p,dy*p);},0,e.RemoveFromHierarchy);
    }
}

public static class Ink {
    public static readonly Color teal=new(.27f,.88f,.98f),ember=new(1,.40f,.17f),gold=new(1,.78f,.38f),red=new(1,.30f,.22f),
        white=new(.95f,.98f,1),text=new(.77f,.86f,.91f),dim=new(.50f,.62f,.69f),deep=new(.012f,.030f,.045f);
    /// <summary>Capitals with air between them.</summary>
    public static Txt Caps(VisualElement to,string text,float x,float y,float w,float size,Color c,TextAnchor align=TextAnchor.MiddleLeft,float h=0,float air=.14f){
        var t=Kit.Text(to,text.ToUpperInvariant(),x,y,w,size,c,align,true,h);t.style.letterSpacing=size*air;return t;
    }
    public static Txt Say(VisualElement to,string text,float x,float y,float w,float size,Color c,TextAnchor align=TextAnchor.MiddleLeft,float h=0)=>Kit.Text(to,text,x,y,w,size,c,align,false,h);
    /// <summary>Several lines of text.</summary>
    public static Txt Tell(VisualElement to,string text,float x,float y,float w,float h,float size,Color c){
        var t=Kit.Text(to,text,x,y,w,size,c,TextAnchor.UpperLeft,false,h);t.style.whiteSpace=WhiteSpace.Normal;return t;
    }
    public static VisualElement Part(string art,int slice)=>new VisualElement().Ghost().Skin(art,slice);
}

/// <summary>A band of colour stops, across or down, optionally leaning. Blends softly, so no stop shows as a line.</summary>
public sealed class Grad:VisualElement {
    readonly float[] at;readonly Color[] tone;readonly bool down;readonly float lean;
    /// <summary>For shades of night: even steps to the eye although the blending is linear.</summary>
    public bool night;
    public Grad(bool down,float lean,params (float at,Color c)[] stops){
        pickingMode=PickingMode.Ignore;this.down=down;this.lean=lean;at=new float[stops.Length];tone=new Color[stops.Length];
        for(int i=0;i<stops.Length;i++){at[i]=stops[i].at;tone[i]=stops[i].c;}
        generateVisualContent+=Draw;
    }
    public Grad(bool down,params (float at,Color c)[] stops):this(down,0,stops){}
    public Grad Set(int i,Color c){if(tone[i]!=c){tone[i]=c;MarkDirtyRepaint();}return this;}
    public Color this[int i]=>tone[i];
    // Night goes on in two thin coats: near black, one coat has too few steps and shows edges.
    void Draw(MeshGenerationContext g){Coat(g);if(night)Coat(g);}
    void Coat(MeshGenerationContext g){
        float w=contentRect.width,h=contentRect.height;if(!(w>0&&h>0))return;
        const int fine=16;int n=(at.Length-1)*fine+1;var m=g.Allocate(n*2,(n-1)*6);
        for(int i=0;i<n;i++){
            int k=Mathf.Min(i/fine,at.Length-2);float f=(i-k*fine)/(float)fine,x=Mathf.Lerp(at[k],at[k+1],f);
            f=f*f*(3-2*f);var c=Color.Lerp(tone[k],tone[k+1],f);
            if(night)c.a=1-Mathf.Pow(Mathf.Lerp(Mathf.Pow(1-tone[k].a,1/2.2f),Mathf.Pow(1-tone[k+1].a,1/2.2f),f),1.1f);
            Vector3 a=down?new(0,x*h,Vertex.nearZ):new(x*w+lean*h,0,Vertex.nearZ),b=down?new(w,x*h,Vertex.nearZ):new(x*w,h,Vertex.nearZ);
            m.SetNextVertex(new Vertex{position=a,tint=c});m.SetNextVertex(new Vertex{position=b,tint=c});
        }
        for(int i=0;i<n-1;i++){
            ushort a=(ushort)(i*2),b=(ushort)(a+1),c=(ushort)(a+2),e=(ushort)(a+3);
            if(down){m.SetNextIndex(a);m.SetNextIndex(b);m.SetNextIndex(e);m.SetNextIndex(a);m.SetNextIndex(e);m.SetNextIndex(c);}
            else{m.SetNextIndex(a);m.SetNextIndex(c);m.SetNextIndex(e);m.SetNextIndex(a);m.SetNextIndex(e);m.SetNextIndex(b);}
        }
    }
}

/// <summary>A word in metal, "wordmark", "victory" or "defeat". It is drawn in from the left by a line of light, and a glint crosses it now and then.</summary>
public sealed class Wordmark:VisualElement {
    public const float Aspect=1108f/352;
    public static float Wide(bool won)=>(won?894f:800f)/352;
    float drawn=1,glint=-1,heat;
    readonly string art;
    public Wordmark(string art="wordmark"){this.art="Panels/"+art;pickingMode=PickingMode.Ignore;generateVisualContent+=Draw;}
    public void DrawIn(float time,float wait=0){
        drawn=0;glint=-1;MarkDirtyRepaint();
        Motion.Play(this,20,time,p=>{drawn=p;MarkDirtyRepaint();},wait,()=>{drawn=1;Motion.Play(this,22,.7f,p=>{heat=.55f*(1-p);MarkDirtyRepaint();});},false);
    }
    public void Glint(){Motion.Play(this,21,1.5f,p=>{glint=p<1?p*1.4f-.2f:-1;MarkDirtyRepaint();},0,null,false);}
    static float Step(float a,float b,float x){x=Mathf.Clamp01((x-a)/(b-a));return x*x*(3-2*x);}
    void Draw(MeshGenerationContext g){
        float w=contentRect.width,h=contentRect.height;if(!(w>0&&h>0))return;
        float front=drawn*1.35f-.12f;
        Sheet(g,Kit.Tex(art),w,h,u=>drawn>=1?1:Step(front,front-.16f,u));
        if(drawn>0&&drawn<1||glint>=0||heat>0)Sheet(g,Kit.Tex(art+"_hot"),w,h,u=>{
            float a=heat;
            if(drawn<1){float q=(u-front+.07f)/.075f;a+=Mathf.Exp(-q*q);}
            if(glint>=0){float q=(u-glint)/.045f;a+=.95f*Mathf.Exp(-q*q);}
            return Mathf.Clamp01(a);
        });
    }
    static void Sheet(MeshGenerationContext g,Texture2D art,float w,float h,Func<float,float> alpha){
        if(!art)return;
        const int n=72;const float slant=.05f;
        var m=g.Allocate((n+1)*2,n*6,art);var r=m.uvRegion;
        for(int i=0;i<=n;i++)for(int k=0;k<2;k++){
            float u=(float)i/n;
            m.SetNextVertex(new Vertex{position=new Vector3(u*w,k*h,Vertex.nearZ),tint=new Color(1,1,1,alpha(u-(k==0?slant:-slant))),uv=new Vector2(r.x+u*r.width,r.y+(1-k)*r.height)});
        }
        for(int i=0;i<n;i++){
            ushort a=(ushort)(i*2),b=(ushort)(a+1),c=(ushort)(a+2),e=(ushort)(a+3);
            m.SetNextIndex(a);m.SetNextIndex(c);m.SetNextIndex(e);m.SetNextIndex(a);m.SetNextIndex(e);m.SetNextIndex(b);
        }
    }
}

/// <summary>Round glow without a texture, so it stays smooth at any size.</summary>
public sealed class Orb:VisualElement {
    readonly Color tone;
    /// <summary>A faint tint has too few steps and shows rings, so the same light is drawn as a darker tone with more cover.</summary>
    public Orb(Color tone){float k=Mathf.Pow(tone.a/.9f,1/2.2f);this.tone=new Color(tone.r*k,tone.g*k,tone.b*k,.9f);pickingMode=PickingMode.Ignore;generateVisualContent+=Draw;}
    void Draw(MeshGenerationContext g){
        var r=contentRect;if(!(r.width>0))return;
        const int rings=20,arms=64;var m=g.Allocate((rings+1)*arms,rings*arms*6);
        for(int i=0;i<=rings;i++){
            float q=(float)i/rings,a=1-q*q;var c=tone;c.a*=a*a*(1-q);
            for(int k=0;k<arms;k++){float w=k*Mathf.PI*2/arms;m.SetNextVertex(new Vertex{position=new Vector3(r.center.x+Mathf.Cos(w)*q*r.width/2,r.center.y+Mathf.Sin(w)*q*r.height/2,Vertex.nearZ),tint=c});}
        }
        for(int i=0;i<rings;i++)for(int k=0;k<arms;k++){
            int n=(k+1)%arms;ushort a=(ushort)(i*arms+k),b=(ushort)(i*arms+n),c=(ushort)(a+arms),e=(ushort)(b+arms);
            m.SetNextIndex(a);m.SetNextIndex(c);m.SetNextIndex(e);m.SetNextIndex(a);m.SetNextIndex(e);m.SetNextIndex(b);
        }
    }
}

/// <summary>Light under a curve: full at the line, gone at the floor.</summary>
public sealed class Underglow:VisualElement {
    readonly List<Vector2> points=new();readonly Color tone;readonly float reach;
    public Underglow(Color tone,float reach){this.tone=tone;this.reach=reach;pickingMode=PickingMode.Ignore;generateVisualContent+=Draw;}
    public void Set(List<Vector2> line){points.Clear();points.AddRange(line);MarkDirtyRepaint();}
    void Draw(MeshGenerationContext g){
        int n=points.Count;if(n<2)return;
        var m=g.Allocate(n*2,(n-1)*6);var none=tone;none.a=0;
        foreach(var p in points){m.SetNextVertex(new Vertex{position=new Vector3(p.x,p.y,Vertex.nearZ),tint=tone});m.SetNextVertex(new Vertex{position=new Vector3(p.x,Mathf.Min(contentRect.height,p.y+reach),Vertex.nearZ),tint=none});}
        for(int i=0;i<n-1;i++){ushort a=(ushort)(i*2),b=(ushort)(a+1),c=(ushort)(a+2),e=(ushort)(a+3);m.SetNextIndex(a);m.SetNextIndex(c);m.SetNextIndex(e);m.SetNextIndex(a);m.SetNextIndex(e);m.SetNextIndex(b);}
    }
}

/// <summary>Cut glass with a lit rim. Everything that can be clicked in the menus is one of these.</summary>
public class Pick:VisualElement {
    protected readonly VisualElement halo,fill,rim,edge;
    readonly VisualElement gate;Grad sheen;
    public Action click;public Action<bool> hover;
    public Color tone;
    /// <summary>How solid the resting glass is, and how loud its rim.</summary>
    public float body=.80f,line=.22f,warm=.04f;
    float heat,lit;bool hot,down,on,off;
    public bool Hot=>hot;
    public bool Selected=>on;
    public bool Blocked=>off;
    public Pick(Color tone,Action click=null){
        this.tone=tone;this.click=click;
        halo=Ink.Part("m_halo",64).Pin(this,-20,-20,-20,-20);
        fill=Ink.Part("m_fill",28).Pin(this,-2,-2,-2,-2);
        gate=new VisualElement().Ghost().Pin(this,1,1,1,1);gate.style.overflow=Overflow.Hidden;
        rim=Ink.Part("m_rim",28).Pin(this,-2,-2,-2,-2);
        edge=Ink.Part("m_edge",28).Pin(this,-2,-2,-2,-2);
        RegisterCallback<PointerEnterEvent>(_=>{Point(true);});
        RegisterCallback<PointerLeaveEvent>(_=>{down=false;Point(false);});
        RegisterCallback<PointerDownEvent>(e=>{if(e.button!=0)return;down=true;Paint();e.StopPropagation();});
        RegisterCallback<PointerUpEvent>(e=>{if(e.button!=0)return;bool was=down;down=false;Paint();if(was)Fire();e.StopPropagation();});
        RegisterCallback<DetachFromPanelEvent>(_=>{hot=down=false;heat=0;});
        Paint();
    }
    public virtual void Fire(){
        if(off){HudCue.Error();return;}
        if(click==null)return;
        HudCue.Click();Flash();click();
    }
    /// <summary>The pointer or the keyboard arrived or left.</summary>
    public void Point(bool now){
        if(hot==now)return;hot=now;hover?.Invoke(now);
        if(now&&!off&&click!=null){HudCue.Hover();Sweep();}
        float from=heat,to=now&&!off?1:0;Motion.Play(this,1,to>from?.12f:.22f,p=>{heat=Mathf.Lerp(from,to,p);Paint();});
    }
    public void On(bool value,bool quick=false){
        if(on==value)return;on=value;float from=lit,to=value?1:0;
        if(quick||panel==null){lit=to;Paint();return;}
        Motion.Play(this,2,.20f,p=>{lit=Mathf.Lerp(from,to,p);Paint();});
    }
    public void Off(bool value){if(off!=value){off=value;if(value)heat=0;Paint();}}
    /// <summary>A flash and a sweep of light, for something that just arrived.</summary>
    public void Shine(){Flash();Sweep();}
    void Sweep(){
        if(sheen==null)sheen=new Grad(false,.45f,(0,Color.clear),(.5f,Color.Lerp(tone,Color.white,.55f).Fade(.20f)),(1,Color.clear)).Pin(gate,0,0,float.NaN,0,110);
        float w=layout.width;if(!(w>0))return;
        Motion.Play(sheen,3,.16f+w*.0007f,p=>{sheen.style.translate=new Translate(-150+(w+180)*p,0);},0,null,false);
    }
    float flash;
    void Flash()=>Motion.Play(this,4,.35f,p=>{flash=1-p;Paint();});
    protected virtual void Paint(){
        if(edge==null)return;
        float glow=Mathf.Max(lit,heat*.62f),press=down?.7f:1;
        var bed=Color.Lerp(Ink.deep,tone,warm+.10f*lit+.06f*heat+.18f*flash)*press;
        fill.style.unityBackgroundImageTintColor=bed.Fade(1-Mathf.Pow(1-(off?.35f:Mathf.Lerp(body,Mathf.Min(1,body+.2f),glow)),2.2f));
        edge.style.unityBackgroundImageTintColor=Color.Lerp(new Color(.55f,.72f,.80f),tone,glow).Fade(off?line*.5f:Mathf.Lerp(line,.95f,glow));
        rim.style.unityBackgroundImageTintColor=tone.Fade(off?0:Mathf.Clamp01(.34f*lit+.20f*heat+.4f*flash));
        halo.style.unityBackgroundImageTintColor=tone.Fade(off?0:Mathf.Clamp01(.30f*lit+.13f*heat+.35f*flash));
        // It leans towards the pointer and gives way under a press, by the same few pixels at any width.
        float wide=layout.width;if(wide>40&&click!=null)style.scale=new Scale(Vector2.one*(1+(off?0:(heat*5-(down?9:0))/Mathf.Max(wide,150))));
        Restyle(heat,lit,off);
    }
    protected virtual void Restyle(float heat,float lit,bool off){}
}

/// <summary>Text button. The main one of a page glows gold.</summary>
public sealed class Btn:Pick {
    readonly Txt label;readonly VisualElement mark;readonly bool main;
    public Btn(string text,Action click,bool main=false,string glyph=null,float size=18,Color? tone=null):base(tone??(main?Ink.gold:Ink.teal),click){
        this.main=main;if(main){body=.95f;line=.8f;warm=.17f;}
        label=Ink.Caps(this,text,0,0,0,size,Ink.white,TextAnchor.MiddleCenter);label.Pin(this,glyph==null?0:34,0,glyph==null?0:34,0);label.style.width=label.style.height=StyleKeyword.Auto;
        if(glyph!=null){mark=new VisualElement().Ghost().Image(glyph.Contains("/")?glyph:"Glyphs/"+glyph).Pin(this,18,float.NaN,float.NaN,float.NaN,20,20);mark.style.top=Length.Percent(50);mark.style.marginTop=-10;}
        Paint();
    }
    public void Set(string text)=>label.Set(text.ToUpperInvariant());
    float beat;
    /// <summary>Slow breathing of the main button.</summary>
    public void Breathe(){
        if(!main||Blocked)return;
        beat=.5f+.5f*Mathf.Sin(Time.unscaledTime*2.4f);Paint();
    }
    protected override void Restyle(float heat,float lit,bool off){
        if(label==null)return;
        if(main&&!off){fill.style.unityBackgroundImageTintColor=Color.Lerp(new Color(.93f,.51f,.10f),new Color(1,.73f,.28f),.12f*beat+.8f*heat);rim.style.unityBackgroundImageTintColor=tone.Fade(.22f+.10f*beat+.30f*heat);halo.style.unityBackgroundImageTintColor=tone.Fade(.10f+.10f*beat+.22f*heat);}
        var c=off?new Color(.38f,.46f,.51f):Color.Lerp(main?new Color(1,.93f,.78f):Ink.text,Color.white,heat);
        if(main&&!off){c=new Color(.06f,.044f,.022f);label.style.textShadow=StyleKeyword.None;}
        label.Tone(c);if(mark!=null){mark.style.unityBackgroundImageTintColor=Color.Lerp(c,tone,.45f+.55f*heat*(main?0:1));mark.style.translate=new Translate(4*heat,0);}
    }
}

/// <summary>Cut metal selector, painted at the actual panel resolution.</summary>
sealed class SelectorPlate:VisualElement {
    public SelectorPlate(){
        pickingMode=PickingMode.Ignore;
        generateVisualContent+=context=>{
            var pen=context.painter2D;
            float w=contentRect.width,h=contentRect.height;
            if(w<48||h<18)return;
            void Plate(float y,float end,Color c){
                pen.fillColor=c;pen.BeginPath();pen.MoveTo(new Vector2(0,y));
                pen.LineTo(new Vector2(w,y));pen.LineTo(new Vector2(w,end-10));
                pen.LineTo(new Vector2(w-10,end));pen.LineTo(new Vector2(0,end));pen.ClosePath();pen.Fill();
            }
            Plate(0,h,new Color(.91f,.46f,.085f));
            Plate(0,h-3,new Color(1,.625f,.135f));
            pen.strokeColor=new Color(1,.86f,.53f);pen.lineWidth=1.5f;
            pen.BeginPath();pen.MoveTo(new Vector2(0,1));pen.LineTo(new Vector2(w,1));pen.Stroke();
            pen.strokeColor=new Color(.1f,.061f,.028f);pen.lineWidth=5;
            pen.BeginPath();pen.MoveTo(new Vector2(w-39,h*.5f-12));pen.LineTo(new Vector2(w-27,h*.5f));pen.LineTo(new Vector2(w-39,h*.5f+12));pen.Stroke();
        };
    }
}

public sealed class Nav:VisualElement {
    readonly Txt label;readonly VisualElement mark,gate;readonly Grad glow,line,sheen;
    readonly Color tone;readonly bool centred;
    readonly SelectorPlate plate;
    public readonly Action click;public Action<bool> hover;
    float heat;bool hot,down;
    public bool Hot=>hot;
    public Nav(string text,Action click,float size=31,bool danger=false,bool centred=false){
        this.click=click;this.centred=centred;tone=danger?Ink.red:Ink.ember;
        Color none=tone.Fade(0);
        glow=centred?new Grad(false,(0,none),(.5f,none),(1,none)).Pin(this,0,4,0,4):new Grad(false,(0,none),(.35f,none),(1,none)).Pin(this,-14,4,0,4);
        if(!centred)plate=new SelectorPlate().Pin(this,-14,5,0,5);
        gate=new VisualElement().Ghost().Pin(this,-14,4,0,4);gate.style.overflow=Overflow.Hidden;
        sheen=new Grad(false,.5f,(0,none),(.5f,Color.Lerp(tone,Color.white,.6f).Fade(.24f)),(1,none)).Pin(gate,0,0,float.NaN,0,120);sheen.style.translate=new Translate(-200,0);
        line=centred?new Grad(false,(0,none),(.5f,none),(1,none)).Pin(this,30,float.NaN,30,3,float.NaN,1.5f):new Grad(false,(0,none),(.5f,none),(1,none)).Pin(this,-14,float.NaN,0,3,float.NaN,1.5f);
        mark=new VisualElement().Ghost().Image("Panels/m_mark",none).Pin(this,-20,float.NaN,float.NaN,float.NaN,12,32);mark.style.top=Length.Percent(50);mark.style.marginTop=-16;
        label=Ink.Caps(this,text,0,0,0,size,Ink.text,centred?TextAnchor.MiddleCenter:TextAnchor.MiddleLeft,0,.12f);label.Pin(this,0,0,0,0);label.style.width=label.style.height=StyleKeyword.Auto;
        if(centred)mark.Show(false);
        else label.style.textShadow=StyleKeyword.None;
        RegisterCallback<PointerEnterEvent>(_=>Point(true));
        RegisterCallback<PointerLeaveEvent>(_=>{down=false;if(centred)Point(false);else Paint();});
        RegisterCallback<PointerDownEvent>(e=>{if(e.button==0){down=true;Paint();e.StopPropagation();}});
        RegisterCallback<PointerUpEvent>(e=>{if(e.button!=0)return;bool was=down;down=false;Paint();if(was)Fire();e.StopPropagation();});
        Paint();
    }
    public void Fire(){HudCue.Click();click();}
    public void Prime(){hot=true;heat=1;Paint();}
    public void Point(bool now){
        if(hot==now)return;hot=now;hover?.Invoke(now);
        if(now){HudCue.Hover();float w=Mathf.Max(200,layout.width);Motion.Play(sheen,3,.42f,p=>sheen.style.translate=new Translate(-160+(w+200)*p,0));}
        float from=heat,to=now?1:0;Motion.Play(this,1,to>from?.16f:.24f,p=>{heat=Mathf.Lerp(from,to,p);Paint();});
    }
    void Paint(){
        if(!centred){
            plate.style.opacity=heat;
            plate.style.scale=new Scale(new Vector2(down?.975f:1,down?.92f:1));
            plate.style.translate=new Translate(-16*(1-heat),0);
            label.style.translate=new Translate(12*heat,0);
            label.Tone(Color.Lerp(new Color(.95f,.93f,.88f),new Color(.065f,.045f,.022f),heat));
            return;
        }
        // A dark tone with much cover fades in finer steps than a faint bright one.
        float k=down?1.25f:1;var bed=new Color(tone.r*.6f,tone.g*.6f,tone.b*.6f);
        if(centred){glow.Set(1,bed.Fade(.62f*heat*k));line.Set(1,tone.Fade(.85f*heat));}
        else{glow.Set(0,bed.Fade(.95f*heat*k));glow.Set(1,bed.Fade(.62f*heat*k));glow.Set(2,bed.Fade(0));line.Set(0,tone.Fade(.9f*heat));line.Set(1,tone.Fade(.35f*heat));}
        mark.style.unityBackgroundImageTintColor=Color.Lerp(tone,Color.white,.35f).Fade(heat);mark.style.scale=new Scale(new Vector2(1,.35f+.65f*heat));
        label.style.translate=new Translate(centred?0:16*heat,0);label.Tone(Color.Lerp(Ink.text,Color.white,heat));
    }
}

/// <summary>Row of choices, one of them chosen.</summary>
public sealed class Segs:VisualElement {
    readonly Pick[] all;readonly Txt[] words;readonly Func<int> get;
    public Segs(string[] names,Func<int> get,Action<int> set,Color tone,float size=16){
        this.get=get;all=new Pick[names.Length];words=new Txt[names.Length];style.flexDirection=FlexDirection.Row;pickingMode=PickingMode.Ignore;
        for(int i=0;i<names.Length;i++){
            int n=i;var p=all[i]=new Pick(tone,()=>{set(n);Sync();});p.style.flexGrow=1;p.style.flexBasis=0;if(i>0)p.style.marginLeft=7;Add(p);
            words[i]=new Txt(size,Ink.text,TextAnchor.MiddleCenter,true).Fill(p);words[i].Set(names[i]);
        }
        Sync(true);
    }
    public void Sync(bool quick=false){int on=get();for(int i=0;i<all.Length;i++){all[i].On(i==on,quick);words[i].Tone(i==on?Color.white:Ink.dim);}}
}

/// <summary>Text tabs with a lit line that slides to the open one.</summary>
public sealed class Tabs:VisualElement {
    readonly Txt[] words;readonly float cell;readonly Grad line,selectedBand;int open=-1;
    readonly Action<int> selectPage;
    public void Cycle(int direction){
        int next=(open+words.Length+direction)%words.Length;
        HudCue.Click();Open(next);selectPage(next);
    }
    public Tabs(string[] names,float cell,Action<int> show,float size=18){
        selectPage=show;this.cell=cell;words=new Txt[names.Length];pickingMode=PickingMode.Ignore;
        var bed=new VisualElement().Ghost().Pin(this,0,float.NaN,0,0,float.NaN,1);bed.style.backgroundColor=new Color(.5f,.7f,.8f,.20f);
        selectedBand=new Grad(true,(0,Ink.gold.Fade(.015f)),(1,Ink.gold.Fade(.21f))).Pin(this,0,0,float.NaN,0,cell);
        line=new Grad(false,(0,Ink.gold.Fade(.3f)),(.5f,Ink.gold),(1,Ink.gold.Fade(.3f))).Pin(this,0,float.NaN,float.NaN,-1,cell,3);
        for(int i=0;i<names.Length;i++){
            int n=i;var b=new VisualElement().Pin(this,i*cell,0,float.NaN,0,cell);
            words[i]=Ink.Caps(b,names[i],0,0,cell,size,Ink.dim,TextAnchor.MiddleCenter);words[i].Pin(b,0,0,0,0);words[i].style.height=StyleKeyword.Auto;
            b.RegisterCallback<PointerEnterEvent>(_=>{if(n!=open){HudCue.Hover();words[n].Tone(Color.white);}});
            b.RegisterCallback<PointerLeaveEvent>(_=>{if(n!=open)words[n].Tone(Ink.dim);});
            b.RegisterCallback<PointerDownEvent>(e=>{if(e.button!=0||n==open)return;HudCue.Click();Open(n);show(n);e.StopPropagation();});
        }
    }
    public void Open(int n){
        float from=open<0?n:line.style.left.value.value/cell;open=n;
        for(int i=0;i<words.Length;i++)words[i].Tone(i==n?Color.white:Ink.dim);
        void Slide(float p){float x=Mathf.Lerp(from,n,p)*cell;line.style.left=x;selectedBand.style.left=x;}
        Motion.Play(this,5,.2f,Slide);Slide(0);
    }
}

/// <summary>On and off.</summary>
public sealed class Flip:VisualElement {
    readonly Pick bed;readonly VisualElement knob;readonly Txt word;float at;
    readonly Func<bool> get;
    public Flip(Func<bool> get,Action<bool> set){
        this.get=get;pickingMode=PickingMode.Ignore;
        word=new Txt(16,Ink.text,TextAnchor.MiddleRight,true).Pin(this,float.NaN,0,86,0,60);
        bed=new Pick(Ink.teal,()=>{set(!get());Sync();}).Pin(this,float.NaN,2,0,2,70);
        knob=new VisualElement().Ghost().Pin(bed,5,5,float.NaN,5,27);knob.Skin("m_fill",28);
        Sync(true);
    }
    public void Sync(bool quick=false){
        bool on=get();bed.On(on,quick);word.Set(on?"On":"Off",on?Color.white:Ink.dim);
        float from=at,to=on?1:0;void Put(float p){at=Mathf.Lerp(from,to,p);knob.style.left=5+33*at;knob.style.unityBackgroundImageTintColor=Color.Lerp(new Color(.36f,.46f,.52f),new Color(.80f,.98f,1),at);}
        if(quick)Put(1);else Motion.Play(this,6,.16f,Put);
    }
}

/// <summary>Arrow, value, arrow.</summary>
public sealed class Stepper:VisualElement {
    readonly Txt word;readonly Func<(string,Color)> read;
    public Stepper(Func<(string,Color)> read,Action<int> turn){
        this.read=read;pickingMode=PickingMode.Ignore;
        void Arrow(bool right){
            var p=new Pick(Ink.teal,()=>{turn(right?1:-1);Sync(right?14:-14);}).Pin(this,right?float.NaN:0,0,right?0:float.NaN,0,44);
            var a=new VisualElement().Ghost().Image("Panels/m_arrow",Ink.text).Fill(p);a.style.left=a.style.right=11;a.style.top=a.style.bottom=9;if(!right)a.style.scale=new Scale(new Vector2(-1,1));
            a.style.backgroundSize=new BackgroundSize(BackgroundSizeType.Contain);a.style.backgroundRepeat=new BackgroundRepeat(Repeat.NoRepeat,Repeat.NoRepeat);a.style.backgroundPositionX=new BackgroundPosition(BackgroundPositionKeyword.Center);a.style.backgroundPositionY=new BackgroundPosition(BackgroundPositionKeyword.Center);
        }
        var bed=Ink.Part("m_fill",28).Pin(this,50,0,50,0);bed.style.unityBackgroundImageTintColor=Ink.deep.Fade(.6f);
        Arrow(false);Arrow(true);
        word=new Txt(17,Color.white,TextAnchor.MiddleCenter,true).Pin(this,50,0,50,0);Sync(0);
    }
    public void Sync(float slide){var (t,c)=read();word.Set(t,c);if(slide!=0)word.Enter(0,slide,0,.16f);}
}

/// <summary>Slider with a slim track.</summary>
public sealed class Rail:VisualElement {
    readonly VisualElement fill,knob,track;readonly Txt value;readonly Action<float> changed;readonly Func<float,string> format;
    bool held;float at;
    public Rail(float start,Action<float> changed,Func<float,string> format=null){
        this.changed=changed;this.format=format??(v=>Mathf.RoundToInt(v*100)+"%");pickingMode=PickingMode.Ignore;
        track=new VisualElement().Pin(this,8,0,76,0);
        var bed=new VisualElement().Ghost().Pin(track,0,float.NaN,0,float.NaN,float.NaN,4);bed.style.top=Length.Percent(50);bed.style.marginTop=-2;bed.style.backgroundColor=new Color(.35f,.52f,.60f,.35f);
        fill=new Grad(false,(0,Ink.teal.Fade(.35f)),(1,Ink.teal)).Pin(bed,0,0,float.NaN,0);
        knob=new VisualElement().Ghost().Image("Panels/m_mark",Color.white).Pin(track,0,float.NaN,float.NaN,float.NaN,14,34);knob.style.top=Length.Percent(50);knob.style.marginTop=-17;knob.style.marginLeft=-7;
        value=new Txt(16,Color.white,TextAnchor.MiddleRight,true).Pin(this,float.NaN,0,0,0,64);
        void Move(float x){Put(x/Mathf.Max(1,track.layout.width));this.changed(at);}
        track.RegisterCallback<PointerEnterEvent>(_=>knob.style.unityBackgroundImageTintColor=Ink.teal);
        track.RegisterCallback<PointerLeaveEvent>(_=>knob.style.unityBackgroundImageTintColor=Color.white);
        track.RegisterCallback<PointerDownEvent>(e=>{held=true;track.CapturePointer(e.pointerId);Move(e.localPosition.x);e.StopPropagation();});
        track.RegisterCallback<PointerMoveEvent>(e=>{if(held)Move(e.localPosition.x);});
        track.RegisterCallback<PointerUpEvent>(e=>{if(!held)return;held=false;track.ReleasePointer(e.pointerId);HudCue.Toggle();});
        Put(start);
    }
    public void Put(float v){at=Mathf.Clamp01(v);fill.style.width=Length.Percent(at*100);knob.style.left=Length.Percent(at*100);value.Set(format(at));}
}

/// <summary>Key cap with the name of a key on it.</summary>
public sealed class Cap:VisualElement {
    readonly Txt word;readonly VisualElement glow;
    public Cap(string text,float size=16){
        pickingMode=PickingMode.Ignore;
        glow=Ink.Part("m_halo",64).Pin(this,-19,-19,-19,-19);glow.style.unityBackgroundImageTintColor=Color.clear;
        this.Skin("m_cap",24);word=new Txt(size,Ink.white,TextAnchor.MiddleCenter,true).Pin(this,0,0,0,4);word.Set(text);
    }
    public void Set(string text,Color c){word.Set(text,c);}
    public void Glow(Color c)=>glow.style.unityBackgroundImageTintColor=c;
    /// <summary>Width that fits the text at the usual cap size.</summary>
    public static float Wide(string text,float high=34)=>Mathf.Max(high,20+text.Length*10.5f);
}
