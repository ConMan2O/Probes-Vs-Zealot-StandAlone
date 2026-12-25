using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

// The hangar: every skin on the real unit, turning on the title stage, and everything else that can be worn.
public partial class Hunt {
    static readonly string[] hangarTabs={HunterName,ProbeName,"Glow","Frames","Banners","Titles"};
    static readonly Reward.Kind[] hangarKinds={Reward.Kind.Hunter,Reward.Kind.Runner,Reward.Kind.Glow,Reward.Kind.Frame,Reward.Kind.Banner,Reward.Kind.Title};
    static int hangarTab=-1;
    static string Worn(Profile p,Reward.Kind k)=>k switch{Reward.Kind.Hunter=>p.hunterSkin,Reward.Kind.Runner=>p.runnerSkin,Reward.Kind.Frame=>p.frame,Reward.Kind.Banner=>p.banner,Reward.Kind.Glow=>p.glow,_=>p.title};
    static void Wear(Reward.Kind kind,string id)=>Profile.Change(p=>{
        if(id!=""&&!p.Has(id))return false;
        switch(kind){case Reward.Kind.Hunter:p.hunterSkin=id;break;case Reward.Kind.Runner:p.runnerSkin=id;break;case Reward.Kind.Frame:p.frame=id;break;case Reward.Kind.Banner:p.banner=id;break;case Reward.Kind.Glow:p.glow=id;break;default:p.title=id;break;}
        return true;
    });
    static bool Fresh(Reward r)=>Profile.Mine.Has(r.id)&&!Profile.Mine.seen.Contains(r.id);
    /// <summary>Earned rewards nobody has looked at yet.</summary>
    static int FreshCount(){int n=0;foreach(var r in Reward.All)if(r.Ready&&Fresh(r))n++;return n;}
    static string PlainName(Reward.Kind k)=>k switch{Reward.Kind.Hunter=>"Crimson",Reward.Kind.Runner=>"Standard",Reward.Kind.Title=>"No title",Reward.Kind.Banner=>"No banner",Reward.Kind.Glow=>"Its own",_=>"Plain frame"};

    void Hangar(){
        const float w=700,h=812;
        var box=Sheet("Rewards","Hangar",w,h);
        if(hangarTab<0)hangarTab=pickHunter?0:1;
        var host=new VisualElement().Ghost().At(box,0,154,w,h-154);VisualElement body=null;int shown=hangarTab;
        void Open(int n){
            int way=n>=shown?1:-1;shown=hangarTab=n;var kind=hangarKinds[n];
            body?.Leave(-22*way);var at=body=new VisualElement().Ghost().Fill(host);
            wave=.03f;turn=way;
            bool blaze=kind==Reward.Kind.Glow,hunter=blaze||kind==Reward.Kind.Hunter,hero=hunter||kind==Reward.Kind.Runner;
            if(hero){StageSide(hunter);RefreshPlate();}
            var all=new List<(string id,Reward r)>{("",null)};foreach(var r in Reward.Of(kind))if(r.Ready)all.Add((r.id,r));
            // Nearest first: by level, then by rank.
            all.Sort((a,b)=>Far(a.r).CompareTo(Far(b.r)));
            static int Far(Reward r)=>r==null?-1:(r.level>0?r.level:1000+r.rank)*32+Reward.Of(r.kind).IndexOf(r);
            int across=kind==Reward.Kind.Banner?3:4;float gap=10,cell=(w-gap*(across-1))/across,tall=kind switch{Reward.Kind.Hunter or Reward.Kind.Runner or Reward.Kind.Glow=>140,Reward.Kind.Frame=>150,Reward.Kind.Banner=>116,_=>58};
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
                if(blaze)StageSkin(true,Profile.Mine.hunterSkin,!has,id);else if(hero)StageSkin(hunter,id,!has);
                if(!quick){name.Enter(0,12,0,.18f);about.Enter(.03f,12,0,.18f);}
            }
            for(int i=0;i<all.Count;i++){
                int k=i;var (id,r)=all[i];bool has=id==""||Profile.Mine.Has(id);
                var card=cards[i]=new Pick(hunter?Ink.ember:Ink.teal,()=>{if(chosen!=k)Choose(k);}).At(at,i%across*(cell+gap),i/across*(tall+gap),cell,tall);
                if(kind==Reward.Kind.Title){
                    Ink.Say(card,r?.name??PlainName(kind),16,has?0:4,cell-28,16,has?Color.white:Ink.dim,TextAnchor.MiddleLeft,has?tall:30);
                    if(!has)Ink.Say(card,r.Price,16,30,cell-28,16,Ink.gold.Fade(.8f),TextAnchor.MiddleLeft,20);
                }else{
                    float art=hero?has?90:80:has?104:92;
                    VisualElement pic=kind==Reward.Kind.Frame?FrameSample(id,art,!has):r!=null?Thumb(r,art,!has):blaze?Ember(BodyTone??new Color(1,.42f,.14f),art,false):hero?Face(hunter?"Hunter":"Runner","",art):null;if(kind==Reward.Kind.Banner)pic=null;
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
                if(hero)StageCheer(hunter);
                RefreshPlate();
            },true,null,20).At(at,w-240,foot+4,240,58));
            Choose(chosen,true);turn=1;
            // Opening the page counts as having looked.
            bool any=false;foreach(var x in all)any|=x.r!=null&&Fresh(x.r);
            if(any)Profile.Change(p=>{foreach(var x in all)if(x.r!=null&&p.Has(x.id)&&!p.seen.Contains(x.id))p.seen.Add(x.id);return true;});
        }
        var tabs=Rise(new Tabs(hangarTabs,w/hangarTabs.Length,Open,16).At(box,0,92,w,44));tabs.Open(hangarTab);
        RegisterTabs(box,tabs,w);
        Open(hangarTab);
        BackButton(box,()=>Show(Form.Home));
        PlateCorner();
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
        var rig=StageCast(model);rig.transform.SetPositionAndRotation(place.position,place.rotation);
        if(hunter){old.Override(null);if(phaseSkin)Destroy(phaseSkin);phaseSkin=null;zealotRig=rig;}else probeRig=rig;
        Destroy(old.gameObject);rig.Warp();rig.Loop(Clip.Idle);
    }
    ModelRig StageCast(string name){var o=HuntArt.Spawn(name,stageOrigin);o.transform.SetParent(stage.transform,true);Layer(o.transform,StageLayer);return o.GetComponent<ModelRig>();}
    /// <summary>Both rivals wear what the player chose.</summary>
    void StageDress(){
        var me=Profile.Mine;StageSkin(false,me.runnerSkin);StageSkin(true,me.hunterSkin);
    }
    void StageCheer(bool hunter){(hunter?zealotRig:probeRig)?.Fire(hunter?Clip.Attack:Clip.Cast);Sound.Select(hunter);}
    /// <summary>In the hangar the unit turns slowly, or follows the mouse while it is held.</summary>
    void StageTurn(float dt){
        bool show=form==Form.Hangar&&!playing;
        var m=Mouse.current;
        if(show&&m!=null&&Application.isFocused){
            if(m.leftButton.wasPressedThisFrame&&m.position.ReadValue().x>Screen.width*.52f)stageHeld=true;
            if(!m.leftButton.isPressed)stageHeld=false;
        }else stageHeld=false;
        if(show&&sideTime>2)stageSpinGoal+=stageHeld?-m.delta.ReadValue().x*.45f:dt*16;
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
