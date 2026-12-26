using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

// Top bar (clock, objective, enemy health, resources, turret bonus) and the middle console.
public partial class Hunt {
    // ---- top bar
    VisualElement topLeft;
    Txt clockText,eventText,eventTime,stackText,earnText;
    readonly Txt[] resources=new Txt[4];
    readonly VisualElement[] pips=new VisualElement[8];
    VisualElement eventBox,stackBox;
    void BuildTopBar(){
        var left=topLeft=new VisualElement().Skin("top_"+Faction,64).Pin(matchLayer,0,-4,float.NaN,float.NaN,438,64);left.name=Dock;
        var menu=new Tile(42).At(left,14,9,42,42);menu.Put("Icons/menu");menu.click=_=>{Sound.Click();TogglePause();};
        menu.tip=(_,t)=>{t.title="Menu";t.key=Keys.Name("pause");t.body=link==null?"Pauses a practice match.":"A LAN match keeps running.";};
        Kit.Icon(left,"Glyphs/clock",70,19,22,steel);
        clockText=Kit.Text(left,"0:00",98,12,80,25,Color.white,TextAnchor.MiddleLeft,true,36);
        new VisualElement().Ghost().Image("Panels/divider",steel.Fade(.5f)).At(left,176,15,1,32);
        Explain(new VisualElement(),CoachTip).At(left,64,8,140,46);
        eventBox=new VisualElement().At(left,182,15,242,30);
        Kit.Icon(eventBox,"Glyphs/event",9,6,18,amber);
        eventText=Kit.Text(eventBox,"",34,0,160,15,pale,TextAnchor.MiddleLeft,false,30);
        eventTime=new Txt(17,amber,TextAnchor.MiddleRight,true).Pin(eventBox,float.NaN,0,4,0,54);
        Explain(eventBox,t=>{t.title="Next event";t.body=nextEventInfo;});


        float w=red?620:560;
        var right=new VisualElement().Skin("top_"+Faction,64).Pin(matchLayer,float.NaN,-4,0,float.NaN,w,64);right.name=Dock;
        void Cell(int i,string glyph,Color c,System.Action<Tip> fill){
            float cw=(w-24)/4,x=12+i*cw;
            var zone=Explain(new VisualElement(),fill).At(right,x,8,cw,46);
            Kit.Icon(zone,"Glyphs/"+glyph,10,9,28,c);
            resources[i]=Kit.Text(zone,"",45,0,cw-46,22,Color.white,TextAnchor.MiddleLeft,true,46);
            if(i>0)new VisualElement().Ghost().Image("Panels/divider",steel.Fade(.4f)).At(right,x,15,1,32);
        }
        if(red){
            Cell(0,"minerals",sky,t=>{t.title="Minerals";t.body="Every hit pays minerals equal to your damage. The last hit on a Generator, mine, mercenary, car or truck pays twice. You also earn 1 per second.";t.Row("Total earned",Kit.Compact(d.hunterIncome));});
            Cell(1,"gas",mint,t=>{t.title="Gas";t.body="Late equipment costs gas. The shop converts 64,000 minerals into 1 gas. There is no way back.";});
            Cell(2,"damage",fire,t=>{t.title="Attack";HunterFacts(t);});
            Cell(3,"shield",ice,t=>{t.title="Damage blocked";t.body="Share of each hit that your armour stops. Better armour is in the shop.";t.Row("Life",Kit.Compact(d.rules.MaxHP));t.Row("Regeneration",Kit.Rate(d.rules.Regen)+" /s");});
        }else{
            Cell(0,"gas",mint,t=>{t.title="Gas";t.body="Produced by your generator and mines. Pays for almost everything.";t.Row("Income",Kit.Rate(GasIncome)+" /s");});
            Cell(1,"minerals",sky,t=>{t.title="Minerals";t.body="Mined by Depot miners or bought at the Market. Needed for higher tiers.";t.Row("Income",Kit.Rate(OreIncome)+" /s");});
            Cell(2,"income",mint,t=>{t.title="Gas income";t.Row("Per second",Kit.Rate(GasIncome));t.Row("Turret bonus","+"+(3.5f*d.stacks).ToString("0.#")+"%");if(d.ninja)t.Row("Cloak field","+10%");});
            Cell(3,"supply",pale,t=>{t.title="Supply";t.body="Every miner takes one supply. Each Repository adds five, up to three.";t.Row("In use",d.Used+" / "+d.Supply);});
        }
        stackBox=new VisualElement().Skin("tag",18).Pin(matchLayer,float.NaN,64,12,float.NaN,SideWide,34);
        if(red){
            Kit.Icon(stackBox,"Glyphs/crown",10,7,20,gold);
            earnText=Kit.Text(stackBox,"",38,0,220,15,pale,TextAnchor.MiddleLeft,false,34);
            Explain(stackBox,t=>{t.title="Total earned";t.body="All minerals you earned this match. The Probe sees this number too.";t.Row("Per second, last 10s",Kit.Rate(FeedRate));});
        }else{
            Kit.Icon(stackBox,"Glyphs/turrets",9,7,20,ice);
            for(int i=0;i<8;i++){pips[i]=new VisualElement().Ghost().At(stackBox,36+i*15,10,12,14);pips[i].style.backgroundColor=new Color(.1f,.16f,.2f);}
            stackText=Kit.Text(stackBox,"",164,0,130,15,pale,TextAnchor.MiddleLeft,false,34);
            Kit.Icon(stackBox,"Glyphs/hunter",SideWide-130,8,18,fire);
            earnText=Kit.Text(stackBox,"",SideWide-105,0,98,15,pale,TextAnchor.MiddleLeft,false,34);
            Explain(stackBox,t=>{
                t.title="Turret bonus "+d.stacks+" / 8";
                t.body="Turrets earn points by tier. Each step raises generator and mine output by 3.5%. The points needed grow with the clock and early turrets stop counting.";
                t.Row("Points",d.points.ToString(),d.goal+" for all 8");
                t.Row("Bonus","+"+(3.5f*d.stacks).ToString("0.#")+"%");
                t.Row(HunterName+" earned",Kit.Compact(d.hunterIncome)+" minerals");
            });
        }
    }
    /// <summary>Armour is always shown as the share it stops, so more is better everywhere.</summary>
    static string Blocked(float taken)=>((1-taken)*100).ToString("0.#")+"%";
    void HunterFacts(Tip t){
        var r=d.rules;
        t.Row("Damage",Kit.Compact(r.Damage));t.Row("Attack interval",r.Interval.ToString("0.##")+"s");
        t.Row("Damage per second",Kit.Compact(r.Damage/r.Interval));t.Row("Speed",d.HuntSpeed.ToString("0.##"));
        t.Row("Sight",r.Sight.ToString("0.#"));t.Row("Detects within",r.Detect.ToString("0.#"));
    }
    double GasIncome{get{
        double n=0;
        foreach(var b in d.buildings.Values){
            if(b.build>0)continue;
            if(b.kind==0)n+=d.GasRate(b.level)*d.Pace(b);
            else if(b.kind==9)n+=b.yieldRate*d.Pace(b);
        }
        return n;
    }}
    double OreIncome{get{double n=0;foreach(var w in d.workers)n+=d.OreRate(w);return n;}}
    string nextEventInfo="";
    static readonly int[] tableMinutes={3,5,7,10,13,15,21};
    /// <summary>The next scheduled change both players can plan for.</summary>
    bool NextEvent(out string name,out float at){
        string best=null,why="";float when=float.MaxValue;
        void Try(float t,string n,string info){if(t>d.time&&t<when){when=t;best=n;why=info;}}
        Try(Rules.HeadStart,red?"You are released in":HunterName+" arrives in",red?"You can buy equipment now and move when the timer ends.":"Find a defensible spot and place your generator before the timer ends.");
        if(!red&&d.ninjaOn&&!d.ninja)Try(60,"Cloak field possible in","Finish a structure or upgrade after 1:00 to start it. No turret may score points.");
        if(!red)foreach(int m in tableMinutes)Try(m*60,"Turret table rises in","More turret points are needed for each income step, and old low tiers stop counting.");
        if(arena==3)Try(300,"Gold ground opens in","Rich mineral ground can be built on from 5:00.");
        name=best;at=when;nextEventInfo=why;
        return best!=null;
    }
    void TickTopBar(){
        clockText.Set(Kit.Clock(d.time));
        if(!slow)return;
        bool any=NextEvent(out string label,out float at);
        // Only what is about to happen earns a place on screen.
        any&=at-d.time<=45;
        eventBox.Show(any);topLeft.style.width=any?438:188;
        if(any){eventText.Set(label);eventTime.Set(Kit.Clock(at-d.time+.99f),at-d.time<10?fire:amber);}
        if(red){
            resources[0].Num(d.rules.credits);resources[1].Num(d.rules.gas);resources[2].Num(d.rules.Damage);
            resources[3].Set(Blocked(d.rules.Taken));
            earnText.Set("Earned  "+Kit.Compact(d.hunterIncome)+"   +"+Kit.Rate(FeedRate)+" /s");
        }else{
            resources[0].Num(d.rules.minerals);resources[1].Num(d.ore);
            resources[2].Set("+"+Kit.Rate(GasIncome));
            resources[3].Set(d.Used+" / "+d.Supply,d.Used>=d.Supply?fire:Color.white);
            for(int i=0;i<8;i++)pips[i].style.backgroundColor=i<d.stacks?mint:new Color(.1f,.16f,.2f);
            stackText.Set(d.stacks+" / 8   +"+(3.5f*d.stacks).ToString("0.#")+"%");
            earnText.Num(d.hunterIncome);
        }
    }

    // ---- middle console
    Bar queueBar;
    VisualElement infoBox,singleBox,manyBox,portraitBox,sidePower,sideBag,sideQueue,sideMarket,sideText;
    Txt nameText,kindText,stateText,sideNote,marketNote,queueName,queueNote;
    Bar lifeBar,shieldBar,workBar;
    readonly (VisualElement icon,Txt value,VisualElement zone)[] facts=new (VisualElement,Txt,VisualElement)[6];
    readonly string[] factNames=new string[6];
    // Passengers of a vehicle: one square per seat, a click lets that one out.
    VisualElement cargoBox;Txt cargoText;
    readonly Tile[] seats=new Tile[16];
    readonly List<Duel.Unit> aboardNow=new();
    readonly int[] seatOf=new int[16];readonly float[] seatLit=new float[16];
    readonly Tile[] many=new Tile[40],bagTiles=new Tile[6],queueTiles=new Tile[5],powerTiles=new Tile[2];
    readonly Txt[] powerNames=new Txt[2];
    readonly Push[] tabs=new Push[10];
    Quads marketChart;VisualElement divide;
    readonly List<float> prices=new();
    float nextPrice;
    Duel.Unit shownUnit;
    void BuildInfo(){
        infoBox=new VisualElement().Skin("inset_"+Faction,32).Pin(barBox,BarRim,BarRim,2*BarRim+CardWide,BarRim);infoBox.name=Dock;
        var page=infoPage=new VisualElement().Ghost().Pin(infoBox,float.NaN,0,float.NaN,0,InfoWide);page.style.left=Length.Percent(50);page.style.marginLeft=-InfoWide/2;
        for(int i=0;i<10;i++){
            int n=(i+1)%10;
            tabs[i]=new Push(n.ToString(),()=>Recall(n),15).Pin(matchLayer,0,float.NaN,float.NaN,BarHigh,62,32);tabs[i].name=Dock;tabs[i].Show(false);
            tabs[i].tip=t=>{t.title="Group "+n;t.key=n.ToString();t.body="Select this group. Press twice to centre on it. Ctrl+"+n+" saves the selection, Shift+"+n+" adds to it.";};
        }
        singleBox=new VisualElement().Ghost().Fill(page);
        manyBox=new VisualElement().Ghost().Fill(page);
        manyName=Kit.Text(manyBox,"",TextLeft,10,400,25,Color.white,TextAnchor.MiddleLeft,true,30);manyNote=Kit.Text(manyBox,"",TextLeft+370,12,200,16,steel,TextAnchor.MiddleRight,false,28);
        for(int i=0;i<many.Length;i++){
            var t=many[i]=new Tile(53).At(manyBox,TextLeft+i%10*58,10+i/10*56,53,53);t.index=i;
            t.click=PickMember;t.tip=MemberTip;
        }
        var well=portraitWell=new VisualElement().Skin("well",30).At(page,8,8,224,224);
        if(!studioWall)studioWall=Studio(red,false);if(!studioGlass)studioGlass=Studio(red,true);
        var frame=new VisualElement().Ghost().At(well,3,3,218,218);frame.style.overflow=Overflow.Hidden;
        portraitWall=new VisualElement().Ghost().Pin(frame,-14,-14,-14,-14);portraitWall.style.backgroundImage=studioWall;wallFor="";wallStands=false;
        portraitBox=new VisualElement().Ghost().At(well,3,3,218,218);
        portraitBox.style.backgroundImage=Background.FromRenderTexture(portraitView);
        portraitShade=new VisualElement().Ghost().At(well,3,3,218,218);portraitShade.style.backgroundImage=studioGlass;
        Explain(well,t=>{var u=selected;if(u==null){if(rockPicked>=0){t.title=FieldName;t.body=FieldNote;}return;}u=Shown;t.title=UnitName(u);t.body=Describe(u);t.note="Click to centre the camera";});
        well.RegisterCallback<PointerDownEvent>(e=>{if(selected!=null){SetLock(false);focus=Smooth(selected);}else if(rockPicked>=0){SetLock(false);focus=Duel.Rock(rockPicked);}});
        nameText=Kit.Text(singleBox,"",TextLeft,10,240,25,Color.white,TextAnchor.MiddleLeft,true,30);
        kindText=Kit.Text(singleBox,"",TextLeft+140,12,190,16,steel,TextAnchor.MiddleRight,false,28);
        lifeBar=new Bar(mint,16).At(singleBox,TextLeft,47,330,26);
        // The same blocks as on the bars in the field.
        for(int i=1;i<20;i++){var cut=new VisualElement().Ghost().At(lifeBar,2+326*i/20,2,2,22);cut.style.backgroundColor=new Color(.01f,.03f,.04f,.5f);}
        lifeBar.text.BringToFront();BuildCargo();
        shieldBar=new Bar(new Color(.35f,.75f,1),13).At(singleBox,TextLeft,76,330,18);
        workBar=new Bar(amber,14).At(singleBox,TextLeft,78,330,20);
        stateText=Kit.Text(singleBox,"",TextLeft,93,330,16,amber,TextAnchor.MiddleLeft,false,20);
        for(int i=0;i<6;i++){
            int n=i;
            var zone=Explain(new VisualElement(),t=>{t.title=factNames[n];FactTip(n,t);}).At(singleBox,TextLeft+i%3*111,152+i/3*38,109,34);
            facts[i]=(Kit.Icon(zone,"Glyphs/damage",0,5,24,steel),Kit.Text(zone,"",31,0,78,18,pale,TextAnchor.MiddleLeft,false,34),zone);
        }
        divide=new VisualElement().Ghost().Image("Panels/divider",steel.Fade(.5f)).At(singleBox,TextLeft+344,20,1,200);
        VisualElement Aside(){var v=new VisualElement().Ghost().At(singleBox,TextLeft+354,36,230,168);v.Show(false);return v;}
        sidePower=Aside();sideBag=Aside();sideQueue=Aside();sideMarket=Aside();sideText=Aside();
        for(int i=0;i<2;i++){
            powerTiles[i]=new Tile(72).At(sidePower,18+i*108,14,72,72);powerTiles[i].index=i;powerTiles[i].tip=PowerSlotTip;
            powerTiles[i].click=t=>{if((t.index==0?d.primary:d.secondary)<0)OpenPage(Page.Abilities);else Command(70+t.index);};
            powerNames[i]=Kit.Text(sidePower,"",i*108+2,92,104,15,pale,TextAnchor.UpperCenter,false,40);powerNames[i].style.whiteSpace=WhiteSpace.Normal;
        }
        for(int i=0;i<6;i++){
            var t=bagTiles[i]=new Tile(70).At(sideBag,4+i%3*75,10+i/3*76,70,70);t.index=i;t.tip=BagTip;
            t.click=_=>OpenPage(Page.Shop);t.alternate=SellSlot;
        }
        // Like a production building: what is being made and how far along, then the numbered places behind it.
        queueName=Kit.Text(sideQueue,"",2,0,226,16,pale);
        queueBar=new Bar(mint,14).At(sideQueue,82,34,144,19);
        for(int i=0;i<5;i++){
            var t=queueTiles[i]=new Tile(i==0?70:50).At(sideQueue,i==0?2:2+(i-1)*57,i==0?26:106,i==0?70:50,i==0?70:50);t.index=i;
            t.tip=QueueTip;t.click=_=>Command(163);
            if(i>0)Kit.Text(sideQueue,(i+1).ToString(),5+(i-1)*57,107,20,14,steel);
        }
        queueNote=Kit.Text(sideQueue,"",82,57,144,15,slate,TextAnchor.UpperLeft,false,40);queueNote.style.whiteSpace=WhiteSpace.Normal;
        Kit.Text(sideMarket,"Price of 10 minerals",2,0,226,15,steel);
        var chartWell=new VisualElement().Ghost().Skin("well",30).At(sideMarket,0,26,226,84);
        marketChart=new Quads().Pin(chartWell,6,6,6,6);
        marketNote=Kit.Text(sideMarket,"",2,116,226,16,pale,TextAnchor.UpperLeft,false,44);marketNote.style.whiteSpace=WhiteSpace.Normal;
        sideNote=new Txt(16,new Color(.77f,.84f,.88f),TextAnchor.UpperLeft,false).Wrap().Pin(sideText,4,4,2,0);
        shownUnit=null;prices.Clear();FitRadar();
    }
    const float InfoWide=840,TextLeft=250;
    /// <summary>The strips under the resources are as wide as the bar above them.</summary>
    float SideWide=>red?596:536;
    Txt manyName,manyNote;
    VisualElement portraitWell,portraitWall,infoPage;string wallFor;bool wallStands;Texture2D studioWall,studioGlass;
    /// <summary>What the middle panel shows: inside a vehicle that is the vehicle.</summary>
    Duel.Unit Shown=>!red&&selected==d.runner&&d.ride!=null?d.ride:selected;
    void BuildCargo(){
        cargoBox=new VisualElement().Ghost().Fill(singleBox);
        cargoText=Kit.Text(cargoBox,"",TextLeft,78,330,16,steel,TextAnchor.MiddleLeft,false,22);
        for(int i=0;i<16;i++){
            var t=seats[i]=new Tile(46).At(cargoBox,TextLeft,104,46,46);t.index=i;seatOf[i]=0;
            t.click=c=>{
                if(c.index>=aboardNow.Count)return;var u=aboardNow[c.index];
                if(u==d.runner)Issue(176);else Issue(187,u.id);
                Sound.Click();
            };
            t.tip=(c,tip)=>{
                if(c.index>=aboardNow.Count)return;var u=aboardNow[c.index];
                tip.title=UnitName(u);tip.Row("Life",Kit.Compact(Mathf.Ceil(u.hp))+" / "+Kit.Compact(MaxHealth(u)));
                tip.note=u==d.runner?"Click to leave the vehicle.":Shown.rally>=0?"Click to unload. Walks to the rally point.":"Click to unload. Starts to mine when minerals are close by.";
            };
        }
    }
    void TickCargo(Duel.Unit v){
        bool mine=v!=null&&v.kind==Duel.Transport&&Own(v);
        cargoBox.Show(mine);
        if(!mine){aboardNow.Clear();System.Array.Clear(seatOf,0,16);return;}
        for(int i=0;i<16;i++)if(seatLit[i]>0){seatLit[i]=Mathf.Max(0,seatLit[i]-Time.unscaledDeltaTime*1.6f);seats[i].Pulse(seatLit[i]);}
        aboardNow.Clear();if(d.ride==v)aboardNow.Add(d.runner);
        foreach(var w in d.workers)if(w.carrier==v)aboardNow.Add(w);
        int cap=Duel.Capacity(v.level),row=cap>10?8:cap;
        float size=cap<=5?104:cap<=10?55:60,gap=cap<=5?8:3;
        for(int i=0;i<16;i++){
            var t=seats[i];t.Show(i<cap);if(i>=cap)continue;
            t.style.width=t.style.height=size;t.style.left=TextLeft+i%row*(size+gap);t.style.top=(cap>10?106:108)+i/row*(size+3);
            if(i>=aboardNow.Count){t.Empty();t.Health(-1);seatOf[i]=0;continue;}
            var u=aboardNow[i];
            t.Put(u==d.runner?"Icons/runner":UnitIcon(u),"",false,u==d.runner);t.Health(u.hp/MaxHealth(u));
            if(seatOf[i]!=u.id){seatOf[i]=u.id;seatLit[i]=1;}
        }
        cargoText.Set("Aboard  "+aboardNow.Count+" / "+cap+(aboardNow.Count>0?"     Click one to unload":""));
    }
    void PickMember(Tile t){
        if(t.index>=selection.Count)return;
        var u=selection[t.index];
        if(Shift)selection.Remove(u);else{selection.Clear();selection.Add(u);}
        mode=0;dirty=true;Sound.Click();
    }
    void MemberTip(Tile t,Tip tip){
        if(t.index>=selection.Count)return;
        var u=selection[t.index];
        tip.title=UnitName(u);tip.Row("Life",Kit.Compact(Mathf.Ceil(u.hp))+" / "+Kit.Compact(MaxHealth(u)));
        if(u.kind>=0)tip.Row("Tier",Duel.Grade(u.kind,u.level).ToString());
        tip.note="Click to select. Shift+click to remove.";
    }
    string Describe(Duel.Unit u)=>u==d.runner?"Builds the base and carries two powers. The match is lost if it dies.":u==d.hunter?"Hunts the "+ProbeName+". Earns minerals with every hit and shops at the centre of the map.":
        u.kind switch{
            -3=>"Stays at a mineral field and earns minerals there. Milestones of the Generator ask for good miners.",-4=>"Fights on its own when an enemy comes near.",-5=>"Carries the "+ProbeName+" and hides it inside. Can blink anywhere.",-6=>"Builds one automated mine and is used up.",
            0=>"Produces gas and strengthens all mines. Each upgrade asks for better miners. The "+HunterName+" can feed on it.",1=>"Blocks the way. Higher tiers also block damage.",2=>"Shoots the "+HunterName+" on sight. Turret points raise income.",
            _=>Duel.Plans[u.plan].detail};
    void Fact(int i,string glyph,string name,string value,Color? c=null){
        var f=facts[i];f.zone.Show(true);
        if(factNames[i]!=name||f.icon.userData as string!=glyph){factNames[i]=name;f.icon.userData=glyph;f.icon.style.backgroundImage=Kit.Tex("Glyphs/"+glyph);}
        f.value.Set(value,c??pale);
    }
    void FactTip(int i,Tip t){
        t.body=factNames[i] switch{
            "Damage blocked"=>"Share of each hit that the armour stops.","Attack interval"=>"Seconds between attacks.","Detection"=>"Cloaked units this close are visible.",
            "Turret points"=>"Counts toward the turret bonus while the clock allows this tier.",_=>null};
        if(selected==d.hunter&&red)HunterFacts(t);
    }
    void TickInfo(){
        bool field=selection.Count==0&&rockPicked>=0;
        if(selected!=null||field)DrawPortrait();
        var u=Shown;
        bool group=selection.Count>1;
        // Nothing selected, nothing in the way.
        singleBox.Show((u!=null||field)&&!group);manyBox.Show(group);portraitWell.Show(u!=null||field);
        if(field)SetPortrait(d.Rich(rockPicked)?"CrystalRich":"Crystal","Idle");
        if(u!=null)SetPortrait(ModelName(u),u.kind<0?"Idle":VisualState(u));
        TickCargo(group?null:u);
        if(u!=null&&!group){
            float max=MaxHealth(u),f=u.hp/max;
            if(shownUnit!=u){lifeBar.Snap();shieldBar.Snap();workBar.Snap();}
            lifeBar.Set(f,f<.28f?new Color(1,.25f,.15f):f<.6f?new Color(.88f,.60f,.16f):new Color(.15f,.68f,.40f));
            float shieldMax=u==d.hunter?0:Duel.MaxShield(u);
            shieldBar.Show(shieldMax>0);
            if(shieldMax>0)shieldBar.Set(u.shield/shieldMax);
            float left=u.build>0?u.build:u.upgrade>0?u.upgrade:0,total=u.build>0?u.buildTime:u.upgradeTime;
            Timers(u);bool timed=left<=0&&running.Count>0;
            workBar.Show(left>0||timed);cargoText.Show(!(left>0||timed));workBar.style.top=shieldMax>0?97:77;
            if(left>0)workBar.Set(total>0?1-left/total:0,amber);
            else if(timed){workBar.Set(running[0].part,new Color(.36f,.40f,.44f));workBar.text.Set(running[0].name+"  "+Mathf.CeilToInt(running[0].left)+"s");}
            if(u==d.runner)for(int i=0;i<2;i++)TickPower(i,powerTiles[i],powerNames[i]);
            if(u.queue.Count>0)queueBar.Set(u.trainTime>0?1-u.train/u.trainTime:0);
        }
        if(!slow&&shownUnit==u&&shownRock==rockPicked)return;
        shownUnit=u;shownRock=rockPicked;
        int at=0;
        for(int i=0;i<10;i++){
            int n=(i+1)%10;var members=groups[n];
            tabs[i].Show(members.Count>0);
            if(members.Count==0)continue;
            tabs[i].style.left=infoBox.layout.x+at++*66;
            tabs[i].Set(Kit.Int(n),Kit.Int(members.Count));
            tabs[i].On(members.Count==selection.Count&&members.Contains(selected));
        }
        if(field)FieldInfo();
        if(u==null)return;
        if(group){
            // A small group gets large pictures under the name of whoever's card is showing.
            bool few=selection.Count<=14;int alike=0;foreach(var m in selection)if(m.kind==u.kind)alike++;
            manyName.Show(few);manyNote.Show(few);
            if(few){manyName.Set(UnitName(u)+(alike>1?"  x"+alike:""));manyNote.Set(selection.Count+" selected");}
            for(int i=0;i<many.Length;i++){
                if(few&&i<14)many[i].Resize(76).At(manyBox,TextLeft+i%7*82,50+i/7*84,76,76);
                else many[i].Resize(53).At(manyBox,TextLeft+i%10*58,10+i/10*56,53,53);
                if(i>=selection.Count){many[i].Empty();many[i].Show(false);continue;}
                var m=selection[i];many[i].Show(true);
                bool more=i==many.Length-1&&selection.Count>many.Length;
                many[i].Put(UnitIcon(m),"",false,i==0,more?"+"+(selection.Count-i):"",m.kind>=0&&m.level>1?Kit.Int(Duel.Grade(m.kind,m.level)):"");
                many[i].Health(m.hp/MaxHealth(m));
            }
            return;
        }
        InfoText(u);
    }
    void InfoText(Duel.Unit u){
        var r=d.rules;
        nameText.Set(UnitName(u));
        kindText.Set(u.kind>=0?u.level>Rules.Limit(u.kind)?"Final tier":Rules.Limit(u.kind)>1?"Tier "+u.level+" / "+Rules.Limit(u.kind):"Structure":u.kind==-1?"Field engineer":u.kind==-2?"Assault unit":u.kind==-3?"Miner":u.kind==-4?"Mercenary":u.kind==-5?"Transport":"Mine builder");
        lifeBar.text.Set(Kit.Compact(Mathf.Ceil(u.hp))+" / "+Kit.Compact(MaxHealth(u)));
        if(shieldBar.Shown())shieldBar.text.Set(Kit.Compact(u.shield));
        bool cargo=u.kind==Duel.Transport&&Own(u);
        // On a vehicle the passengers take the lower half, so its facts stand to the right of the life bar.
        for(int i=3;i<5;i++){var s=facts[i].zone.style;s.left=cargo?TextLeft+354:TextLeft+i%3*111;s.top=cargo?20+(i-3)*38:190;}
        if(u.build>0)workBar.text.Set("Assembling  "+u.build.ToString("0.0")+"s");
        else if(u.upgrade>0)workBar.text.Set("Upgrading to tier "+(u.level+1)+"  "+u.upgrade.ToString("0.0")+"s");
        string state=!Own(u)?"Enemy":u==d.runner?d.ninja?"Cloak field active":d.mending!=null?"Repairing "+Duel.Title(d.mending):"":
            u==d.hunter?d.prison>0?"Imprisoned  "+d.prison.ToString("0.0")+"s":d.Sheltered?"The shop heals and shields you":d.AtShop?Keys.Slot(14)+"  Shop":"":
            d.mending==u?"Being repaired":u.held?u.kind==Duel.Miner?"Holding position":"Holding fire":u.sacred?"Sacrificed: takes 30% damage":d.ninja&&u.kind<0?"Cloaked by the field":"";
        Timers(u);if(running.Count>1)state=running[1].name+"  "+Mathf.CeilToInt(running[1].left)+"s";
        stateText.Set(state,Own(u)?amber:fire);
        stateText.style.top=(shieldBar.Shown()?21:0)+(workBar.Shown()?22:0)+78;
        stateText.Show(!cargo);
        for(int i=0;i<6;i++)facts[i].zone.Show(false);
        divide.Show(!cargo);
        VisualElement side=sideText;string note=Describe(u);
        if(cargo){
            side=null;Fact(3,"income","Speed",d.SpeedOf(u).ToString("0.0#"));
            Fact(4,"rally","Rally point",u.rally<0?"None":u.stops.Count==0?"Set":u.stops.Count+1+" stops");
        }
        else if(u==d.runner){
            Fact(0,"sight","Sight","11");Fact(1,"income","Speed",d.RunSpeed.ToString("0.0#"));
            Fact(2,"auto","Automatic repair",d.autoRepair?"On":"Off");
            side=red?sideText:sidePower;
        }else if(u==d.hunter){
            if(red){
                Fact(0,"damage","Damage",Kit.Compact(r.Damage));Fact(1,"interval","Attack interval",r.Interval.ToString("0.##")+"s");Fact(2,"shield","Damage blocked",Blocked(r.Taken));
                Fact(3,"income","Speed",d.HuntSpeed.ToString("0.0#"));Fact(4,"regen","Regeneration",Kit.Rate(r.Regen)+"/s");Fact(5,"sight","Sight",r.Sight.ToString("0.#"));
                side=sideBag;
                for(int i=0;i<6;i++){
                    int id=r.bag[i];
                    if(id<0)bagTiles[i].Empty();else{var item=Arsenal.Items[id];bagTiles[i].Put(ItemIcon(item),"",false,false,"",Kit.Int(item.tier));}
                }
            }
        }else if(u.kind>=0){
            Fact(0,"sight","Sight",d.Vision(u).ToString("0"));
            switch(u.kind){
                case 0:Fact(1,"gas","Gas per second",Kit.Rate(d.GasRate(u.level)*d.Pace(u)),mint);Fact(2,"mines","Bonus for all mines","+"+Mathf.RoundToInt(100*Duel.MineBonus(u.level))+"%");break;
                case 1:Fact(1,"shield","Damage blocked",Blocked((u.sacred?.3f:1)*Rules.Armour(1,u.level)));break;
                case 2:
                    Fact(1,"damage","Damage",Kit.Compact(Rules.TowerDamage(u.level)));Fact(2,"interval","Attack interval",Rules.Period(u.level).ToString("0.##")+"s");
                    Fact(3,"range","Range",Rules.Reach(u.level).ToString());Fact(4,"nova","Damage per second",Kit.Compact(Rules.TowerDamage(u.level)/Rules.Period(u.level)));break;
                case 4:Fact(1,"supply","Miners",d.workers.Count.ToString());Fact(2,"minerals","Minerals per second",Kit.Rate(OreIncome),sky);side=sideQueue;break;
                case 7:Fact(1,"merc","Mercenaries",d.forces.FindAll(f=>f.kind==-4).Count.ToString());side=sideQueue;break;
                case 9:Fact(1,"gas","Gas per second",Kit.Rate(u.yieldRate*d.Pace(u)),mint);break;
                case 3:side=sideMarket;break;
            }
            if(!Own(u)||u.build>0)side=sideText;
            if(side==sideQueue){
                for(int i=0;i<5;i++){
                    if(i<u.queue.Count){queueTiles[i].Put(TrainIcon(u.queue[i]));queueTiles[i].Wait(0,0);}else queueTiles[i].Empty();
                }
                bool busy=u.queue.Count>0;queueBar.Show(busy);
                queueName.Set(busy?Duel.Offer(u.queue[0]).name:"Nothing in training");
                queueNote.Set(busy?(u.queue[0]>=158?"Researching  ":"Training  ")+Mathf.CeilToInt(u.train)+"s":u.kind==4?"Train miners to earn minerals.":"Hire mercenaries or research.");
            }
            if(side==sideMarket)DrawMarket();
        }else{
            Fact(0,"income","Speed",d.SpeedOf(u).ToString("0.0#"));
            if(u.kind==-3){Fact(1,"minerals","Minerals per second",Kit.Rate(d.OreRate(u)),sky);}
            else if(u.kind==-4){
                var h=Duel.Mercs[u.level-1];
                Fact(1,"damage","Damage",Kit.Compact(h.damage));Fact(2,"interval","Attack interval",h.period.ToString("0.##")+"s");Fact(3,"range","Range",h.range.ToString("0"));Fact(4,"sight","Sight",h.sight.ToString("0"));
            }
        }
        sidePower.Show(side==sidePower);sideBag.Show(side==sideBag);sideQueue.Show(side==sideQueue);sideMarket.Show(side==sideMarket);sideText.Show(side==sideText);
        if(side==sideText)sideNote.Set(note);
    }
    void TickPower(int i,Tile t,Txt name){
        int pick=i==0?d.primary:d.secondary;
        if(pick<0){
            t.Put(i==0?"Icons/learn_control":"Icons/learn_mobility",d.ride!=null?"":Keys.Slot(i),false,false);t.Wait(0,0);t.Pulse(.35f+.35f*Mathf.Sin(Time.unscaledTime*4));
            name?.Set(i==0?"Choose control":"Choose mobility",amber);return;
        }
        t.Pulse(0);
        float cd=i==0?d.primaryCD:d.secondaryCD;
        bool blink=i==1&&(pick==5||pick==8);
        t.Put(PowerIcon(pick),Keys.Slot(i),cd>0&&!(blink&&d.charges>0),mode==70+i,blink?Kit.Int(d.charges):"");
        if(blink&&d.charges>0)t.Wait(0,0);else t.Wait(cd,Duel.Recharge[pick]);
        name?.Set(Duel.Powers[pick],pale);
    }
    void PowerSlotTip(Tile t,Tip tip){
        int pick=t.index==0?d.primary:d.secondary;
        if(pick<0){tip.title=t.index==0?"Control power":"Mobility power";tip.key=d.ride!=null?null:Keys.Slot(t.index);tip.body="Choose one for the whole match.";}
        else PowerTip(pick,tip,Keys.Slot(t.index));
    }
    void QueueTip(Tile t,Tip tip){
        var u=selected;if(u==null||t.index>=u.queue.Count)return;
        var offer=Duel.Offer(u.queue[t.index]);
        tip.title=offer.name;tip.seconds=t.index==0?u.train:offer.time;tip.note="Click to cancel the last order. Refunds the full price.";
    }
    void DrawMarket(){
        // A new match starts with a level line, not with an empty box.
        while(prices.Count<59)prices.Add(d.BuyRate);
        if(Time.unscaledTime>=nextPrice){
            nextPrice=Time.unscaledTime+1;prices.Add(d.BuyRate);if(prices.Count>60)prices.RemoveAt(0);
        }
        float lo=float.MaxValue,hi=float.MinValue;
        foreach(float p in prices){lo=Mathf.Min(lo,p);hi=Mathf.Max(hi,p);}
        lo=Mathf.Min(lo-10,140);hi=Mathf.Max(hi+10,170);
        var c=marketChart;c.Clean();float w=214,h=72;
        for(int i=1;i<4;i++)c.Box(0,h*i/4,w,1,new Color32(80,110,130,60));
        for(int i=1;i<prices.Count;i++){
            Vector2 At(int k)=>new(w*k/59,h-h*(prices[k]-lo)/(hi-lo));
            c.Line(At(i-1),At(i),2.4f,new Color32(255,190,70,255));
        }
        c.Commit();
        marketNote.Set("Buy "+d.BuyRate+", sell "+d.SellRate+" gas\nEvery trade moves the price");
    }
    static string ItemIcon(Arsenal.Item item)=>"Icons/"+(item.kind switch{Arsenal.Kind.Blade=>"blade",Arsenal.Kind.Gloves=>"gloves",Arsenal.Kind.Armor=>"armor",Arsenal.Kind.Amulet=>"amulet",Arsenal.Kind.Regen=>"potion",Arsenal.Kind.Boots=>"boots",_=>"ring"})+(item.kind==Arsenal.Kind.Gloves?item.tier*2-1:item.tier);
    void BagTip(Tile t,Tip tip){
        int id=d.rules.bag[t.index];
        if(id<0){tip.title=t.index==0?"Boots or ring slot":"Empty slot";tip.key=Keys.Slot(14);tip.body=t.index==0?"Only boots and rings fit here. They may use the other slots too.":"Buy equipment at the central shop.";return;}
        var item=Arsenal.Items[id];
        tip.title=item.name;tip.body=item.effect+".";tip.gas=item.gas;tip.ore=item.minerals;
        tip.note=d.AtShop?"Right click sells for the full price.":"Sells for the full price at the shop.";
    }
    void SellSlot(Tile t){
        if(d.rules.bag[t.index]<0)return;
        if(!d.AtShop){Refuse("Return to the shop to sell");return;}
        Issue(Duel.SellSlot+t.index);
    }
}
