using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

// Everything drawn over the battlefield: life bars, income and damage numbers, pallets, vignette, drag box.
public partial class Hunt {
    Quads marks;
    VisualElement vignette;
    float hurtGlow;
    sealed class Float { public Txt text;public Duel.Unit unit;public Vector3 at;public double sum;public float born;public int kind;public Vector2 drift; }
    readonly List<Float> floats=new();
    readonly Txt[] dropLabels=new Txt[8];
    static bool alwaysBars;
    void BuildWorldMarks(){
        vignette=new VisualElement().Ghost().Image("Panels/vignette",Color.clear).Fill(worldLayer);
        marks=new Quads().Fill(worldLayer);
        floats.Clear();hurtGlow=0;
        for(int i=0;i<28;i++){
            var f=new Float{text=new Txt(19,Color.white,TextAnchor.MiddleCenter,true),born=-9};
            f.text.At(worldLayer,0,0,160,26);f.text.Show(false);floats.Add(f);
        }
        for(int i=0;i<dropLabels.Length;i++){dropLabels[i]=new Txt(15,amber,TextAnchor.MiddleCenter,true).At(worldLayer,0,0,200,20);dropLabels[i].Show(false);}
    }
    /// <summary>Kinds: 0 damage dealt, 1 damage taken, 2 minerals, 3 gas, 4 repair.</summary>
    void FloatNumber(Duel.Unit unit,Vector2 p,double value,int kind){
        if(value<.5&&kind!=2||hudHidden)return;
        Float free=null;float now=Time.unscaledTime,oldest=float.MaxValue;
        foreach(var f in floats){
            if(f.unit==unit&&f.kind==kind&&now-f.born<.4f){f.sum+=value;Write(f);return;}
            if(f.born<oldest){oldest=f.born;free=f;}
        }
        free.unit=unit;free.kind=kind;free.sum=value;free.born=now;
        free.at=Pos(p)+Vector3.up*(unit!=null?ViewHeight(unit)*.85f+.3f:1.2f);
        free.drift=new Vector2(kind>=2?0:((floats.IndexOf(free)*37)%50-25)*.9f,0);
        Write(free);
    }
    void Write(Float f)=>f.text.Set((f.kind>=2?"+":"")+(f.sum<10&&f.kind>=2?f.sum.ToString("0.#"):Kit.Compact(f.sum)),f.kind switch{0=>new Color(1,.93f,.72f),1=>new Color(1,.36f,.25f),2=>sky,3=>mint,_=>new Color(.5f,1,.6f)});
    static readonly Color32 barFrame=new(0,0,0,240),lifeGreen=new(62,232,48,255),lifeYellow=new(250,204,40,255),lifeRed=new(255,62,36,255),
        shieldBlue=new(72,170,255,255),workCyan=new(24,190,205,255),seatTaken=new(245,248,242,255),seatEmpty=new(122,84,24,255);
    /// <summary>Blocks in a black frame, snapped to whole pixels. The last lit block fills in part.</summary>
    void Segments(float left,float top,float w,float h,int n,float lit,Color32 on,Color32 off){
        float Snap(float v)=>Mathf.Round(v*scale)/scale;
        float px=1/scale,x=Snap(left),y=Snap(top),gap=Mathf.Max(px,Snap(1.2f)),rim=Mathf.Max(px,Snap(1.7f));
        h=Mathf.Max(2*px,Snap(h));
        marks.Box(x-rim,y-rim,Snap(w)+2*rim-gap,h+2*rim,barFrame);
        for(int i=0;i<n;i++){
            float a=x+Snap(w*i/n),b=x+Snap(w*(i+1)/n)-gap,fill=Mathf.Clamp01(lit-i);
            if(fill<1)marks.Box(a,y,b-a,h,off);
            if(fill>0)marks.Box(a,y,(b-a)*fill,h,on);
        }
    }
    static Color32 Dark(Color32 c)=>new((byte)(c.r/6),(byte)(c.g/6),(byte)(c.b/6),255);
    /// <summary>Blocks and width of a life bar. Bigger things get longer bars, never taller ones.</summary>
    static (int blocks,float width) Gauge(Duel.Unit u)=>u.kind switch{
        Duel.Hunter=>(20,112),Duel.Runner=>(10,60),Duel.Transport=>(u.level==1?12:u.level==2?16:20,u.level==1?80:u.level==2?104:128),
        Duel.Constructor=>(8,46),Duel.Merc=>(6+u.level,34+5*u.level),Duel.Miner=>u.level==9?(10,54):(5,30),
        _=>Duel.Width(u.plan)>=4?(18,94):Duel.Width(u.plan)==1?(6,34):(9,50)};
    void DrawTrails(){
        float px=1/scale,near=cam.nearClipPlane+.2f;var eye=cam.transform.position;var ahead=cam.transform.forward;
        foreach(var (from,to,tone) in trails){
            // The part behind the camera has no place on the screen.
            Vector3 a=from,b=to;float da=Vector3.Dot(a-eye,ahead),db=Vector3.Dot(b-eye,ahead);
            if(da<near&&db<near)continue;
            if(da<near)a=Vector3.Lerp(a,b,(near-da)/(db-da));else if(db<near)b=Vector3.Lerp(b,a,(near-db)/(da-db));
            Project(a,out var p);Project(b,out var q);
            marks.Line(p,q,4.2f,new Color(0,.03f,.01f,tone.a*.35f));marks.Line(p,q,1.7f+2*px,tone.Fade(tone.a*.4f));marks.Line(p,q,1.7f,tone);
        }
    }
    void TickWorldMarks(){
        marks.Clean();DrawTrails();
        bool alt=alwaysBars||Keys.Held("bars");
        float near=Mathf.Clamp(11/Mathf.Max(4,distance),.62f,1.35f);
        if(!hudHidden)foreach(var v in views.Values){
            var u=v.unit;
            if(!v.visible||u.hp<=0)continue;
            bool hero=u.kind is Duel.Runner or Duel.Hunter;
            float max=MaxHealth(u),part=u.hp/max;
            bool busy=u.build>0||u.upgrade>0||u.train>0;
            bool hurt=u.build<=0&&part<=.999f||Duel.MaxShield(u)>0&&u.shield<Duel.MaxShield(u);
            // Everything that moves carries its bar, except a crowd of healthy miners. Buildings show theirs when it matters.
            bool bar=hero||alt||hurt||u==under||u.kind<0&&u.kind!=Duel.Miner||selection.Contains(u);
            Timers(u);
            if(!bar&&!busy&&running.Count==0)continue;
            if(!Project(v.at.position+Vector3.up*(v.rig.height*v.rig.size*v.at.localScale.y+(hero?.4f:u.kind==Duel.Transport?.55f:.2f)),out var p)||p.x<-80||p.x>W+80||p.y<-30||p.y>H+30)continue;
            var (blocks,w)=Gauge(u);w*=near;
            bool seats=u.kind==Duel.Transport&&Own(u);
            float h=(u==d.hunter?7.5f:seats?7:6)*Mathf.Max(.85f,near),step=h+5,x=p.x-w/2;
            float shield=Duel.MaxShield(u)>0?u.shield/Duel.MaxShield(u):-1;
            // Rows stack upward from the unit, so nothing covers the model.
            float timer=u!=d.hunter?0:d.doom>0?d.doom/2:d.prison>0?d.prison/Duel.Span[0]:0;
            int rows=(bar?1:0)+(seats?1:0)+(shield>=0&&bar?1:0)+(busy&&Own(u)?1:0)+(timer>0?1:0)+running.Count;
            float y=p.y-(rows-1)*step;
            if(bar){
                if(shield>=0){Segments(x,y,w,h*.6f,blocks,shield*blocks,shieldBlue,Dark(shieldBlue));y+=step-h*.4f;}
                var tone=!Own(u)?lifeRed:u.build>0?lifeGreen:part<.28f?lifeRed:part<.6f?lifeYellow:lifeGreen;
                Segments(x,y,w,h,blocks,Mathf.Max(part*blocks,.35f),tone,Dark(tone));y+=step;
            }
            // One block for every seat, white when somebody sits there.
            if(seats){int cap=Duel.Capacity(u.level);Segments(x,y,w,h,cap,d.SeatsUsed(u),seatTaken,seatEmpty);y+=step;}
            if(busy&&Own(u)){
                float done=u.build>0?1-u.build/Mathf.Max(.01f,u.buildTime):u.upgrade>0?1-u.upgrade/Mathf.Max(.01f,u.upgradeTime):1-u.train/Mathf.Max(.01f,u.trainTime);
                Segments(x,y,w,h*.75f,1,done,workCyan,Dark(workCyan));y+=step;
            }
            if(timer>0)Segments(x,y,w,h*.75f,1,timer,d.doom>0?lifeRed:new Color32(176,96,255,255),new Color32(30,14,44,255));
            if(timer>0)y+=step;
            foreach(var t in running){Segments(x,y,w,h*.75f,1,t.part,timeLeft,timeGone);y+=step;}
        }
        if(!hudHidden){
            // What lies on the ground for a while: scans and the force field.
            float w=74*near,h=5.5f*Mathf.Max(.85f,near);
            if(red&&d.scanTime>0)TimeBar(Pos(d.sweep)+Vector3.up*.4f,d.scanTime/12.28f,w,h);
            if(red&&d.scan2Time>0)TimeBar(Pos(d.sweep2)+Vector3.up*.4f,d.scan2Time/12.28f,w,h);
            if(!red&&d.fieldTime>0)TimeBar(Pos(d.fieldAt)+Vector3.up*1.6f,d.fieldTime/Duel.Span[6],w,h);
        }
        // Pallets show what they are worth to the hunter.
        for(int i=0;i<dropLabels.Length;i++){
            bool on=false;
            if(i<d.drops.Count&&!hudHidden){
                var drop=d.drops[i];
                if(Bright(drop.p)&&Project(Pos(drop.p)+Vector3.up*1.5f,out var p)){
                    on=true;dropLabels[i].Set(Kit.Compact(drop.value)+"  "+Mathf.CeilToInt(drop.until-d.time)+"s",red?sky:amber);
                    dropLabels[i].style.translate=new Translate(p.x-100,p.y-10);
                }
            }
            dropLabels[i].Show(on);
        }
        float now=Time.unscaledTime;
        foreach(var f in floats){
            float t=(now-f.born)/1.15f;
            if(t>=1||hudHidden){if(f.text.Shown())f.text.Show(false);continue;}
            if(!Project(f.at,out var p)){f.text.Show(false);continue;}
            f.text.Show(true);
            float ease=1-(1-t)*(1-t);
            f.text.style.translate=new Translate(p.x-80+f.drift.x*ease,p.y-20-58*ease);
            f.text.style.opacity=t<.6f?1:(1-t)/.4f;
            float pop=t<.12f?Mathf.Lerp(1.45f,1,t/.12f):1;
            f.text.style.scale=new Scale(new Vector2(pop,pop));
        }
        if(dragging&&Mouse.current!=null){
            var r=DragRect(Mouse.current.position.ReadValue());
            if(r.width+r.height>6){
                var box=new Rect(r.x/scale,H-r.yMax/scale,r.width/scale,r.height/scale);
                marks.Box(box.x,box.y,box.width,box.height,new Color32(60,255,170,28));marks.Frame(box,1.5f,new Color32(110,255,190,235));
            }
        }
        marks.Commit();
        float life=me.hp/MaxHealth(me);
        hurtGlow=Mathf.MoveTowards(hurtGlow,0,Time.unscaledDeltaTime*.8f);
        float low=life<.35f&&d.winner==0?(.35f-life)/.35f*(.30f+.08f*Mathf.Sin(now*3)):0;
        vignette.style.unityBackgroundImageTintColor=new Color(.80f,.06f,.03f,Mathf.Clamp01(Mathf.Max(hurtGlow,low)));
    }
}
