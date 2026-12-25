using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

// Reads the event feed once per frame: alerts, the centre banner, floating numbers and match statistics.
public partial class Hunt {
    int feedCursor;
    Vector2? lastAlertAt;float lastAlertTime=-99;bool lastAlertBad;
    sealed class Alert { public VisualElement box,icon;public Txt text,time;public string key="",label="";public int count;public float born=-99;public Vector2? at;public bool bad; }
    readonly List<Alert> alerts=new();
    VisualElement banner;Txt bannerText,bannerSub;float bannerUntil;

    // Match statistics.
    sealed class Tally {
        public double dealt,taken,repaired,gained;public int built,lost,upgrades,razed,hired,casts,bought;
        public float peak;
        public readonly List<Vector2> econ=new();   // x gas income per second, y hunter minerals earned so far
        public readonly List<float> times=new();
    }
    Tally tally=new();float nextSample;
    void ResetFeed(){
        feedCursor=0;tally=new Tally();nextSample=0;lastAlertAt=null;lastAlertTime=-99;bannerUntil=0;messageUntil=0;
        foreach(var a in alerts){a.born=-99;a.key="";}
    }
    void BuildFeed(){
        alerts.Clear();
        for(int i=0;i<3;i++){
            var a=new Alert();
            a.box=new VisualElement().Skin("alert",24).Pin(matchLayer,8,float.NaN,float.NaN,radarHigh+84+i*37,312,34);a.box.name=Dock;
            a.icon=Kit.Icon(a.box,"Glyphs/alert",10,7,20,amber);
            a.text=Kit.Text(a.box,"",39,0,226,15,pale,TextAnchor.MiddleLeft,false,34);
            a.time=new Txt(13,slate,TextAnchor.MiddleRight,false).Pin(a.box,float.NaN,0,10,0,50);
            a.box.RegisterCallback<PointerDownEvent>(e=>{if(a.at.HasValue){SetLock(false);focus=a.at.Value;Sound.Click();}e.StopPropagation();});
            a.box.Show(false);alerts.Add(a);
        }
        banner=new VisualElement().Ghost().Band(new Color(.01f,.03f,.05f,.94f)).Pin(matchLayer,float.NaN,150,float.NaN,float.NaN,760,86);
        banner.style.left=Length.Percent(50);banner.style.marginLeft=-380;
        bannerText=Kit.Text(banner,"",0,10,760,34,Color.white,TextAnchor.MiddleCenter,true,42);
        bannerSub=Kit.Text(banner,"",0,51,760,18,pale,TextAnchor.MiddleCenter,false,24);
        banner.Show(false);
    }
    void Banner(string text,string sub,Color c,float seconds=3.5f){
        if(banner==null)return;
        bannerText.Set(text,c);bannerSub.Set(sub);bannerUntil=Time.unscaledTime+seconds;
    }
    void Notify(string label,string glyph,Vector2? at,bool bad=false,string key=null){
        key??=label;
        if(at.HasValue){lastAlertAt=at;lastAlertTime=Time.unscaledTime;lastAlertBad=bad;}
        foreach(var old in alerts)if(old.key==key&&Time.unscaledTime-old.born<7){old.count++;old.born=Time.unscaledTime;old.at=at??old.at;Show(old);return;}
        if(alerts.Count==0)return;
        // The oldest row moves to the bottom and becomes the newest one.
        var a=alerts[alerts.Count-1];alerts.RemoveAt(alerts.Count-1);alerts.Insert(0,a);
        a.key=key;a.label=label;a.at=at;a.bad=bad;a.count=1;a.born=Time.unscaledTime;
        a.icon.style.backgroundImage=Kit.Tex("Glyphs/"+glyph);
        a.icon.style.unityBackgroundImageTintColor=bad?fire:mint;
        if(bad)a.box.Skin("alert",24);else a.box.Skin("tag",18);
        a.time.Set(Kit.Clock(d.time));Show(a);
    }
    static void Show(Alert a){a.text.Set(a.label,a.bad?new Color(1,.78f,.68f):pale);if(a.count>1)a.time.Set("x"+a.count);}
    void TickFeed(){
        float now=Time.unscaledTime;int row=0;
        foreach(var a in alerts){
            float age=now-a.born;bool on=age<6&&a.key!="";
            a.box.Show(on);if(!on)continue;
            a.box.style.bottom=radarHigh+84+row++*37;
            a.box.style.opacity=age>4.5f?(6-age)/1.5f:1;
            a.box.style.left=8;
        }
        bool show=now<bannerUntil&&d.winner==0;
        banner.Show(show);if(show)banner.style.opacity=Mathf.Clamp01((bannerUntil-now)*2.5f);
        if(d.time>=nextSample&&d.winner==0){
            nextSample=d.time+2;
            float income=(float)GasIncome;tally.peak=Mathf.Max(tally.peak,income);
            tally.econ.Add(new Vector2(income,(float)d.hunterIncome));tally.times.Add(d.time);
        }
    }
    void ReadFeed(){
        while(d.Next(ref feedCursor,out var e))Digest(e);
    }
    void Digest(Duel.Event e){
        var u=e.unit;
        switch(e.type){
            case Fx.Built:tally.built++;break;
            case Fx.Spawned:
                if(red||u==null||u.kind<0)break;
                if(u.kind!=1)Notify(UnitName(u)+" ready","build",e.p);break;
            case Fx.UpgradeDone:
                tally.upgrades++;
                if(red||u==null)break;
                if(u.kind==7)Notify(Duel.Offer((int)e.value+157)?.name+" done","research",e.p);
                else if(u.kind!=1)Notify(UnitName(u)+" reached tier "+u.level,"upgrade",e.p,false,"up"+u.kind+"/"+u.level);break;
            case Fx.Hired:
                tally.hired++;if(red||u==null)break;
                Notify(UnitName(u)+" ready",u.kind==Duel.Merc?"merc":"miner",e.p);break;
            case Fx.Hit:
                if(u==null)break;
                if(u==d.hunter)tally.taken+=e.value;else tally.dealt+=e.value;
                if(u==me)hurtGlow=Mathf.Clamp(hurtGlow+.10f+e.value/MaxHealth(me),0,.32f);
                if(Own(u))FloatNumber(u,e.p,e.value,1);
                else if(d.Visible(u,red)||u.hp<=0&&d.Seen(e.p,red))FloatNumber(u,e.p,e.value,0);
                break;
            case Fx.Income:
                if(e.red!=red)break;
                if(red){if(e.value>=2)FloatNumber(d.hunter,d.hunter.p,e.value,2);}
                break;
            case Fx.Repaired:if(!red)FloatNumber(u,e.p,e.value,4);tally.repaired+=e.value;break;
            case Fx.PickedUp:
                if(red){FloatNumber(null,e.p,e.value,2);Notify("Pallet: +"+Kit.Compact(e.value)+" minerals","minerals",e.p);}
                else Notify(HunterName+" took a pallet: "+Kit.Compact(e.value),"minerals",null,true);break;
            case Fx.DropSpawned:if(d.Seen(e.p,red))Notify("Pallet dropped","event",e.p,!red);break;
            case Fx.Raid:
                if(red)break;
                Notify((u==null?"Base":UnitName(u))+" under attack",u!=null&&u.kind==9?"mines":"attack",e.p,true,"raid"+(u==null?0:u.kind));break;
            case Fx.Destroyed:
                if(e.red){tally.razed++;Notify(UnitName(u)+(red||u.kind!=9?" destroyed":" lost, vision gone"),u.kind==9?"mines":"attack",e.p,!red);}
                break;
            case Fx.Killed:
                if(u==null||u==d.hunter||u==d.runner)break;
                tally.lost++;if(!red)Notify(UnitName(u)+" lost","merc",e.p,true);break;
            case Fx.Salvaged:tally.gained+=e.value;if(!red)FloatNumber(null,e.p,e.value,3);break;
            case Fx.Purchased:tally.bought++;if(red&&e.id>=0&&e.id<Arsenal.Items.Length)Notify(Arsenal.Items[e.id].name+" bought","shop",null);break;
            case Fx.Ability:tally.casts++;break;
            case Fx.Denied:
                if(e.red!=red)break;
                Refuse(!red&&!string.IsNullOrEmpty(d.refusal)?d.refusal:"Not possible right now");break;
            case Fx.Warning:Warned(e);break;
        }
    }
    Vector2 surge;float surgeUntil=-1;
    void Warned(Duel.Event e){
        switch(e.id){
            case 0:Banner(red?"You are released":"The "+HunterName+" is loose",red?"Find the "+ProbeName+" before its base grows":"It earns with every hit. Do not feed it",red?amber:fire);break;
            case 1:if(!red)Notify("Turret table: "+e.value.ToString("0")+" points for 8","turrets",null);break;
            case 2:Banner("Gold ground is open","Rich mineral fields can be built on",gold);break;
            case 4:if(!red)Banner("Cloak field active","All probe units are cloaked and 10% faster",ice,2.8f);break;
            case 5:if(!red)Notify("Cloak field lost","cloak",null,true);break;
            case 6:Banner("Doom","The "+HunterName+" falls in 2 seconds",fire,2.5f);break;
            case 7:if(!red)Notify("Turret bonus "+e.value.ToString("0")+" of 8","turrets",null,false,"stack");break;
            case 8:if(!red)Notify("Salvaging the base in 5s","salvage",null,true);break;
            case 10:
                if(red){surge=e.p;surgeUntil=d.time+12;Notify("Generator upgrading","gas",e.p,false);}
                else Notify(HunterName+" knows the region","gas",null,true);break;
            case 9:if(!red)Notify("Supply blocked","supply",null,true);break;
        }
    }
}
