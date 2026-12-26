using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

// The hangar: every skin and chroma on the real unit, standing on the title stage, and everything else that can be worn.
public partial class Hunt {
    static readonly string[] hangarTabs={HunterName,ProbeName,"Frames","Banners","Titles"};
    static readonly Reward.Kind[] hangarKinds={Reward.Kind.Hunter,Reward.Kind.Runner,Reward.Kind.Frame,Reward.Kind.Banner,Reward.Kind.Title};
    static int hangarTab=-1;
    /// <summary>The page that shows a kind of reward. Glows are chosen beside the Zealot's skins.</summary>
    static int HangarTab(Reward.Kind k)=>Mathf.Max(0,Array.IndexOf(hangarKinds,k));
    static string Worn(Profile p,Reward.Kind k)=>k switch{Reward.Kind.Hunter=>p.hunterSkin,Reward.Kind.Runner=>p.runnerSkin,Reward.Kind.Frame=>p.frame,Reward.Kind.Banner=>p.banner,Reward.Kind.Glow=>p.glow,_=>p.title};
    static void Wear(Reward.Kind kind,string id)=>Profile.Change(p=>{
        if(id!=""&&!p.Has(id))return false;
        switch(kind){case Reward.Kind.Hunter:p.hunterSkin=id;break;case Reward.Kind.Runner:p.runnerSkin=id;break;case Reward.Kind.Frame:p.frame=id;break;case Reward.Kind.Banner:p.banner=id;break;case Reward.Kind.Glow:p.glow=id;break;default:p.title=id;break;}
        return true;
    });
    static bool Fresh(Reward r)=>Profile.Mine.Has(r.id)&&!Profile.Mine.seen.Contains(r.id);
    /// <summary>Earned rewards nobody has looked at yet.</summary>
    static int FreshCount(){int n=0;foreach(var r in Reward.All)if(r.Ready&&Fresh(r))n++;return n;}
    static string PlainName(Reward.Kind k)=>k switch{Reward.Kind.Hunter=>"Crimson",Reward.Kind.Runner=>"Standard",Reward.Kind.Title=>"No title",Reward.Kind.Banner=>"No banner",_=>"Plain frame"};

    void Hangar(){
        const float w=700,h=812;
        var box=Sheet("Rewards","Hangar",w,h);
        if(hangarTab<0)hangarTab=pickHunter?0:1;
        var host=new VisualElement().Ghost().At(box,0,154,w,h-154);VisualElement body=null;int shown=hangarTab;
        void Open(int n){
            int way=n>=shown?1:-1;shown=hangarTab=n;var kind=hangarKinds[n];
            body?.Leave(-22*way);var at=body=new VisualElement().Ghost().Fill(host);
            wave=.03f;turn=way;
            bool hunter=kind==Reward.Kind.Hunter,hero=hunter||kind==Reward.Kind.Runner;turnHint?.Show(hero);
            if(hero){StageSide(hunter);RefreshPlate();}
            if(hunter){Wardrobe(at,w,h-154);turn=1;return;}
            var all=new List<(string id,Reward r)>{("",null)};foreach(var r in Reward.Of(kind))if(r.Ready)all.Add((r.id,r));
            // Nearest first: by level, then by rank.
            all.Sort((a,b)=>Far(a.r).CompareTo(Far(b.r)));
            static int Far(Reward r)=>r==null?-1:(r.level>0?r.level:1000+r.rank)*32+Reward.Of(r.kind).IndexOf(r);
            int across=kind==Reward.Kind.Banner?3:4;float gap=10,cell=(w-gap*(across-1))/across,tall=kind switch{Reward.Kind.Runner=>140,Reward.Kind.Frame=>150,Reward.Kind.Banner=>116,_=>58};
            var cards=new Pick[all.Count];int chosen=Mathf.Max(0,all.FindIndex(x=>x.id==Worn(Profile.Mine,kind)));
            float foot=h-154-190;
            var name=Ink.Caps(at,"",0,foot,440,28,Color.white,TextAnchor.MiddleLeft,38,.08f);
            var about=Ink.Say(at,"",0,foot+40,440,17,Ink.text,TextAnchor.MiddleLeft,26);
            Btn wear=null;
            void Choose(int i,bool quick=false){
                chosen=i;var (id,r)=all[i];bool has=id==""||Profile.Mine.Has(id),on=Worn(Profile.Mine,kind)==id;
                for(int k=0;k<cards.Length;k++)cards[k].On(k==i,quick);
                name.Set((r?.name??PlainName(kind)).ToUpperInvariant());
                about.Set(on?"In use":has?"Yours to use":"Earned at "+r.Where,on?xpTone:has?Ink.text:Ink.gold);
                wear.Set(on?"In use":has?"Equip":"Locked");wear.Off(on||!has);
                if(hero)StageSkin(false,id,!has);
                if(!quick){name.Enter(0,12,0,.18f);about.Enter(.03f,12,0,.18f);}
            }
            for(int i=0;i<all.Count;i++){
                int k=i;var (id,r)=all[i];bool has=id==""||Profile.Mine.Has(id);
                var card=cards[i]=new Pick(Ink.teal,()=>{if(chosen!=k)Choose(k);}).At(at,i%across*(cell+gap),i/across*(tall+gap),cell,tall);
                if(kind==Reward.Kind.Title){
                    Ink.Say(card,r?.name??PlainName(kind),16,has?0:4,cell-28,16,has?Color.white:Ink.dim,TextAnchor.MiddleLeft,has?tall:30);
                    if(!has)Ink.Say(card,r.Price,16,30,cell-28,16,Ink.gold.Fade(.8f),TextAnchor.MiddleLeft,20);
                }else{
                    float art=hero?has?90:80:has?104:92;
                    VisualElement pic=kind==Reward.Kind.Frame?FrameSample(id,art,!has):r!=null?Thumb(r,art,!has):hero?Face("Runner","",art):null;if(kind==Reward.Kind.Banner)pic=null;
                    if(kind==Reward.Kind.Banner){var strip=new VisualElement().Ghost().At(card,10,10,cell-20,(cell-20)*.29f);PlateBed(strip,id,has?0:.72f);}
                    pic?.At(card,(cell-art)/2,10,art,art);
                    Ink.Say(card,r?.name??PlainName(kind),4,tall-(has?32:kind==Reward.Kind.Banner?42:46),cell-8,16,has?Color.white:Ink.dim,TextAnchor.MiddleCenter,22);
                    if(!has){
                        Ink.Say(card,r.Price,4,tall-23,cell-8,16,Ink.gold.Fade(.8f),TextAnchor.MiddleCenter,18);
                        Kit.Icon(card,"Glyphs/locked",cell-30,10,18,Ink.dim);
                    }
                }
                if(r!=null&&Fresh(r)){var tag=Ink.Caps(card,"New",cell-54,kind==Reward.Kind.Title?20:8,46,14,Ink.gold,TextAnchor.MiddleRight,18,.1f);tag.style.color=Ink.gold;}
                Rise(card,.012f);
            }
            Rise(name,0);Rise(about);
            wear=Rise(new Btn("Equip",()=>{
                Wear(kind,all[chosen].id);Sound.Learn();Choose(chosen,true);cards[chosen].Shine();
                if(hero)StageCheer(false);
                RefreshPlate();
            },true,null,20).At(at,w-240,foot+4,240,58));
            Choose(chosen,true);turn=1;
            // Opening the page counts as having looked.
            bool any=false;foreach(var x in all)any|=x.r!=null&&Fresh(x.r);
            if(any)Profile.Change(p=>{foreach(var x in all)if(x.r!=null&&p.Has(x.id)&&!p.seen.Contains(x.id))p.seen.Add(x.id);return true;});
        }
        turnHint=Ink.Say(formBox,"Drag to turn",0,0,240,17,Ink.dim,TextAnchor.MiddleCenter,24).Pin(formBox,float.NaN,float.NaN,float.NaN,16,240,24);turnHint.style.top=StyleKeyword.Auto;turnHint.style.left=Length.Percent(66);turnHint.Enter(.6f,0,8);
        var tabs=Rise(new Tabs(hangarTabs,w/hangarTabs.Length,Open,16).At(box,0,92,w,44));tabs.Open(hangarTab);
        RegisterTabs(box,tabs,w);
        Open(hangarTab);
        BackButton(box,()=>Show(Form.Home));
        PlateCorner();
    }
    Txt turnHint;
    /// <summary>The Zealot's page: a skin first, then its chroma, then the colour it burns in. All three are worn together.</summary>
    void Wardrobe(VisualElement at,float w,float h){
        var me=Profile.Mine;var looks=Reward.Of(Reward.Kind.Hunter).FindAll(r=>r.Ready);
        string suit=Reward.SuitOf(me.hunterSkin),skin=me.hunterSkin,glow=me.glow;
        bool Has(string id)=>string.IsNullOrEmpty(id)||Profile.Mine.Has(id);
        var suits=new List<string>();foreach(var s in Reward.suits)if(s==""||looks.Exists(r=>r.id==s))suits.Add(s);
        List<string> Chromas(string s){
            var list=looks.FindAll(r=>r.Suit==s&&r.Chroma);list.Sort((a,b)=>Far(a).CompareTo(Far(b)));var ids=new List<string>{s};foreach(var r in list)ids.Add(r.id);return ids;
            static int Far(Reward r)=>(r.level>0?r.level:1000+r.rank)*256+Reward.Of(r.kind).IndexOf(r);
        }
        Action<bool> show=null,fill=null;
        const float gap=8,cards=170,small=70.2f,tile=104;
        float wide=(w-gap*(suits.Count-1))/suits.Count,row2=cards+16,row3=row2+30+tile+12,foot=h-190;
        // --- skins
        var suitCards=new Pick[suits.Count];
        for(int i=0;i<suits.Count;i++){
            string s=suits[i];var of=Chromas(s);int have=0;bool news=false;foreach(var c in of){if(Has(c))have++;news|=Reward.Find(c) is Reward r&&Fresh(r);}
            var card=suitCards[i]=new Pick(Ink.ember,()=>{if(suit!=s){suit=s;skin=Reward.SuitOf(Profile.Mine.hunterSkin)==s?Profile.Mine.hunterSkin:s;fill(false);show(false);}}).At(at,i*(wide+gap),0,wide,cards);
            Face(s==""?"Hunter":"Hunter_"+s.Substring(2),"",112).At(card,(wide-112)/2,10,112,112);
            Ink.Caps(card,Reward.SuitName(s),4,124,wide-8,18,Color.white,TextAnchor.MiddleCenter,22,.06f);
            Ink.Say(card,have+" of "+of.Count+" chromas",4,145,wide-8,16,Ink.dim,TextAnchor.MiddleCenter,18);
            if(news)NewDot(card,wide-20);
            Rise(card,.02f);
        }
        // --- chromas
        var chromaWord=Ink.Caps(at,"Chroma",0,row2,300,16,Ink.dim,TextAnchor.MiddleLeft,22,.18f);var chromaName=Ink.Say(at,"",110,row2,w-110,17,Color.white,TextAnchor.MiddleLeft,22);
        var chromaRow=new VisualElement().Ghost().At(at,0,row2+28,w,tile);var chromaCards=new List<(string id,Pick card)>();
        fill=first=>{
            chromaRow.Clear();chromaCards.Clear();var ids=Chromas(suit);
            for(int i=0;i<ids.Count;i++){
                string id=ids[i];var r=Reward.Find(id);bool has=Has(id);
                var card=new Pick(Ink.ember,()=>{if(skin!=id){skin=id;show(false);}}).At(chromaRow,i*(small+gap+.5f),0,small,tile);
                new Gem(Skins.Sample(id),!has).At(card,(small-54)/2,8,54,54);
                Ink.Say(card,r==null||!r.Chroma?"Original":r.name,0,64,small,16,has?Color.white:Ink.dim,TextAnchor.MiddleCenter,20);
                Ink.Say(card,has?"":r.Price,0,82,small,16,Ink.gold.Fade(.85f),TextAnchor.MiddleCenter,18);
                if(r!=null&&Fresh(r))NewDot(card,small-14);
                chromaCards.Add((id,card));card.Enter((first?.10f:0)+i*.018f,first?26:14,0,.18f);
            }
        };
        // --- glows
        Ink.Caps(at,"Glow",0,row3,300,16,Ink.dim,TextAnchor.MiddleLeft,22,.18f);var glowName=Ink.Say(at,"",110,row3,w-110,17,Color.white,TextAnchor.MiddleLeft,22);
        var glowIds=new List<string>();foreach(var r in Reward.Of(Reward.Kind.Glow))glowIds.Add(r.id);var glowCards=new List<Pick>();var glowPrices=new List<Txt>();
        // Every look burns in one of these colours by nature. That one is always free and is kept as "no glow chosen", so the look keeps its exact fire.
        string Natural()=>Skins.Natural(skin);bool GlowOk(string id)=>id==""||id==Natural()||Has(id);string Pickable(string id)=>id==Natural()?"":id;
        for(int i=0;i<glowIds.Count;i++){
            string id=glowIds[i];var r=Reward.Find(id);bool has=Has(id);
            var card=new Pick(Ink.ember,()=>{if(glow!=Pickable(id)){glow=Pickable(id);show(false);}}).At(at,i*(small+gap+.5f),row3+28,small,has?64:tile-20);
            var e=Ember(r.Tone,48,!has).At(card,8,8,small-16,48);Stretch(e,small-16);
            glowPrices.Add(has?null:Ink.Say(card,r.Price,0,60,small,16,Ink.gold.Fade(.85f),TextAnchor.MiddleCenter,18));
            if(Fresh(r))NewDot(card,small-14);
            glowCards.Add(card);Rise(card,.01f);
        }
        // --- what it is, and the one button
        new Grad(false,(0,Ink.dim.Fade(.35f)),(1,Ink.dim.Fade(0))).At(at,0,foot-14,w,1);
        var name=Ink.Caps(at,"",0,foot,440,28,Color.white,TextAnchor.MiddleLeft,38,.08f);var about=Ink.Say(at,"",0,foot+40,440,17,Ink.text,TextAnchor.MiddleLeft,26);
        Btn wear=Rise(new Btn("Equip",()=>{
            Wear(Reward.Kind.Hunter,skin);Wear(Reward.Kind.Glow,glow);Sound.Learn();StageCheer(true);RefreshPlate();show(true);
            foreach(var c in chromaCards)if(c.id==skin)c.card.Shine();
        },true,null,20).At(at,w-240,foot+4,240,58));
        show=quick=>{
            for(int i=0;i<suits.Count;i++)suitCards[i].On(suits[i]==suit,quick);
            foreach(var c in chromaCards)c.card.On(c.id==skin,quick);
            if(glow==Natural())glow="";string lit=glow==""?Natural():glow;
            for(int i=0;i<glowIds.Count;i++){glowCards[i].On(glowIds[i]==lit,quick);glowPrices[i]?.Set(GlowOk(glowIds[i])?"":Reward.Find(glowIds[i]).Price);}
            var look=Reward.Find(skin);var burn=Reward.Find(glow);string chroma=look==null||!look.Chroma?"Original":look.name;
            chromaName.Set(chroma);glowName.Set(Reward.Find(lit).name);
            bool skinOk=Has(skin),glowOk=GlowOk(glow),on=Profile.Mine.hunterSkin==skin&&Pickable(Profile.Mine.glow)==glow;
            name.Set((Reward.SuitName(suit)+(chroma=="Original"?"":" "+chroma)).ToUpperInvariant());
            about.Set(on?"In use":!skinOk?chroma+" is earned at "+look.Where:!glowOk?burn.name+" glow is earned at "+burn.Where:"Yours to use",on?xpTone:skinOk&&glowOk?Ink.text:Ink.gold);
            wear.Set(on?"In use":skinOk&&glowOk?"Equip":"Locked");wear.Off(on||!skinOk||!glowOk);
            StageSkin(true,skin,!skinOk,glow);
            if(!quick){name.Enter(0,12,0,.18f);about.Enter(.03f,12,0,.18f);}
        };
        fill(true);Rise(name,0);Rise(about);show(true);
        // Opening the page counts as having looked.
        Profile.Change(p=>{foreach(var r in Reward.All)if((r.kind==Reward.Kind.Hunter||r.kind==Reward.Kind.Glow)&&r.Ready&&p.Has(r.id)&&!p.seen.Contains(r.id))p.seen.Add(r.id);return true;});
        static void Stretch(VisualElement e,float to){e.style.width=to;}
        static void NewDot(VisualElement card,float x){var dot=new VisualElement().Ghost().At(card,x,7,9,9);dot.style.backgroundColor=Ink.gold;dot.style.rotate=new Rotate(45);}
    }
    static VisualElement FrameSample(string id,float size,bool dark){
        var face=Face(Profile.Mine.hunterSkin==""?"Hunter":Skins.Model(true,Profile.Mine.hunterSkin),id,size,dark);
        return face;
    }

    // ---- my own plate in the corner
    VisualElement plateBox;
    /// <summary>My plate in the upper right corner. On the home page it opens the career.</summary>
    void PlateCorner(){
        plateBox=new VisualElement().Ghost().Pin(formBox,float.NaN,40,56,float.NaN,430,112);
        RefreshPlate();plateBox.Enter(.12f,30);
    }
    void RefreshPlate(){
        if(plateBox?.panel==null&&plateBox?.parent==null)return;
        plateBox.Clear();var me=Card.Of(Profile.Mine);bool home=form==Form.Home;
        if(home){
            var pick=new Pick(Ink.teal,()=>Show(Form.Career)){body=.35f,line=0}.Fill(plateBox);
            pick.RegisterCallback<PointerEnterEvent>(_=>plateGo?.Tone(Color.white));pick.RegisterCallback<PointerLeaveEvent>(_=>plateGo?.Tone(Ink.dim));
        }
        Plate(me,stageHunter,"You",430).Fill(plateBox);
        if(home){int n=FreshCount();plateGo=Ink.Say(plateBox,n==0?"Open your career":n==1?"1 new reward in the hangar":n+" new rewards in the hangar",0,118,430,17,n==0?Ink.dim:Ink.gold,TextAnchor.MiddleRight,24);if(n>0)plateGo=null;}
    }
    Txt plateGo;

    // ---- the skins on the stage
    readonly string[] stageWorn={"",""};
    float stageSpin,stageSpinGoal,stageDim,stageDimGoal;bool stageHeld;
    /// <summary>Dresses one of the two rivals. A locked skin stands in the dark.</summary>
    void StageSkin(bool hunter,string id,bool locked=false,string glow=null){
        stageDimGoal=locked?1:0;
        int i=hunter?1:0;string model=Skins.Model(hunter,id,glow??Profile.Mine.glow);
        if(!stage||stageWorn[i]==model)return;
        stageWorn[i]=model;
        var old=hunter?zealotRig:probeRig;var place=old.transform;
        if(hunter!=lastDressed.hunter||Skins.Suit(model)!=lastDressed.suit)stageSpin=stageSpinGoal=Mathf.Repeat(stageSpinGoal+180,360)-180;lastDressed=(hunter,Skins.Suit(model));
        var rig=StageCast(model);rig.transform.SetPositionAndRotation(place.position,place.rotation);
        if(hunter){old.Override(null);if(phaseSkin)Destroy(phaseSkin);phaseSkin=null;zealotRig=rig;}else probeRig=rig;
        Destroy(old.gameObject);rig.Warp();rig.Loop(hunter?Clip.Stalk:Clip.Idle);
    }
    (bool hunter,string suit) lastDressed;
    ModelRig StageCast(string name){var o=HuntArt.Spawn(name,stageOrigin);o.transform.SetParent(stage.transform,true);Layer(o.transform,StageLayer);return o.GetComponent<ModelRig>();}
    /// <summary>Both rivals wear what the player chose.</summary>
    void StageDress(){
        var me=Profile.Mine;StageSkin(false,me.runnerSkin);StageSkin(true,me.hunterSkin);
    }
    void StageCheer(bool hunter){(hunter?zealotRig:probeRig)?.Fire(hunter?Clip.Show:Clip.Cast);Sound.Select(hunter);}
    /// <summary>In the hangar the unit stands and breathes. It turns only when it is dragged, and stays as it was left.</summary>
    void StageTurn(float dt){
        bool show=form==Form.Hangar&&!playing;
        var m=Mouse.current;
        if(show&&m!=null&&Application.isFocused){
            if(m.leftButton.wasPressedThisFrame&&m.position.ReadValue().x>Screen.width*.52f)stageHeld=true;
            if(!m.leftButton.isPressed)stageHeld=false;
        }else stageHeld=false;
        if(show&&stageHeld&&sideTime>2)stageSpinGoal-=m.delta.ReadValue().x*.45f*1080/Mathf.Max(1,Screen.height);
        else if(!show)stageSpinGoal=Mathf.Round(stageSpinGoal/360)*360;
        stageSpin=Mathf.Lerp(stageSpin,stageSpinGoal,1-Mathf.Exp(-dt*(show?14:3)));
        if(!show)stageDimGoal=0;
        stageDim=Mathf.MoveTowards(stageDim,stageDimGoal,dt*3);
        // One unit alone in the light.
        var other=stageHunter?probeRig:zealotRig;bool alone=show&&sideTime>1.7f;
        if(other.gameObject.activeSelf==alone)other.gameObject.SetActive(!alone);
        bool parked=!show&&!stagePair;if(truckRig.gameObject.activeSelf!=parked)truckRig.gameObject.SetActive(parked);
        (stageHunter?zealotRig:probeRig).gameObject.SetActive(true);
        if(sideTime>2&&!stagePair&&pairTime>=PairTime){
            var rig=stageHunter?zealotRig:probeRig;var mark=stageHunter?zealotFront:probeFront;
            rig.transform.rotation=Quaternion.Euler(0,mark.w+stageSpin,0);
        }
    }
}

/// <summary>A cut stone in the two colours of a chroma, with its glow along the middle.</summary>
public sealed class Gem:VisualElement {
    readonly (Color main,Color second,Color glow) tone;readonly float dim;
    public Gem((Color main,Color second,Color glow) tone,bool dark){this.tone=tone;dim=dark?.38f:1;pickingMode=PickingMode.Ignore;generateVisualContent+=Draw;}
    void Draw(MeshGenerationContext g){
        float w=contentRect.width,h=contentRect.height;if(!(w>8&&h>8))return;
        var pen=g.painter2D;Vector2 top=new(w/2,2),right=new(w-2,h/2),low=new(w/2,h-2),left=new(2,h/2),mid=new(w/2,h/2);
        void Face(Color c,float light,params Vector2[] p){
            // Little samples need a touch more light than the armour itself.
            var k=Color.Lerp(c,Color.white,.06f)*(light*dim);k.a=1;pen.fillColor=k;pen.BeginPath();pen.MoveTo(p[0]);for(int i=1;i<p.Length;i++)pen.LineTo(p[i]);pen.ClosePath();pen.Fill();
        }
        Face(tone.main,1.18f,top,mid,left);Face(tone.main,.86f,left,mid,low);Face(tone.second,1.12f,top,right,mid);Face(tone.second,.80f,right,low,mid);
        void Line(Color c,float wide,params Vector2[] p){pen.strokeColor=c;pen.lineWidth=wide;pen.BeginPath();pen.MoveTo(p[0]);for(int i=1;i<p.Length;i++)pen.LineTo(p[i]);if(p.Length>2)pen.ClosePath();pen.Stroke();}
        Vector2 a=new(w/2,h*.20f),b=new(w/2,h*.80f);
        Line(tone.glow.Fade(.28f*dim),7,a,b);Line(Color.Lerp(tone.glow,Color.white,.25f)*new Color(dim,dim,dim,1),2.4f,a,b);
        Line(new Color(.72f,.82f,.88f,.55f*dim),1.4f,top,right,low,left);
    }
}
