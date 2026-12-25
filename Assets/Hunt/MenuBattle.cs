using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

// Choosing a side: both rivals stand on the title stage, one on each half of the screen, and a click on a half takes it.
// Everything else fits into one bar along the bottom, like the one in a match.
public partial class Hunt {
    Btn startButton;
    static Color SideTone(bool hunter)=>hunter?Ink.ember:Ink.teal;
    const float BattleBar=150;
    readonly SideHalf[] halves=new SideHalf[2];
    bool battleHost;

    /// <summary>One half of the screen with the name of the rival who stands there.</summary>
    sealed class SideHalf{
        readonly Txt name,role,seat,about;readonly VisualElement words;readonly Grad line;readonly Color tone;
        float lit,heat;bool on,hot;
        public System.Action click;
        public SideHalf(VisualElement page,bool hunter,string title,string job,string note){
            tone=SideTone(hunter);
            var half=new VisualElement().Pin(page,hunter?float.NaN:0,0,hunter?0:float.NaN,BattleBar);half.style.width=Length.Percent(50);
            words=new VisualElement().Ghost().Pin(half,float.NaN,float.NaN,float.NaN,20,560,176);words.style.left=Length.Percent(50);words.style.marginLeft=-280+(hunter?48:-48);
            name=Ink.Caps(words,title,0,0,560,56,Color.white,TextAnchor.MiddleCenter,64,.14f);
            line=new Grad(false,(0,tone.Fade(0)),(.5f,tone),(1,tone.Fade(0))).At(words,130,70,300,2);
            role=Ink.Say(words,job,0,82,560,20,Ink.text,TextAnchor.MiddleCenter,28);
            about=Ink.Tell(words,note,40,113,480,24,17,Ink.text);about.style.unityTextAlign=TextAnchor.UpperCenter;
            seat=Ink.Caps(words,"",0,148,560,15,tone,TextAnchor.MiddleCenter,20,.18f);
            half.RegisterCallback<PointerEnterEvent>(_=>{if(!on)HudCue.Hover();Heat(true);});
            half.RegisterCallback<PointerLeaveEvent>(_=>Heat(false));
            half.RegisterCallback<PointerDownEvent>(e=>{if(e.button!=0)return;click?.Invoke();e.StopPropagation();});
            Paint();
        }
        void Heat(bool now){if(hot==now)return;hot=now;float from=heat;Motion.Play(words,1,.16f,p=>{heat=Mathf.Lerp(from,hot?1:0,p);Paint();});}
        public void Choose(bool now,string text,bool quick){
            on=now;seat.Set(text.ToUpperInvariant());float from=lit,to=now?1:0;
            if(quick){lit=to;Paint();}else Motion.Play(words,2,.35f,p=>{lit=Mathf.Lerp(from,to,p);Paint();});
        }
        void Paint(){
            float k=Mathf.Clamp01(lit+heat*.45f*(1-lit));
            name.Tone(Color.Lerp(new Color(.44f,.50f,.55f),Color.white,k));role.Tone(Color.Lerp(Ink.dim,Color.Lerp(tone,Color.white,.35f),k));
            about.Tone(Color.Lerp(Ink.dim,Ink.text,k));seat.Tone(Color.Lerp(Ink.dim,tone,lit));line.style.opacity=.15f+.85f*k;line.style.scale=new Scale(new Vector2(.35f+.65f*k,1));
        }
    }

    /// <summary>Side and difficulty. Hosting has no difficulty: the opponent is a person.</summary>
    void Battle(bool host){
        battleHost=host;
        var page=leaf=new VisualElement().Ghost().Fill(formBox);
        new Grad(true,(0,Dark(0)),(.45f,Dark(.62f)),(1,Dark(.92f))){night=true}.Pin(page,0,float.NaN,0,BattleBar,float.NaN,330);
        halves[0]=new SideHalf(page,false,ProbeName,"The builder","Mine out of sight, hire help and fortify a choke point.");
        halves[1]=new SideHalf(page,true,HunterName,"The hunter","Scan for the "+ProbeName+", break its buildings, buy better gear.");
        for(int i=0;i<2;i++){bool hunter=i==1;halves[i].click=()=>TakeSide(hunter);}

        var head=new VisualElement().Ghost().Pin(page,0,0,0,float.NaN,float.NaN,130);
        void Centred(Txt t){t.style.left=0;t.style.right=0;t.style.width=StyleKeyword.Auto;}
        Centred(Rise(Ink.Caps(head,host?"Host a match":"Against the computer",0,24,0,14,Ink.gold,TextAnchor.MiddleCenter,20,.24f),0));
        Centred(Rise(Ink.Caps(head,"Choose your side",0,44,0,36,Color.white,TextAnchor.MiddleCenter,50,.14f)));

        var bar=new VisualElement().Pin(page,0,float.NaN,0,0,float.NaN,BattleBar);bar.Enter(.06f,0,40,.3f);
        bar.style.backgroundColor=new Color(.004f,.009f,.014f,.985f);
        new Grad(false,(0,Ink.teal.Fade(.75f)),(.5f,Ink.dim.Fade(.35f)),(1,Ink.ember.Fade(.75f))).Pin(bar,0,0,0,float.NaN,float.NaN,2);
        float edge=Mathf.Min(Margin,W*.045f);
        var row=new VisualElement().Ghost().Pin(bar,edge,0,edge,0);row.style.flexDirection=FlexDirection.Row;row.style.justifyContent=Justify.SpaceBetween;row.style.alignItems=Align.Center;
        VisualElement Cell(float w,float h=100,bool gives=false){var c=new VisualElement{pickingMode=PickingMode.Ignore};c.style.width=w;c.style.height=h;c.style.flexShrink=gives?1:0;if(gives)c.style.overflow=Overflow.Hidden;row.Add(c);return c;}
        new Btn("Back",()=>Show(host?Form.Multi:Form.Home),false,"back").At(Cell(176),0,23,176,54);

        var field=Cell(440,100,true);var tex=Kit.Tex("Icons/arena"+(arena+1));float wide=0;
        if(tex){
            wide=88f*tex.width/tex.height;var frame=new VisualElement().Ghost().At(field,0,4,wide+4,92);frame.style.backgroundColor=new Color(.20f,.30f,.36f,.55f);
            var bed=new VisualElement().Ghost().Pin(frame,2,2,2,2);bed.style.backgroundColor=new Color(.012f,.024f,.034f);
            new VisualElement().Ghost().Image("Icons/arena"+(arena+1)).Fill(bed);
        }
        Ink.Caps(field,"Battlefield",wide+24,14,200,12,Ink.dim,TextAnchor.MiddleLeft,18,.18f);
        Ink.Caps(field,arenas[arena],wide+24,36,260,24,Color.white,TextAnchor.MiddleLeft,34,.08f);

        var mid=Cell(460);
        if(host){
            Ink.Caps(mid,"Opponent",0,14,460,12,Ink.dim,TextAnchor.MiddleLeft,18,.18f);
            Ink.Say(mid,"One player on your local network. You share your address on the next page.",0,36,460,17,Ink.text,TextAnchor.UpperLeft,48).style.whiteSpace=WhiteSpace.Normal;
        }else{
            Ink.Caps(mid,"Computer",0,0,200,12,Ink.dim,TextAnchor.MiddleLeft,18,.18f);Txt note=null;
            new Segs(levels,()=>level,i=>{level=i;PlayerPrefs.SetInt("Nightfall.Level",i);note.Set(levelNotes[i]);note.Enter(0,8,0,.16f);},Ink.teal,17).At(mid,0,24,460,46);
            note=Ink.Say(mid,levelNotes[level],0,76,460,15,Ink.dim,TextAnchor.MiddleLeft,24);
        }
        startButton=new Btn(host?"Open the match":"Start",BattleGo,true,null,22).At(Cell(290),0,18,290,64);
        halves[0].Choose(!pickHunter,Seat(false),true);halves[1].Choose(pickHunter,Seat(true),true);
        StageSide(pickHunter);
    }
    string Seat(bool hunter)=>pickHunter==hunter?"You":battleHost?"Your opponent":"The computer";
    void BattleGo(){
        if(leaving)return;
        if(!battleHost){Launch(pickHunter);return;}
        hostRed=pickHunter;waitNote="";Connect(false);if(link!=null)Show(Form.Waiting);
    }
    void TakeSide(bool hunter){
        if(leaving||pickHunter==hunter)return;
        pickHunter=hunter;PlayerPrefs.SetInt("Nightfall.Side",hunter?1:0);StageSide(hunter);Sound.Select(hunter);
        for(int i=0;i<2;i++)halves[i].Choose(hunter==(i==1),Seat(i==1),false);
    }
    /// <summary>Left and right take a side, Enter starts.</summary>
    void BattleKeys(Keyboard k){
        if(k.leftArrowKey.wasPressedThisFrame)TakeSide(false);
        else if(k.rightArrowKey.wasPressedThisFrame)TakeSide(true);
        else if(k.enterKey.wasPressedThisFrame||k.numpadEnterKey.wasPressedThisFrame)startButton?.Fire();
    }
}
