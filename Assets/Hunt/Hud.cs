using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

// Root of the interface: one UI Toolkit panel, scaled from a 1080-high reference.
// Layers from back to front: world marks, match HUD, windows, title or pause, tooltip.
public partial class Hunt {
    static readonly Color mint=new(.36f,1,.74f),steel=new(.56f,.72f,.79f),amber=new(1,.72f,.27f),slate=new(.60f,.69f,.76f),
        pale=new(.92f,.955f,.97f),ice=new(.30f,.93f,1),fire=new(1,.42f,.2f),gold=new(1,.8f,.36f),sky=new(.45f,.74f,1);
    const string ProbeName="Probe",HunterName="Zealot";
    /// <summary>Screen pixels per HUD unit.</summary>
    float scale=1;
    float uiScale=1;
    /// <summary>The one bar along the bottom: its height in HUD units, and the metal that shows around its three windows.</summary>
    const float BarHigh=256,BarRim=8,CardWide=391;
    float W=>Screen.width/scale;
    float H=>Screen.height/scale;
    PanelSettings panel;
    VisualElement root,worldLayer,matchLayer,windowLayer,screenLayer,tipBox;
    float nextSlow;
    bool slow,hudHidden;
    string Faction=>red?"hunter":"probe";

    void InitHud(){
        Kit.Init();
        LoadSettings();
        panel=Instantiate(Resources.Load<PanelSettings>("HudPanel"));
        var host=new GameObject("Interface");host.transform.SetParent(transform);host.SetActive(false);
        var document=host.AddComponent<UIDocument>();
        document.panelSettings=panel;
        host.SetActive(true);
        root=document.rootVisualElement;
        root.pickingMode=PickingMode.Ignore;
        root.style.position=Position.Absolute;
        root.style.left=root.style.top=root.style.right=root.style.bottom=0;
        worldLayer=new VisualElement().Ghost().Fill(root);
        matchLayer=new VisualElement().Ghost().Fill(root);
        windowLayer=new VisualElement().Ghost().Fill(root);
        screenLayer=new VisualElement().Ghost().Fill(root);
        BuildTooltip();
        InitPortrait();
        Rescale();
    }
    void CloseHud(){
        SetAim(Aim.None);foreach(var t in pointers)if(t)Destroy(t);
        if(panel)Destroy(panel);
        if(portraitView)Destroy(portraitView);if(studioWall)Destroy(studioWall);if(studioGlass)Destroy(studioGlass);
        foreach(var t in thumbnails)if(t)Destroy(t);
        if(radarImage)Destroy(radarImage);
    }
    void Rescale(){
        scale=Mathf.Max(.4f,Mathf.Min(Screen.height/1080f,Screen.width/1700f)*uiScale);
        if(panel.scale!=scale)panel.scale=scale;
    }
    /// <summary>Rebuilds everything that depends on the side being played.</summary>
    void BuildScreens(){
        worldLayer.Clear();matchLayer.Clear();windowLayer.Clear();screenLayer.Clear();
        Tile.Hovered=null;Push.Hovered=null;pauseBox=endBox=null;
        StageShow(!playing);
        if(!playing){BuildTitle();return;}
        BuildWorldMarks();
        BuildTopBar();
        BuildBar();
        BuildRadar();
        BuildInfo();
        BuildCard();
        BuildFeed();
        BuildPanels();
        dirty=true;nextSlow=0;
    }
    Vector2 checkedAt;int checkedFrame=-1;bool checkedWorld;
    /// <summary>True when no HUD element lies under this screen position (pixels, origin bottom left).</summary>
    public bool OverWorld(Vector2 cursor){
        if(menuOpen||!playing||root?.panel==null)return false;
        if(checkedFrame==Time.frameCount&&checkedAt==cursor)return checkedWorld;
        checkedFrame=Time.frameCount;checkedAt=cursor;
        return checkedWorld=root.panel.Pick(new Vector2(cursor.x/scale,(Screen.height-cursor.y)/scale))==null;
    }
    /// <summary>World position to HUD units. False behind the camera.</summary>
    bool Project(Vector3 at,out Vector2 p){
        var v=cam.WorldToScreenPoint(at);
        p=new Vector2(v.x/scale,H-v.y/scale);
        return v.z>0;
    }
    /// <summary>Called once per frame after the camera has moved.</summary>
    void Interface(){
        SetAim(CurrentAim());
        Rescale();
        slow=Time.unscaledTime>=nextSlow;
        if(slow)nextSlow=Time.unscaledTime+.1f;
        if(!playing){TickTitle();TickTooltip();return;}
        ReadFeed();
        TickWorldMarks();
        TickTopBar();
        TickRadar();
        TickInfo();
        TickCard();
        TickPanels();
        TickWindows();
        TickFeed();
        TickScreens();TickCinema();
        TickTooltip();
        matchLayer.Show(!hudHidden&&!menuOpen&&!(endBox!=null&&endBox.Shown()));
        windowLayer.Show(!hudHidden);
    }

    // ---- tooltip
    readonly Tip tip=new();
    Txt tipTitle,tipKey,tipBody,tipNeed,tipNote,tipGas,tipOre,tipTime;
    VisualElement tipCost,tipGasIcon,tipOreIcon,tipTimeIcon,tipRows,tipKeyBox;
    readonly List<(VisualElement line,Txt name,Txt from,Txt arrow,Txt to)> tipLines=new();
    VisualElement tipFor;float tipSince;
    void BuildTooltip(){
        tipBox=new VisualElement().Ghost().Skin("tip",30);
        new VisualElement().Ghost().Skin("tip",30).Fill(tipBox);new VisualElement().Ghost().Skin("tip",30).Fill(tipBox);
        tipBox.style.position=Position.Absolute;tipBox.style.width=356;
        tipBox.style.paddingLeft=tipBox.style.paddingRight=16;tipBox.style.paddingTop=11;tipBox.style.paddingBottom=13;
        root.Add(tipBox);
        T Flow<T>(T e,VisualElement parent,float top=0)where T:VisualElement{e.style.position=Position.Relative;e.style.marginTop=top;parent.Add(e);return e;}
        VisualElement Line(VisualElement parent,float top){
            var v=new VisualElement().Ghost();v.style.flexDirection=FlexDirection.Row;v.style.alignItems=Align.Center;return Flow(v,parent,top);
        }
        var head=Line(tipBox,0);
        tipTitle=Flow(new Txt(20,Color.white,TextAnchor.MiddleLeft,true).Wrap(),head);tipTitle.style.flexGrow=1;tipTitle.style.flexShrink=1;
        tipKeyBox=new VisualElement().Ghost().Skin("tag",18);tipKeyBox.style.height=25;tipKeyBox.style.minWidth=27;tipKeyBox.style.paddingLeft=tipKeyBox.style.paddingRight=8;tipKeyBox.style.marginLeft=8;
        tipKeyBox.style.justifyContent=Justify.Center;tipKeyBox.style.alignItems=Align.Center;head.Add(tipKeyBox);
        tipKey=Flow(new Txt(15,amber,TextAnchor.MiddleCenter,true),tipKeyBox);
        tipCost=Line(tipBox,7);
        (VisualElement,Txt) Price(string glyph,Color c){
            var i=new VisualElement().Ghost().Image("Glyphs/"+glyph,c);i.style.width=i.style.height=20;i.style.marginRight=5;tipCost.Add(i);
            var t=Flow(new Txt(17,Color.white,TextAnchor.MiddleLeft,false),tipCost);t.style.marginRight=17;return (i,t);
        }
        (tipGasIcon,tipGas)=Price("gas",mint);(tipOreIcon,tipOre)=Price("minerals",sky);(tipTimeIcon,tipTime)=Price("clock",slate);
        tipBody=Flow(new Txt(16,new Color(.79f,.86f,.9f),TextAnchor.UpperLeft,false).Wrap(),tipBox,7);
        tipRows=Flow(new VisualElement().Ghost(),tipBox,6);
        for(int i=0;i<8;i++){
            var line=Line(tipRows,2);
            var name=Flow(new Txt(15,slate,TextAnchor.MiddleLeft,false),line);name.style.flexGrow=1;
            var from=Flow(new Txt(15,pale,TextAnchor.MiddleRight,false),line);
            var arrow=Flow(new Txt(15,slate,TextAnchor.MiddleCenter,false),line);arrow.style.width=26;arrow.Set(">");
            var to=Flow(new Txt(16,mint,TextAnchor.MiddleRight,true),line);
            tipLines.Add((line,name,from,arrow,to));
        }
        tipNeed=Flow(new Txt(16,fire,TextAnchor.UpperLeft,false).Wrap(),tipBox,7);
        tipNote=Flow(new Txt(14,steel,TextAnchor.UpperLeft,false).Wrap(),tipBox,6);
        tipBox.Show(false);
    }
    /// <summary>Marks a panel that tooltips must not cover.</summary>
    const string Dock="dock",Side="side";
    void TickTooltip(){
        VisualElement over=(VisualElement)Tile.Hovered??(VisualElement)Push.Hovered??hoverZone;
        if(over!=null&&(over.panel==null||!Visible(over)))over=null;
        if(over!=tipFor){tipFor=over;tipSince=Time.unscaledTime;tipBox.Show(false);if(over==null)return;}
        else if(over==null||!slow&&tipBox.Shown())return;
        if(Time.unscaledTime-tipSince<.09f)return;
        tip.Clear();
        if(over is Tile t)t.tip?.Invoke(t,tip);
        else if(over is Push p)p.tip?.Invoke(tip);
        else if(over.userData is System.Action<Tip> fill)fill(tip);
        if(string.IsNullOrEmpty(tip.title)){tipBox.Show(false);return;}
        tipBox.Show(true);
        tipTitle.Set(tip.title);
        tipKeyBox.Show(!string.IsNullOrEmpty(tip.key));tipKey.Set(tip.key??"");
        void Cost(VisualElement icon,Txt text,double v,bool enough,string shown){
            icon.Show(v>0);text.Show(v>0);
            if(v>0)text.Set(shown,enough?Color.white:fire);
        }
        double haveGas=red?d?.rules.gas??0:d?.rules.minerals??0,haveOre=red?d?.rules.credits??0:d?.ore??0;
        Cost(tipGasIcon,tipGas,tip.gas,haveGas>=tip.gas,tip.gas.ToString("N0"));
        Cost(tipOreIcon,tipOre,tip.ore,haveOre>=tip.ore,tip.ore.ToString("N0"));
        Cost(tipTimeIcon,tipTime,tip.seconds,true,tip.seconds.ToString("0.#")+"s");
        tipCost.Show(tip.gas>0||tip.ore>0||tip.seconds>0);
        tipBody.Show(!string.IsNullOrEmpty(tip.body));tipBody.Set(tip.body??"");
        tipRows.Show(tip.rows.Count>0);
        for(int i=0;i<tipLines.Count;i++){
            var line=tipLines[i];bool on=i<tip.rows.Count;
            line.line.Show(on);if(!on)continue;
            var row=tip.rows[i];
            line.name.Set(row.name);line.from.Set(row.from);
            line.arrow.Show(row.to!=null);line.to.Show(row.to!=null);line.to.Set(row.to??"");
        }
        tipNeed.Show(!string.IsNullOrEmpty(tip.need));tipNeed.Set(tip.need==null?"":tip.need.StartsWith("Requires ")?"Requirements:\n - "+tip.need.Substring(9):tip.need);
        tipNote.Show(!string.IsNullOrEmpty(tip.note));tipNote.Set(tip.note??"");
        PlaceTip(over);
    }
    static bool Visible(VisualElement e){
        for(;e!=null;e=e.parent)if(!e.Shown())return false;
        return true;
    }
    void PlaceTip(VisualElement over){
        var at=over.worldBound;var dock=at;string kind="";
        for(var e=over;e!=null;e=e.parent)if(e.name==Dock||e.name==Side){dock=e.worldBound;kind=e.name;break;}
        const float w=356;
        var s=tipBox.style;
        float x=Mathf.Clamp(at.center.x-w/2,10,W-w-10);
        // Above the command card, unless a window stands there: the panel in the middle stays readable.
        if(cardBox!=null&&dock==cardBox.worldBound&&shopBox?.Shown()!=true&&powerBox?.Shown()!=true){
            x=W-w-10;s.top=StyleKeyword.Auto;s.bottom=H-dock.y+BarRim+(cardTag.Shown()?36:8);
        }else if(kind==Side){
            x=dock.x-w-8;if(x<8)x=dock.xMax+8;
            float tall=tipBox.layout.height;if(float.IsNaN(tall))tall=200;
            s.top=Mathf.Clamp(at.y,8,Mathf.Max(8,H-tall-8));s.bottom=StyleKeyword.Auto;
        }else if(at.center.y>H/2){s.top=StyleKeyword.Auto;s.bottom=Mathf.Max(H-dock.y,BarHigh)+8;}
        else{s.top=dock.yMax+8;s.bottom=StyleKeyword.Auto;}
        s.left=x;
    }
    VisualElement hoverZone;
    /// <summary>Gives any element a tooltip.</summary>
    T Explain<T>(T e,System.Action<Tip> fill)where T:VisualElement{
        e.pickingMode=PickingMode.Position;e.userData=fill;
        e.RegisterCallback<PointerEnterEvent>(_=>hoverZone=e);
        e.RegisterCallback<PointerLeaveEvent>(_=>{if(hoverZone==e)hoverZone=null;});
        return e;
    }

    // ---- shared unit facts
    float MaxHealth(Duel.Unit u)=>u==d.hunter?d.rules.MaxHP:u.kind==0||u.kind>0?Duel.MaxLife(u):Mathf.Max(u.hp,Duel.MaxLife(u));
    bool Own(Duel.Unit u)=>u!=null&&(u==d.hunter)==red;
    string UnitName(Duel.Unit u)=>u==d.runner?ProbeName:u==d.hunter?HunterName:Duel.Title(u);
    string ModelName(Duel.Unit u)=>views.TryGetValue(u,out var v)?v.model:HeroModel(u==d.hunter);
    static string PlanModel(int id)=>HuntArt.ModelFor(Duel.Plans[id].kind,Duel.Plans[id].tier,Duel.Plans[id].model);
    static readonly string[] kindIcons={"gas","hold","turrets","trade","mines","learn","detect","merc","supply","mine"};
    static string ModelIcon(string model,int kind){
        string path="Icons/b_"+model;
        return Kit.Tex(path)?path:"Icons/"+(kind>=0&&kind<kindIcons.Length?kindIcons[kind]:kind==-2?"hunter":kind==-3?"miner":kind==-4?"merc":kind==-5?"vehicle":kind==-6?"constructor":"runner");
    }
    string UnitIcon(Duel.Unit u)=>u.kind==-4?"Icons/merc"+u.level:u.kind==-3?"Icons/miner"+Mathf.Clamp(u.level,1,9):
        u.kind==-5?"Icons/"+(u.level==1?"car":u.level==2?"vehicle":"train"):u.kind==-6?"Icons/constructor":ModelIcon(ModelName(u),u.kind);
}
