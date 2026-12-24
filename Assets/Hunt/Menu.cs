using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

// Title screen: opening, navigation, leaf changes and help. Setup, options, pause, result and launch have their own files.
public partial class Hunt {
    enum Form { Opening,Home,Practice,Multi,Host,Join,Waiting,Invite,Options,Help,Quit,Career,Hangar }
    Form form;
    VisualElement titleBox,formBox,leaf,brand;
    Wordmark mark;Txt pressKey;Grad shade,veilDown;
    VisualElement titleFoot;
    bool pickHunter;int level=1,speed;
    static readonly string[] levels={"Easy","Normal","Hard"},speeds={"x1","x1.5","x2"},speedNotes={"Original pace.","Faster. The hunter hits 25% harder.","Fastest. The hunter hits 50% harder."};
    static readonly string[] levelNotes={"Slow to react. Counts up to rank C+.","Plays a sound plan. Counts up to rank A+.","Quick and efficient. Counts for every rank."};
    static readonly string[] arenaNotes={"Compact, three levels","Ruins with long sight lines","Tight corridors","Largest arena. Gold fields and speed arrows","Mirrored station around a lake","Camping Trip, Temple Ruins and Close Quarters in one, with speed arrows"};
    static string ArenaNote(int i)=>i<arenaNotes.Length?arenaNotes[i]:"";
    /// <summary>The opening waits for a key once per start of the game.</summary>
    static bool opened;
    float nextGlint;
    const float Margin=120;

    void BuildTitle(){
        leaf=null;navs.Clear();
        titleBox=new VisualElement().Ghost().Fill(screenLayer);
        shade=new Grad(false,(0,Dark(0)),(.32f,Dark(0)),(.56f,Dark(0)),(.80f,Dark(0)),(1,Dark(0))){night=true}.Fill(titleBox);
        veilDown=new Grad(true,(0,Dark(.55f)),(.16f,Dark(0)),(.80f,Dark(0)),(1,Dark(.72f))){night=true}.Fill(titleBox);
        formBox=new VisualElement().Ghost().Fill(titleBox);
        brand=new VisualElement().Ghost().Pin(titleBox,0,0,float.NaN,float.NaN,LogoWide,LogoWide/Wordmark.Aspect);brand.style.transformOrigin=new TransformOrigin(0,0);
        mark=new Wordmark().Fill(brand);
        titleFoot=new VisualElement().Ghost().Pin(titleBox,Margin,float.NaN,Margin,26,float.NaN,24);
        var version=Ink.Say(titleFoot,"Nightfall "+Application.version,0,0,400,14,Ink.dim,TextAnchor.MiddleLeft,24);
        version.style.opacity=.8f;
        if(!opened&&link==null&&notice=="")Show(Form.Opening);else{opened=true;Show(link!=null?Form.Waiting:returnTo);}returnTo=Form.Home;
    }
    /// <summary>Night over the picture. Blending is linear, so the share is bent to look like what it says.</summary>
    static Color Dark(float a)=>new(.004f,.010f,.018f,1-Mathf.Pow(1-a,2.2f));
    const float LogoWide=700;
    /// <summary>Where the wordmark stands: big in the middle, over the menu, or small in the corner of a page.</summary>
    (float x,float y,float size) LogoPlace(Form f){
        if(f==Form.Opening){float s=Mathf.Min(860,W*.48f)/LogoWide;return (Margin-22*s,H*.42f-LogoWide/Wordmark.Aspect*s/2,s);}
        if(f is Form.Home)return (Margin-31,H/2-HomeTall/2-60,1);
        return (Margin-9,26,.32f);
    }
    (float x,float y,float size) logoAt;
    void SetLogo((float x,float y,float size) p){logoAt=p;brand.style.translate=new Translate(p.x,p.y);brand.style.scale=new Scale(new Vector2(p.size,p.size));}
    void MoveLogo(Form f,float time){
        var a=logoAt;
        // The goal is read every step, so a resized window ends in the right place.
        Motion.Play(brand,7,time,p=>{var b=LogoPlace(f);SetLogo((Mathf.Lerp(a.x,b.x,p),Mathf.Lerp(a.y,b.y,p),Mathf.Lerp(a.size,b.size,p)));});
    }
    /// <summary>How dark the stage gets behind the text, at five places from left to right.</summary>
    void Shade(params float[] want){
        var from=new Color[5];for(int i=0;i<5;i++)from[i]=shade[i];
        Motion.Play(shade,8,.3f,p=>{for(int i=0;i<5;i++)shade.Set(i,Color.Lerp(from[i],Dark(want[i]),p));});
    }

    // ---- pages
    float wave;int turn=1;
    /// <summary>Puts an element into the staggered entry of the page.</summary>
    T Rise<T>(T e,float step=.028f)where T:VisualElement{e.Enter(wave,26*turn);wave+=step;return e;}
    void Show(Form next){
        bool first=leaf==null;
        turn=next==Form.Home?-1:1;wave=first?.05f:.05f;
        leaf?.Leave(-24*turn);leaf=null;plateBox?.Leave(24);plateBox=null;
        pageTabs=null;navs.Clear();nav=-1;startButton=null;Push.Hovered=null;Tile.Hovered=null;hoverZone=null;StopListening();
        var before=form;form=next;
        if(!first&&before!=Form.Opening)PageCue();
        if(first)SetLogo(LogoPlace(next));else MoveLogo(next,before==Form.Opening?.75f:.32f);
        StageShot(next switch{Form.Practice=>"play",Form.Multi or Form.Host or Form.Waiting or Form.Invite=>"host",Form.Join=>"join",Form.Options=>"options",Form.Help=>"help",Form.Quit=>"quit",Form.Career=>"career",Form.Hangar=>"hangar",_=>"home"});
        titleFoot.Show(next==Form.Home);if(before==Form.Hangar)StageDress();
        switch(next){
            case Form.Opening:BuildOpening();Shade(.72f,.46f,.06f,0,0);return;
            case Form.Home:StageSide(true);Home(before==Form.Opening);Shade(.86f,.66f,.10f,0,0);break;
            case Form.Practice:Setup(false);Shade(.94f,.91f,.84f,.06f,0);break;
            case Form.Multi:StageSide(true);Multi();Shade(.90f,.82f,.62f,.02f,0);break;
            case Form.Host:Setup(true);Shade(.94f,.91f,.84f,.06f,0);break;
            case Form.Join:JoinForm();Shade(.90f,.78f,.30f,0,0);break;
            case Form.Waiting:Waiting();Shade(.90f,.78f,.30f,0,0);break;
            case Form.Invite:Invite();Shade(.90f,.78f,.30f,0,0);break;
            case Form.Options:Options(()=>Show(Form.Home));Shade(.97f,.96f,.93f,.50f,.15f);break;
            case Form.Help:Help(()=>Show(Form.Home));Shade(.97f,.96f,.92f,.30f,.05f);break;
            case Form.Career:CareerPage();Shade(.97f,.96f,.93f,.50f,.15f);break;
            case Form.Hangar:Hangar();Shade(.95f,.90f,.40f,0,0);break;
            case Form.Quit:Quit();Shade(.90f,.78f,.30f,0,0);break;
        }
        if(first&&next!=Form.Opening)mark.Glint();
        nextGlint=Time.unscaledTime+7;
    }
    int cue;
    /// <summary>The sweep of a page change, two versions in turn.</summary>
    void PageCue()=>Sound.Play((cue^=1)==0?"menu_page_1":"menu_page_2",.8f);
    /// <summary>A page with its heading. On the title it stands left over the stage, in a match it is centred on glass.</summary>
    VisualElement Sheet(string over,string title,float w,float h){
        VisualElement box;
        if(playing)box=PauseSheet(w,h);
        else{
            box=new VisualElement().Ghost().Pin(formBox,Margin,float.NaN,float.NaN,float.NaN,w,h);
            box.style.top=Length.Percent(50);box.style.marginTop=-h/2+22;leaf=box;
        }
        // Leave the portal visible through the right edge of each page.
        if(!playing){
            var glass=new Grad(false,(0,new Color(.014f,.033f,.048f,.77f)),(.74f,new Color(.018f,.045f,.066f,.62f)),(1,Ink.deep.Fade(0))).Pin(box,-34,-28,-72,-23);
            glass.SendToBack();
            var pane=new VisualElement().Ghost().Pin(box,-34,-28,-72,-23);pane.style.overflow=Overflow.Hidden;pane.SendToBack();
            var beam=new Grad(false,.35f,(0,Ink.teal.Fade(0)),(.7f,Ink.teal.Fade(.10f)),(.98f,Color.Lerp(Ink.teal,Color.white,.4f).Fade(.22f)),(1,Ink.teal.Fade(0))).Pin(pane,0,0,float.NaN,0,300);beam.style.translate=new Translate(-460,0);
            Motion.Play(beam,3,.55f,p=>{beam.style.translate=new Translate(-460+(w+560)*p,0);beam.style.opacity=1-p*p;},.02f,beam.RemoveFromHierarchy);
            new Grad(true,(0,Ink.gold),(.085f,Ink.gold),(.086f,Ink.dim.Fade(.35f)),(1,Ink.dim.Fade(0))).Pin(box,-34,-28,float.NaN,-23,2);
            new Grad(false,(0,Ink.gold),(.06f,Ink.gold),(.061f,Ink.dim.Fade(.35f)),(1,Ink.dim.Fade(0))).Pin(box,-34,-28,0,float.NaN,float.NaN,2);
        }
        Rise(Ink.Caps(box,over,0,0,w,14,Ink.gold,TextAnchor.MiddleLeft,20,.22f),0);
        Rise(Ink.Caps(box,title,0,20,w,38,Color.white,TextAnchor.MiddleLeft,50,.10f));
        var line=new Grad(false,(0,Ink.teal.Fade(.9f)),(.35f,Ink.teal.Fade(.30f)),(1,Ink.teal.Fade(0))).At(box,0,76,w,1.5f);
        Motion.Play(line,9,.5f,p=>line.style.width=w*p,wave);line.style.width=0;
        return box;
    }
    void BackButton(VisualElement leaf,Action go,string text="Back")=>Rise(new Btn(text,go,false,"back").Pin(leaf,0,float.NaN,float.NaN,0,176,54));

    // ---- opening and home
    void BuildOpening(){
        leaf=new VisualElement().Fill(formBox);     // catches the click as well
        leaf.RegisterCallback<PointerDownEvent>(_=>Opened());
        var cover=new VisualElement().Ghost().Fill(titleBox);cover.style.backgroundColor=Color.black;
        brand.BringToFront();
        Motion.Play(cover,0,2.2f,p=>cover.style.opacity=1-p,.25f,cover.RemoveFromHierarchy);
        mark.DrawIn(1.5f,.7f);
        var line=new Grad(false,(0,Ink.teal.Fade(0)),(.4f,Ink.teal.Fade(0)),(1,Ink.ember.Fade(0))).Pin(leaf,Margin,0,float.NaN,float.NaN,860,1.5f);
        line.style.transformOrigin=new TransformOrigin(0,0);line.style.top=Length.Percent(53);
        Motion.Play(line,9,.9f,p=>{line.Set(0,Ink.teal.Fade(.9f*p)).Set(1,Color.Lerp(Ink.teal,Color.white,.3f).Fade(.5f*p));line.style.scale=new Scale(new Vector2(p,1));},2.1f);line.style.scale=new Scale(new Vector2(0,1));
        var motto=Ink.Caps(leaf,"One builds. One hunts.",0,0,0,26,Ink.text,TextAnchor.MiddleLeft,0,.34f);motto.Pin(leaf,Margin+2,float.NaN,0,float.NaN);motto.style.width=StyleKeyword.Auto;motto.style.top=Length.Percent(55);motto.style.height=36;motto.Enter(2.3f,0,8,.6f);
        pressKey=Ink.Caps(leaf,"Press any key",0,0,0,22,Color.white,TextAnchor.MiddleLeft,0,.30f);pressKey.Pin(leaf,Margin+2,float.NaN,0,float.NaN);pressKey.style.width=StyleKeyword.Auto;pressKey.style.top=Length.Percent(80);pressKey.style.height=32;pressKey.style.opacity=0;
        openedAt=0;
    }
    float openedAt;
    void Opened(){
        if(form!=Form.Opening)return;
        opened=true;StageIntro=false;Sound.Learn();mark.Glint();Show(Form.Home);
    }
    const float HomeTall=790;
    readonly List<Nav> navs=new();int nav=-1;
    void Home(bool grand){
        var box=leaf=new VisualElement().Ghost().Pin(formBox,Margin,float.NaN,float.NaN,float.NaN,560,HomeTall);box.style.top=Length.Percent(50);box.style.marginTop=-HomeTall/2;
        if(grand)wave=.38f;
        float step=grand?.075f:.035f;
        var motto=Rise(Ink.Caps(box,"One builds.    One hunts.",2,130,640,22,new Color(.84f,.84f,.82f),TextAnchor.MiddleLeft,36,.30f),step);
        motto.style.letterSpacing=5;
        Rise(new Grad(false,(0,Ink.gold.Fade(.85f)),(.11f,Ink.gold.Fade(.85f)),(.112f,Ink.dim.Fade(.32f)),(1,Ink.dim.Fade(0))).At(box,2,191,610,2),step);
        var note=Ink.Say(box,"",16,HomeTall-77,700,17,Ink.text,TextAnchor.MiddleLeft,26);
        float y=225;
        void Item(string text,string about,Action go){
            var n=Rise(new Nav(text,go,32).At(box,14,y,496,58),step);y+=64;navs.Add(n);
            if(navs.Count==1){nav=0;n.Prime();note.Set(about);}
            n.hover=on=>{
                if(!on||!navs.Contains(n))return;
                nav=navs.IndexOf(n);
                foreach(var o in navs)if(o!=n)o.Point(false);
                note.Set(about,Ink.text);note.Enter(0,8,0,.16f);
            };
        }
        Item("Play","Practice against the computer on either side.",()=>Show(Form.Practice));
        Item("Multiplayer","One against one on your local network.",()=>Show(Form.Multi));
        Item("Career","Your level, your rank and what comes next.",()=>Show(Form.Career));
        Item("Hangar","Skins, frames, banners and titles you have earned.",()=>Show(Form.Hangar));
        Item("How to play","Rules, controls and a plan for your first match.",()=>Show(Form.Help));
        Item("Options","Hotkeys, picture, sound and the look of your unit.",()=>Show(Form.Options));
        Item("Quit","Leave the game.",()=>Show(Form.Quit));
        Rise(new Grad(false,(0,Ink.gold),(1,Ink.ember)).At(box,2,HomeTall-74,3,20));
        if(notice!="")note.Set(notice,Ink.gold);
        PlateCorner();
    }
    void Quit(){
        var box=Sheet("Nightfall","Leave the game?",620,300);
        Rise(Ink.Say(box,"Your settings and hotkeys are saved.",0,98,600,18,Ink.text,TextAnchor.MiddleLeft,28));
        Rise(new Btn("Stay",()=>Show(Form.Home),false,"back").At(box,0,166,200,56));
        Rise(new Btn("Quit",Application.Quit,false,"exit",18,Ink.red).At(box,216,166,200,56));
    }

    // ---- once per frame
    Tabs pageTabs;
    void RegisterTabs(VisualElement sheet,Tabs tabs,float width){
        pageTabs=tabs;
        var hint=Rise(Ink.Caps(sheet,"Tab   /   Switch page",width-220,37,220,14,Ink.dim,TextAnchor.MiddleRight,24,.08f),0);
        hint.style.letterSpacing=1;
    }
    void TickPageKeys(){
        var k=Keyboard.current;
        if(!Application.isFocused||k==null||listening!=null||askBox!=null||pageTabs?.panel==null)return;
        if(k.tabKey.wasPressedThisFrame)pageTabs.Cycle(k.shiftKey.isPressed?-1:1);
    }
    void TickTitle(){
        if(titleBox==null||titleBox.panel==null)return;
        Motion.Tick();TickPageKeys();TickListen();TickPictureAsk();TickBooths();
        if(leaving)return;
        var k=Keyboard.current;
        if(form==Form.Opening){
            openedAt+=Mathf.Min(.05f,Time.unscaledDeltaTime);
            if(openedAt>2.6f)pressKey.style.opacity=Mathf.Clamp01((openedAt-2.6f)*2)*(.62f+.38f*Mathf.Sin(openedAt*2.6f));
            if(openedAt>.6f&&k!=null&&Application.isFocused&&k.anyKey.wasPressedThisFrame&&!k.escapeKey.isPressed)Opened();
            SetLogo(LogoPlace(form));
            return;
        }
        if(Time.unscaledTime>nextGlint){nextGlint=Time.unscaledTime+8.5f;mark.Glint();}
        if(link!=null){
            if(link.guest&&offered&&greeted==Card.Words&&form!=Form.Invite){Sound.Ping();Show(Form.Invite);}
            if(form==Form.Waiting)TickWaiting();
            else if(form==Form.Invite&&!offered)Show(Form.Waiting);
        }else if(form is Form.Waiting or Form.Invite)Show(Form.Home);
        else if(form==Form.Join)TickJoin();
        startButton?.Breathe();
        if(k!=null&&navs.Count>0&&Application.isFocused)NavKeys(k);
        if(Mathf.Abs(W-lastWide)+Mathf.Abs(H-lastTall)>.5f){lastWide=W;lastTall=H;MoveLogo(form,.01f);}
    }
    float lastWide,lastTall;
    /// <summary>Up, down and Enter walk through the navigation.</summary>
    void NavKeys(Keyboard k){
        int step=(k.downArrowKey.wasPressedThisFrame?1:0)-(k.upArrowKey.wasPressedThisFrame?1:0);
        if(step!=0){
            nav=nav<0?(step>0?0:navs.Count-1):(nav+step+navs.Count)%navs.Count;
            for(int i=0;i<navs.Count;i++)if(i!=nav)navs[i].Point(false);
            navs[nav].Point(true);
        }else if((k.enterKey.wasPressedThisFrame||k.numpadEnterKey.wasPressedThisFrame)&&nav>=0&&nav<navs.Count&&navs[nav].Hot)navs[nav].Fire();
    }
    bool TitleEscape(){
        if(leaving)return true;
        if(listening!=null){StopListening();Sound.Close();return true;}
        if(form==Form.Opening){Opened();return true;}
        if(link!=null){Withdraw();return true;}
        Show(form is Form.Home?Form.Quit:form is Form.Host or Form.Join?Form.Multi:Form.Home);Sound.Close();return true;
    }

    // ---- help
    /// <summary>Tab the manual opens on, -1 for the side being played.</summary>
    int helpAt=-1;
    void Help(Action back){
        var box=Sheet("Field manual","How to play",1000,800);
        var text=new VisualElement().Ghost().At(box,0,158,1000,570);VisualElement body=null;int shown=0;
        void Open(int n){
            int way=n>=shown?1:-1;shown=n;
            body?.Leave(-22*way);
            var at=body=new VisualElement().Ghost().Fill(text);float y=0,wait=.03f;
            void Line(string icon,string head,string line){
                var row=new VisualElement().Ghost().At(at,0,y,1000,72);row.Enter(wait,24*way);wait+=.022f;y+=79;
                new Grad(false,(0,Ink.dim.Fade(.07f)),(.7f,Ink.dim.Fade(.025f)),(1,Ink.dim.Fade(0))).Pin(row,-6,-1,0,0);
                var frame=Ink.Part("m_fill",28).At(row,0,2,64,64);frame.style.unityBackgroundImageTintColor=Ink.deep.Fade(.8f);
                Kit.Icon(frame,"Icons/"+icon,5,5,54);var rim=Ink.Part("m_edge",28).Fill(frame);rim.style.unityBackgroundImageTintColor=Ink.teal.Fade(.4f);
                Ink.Say(row,head,88,3,900,22,Color.white,TextAnchor.MiddleLeft,30).style.unityFontDefinition=Kit.Head;
                Ink.Say(row,line,88,35,900,19,Ink.text,TextAnchor.MiddleLeft,28);
            }
            string leave=Keys.Name("board"),q=Keys.Slot(0),w=Keys.Slot(1),e=Keys.Slot(2);
            if(n==0){
                Line("vehicle","Stay mobile","Right click your Truck to get in, "+leave+" gets out. Right click drives, "+q+" blinks everyone aboard.");
                Line("gas","Generator, then Depots","The first Generator is free. Depots train miners and replace a lost vehicle.");
                Line("mines","Mines are income and eyes","Train Automated Miners with "+Keys.Slot(4)+". Each one builds a mine that earns gas and watches the area.");
                Line("miner","Carry a miner screen",w+" loads miners, "+e+" drops them. After a wreck the "+HunterName+" strikes them first.");
                Line("turrets","Build the fortress when ahead","Walls on a ramp, turrets behind. But every hit on your base pays the "+HunterName+".");
                Line("learn","Choose two powers","One for control and one for mobility, for the whole match. Press "+q+" and "+w+".");
                Line("crown","Win","Kill the "+HunterName+" with turrets, mercenaries or Doom. If the "+ProbeName+" dies, you lose.");
            }else if(n==1){
                Line("shop","Shop first","You have 40 seconds and 100 minerals. Everything sells for its full price.");
                Line("scan","Find the "+ProbeName,"Scan with "+q+". Look at mineral bases, dead ends and high ground.");
                Line("mines","Kill the mines","They are its income and its eyes. With fewer mines it sees you later.");
                Line("feed","Every hit pays","You earn minerals equal to your damage. The Generator pays best.");
                Line("blade8","Outgrow the turrets","Blades, amulets and potions add up. Of the rest only the best piece counts.");
                Line("recall","Return in time","The shop heals you. Recall with "+w+" takes you there every three minutes.");
                Line("crown","Win","Wreck its vehicle and kill the "+ProbeName+". If your life runs out or Doom strikes, you lose.");
            }else{
                string K(string id)=>Keys.Name(id);
                (string[],string)[] keys={(new[]{"Left click"},"Select. Drag for several"),(new[]{"Right click"},"Move, attack, repair, board"),(new[]{"Shift"},"Queue orders, show the queue"),(new[]{Keys.Slot(0),Keys.Slot(1),Keys.Slot(2),Keys.Slot(3),Keys.Slot(4)},"Command card, first row"),
                    (new[]{Keys.Slot(5),Keys.Slot(6),Keys.Slot(7),Keys.Slot(8),Keys.Slot(9)},"Command card, second row"),(new[]{Keys.Slot(10),Keys.Slot(11),Keys.Slot(12),Keys.Slot(13),Keys.Slot(14)},"Command card, third row"),
                    (new[]{K("board")},"Board or leave a vehicle"),(new[]{K("hero"),K("center")},"Go to your unit"),(new[]{K("mercs")},"Select all mercenaries"),(new[]{K("cycle")},"Next kind in the selection"),(new[]{"Esc"},"Cancel, back, menu"),(new[]{K("pause")},"Menu"),
                    (new[]{K("left"),K("right"),K("up"),K("down")},"Move the camera, or push the edge"),(new[]{"Wheel"},"Zoom"),(new[]{"Middle drag"},"Pan, with Alt turn the camera"),(new[]{K("reset")},"Reset the camera"),(new[]{K("follow")},"Camera follows your unit"),(new[]{K("alert")},"Go to the last alert"),
                    (new[]{K("depot")},"Go to the next Depot"),(new[]{K("place1"),K("place2"),K("place3"),K("place4")},"Camera places, Ctrl saves"),(new[]{"1","to","0"},"Groups, Ctrl saves"),(new[]{"Double click"},"All of a kind on screen"),(new[]{K("bars")},"Show all life bars"),(new[]{K("hide")},"Hide the interface")};
                int half=(keys.Length+1)/2;
                for(int i=0;i<keys.Length;i++){
                    var row=new VisualElement().Ghost().At(at,i<half?0:512,i%half*46,488,40);row.Enter(.03f+i%half*.016f,24*way);
                    var rail=new VisualElement().Ghost().At(row,0,0,206,40);rail.style.flexDirection=FlexDirection.Row;rail.style.justifyContent=Justify.FlexEnd;rail.style.alignItems=Align.Center;
                    foreach(var s in keys[i].Item1){
                        if(s=="to"){var t=new Txt(15,Ink.dim,TextAnchor.MiddleCenter,false);t.Set("to");t.style.marginLeft=6;t.style.marginRight=2;rail.Add(t);continue;}
                        var cap=new Cap(s,s.Length>3?13:15);cap.style.height=34;cap.style.width=s.Length<2?34:18+s.Length*(s.Length>3?8f:9.5f);cap.style.marginLeft=4;cap.style.flexShrink=0;rail.Add(cap);
                    }
                    Ink.Say(row,keys[i].Item2,222,0,270,17,Ink.text,TextAnchor.MiddleLeft,40);
                }
            }
        }
        var tabs=Rise(new Tabs(new[]{ProbeName,HunterName,"Controls"},190,Open).At(box,0,96,1000,44));
        RegisterTabs(box,tabs,1000);
        int start=helpAt>=0?helpAt:red&&playing?1:0;tabs.Open(start);Open(start);
        BackButton(box,back);
    }
}
