using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

// The career in the game: books each match exactly once, knows who plays against whom, and draws level, rank and profile plates.
public partial class Hunt {
    // ---- one match, one booking
    /// <summary>This match is booked, or never will be.</summary>
    bool counted=true;
    /// <summary>Set by the playtest menu, and by anything that plays without the player. The match then counts for nothing.</summary>
    bool cheated;
    float beganAt;
    /// <summary>What the last match changed. Null when it was not booked.</summary>
    Profile.Gain gain;
    bool gainShown;
    /// <summary>The other player as they presented themselves, or an invented computer opponent.</summary>
    Card? rival;
    static readonly System.Random dice=new();
    Card RivalCard=>rival??=Card.Rival(Profile.Mine,dice);
    /// <summary>Model a hero wears for this player: my own skin, or the opponent's.</summary>
    string HeroModel(bool hunter)=>Skins.Model(hunter,hunter==red||!playing?(hunter?Profile.Mine.hunterSkin:Profile.Mine.runnerSkin):RivalCard.Skin(hunter),HeroGlow);
    /// <summary>The colour the Zealot of this match burns in, "" for its own.</summary>
    /// <summary>The colour of the Zealot's blows: the glow worn, else that of the body. Null is the usual fire.</summary>
    Color? HeroTone=>Reward.Find(HeroGlow)?.Tone??BodyTone;
    Color? BodyTone=>Skins.Body(HeroModel(true)) switch{"Hunter_Harrow"=>new Color(.20f,1,.58f),"Hunter_Oni"=>new Color(1,.14f,.28f),_=>null};
    string HeroGlow=>red||!playing?Profile.Mine.glow:RivalCard.glow;

    void CareerBegin(){counted=cheated=gainShown=false;gain=null;beganAt=0;}
    void CareerTick(){
        if(!playing||counted)return;
        if(bot!=null&&(Revealed||DebugRate!=1))cheated=true;
        if(d.winner!=0)Book(d.winner==1!=red,false);
    }
    /// <summary>Walking out of a running match loses it. Called before anything is torn down.</summary>
    void CareerLeave(){
        CareerTick();
        // The other side went silent first: nobody's loss.
        if(playing&&!counted&&link!=null&&link.Silence>3){counted=true;return;}
        if(playing&&!counted)Book(false,true);
    }
    void Book(bool won,bool left){
        counted=true;
        if(cheated||desynced){gain=new Profile.Gain{won=won,note=cheated?"Playtest cheats were used. This match does not count.":"The two games drifted apart. This match does not count."};return;}
        int deeds=red?tally.bought*8+tally.razed*8:tally.built*4+tally.upgrades*4+tally.hired*3;
        var m=new Ladder.Match{won=won,left=left,deeds=deeds,seconds=(d.time-beganAt)/Mathf.Max(.1f,d.TimeScale),foe=bot!=null?(Ladder.Foe)Mathf.Clamp(level,0,2):Ladder.Foe.Person};
        gain=Profile.Change(p=>p.Book(m,red));
        if(!gain.counted)gain.note="Matches under a minute do not count.";
    }
    void OnApplicationQuit(){if(d!=null)CareerLeave();}

    // ---- pieces shared by all pages
    static VisualElement Fit(VisualElement e){
        e.style.backgroundSize=new BackgroundSize(BackgroundSizeType.Contain);e.style.backgroundRepeat=new BackgroundRepeat(Repeat.NoRepeat,Repeat.NoRepeat);
        e.style.backgroundPositionX=new BackgroundPosition(BackgroundPositionKeyword.Center);e.style.backgroundPositionY=new BackgroundPosition(BackgroundPositionKeyword.Center);return e;
    }
    /// <summary>Metal emblem of a rank. From S on the number stands on its plaque.</summary>
    sealed class Emblem:VisualElement {
        readonly Txt number;int shown=-1;
        public Emblem(int rank,float size){
            pickingMode=PickingMode.Ignore;Fit(this);
            number=new Txt(size*.15f,new Color(1,.93f,.74f),TextAnchor.MiddleCenter,true).Pin(this,0,float.NaN,0,size*.075f,float.NaN,size*.17f);
            Set(rank);
        }
        public static string Art(int rank)=>"Career/rank_"+(rank>=Ladder.StepS?rank<Ladder.StepS+1?"S":rank<Ladder.StepS+10?"S1":rank<Ladder.StepS+50?"S10":rank<Ladder.StepS+100?"S50":"S100":"DCBA"[Ladder.Grade(rank)]+(Ladder.Mark(rank) switch{-1=>"_minus",1=>"_plus",_=>""}));
        public void Set(int rank){
            if(shown==rank)return;shown=rank;
            style.backgroundImage=Kit.Tex(Art(rank));number.Set(rank>Ladder.StepS?(rank-Ladder.StepS).ToString():"");
        }
        /// <summary>Dark, for ranks not reached yet.</summary>
        public Emblem Dim(bool on){style.unityBackgroundImageTintColor=on?new Color(.20f,.25f,.29f,.85f):Color.white;return this;}
    }
    /// <summary>Six sided plate with the level on it.</summary>
    sealed class LevelPlate:VisualElement {
        readonly Txt number;readonly float size;int shown=-1;
        public LevelPlate(int level,float size){
            pickingMode=PickingMode.Ignore;Fit(this);this.size=size;
            number=new Txt(size*.36f,Color.white,TextAnchor.MiddleCenter,true).Pin(this,0,0,0,0);Set(level);
        }
        public void Set(int level){
            if(shown==level)return;shown=level;
            style.backgroundImage=Kit.Tex("Career/level_"+(level<10?1:level<25?2:level<50?3:4));
            string s=level.ToString();number.Set(s);number.style.fontSize=size*(s.Length<3?.40f:s.Length==3?.31f:s.Length==4?.25f:.18f);
        }
    }
    static Color GradeTone(int rank)=>Ladder.Grade(rank) switch{0=>new(.72f,.66f,.60f),1=>new(.93f,.62f,.36f),2=>new(.45f,.78f,1),3=>new(1,.42f,.30f),_=>new(1,.86f,.55f)};
    static readonly Color xpTone=new(.36f,.86f,.80f);
    /// <summary>Flat bar with a bright front edge. Lane 14 moves it.</summary>
    sealed class Meter:VisualElement {
        readonly VisualElement fill,tip;readonly Grad light;public float at;
        public Meter(Color tone,int cuts=0){
            pickingMode=PickingMode.Ignore;style.backgroundColor=new Color(.16f,.24f,.28f,.55f);style.overflow=Overflow.Hidden;
            fill=new VisualElement().Ghost().Pin(this,0,0,float.NaN,0,0);
            light=new Grad(false,(0,tone.Fade(.55f)),(1,Color.Lerp(tone,Color.white,.15f))).Fill(fill);
            tip=new VisualElement().Ghost().Pin(fill,float.NaN,0,0,0,3);tip.style.backgroundColor=Color.Lerp(tone,Color.white,.75f);
            for(int i=1;i<cuts;i++){var c=new VisualElement().Ghost().Pin(this,float.NaN,0,float.NaN,0,2);c.style.left=Length.Percent(100f*i/cuts);c.style.backgroundColor=new Color(.008f,.02f,.03f,.8f);}
        }
        public Meter Put(float v){at=Mathf.Clamp01(v);fill.style.width=Length.Percent(at*100);tip.style.opacity=at>.002f?1:0;return this;}
        public Meter Tone(Color tone){light.Set(0,tone.Fade(.55f)).Set(1,Color.Lerp(tone,Color.white,.15f));tip.style.backgroundColor=Color.Lerp(tone,Color.white,.75f);return this;}
        public void Run(float to,float time,float wait=0,Action done=null){float from=at;Motion.Play(this,14,time,p=>Put(Mathf.Lerp(from,to,p)),wait,done);}
    }
    /// <summary>Hero picture inside its earned frame.</summary>
    static VisualElement Face(string model,string frame,float size,bool dark=false){
        var box=new VisualElement().Ghost();box.style.width=box.style.height=size;
        float rim=size*.085f;
        var wall=new VisualElement().Ghost().Pin(box,rim,rim,rim,rim);wall.style.backgroundColor=new Color(.018f,.036f,.048f);wall.style.overflow=Overflow.Hidden;
        bool hunter=Skins.Plain(model)=="Hunter";var tone=SideTone(hunter);
        new Grad(true,(0,tone.Fade(.02f)),(1,tone.Fade(dark?.05f:.22f))).Fill(wall);
        string art="Portraits/"+Skins.Body(model);if(!Kit.Tex(art))art="Portraits/"+Skins.Plain(model);
        var pic=Fit(new VisualElement().Ghost().Image(art,dark?new Color(.36f,.41f,.46f):Color.white).Fill(wall));
        if(hunter){pic.style.left=pic.style.right=Length.Percent(-16);pic.style.top=Length.Percent(-3);pic.style.bottom=Length.Percent(-29);}
        var art2=Reward.Find(frame)?.Art??"Career/frame_plain";
        if(Kit.Tex(art2))new VisualElement().Ghost().Image(art2).Fill(box);
        else{var edge=Ink.Part("m_edge",28).Fill(box);edge.style.unityBackgroundImageTintColor=Ink.dim.Fade(.8f);}
        return box;
    }
    /// <summary>Profile plate: face, level and rank, over the earned banner.</summary>
    VisualElement Plate(Card c,bool hunter,string who,float w=430,bool mirror=false){
        const float h=112;
        var box=new VisualElement().Ghost();box.style.width=w;box.style.height=h;
        PlateBed(box,c.banner);
        Face(Skins.Model(hunter,c.Skin(hunter)),c.frame,96).At(box,8,8,96,96);
        int rank=Ladder.Rank(c.points);string title=Reward.Find(c.title)?.name;
        var head=Ink.Caps(box,who,120,12,w-240,20,Color.white,TextAnchor.MiddleLeft,28,.08f);
        Ink.Say(box,title??(hunter?HunterName:ProbeName),120,40,w-236,17,title!=null?Ink.gold:Color.Lerp(SideTone(hunter),Color.white,.3f),TextAnchor.MiddleLeft,20);
        Ink.Say(box,"Level",120,64,60,17,Ink.text,TextAnchor.MiddleLeft,40);new LevelPlate(c.level,42).At(box,160,63,42,42);
        new Emblem(rank,84).At(box,w-104,4,84,84);
        Ink.Caps(box,"Rank "+Ladder.Name(rank),w-122,87,120,16,GradeTone(rank),TextAnchor.MiddleCenter,20,.06f);
        return box;
    }
    /// <summary>Who plays whom, over the first seconds of a match.</summary>
    void IntroPlates(){
        for(int i=0;i<2;i++){
            bool mine=i==0;var p=Plate(mine?Card.Of(Profile.Mine):RivalCard,mine?red:!red,mine?"You":bot!=null||link==null?"Computer":"Opponent",430);
            p.Pin(cineBox,mine?56:float.NaN,float.NaN,mine?float.NaN:56,float.NaN);p.style.top=Length.Percent(14);p.Enter(.35f+.12f*i,mine?-70:70,0,.4f);
            Motion.Play(p,18,.01f,_=>{},2.3f,()=>Motion.Play(p,0,.3f,q=>{p.style.opacity=1-q;p.style.translate=new Translate((mine?-50:50)*q,0);}));
        }
    }
    static void PlateBed(VisualElement box,string banner,float dark=-1){
        var bed=new VisualElement().Ghost().Fill(box);bed.style.overflow=Overflow.Hidden;bed.style.backgroundColor=new Color(.012f,.027f,.037f,.88f);
        var art=Reward.Find(banner)?.Art;
        if(art!=null&&Kit.Tex(art)){var pic=new VisualElement().Ghost().Image(art).Fill(bed);pic.style.backgroundSize=new BackgroundSize(BackgroundSizeType.Cover);pic.style.backgroundPositionX=new BackgroundPosition(BackgroundPositionKeyword.Center);pic.style.backgroundPositionY=new BackgroundPosition(BackgroundPositionKeyword.Center);
            if(dark>=0)new Grad(false,(0,Dark(dark)),(1,Dark(dark))).Fill(bed);else new Grad(false,(0,Dark(.35f)),(.30f,Dark(.55f)),(.60f,Dark(.30f)),(.80f,Dark(.72f)),(1,Dark(.62f))).Fill(bed);}
        var edge=Ink.Part("m_edge",28).Pin(box,-2,-2,-2,-2);edge.style.unityBackgroundImageTintColor=new Color(.55f,.72f,.80f,.30f);
    }
    /// <summary>Small round burst of light behind something that just improved.</summary>
    static void Burst(VisualElement at,Color tone,float size){
        var glow=new Orb(tone.Fade(.75f)).Pin(at,float.NaN,float.NaN,float.NaN,float.NaN,size,size);glow.style.left=glow.style.top=Length.Percent(50);glow.style.marginLeft=glow.style.marginTop=-size/2;glow.SendToBack();
        Motion.Play(glow,0,.9f,p=>{glow.style.opacity=1-p;glow.style.scale=new Scale(Vector2.one*(.35f+.9f*p));},0,glow.RemoveFromHierarchy);
        var ring=new Quads().Pin(at,float.NaN,float.NaN,float.NaN,float.NaN,size,size);ring.style.left=ring.style.top=Length.Percent(50);ring.style.marginLeft=ring.style.marginTop=-size/2;
        Motion.Play(ring,0,.7f,p=>{ring.Clean();ring.Ring(new Vector2(size/2,size/2),size*(.20f+.28f*p),3*(1-p)+.5f,Color.Lerp(tone,Color.white,.4f).Fade(1-p),56);ring.Commit();},0,ring.RemoveFromHierarchy);
    }
    static void Pop(VisualElement e,float from=1.5f)=>Motion.Play(e,15,.35f,p=>e.style.scale=new Scale(Vector2.one*Mathf.Lerp(from,1,p)));

    // ---- the career page
    void CareerPage(){
        const float w=1180,half=582;
        var me=Profile.Mine;var box=Sheet("Profile","Career",w,812);
        VisualElement Panel(float x,float y,float pw,float ph,Color tone){
            var p=Rise(new VisualElement().Ghost().At(box,x,y,pw,ph),.05f);
            var bed=Ink.Part("m_fill",28).Pin(p,-2,-2,-2,-2);bed.style.unityBackgroundImageTintColor=Ink.deep.Fade(.86f);
            var edge=Ink.Part("m_edge",28).Pin(p,-2,-2,-2,-2);edge.style.unityBackgroundImageTintColor=new Color(.55f,.72f,.80f,.20f);
            new Grad(false,(0,tone),(.5f,tone.Fade(.25f)),(1,tone.Fade(0))).Pin(p,2,0,2,float.NaN,float.NaN,2);return p;
        }
        void NextGift(VisualElement p,bool byRank,float y){
            var next=Reward.Next(me,byRank);
            new Grad(false,(0,Ink.dim.Fade(.30f)),(1,Ink.dim.Fade(0))).At(p,24,y-10,half-48,1);
            if(next==null){Ink.Say(p,"Every reward here is yours.",24,y,half-48,16,Ink.text,TextAnchor.MiddleLeft,56);return;}
            Thumb(next,56,false).At(p,24,y,56,56);
            Ink.Say(p,"Next reward at "+(byRank?"rank "+Ladder.Name(next.rank):"level "+next.level),94,y+3,300,16,Ink.dim,TextAnchor.MiddleLeft,22);
            var t=Ink.Say(p,next.name,94,y+24,300,19,Color.white,TextAnchor.MiddleLeft,30);t.style.unityFontDefinition=Kit.Head;
            Ink.Say(p,next.Sort,half-224,y+24,200,17,Ink.text,TextAnchor.MiddleRight,30);
        }
        // Level on the left, rank on the right. Different shapes, different colours, different words.
        int level=Ladder.Level(me.experience,out int into),cost=Ladder.Cost(level);
        var a=Panel(0,96,half,296,xpTone);
        new LevelPlate(level,156).At(a,22,24,156,156);
        Ink.Caps(a,"Level "+level,200,24,360,34,Color.white,TextAnchor.MiddleLeft,44,.06f);
        Ink.Say(a,"Every match brings you closer. Levels never drop.",200,70,370,17,Ink.text,TextAnchor.MiddleLeft,24);
        var ga=new Meter(xpTone,10).At(a,200,112,356,14);ga.Put(0).Run((float)into/cost,.9f,.25f);
        Ink.Say(a,into.ToString("N0")+" / "+cost.ToString("N0")+" experience",200,132,260,17,xpTone,TextAnchor.MiddleLeft,24);Ink.Say(a,"Level "+(level+1),456,132,100,17,Ink.dim,TextAnchor.MiddleRight,24);
        NextGift(a,false,222);
        int rank=me.Rank,inRank=Ladder.Into(me.points);var tone=GradeTone(rank);
        var b=Panel(w-half,96,half,296,tone);
        new Emblem(rank,172).At(b,14,14,172,172);
        Ink.Caps(b,"Rank "+Ladder.Name(rank),200,24,360,34,Color.white,TextAnchor.MiddleLeft,44,.06f);
        Ink.Say(b,rank<3?"Win to climb. A D rank cannot be lost.":rank<Ladder.StepS?"Win to climb. Losing costs points.":"S has no end. Every 100 points raise the number.",200,70,370,17,Ink.text,TextAnchor.MiddleLeft,24);
        var gb=new Meter(tone,10).At(b,200,112,356,14);gb.Put(0).Run(inRank/100f,.9f,.35f);
        Ink.Say(b,inRank+" / 100 points",200,132,260,17,tone,TextAnchor.MiddleLeft,24);Ink.Say(b,"Rank "+Ladder.Name(rank+1),456,132,100,17,Ink.dim,TextAnchor.MiddleRight,24);
        NextGift(b,true,222);

        // The whole ladder at a glance.
        var road=Panel(0,410,w,124,Ink.dim);
        Ink.Caps(road,"All ranks",24,10,300,16,Ink.dim,TextAnchor.MiddleLeft,20,.18f);
        if(me.peak>me.points&&Ladder.Rank(me.peak)>rank)Ink.Say(road,"Your best: "+Ladder.Name(Ladder.Rank(me.peak)),w-324,10,300,16,Ink.text,TextAnchor.MiddleRight,20);
        int cells=14;float cell=(w-40)/cells;
        for(int i=0;i<cells;i++){
            int r=i<13?i:Mathf.Max(13,rank);bool here=r==rank,had=r<=rank;
            var spot=new VisualElement().Ghost().At(road,20+i*cell,30,cell,90);
            if(here){new Orb(tone.Fade(.42f)).At(spot,cell/2-52,-18,104,96);}
            float s=here?66:54;new Emblem(r,s).Dim(!had).At(spot,(cell-s)/2,here?-4:4,s,s);
            Ink.Say(spot,i==13&&rank<13?"S1 ...":Ladder.Name(r),0,63,cell,19,here?Color.white:had?Ink.text:Ink.dim,TextAnchor.MiddleCenter,22).style.unityFontDefinition=Kit.Head;
        }
        // What the coming levels give.
        var gifts=Panel(0,552,w*.62f,176,Ink.dim);
        Ink.Caps(gifts,"Level rewards",24,10,300,16,Ink.dim,TextAnchor.MiddleLeft,20,.18f);
        var path=new List<Reward>();foreach(var r in Reward.All)if(r.level>0&&r.Ready)path.Add(r);path.Sort((x,y)=>x.level-y.level);
        int first=path.FindIndex(r=>!me.Has(r.id));first=first<0?path.Count-6:Mathf.Clamp(first-2,0,Mathf.Max(0,path.Count-6));
        float gap=(w*.62f-48)/6;
        for(int i=0;i<6&&first+i<path.Count;i++){
            var r=path[first+i];bool has=me.Has(r.id);var spot=new VisualElement().Ghost().At(gifts,24+i*gap,36,gap,134);
            Thumb(r,72,!has).At(spot,(gap-72)/2,0,72,72);
            Ink.Say(spot,r.name,-6,76,gap+12,16,has?Color.white:Ink.text,TextAnchor.MiddleCenter,22);
            Ink.Say(spot,has?"Earned":r.Price,0,98,gap,16,has?xpTone:Ink.dim,TextAnchor.MiddleCenter,22);
        }
        var book=Panel(w*.62f+16,552,w*.38f-16,176,Ink.dim);float bw=w*.38f-16;
        Ink.Caps(book,"Record",24,10,200,16,Ink.dim,TextAnchor.MiddleLeft,20,.18f);
        void Row(float y,string name,string value,Color c){Ink.Say(book,name,24,y,220,17,c,TextAnchor.MiddleLeft,28);var t=Ink.Say(book,value,bw-244,y,220,17,Color.white,TextAnchor.MiddleRight,28);t.style.unityFontDefinition=Kit.Head;}
        string Wins(int i)=>me.wins[i]+" won   "+me.losses[i]+" lost";
        Row(38,"As the "+ProbeName,Wins(0),Color.Lerp(Ink.teal,Color.white,.2f));Row(70,"As the "+HunterName,Wins(1),Color.Lerp(Ink.ember,Color.white,.2f));
        Row(102,"Wins in a row",me.streak+"   best "+me.bestStreak,Ink.text);Row(134,"Time played",me.seconds<3600?Mathf.FloorToInt((float)me.seconds/60)+" min":(me.seconds/3600).ToString("0.0")+" h",Ink.text);
        BackButton(box,()=>Show(Form.Home));
        Rise(new Btn("Hangar",()=>Show(Form.Hangar),true,null,20).Pin(box,float.NaN,float.NaN,0,0,260,58));
    }
    /// <summary>A burning edge in the dark, the sample of a glow.</summary>
    static VisualElement Ember(Color tone,float size,bool dark){
        var box=new VisualElement().Ghost();box.style.width=box.style.height=size;box.style.backgroundColor=new Color(.018f,.028f,.036f);box.style.overflow=Overflow.Hidden;
        float k=dark?.3f:1;
        void Band(float wide,Color c)=>new Grad(false,(0,c.Fade(0)),(.5f,c),(1,c.Fade(0))).At(box,size*(.5f-wide*.5f),0,size*wide,size);
        Band(1,tone.Fade(.30f*k));Band(.34f,tone.Fade(.75f*k));Band(.09f,Color.Lerp(tone,Color.white,.7f).Fade(k));
        var edge=Ink.Part("m_edge",28).Fill(box);edge.style.unityBackgroundImageTintColor=Ink.dim.Fade(.6f);
        return box;
    }
    /// <summary>Little picture of a reward.</summary>
    static VisualElement Thumb(Reward r,float size,bool dark){
        if(r.Skin)return Face(r.Model,"",size,dark);
        if(r.kind==Reward.Kind.Glow)return Ember(r.Tone,size,dark);
        var box=new VisualElement().Ghost();var dim=dark?new Color(.32f,.38f,.42f):Color.white;
        if(r.kind==Reward.Kind.Frame){var wall=new VisualElement().Ghost().Pin(box,size*.08f,size*.08f,size*.08f,size*.08f);wall.style.backgroundColor=new Color(.02f,.04f,.05f);Fit(new VisualElement().Ghost().Image(r.Art,dim).Fill(box));}
        else if(r.kind==Reward.Kind.Banner){var clip=new VisualElement().Ghost().Pin(box,0,size*.2f,0,size*.2f);clip.style.overflow=Overflow.Hidden;var pic=new VisualElement().Ghost().Image(r.Art,dim).Fill(clip);pic.style.backgroundSize=new BackgroundSize(BackgroundSizeType.Cover);pic.style.backgroundPositionX=new BackgroundPosition(BackgroundPositionKeyword.Center);
            var edge=Ink.Part("m_edge",28).Fill(clip);edge.style.unityBackgroundImageTintColor=Ink.dim.Fade(.5f);}
        else{Fit(new VisualElement().Ghost().Image("Career/title",dim).Fill(box));}
        return box;
    }
}
