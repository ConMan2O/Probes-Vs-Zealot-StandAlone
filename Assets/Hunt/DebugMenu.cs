using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;
#pragma warning disable 162

// Playtest menu, opened with F9. Set DebugAllowed to false for a release: no key, no button and no cheat remains.
// Match cheats exist only in practice. In a LAN match both peers simulate, so changing one side would split the game.
public partial class Hunt {
    const bool DebugAllowed=true;
    const float DebugWidth=386;
    /// <summary>When an entry can be used: always, during a match, in practice (also on the result), in a running practice match.</summary>
    enum Allow { Always,Playing,Practice,Running }
    sealed class DebugEntry { public string key;public Push push;public Func<bool> on;public Allow need; }
    readonly List<DebugEntry> debugEntries=new();
    readonly VisualElement[] debugPages=new VisualElement[2];
    readonly float[] debugHeights=new float[2];
    readonly Push[] debugTabs=new Push[2];
    VisualElement debugLayer,debugPanel;
    Txt debugReason,debugTag,debugInfo;
    int debugTab,debugSkip;
    bool debugOpen,debugFrozen,debugReveal,debugReadout;
    float debugSpeed=1,debugNext,debugWorst,debugSum;int debugFrames;
    Duel debugFor;
    // What the map looked like before it was revealed.
    readonly byte[] debugSeen=new byte[65536];

    bool DebugPractice=>DebugAllowed&&playing&&link==null;
    bool DebugRunning=>DebugPractice&&d.winner==0;
    bool DebugCan(Allow need)=>need switch{Allow.Always=>true,Allow.Playing=>playing,Allow.Practice=>DebugPractice,_=>DebugRunning};
    /// <summary>Cheats of this match. They live on the simulation, so a new match starts without any.</summary>
    Duel.Cheats DebugCheats=>d.cheats??=new Duel.Cheats();
    /// <summary>Factor on real time for the simulation clock. Always 1 in a LAN match.</summary>
    float DebugRate=>!DebugPractice?1:debugFrozen?0:debugSpeed;
    bool DebugHold=>DebugPractice&&d.cheats!=null&&d.cheats.hold;
    /// <summary>Lets the drawing and the mouse see everything. Never on while the simulation steps.</summary>
    void DebugSee(bool on)=>d.debugSee=on&&Revealed;
    /// <summary>Practice only: against a person, seeing the whole map is cheating.</summary>
    bool Revealed=>debugReveal&&DebugPractice;
    /// <summary>Right before every simulation step.</summary>
    void DebugStep(){if(DebugPractice)d.cheats?.Prepare(d,!red);}

    // ---- once per frame, before orders and simulation
    void DebugUpdate(Keyboard k){
        if(!DebugAllowed)return;
        if(debugLayer==null)BuildDebug();
        d.debugSee=false;
        if(debugFor!=d){debugFor=d;debugSkip=0;debugFrozen=false;Array.Clear(debugSeen,0,debugSeen.Length);}
        if(Keys.Down("debug")){OpenDebug(!debugOpen);if(debugOpen)Sound.Open();else Sound.Close();}
        if(DebugRunning){
            d.cheats?.TopUp(d);
            if(debugOpen&&!menuOpen&&Application.isFocused&&Keys.Down("teleport")&&!Ctrl)DebugTeleport();
            if(!menuOpen)DebugSkipAhead();
        }else debugSkip=0;
        TickDebug();
    }
    // Real steps, with the computer thinking, for a few milliseconds per frame.
    void DebugSkipAhead(){
        if(debugSkip<=0)return;
        float start=Time.realtimeSinceStartup;
        for(int i=0;i<200&&debugSkip>0&&d.winner==0&&Time.realtimeSinceStartup-start<.012f;i++){Simulate();debugSkip--;}
        if(d.winner!=0)debugSkip=0;
    }
    /// <summary>Opens or closes the menu. Tab 0 holds resources and units, tab 1 the match, sound and view.</summary>
    public void OpenDebug(bool open,int tab=-1){
        if(!DebugAllowed)return;
        if(debugLayer==null)BuildDebug();
        debugOpen=open;
        if(tab>=0)debugTab=Mathf.Clamp(tab,0,1);
        debugNext=0;TickDebug();
    }
    /// <summary>Presses an entry by its key, "group label" as built below. False when it is missing or greyed out.</summary>
    public bool DebugPress(string key){
        if(!DebugAllowed)return false;
        if(debugLayer==null)BuildDebug();
        foreach(var e in debugEntries)if(e.key==key){
            if(!DebugCan(e.need))return false;
            e.push.click();debugNext=0;return true;
        }
        return false;
    }
    /// <summary>Small button in the corner of the pause sheet.</summary>
    void DebugButton(VisualElement page){
        if(DebugAllowed)new Push("Debug",()=>{ClosePause();OpenDebug(true);},14).Center().At(page,322,20,78,32);
    }

    // ---- the cheats
    void DebugInfinite(bool hunter)=>DebugCheats.Infinite(d,hunter);
    void DebugRestart(bool hunter,int nextArena){
        arena=nextArena;Practice(hunter);
    }
    void DebugSingleStep(){
        debugFrozen=true;Simulate();
        // Show the end of the step, not a blend from the one before.
        elapsed=Duel.dt*.99f;
    }
    void DebugRevealMap(bool on){
        if(debugReveal==on)return;
        debugReveal=on;
        if(playing)for(int i=0;i<pixels.Length;i++){
            if(on)debugSeen[i]=pixels[i].r;else pixels[i].r=debugSeen[i];
        }
        nextFog=-1;
    }
    void DebugLearn(){
        d.DebugUnlearn();
        mode=0;page=Page.Main;dirty=true;
        if(!red)FillCard();     // the old card still offers the powers that are gone
        Tell("Choose two powers again");
    }
    void DebugTeleport(){
        var m=Mouse.current;
        if(m==null||!OverWorld(m.position.ReadValue()))return;
        var moved=new List<Duel.Unit>();
        foreach(var u in selection){
            var who=u==d.runner&&d.ride!=null?d.ride:u;
            if(who.kind<0&&who.hp>0&&who.carrier==null&&!moved.Contains(who))moved.Add(who);
        }
        DebugSend(moved,hover);
    }
    void DebugSend(List<Duel.Unit> units,int cell){
        if(units.Count==0){Refuse("Select a unit to teleport");return;}
        cheated=true;
        var taken=new List<Vector2>();int n=0;
        foreach(var u in units)if(d.DebugMove(u,cell,taken))n++;
        if(n==0)Refuse("No open ground there");
    }
    void DebugSpawn(int op){
        string why=d.DebugSpawn(op,selected!=null&&selected.kind==4&&selected.build<=0?selected:null);
        if(why!="")Refuse(why);
    }

    // ---- panel
    void BuildDebug(){
        Sound.MuteMusic=Sound.MuteAll=false;    // statics outlive play mode in the editor
        debugLayer=new VisualElement().Ghost().Fill(root);
        if(tipBox!=null&&tipBox.parent==root)debugLayer.PlaceBehind(tipBox);
        debugTag=new Txt(13,amber,TextAnchor.MiddleLeft,false).Pin(debugLayer,16,102,float.NaN,float.NaN,float.NaN,20);
        debugTag.style.backgroundColor=new Color(.01f,.03f,.045f,.72f);debugTag.style.paddingLeft=debugTag.style.paddingRight=7;
        debugInfo=new Txt(13,pale,TextAnchor.MiddleLeft,false).Pin(debugLayer,float.NaN,float.NaN,float.NaN,float.NaN,float.NaN,20);
        debugInfo.style.backgroundColor=new Color(.01f,.03f,.045f,.72f);debugInfo.style.paddingLeft=debugInfo.style.paddingRight=7;
        debugPanel=new VisualElement().Skin("menu",56).Solid();debugPanel.name=Side;
        debugPanel.At(debugLayer,14,126,DebugWidth,400);
        // The panel keeps every click for itself.
        debugPanel.RegisterCallback<PointerDownEvent>(e=>e.StopPropagation());
        debugPanel.RegisterCallback<PointerUpEvent>(e=>e.StopPropagation());
        Kit.Text(debugPanel,"Debug",18,8,120,18,Color.white,TextAnchor.MiddleLeft,true,30);
        string[] names={"Cheats","Match and view"};
        for(int i=0;i<2;i++){
            int n=i;
            debugTabs[i]=new Push(names[i],()=>{debugTab=n;debugNext=0;},14).Center().At(debugPanel,96+i*106,9,i==0?100:138,28);
            debugPages[i]=new VisualElement().Ghost().At(debugPanel,16,62,DebugWidth-32,10);
        }
        var shut=new Tile(26).At(debugPanel,DebugWidth-42,10,26,26);shut.Put("Icons/cancel");
        shut.click=_=>{OpenDebug(false);Sound.Close();};shut.tip=(_,t)=>{t.title="Close";t.key=Keys.Name("debug");t.body="Active cheats stay on.";};
        debugReason=Kit.Text(debugPanel,"",18,40,DebugWidth-36,13,steel,TextAnchor.MiddleLeft,false,20);

        VisualElement to=null;float y=0;const float wide=DebugWidth-32,row=29;
        void Page(int i){to=debugPages[i];y=0;}
        void Head(string text){y+=2;Kit.Text(to,text,2,y,wide,14,amber,TextAnchor.MiddleLeft,true,20);y+=21;}
        void Done(int i){debugPages[i].style.height=y;debugHeights[i]=y+62+14;}
        void DebugEntryRow(string name,float lead,params (string text,Action go,Func<bool> on,Allow need,string tip)[] all){
            if(all.Length==0)return;
            if(name!=null)Kit.Text(to,name,2,y,lead,13,pale,TextAnchor.MiddleLeft,false,26);
            float cell=(wide-lead)/all.Length;
            for(int i=0;i<all.Length;i++){
                var a=all[i];
                var push=new Push(a.text,()=>{if(a.need==Allow.Running)cheated=true;a.go();},13).Center().At(to,lead+i*cell,y,cell-4,26);
                if(a.tip!=null)push.tip=t=>{t.title=name==null?a.text:name+"  "+a.text;t.body=a.tip;};
                debugEntries.Add(new DebugEntry{key=name==null?a.text:name+" "+a.text,push=push,on=a.on,need=a.need});
            }
            y+=row;
        }
        (string,Action,Func<bool>,Allow,string) Do(string text,Action go,string tip=null)=>(text,go,null,Allow.Running,tip);
        (string,Action,Func<bool>,Allow,string) Flip(string text,Func<Duel.Cheats,bool> get,Action<Duel.Cheats,bool> set,string tip=null)=>
            (text,()=>{var c=DebugCheats;set(c,!get(c));},()=>d.cheats!=null&&get(d.cheats),Allow.Running,tip);

        Page(0);
        Head("Resources");
        const float lead=112;
        string[] sums={"+1k","+100k","+10M"};double[] amounts={1000,100000,10000000};
        void Purse(string name,Action<double> add,Action zero,double unit=1,string[] labels=null){
            labels??=sums;
            var cells=new (string,Action,Func<bool>,Allow,string)[4];
            for(int i=0;i<3;i++){double n=amounts[i]*unit;cells[i]=Do(labels[i],()=>add(n));}
            cells[3]=Do("Zero",zero,"Also switches this side's infinite resources off.");
            DebugEntryRow(name,lead,cells);
        }
        void Finite(bool hunter){if(d.cheats!=null&&(hunter?d.cheats.richHunter:d.cheats.richProbe))DebugInfinite(hunter);}
        Purse("Vespene",n=>d.rules.minerals+=n,()=>{Finite(false);d.rules.minerals=0;});
        Purse("Minerals",n=>d.ore+=n,()=>{Finite(false);d.ore=0;});
        Purse(HunterName+" minerals",n=>d.rules.credits+=n,()=>{Finite(true);d.rules.credits=0;});
        Purse(HunterName+" gas",n=>d.rules.gas+=(long)n,()=>{Finite(true);d.rules.gas=0;},.001,new[]{"+1","+100","+10k"});
        DebugEntryRow("Infinite",lead,
            (ProbeName,()=>DebugInfinite(false),()=>d.cheats!=null&&d.cheats.richProbe,Allow.Running,"Keeps gas and minerals at a billion. Switching it off brings the old amounts back."),
            (HunterName,()=>DebugInfinite(true),()=>d.cheats!=null&&d.cheats.richHunter,Allow.Running,"Keeps minerals and gas at a billion. Switching it off brings the old amounts back."));
        Head("Units");
        DebugEntryRow("Invulnerable",lead,
            Flip(ProbeName,c=>c.safeProbe,(c,v)=>c.safeProbe=v,"The "+ProbeName+" itself takes no damage."),
            Flip("Its base",c=>c.safeBase,(c,v)=>c.safeBase=v,"Structures, miners, vehicles and mercenaries take no damage. Hits still pay the "+HunterName+"."),
            Flip(HunterName,c=>c.safeHunter,(c,v)=>c.safeHunter=v,"Takes no damage. Doom passes without effect."));
        DebugEntryRow(null,0,
            ("Freeze bot",()=>{var c=DebugCheats;c.hold=!c.hold;if(c.hold)d.DebugHalt(!red);},()=>d.cheats!=null&&d.cheats.hold,Allow.Running,"The computer gives no orders. A frozen "+HunterName+" does not move or strike. Structures, miners and mercenaries keep working."),
            Flip("Instant build",c=>c.instant,(c,v)=>c.instant=v,"Building, upgrading, training and research finish at once. A long queue takes one step per order."),
            Flip("No cooldowns",c=>c.ready,(c,v)=>c.ready=v,"Every power is always ready, for both sides."));
        DebugEntryRow(null,0,
            Do("Heal all",()=>d.DebugHeal(),"Full life and shields for both sides."),
            Do("Reset timers",()=>d.DebugReady(),"All powers, blinks and the Market of both sides are ready."),
            Do("Learn again",DebugLearn,"Forgets both "+ProbeName+" powers, so you can choose two new ones."));
        DebugEntryRow(null,0,
            Do("Kill the "+ProbeName,()=>d.DebugKill(false),"Ends the match."),
            Do("Kill the "+HunterName,()=>d.DebugKill(true),"Ends the match."));
        Head("Spawn for the "+ProbeName);
        DebugEntryRow(null,0,Do("Car",()=>DebugSpawn(154)),Do("Truck",()=>DebugSpawn(155)),Do("Train",()=>DebugSpawn(156)),Do("Auto Miner",()=>DebugSpawn(153),"An Automated Miner, which builds one automated mine."));
        var tiers=new (string,Action,Func<bool>,Allow,string)[9];
        for(int i=0;i<9;i++){int op=82+i;tiers[i]=Do((i+1).ToString(),()=>DebugSpawn(op),Duel.Miners[i]+" Miner. Leaves the selected or nearest Depot, or appears beside the "+ProbeName+".");}
        DebugEntryRow("Miner",50,tiers);
        DebugEntryRow(null,0,Do("Gunner",()=>DebugSpawn(92)),Do("Marksman",()=>DebugSpawn(93)),Do("Commander",()=>DebugSpawn(94)),Do("Strider",()=>DebugSpawn(157)));
        Kit.Text(to,"J teleports the selected units to the mouse",2,y,wide,13,pale,TextAnchor.MiddleLeft,false,20);y+=20;
        Done(0);

        Page(1);
        Head("Match");
        DebugEntryRow(null,0,
            ("Restart",()=>DebugRestart(red,arena),null,Allow.Practice,"Same side, arena, speed and difficulty."),
            ("Other side",()=>DebugRestart(!red,arena),null,Allow.Practice,"Restarts as the other side."),
            ("Next arena",()=>DebugRestart(red,(arena+1)%arenas.Length),null,Allow.Practice,"Restarts on the next arena."));
        DebugEntryRow(null,0,
            Do("Release "+HunterName,()=>{if(d.DebugRelease())Simulate();else Refuse("The "+HunterName+" is already loose");},"Skips the rest of the head start."));
        DebugEntryRow("Time",60,
            Do("+1 min",()=>debugSkip=Mathf.Min(debugSkip+1200,12000),"Plays one minute as fast as it can. Your orders still count."),
            Do("+5 min",()=>debugSkip=Mathf.Min(debugSkip+6000,12000),"Plays five minutes as fast as it can."),
            ("Stop",()=>debugSkip=0,null,Allow.Running,"Stops skipping."));
        var paces=new (string,Action,Func<bool>,Allow,string)[4];float[] rates={.5f,1,2,4};string[] words={"x0.5","x1","x2","x4"};
        for(int i=0;i<4;i++){float r=rates[i];paces[i]=(words[i],()=>{debugSpeed=r;debugFrozen=false;},()=>debugSpeed==r,Allow.Practice,"On top of the match speed. Stays for the next match.");}
        DebugEntryRow("Speed",60,paces);
        DebugEntryRow(null,0,
            ("Freeze",()=>debugFrozen=!debugFrozen,()=>debugFrozen,Allow.Running,"Stops the simulation. Orders and cheats still arrive."),
            ("Step",DebugSingleStep,null,Allow.Running,"Freezes and advances one step, 0.05 seconds."));
        Head("Sound");
        DebugEntryRow(null,0,
            ("Music off",()=>Sound.MuteMusic=!Sound.MuteMusic,()=>Sound.MuteMusic,Allow.Always,"Your saved volume does not change."),
            ("All sound off",()=>{Sound.MuteAll=!Sound.MuteAll;if(Sound.MuteAll)Sound.Silence();},()=>Sound.MuteAll,Allow.Always,"Your saved volume does not change."));
        Head("View");
        DebugEntryRow(null,0,
            ("Reveal map",()=>DebugRevealMap(!debugReveal),()=>debugReveal,Allow.Practice,"Shows the whole map and every unit to you. Neither side's units see more. Stays for the next match."),
            ("Hide interface",()=>hudHidden=!hudHidden,()=>hudHidden,Allow.Playing,"Also on a key, see Options."));
        DebugEntryRow(null,0,
            ("Hide guidance",()=>guide=!guide,()=>!guide,Allow.Playing,"Hides the step by step hints until the next start of the game."),
            ("Readout",()=>debugReadout=!debugReadout,()=>debugReadout,Allow.Always,"Frame time, unit counts and what the computer is doing."));
        Done(1);
        TickDebug();
    }
    void TickDebug(){
        float now=Time.unscaledTime,took=Time.unscaledDeltaTime;
        debugFrames++;debugSum+=took;debugWorst=Mathf.Max(debugWorst,took);
        if(now<debugNext)return;
        debugNext=now+.2f;
        debugPanel.Show(debugOpen);
        if(debugOpen){
            for(int i=0;i<2;i++){debugPages[i].Show(i==debugTab);debugTabs[i].On(i==debugTab);}
            var s=debugPanel.style;float tall=debugHeights[debugTab];
            s.height=tall;
            // The title menu is on the left, the match consoles are at the bottom.
            s.left=playing?14:Mathf.Max(14,W-DebugWidth-14);
            float fit=Mathf.Clamp((H-126-(playing?370:20))/tall,.6f,1);
            s.transformOrigin=new TransformOrigin(playing?0:DebugWidth,0,0);s.scale=new Scale(new Vector2(fit,fit));
            foreach(var e in debugEntries){e.push.Off(!DebugCan(e.need));e.push.On(e.on!=null&&DebugCan(e.need)&&e.on());}
            debugReason.Set(!playing?"Start a practice match to use the cheats":link!=null?"LAN match: both players simulate, cheats would split it":d.winner!=0?"The match is over":Keys.Name("debug")+" closes this. Cheats end with the match",
                playing&&link!=null?amber:steel);
        }
        string tag=DebugState();
        debugTag.Show(tag!=""&&!(playing&&hudHidden)&&!(debugOpen&&!playing));debugTag.Set(tag);
        debugInfo.Show(debugReadout&&playing);
        if(debugReadout&&playing){
            float mean=debugSum/Mathf.Max(1,debugFrames);
            debugInfo.style.top=debugTag.Shown()?78:102;debugInfo.style.left=440;
            debugInfo.Set((1/Mathf.Max(.0001f,mean)).ToString("0")+" fps   "+(mean*1000).ToString("0.0")+" ms, worst "+(debugWorst*1000).ToString("0")+
                "   buildings "+d.buildings.Count+"   miners "+d.workers.Count+"   units "+d.forces.Count+"   step "+steps+
                (bot==null||string.IsNullOrEmpty(bot.note)?"":"   computer: "+bot.note));
        }
        debugFrames=0;debugSum=debugWorst=0;
    }
    /// <summary>Every active cheat in one line, empty when there is none.</summary>
    string DebugState(){
        string text="";
        void Add(bool on,string what){if(on)text+=(text==""?"":", ")+what;}
        if(DebugPractice){
            Add(debugSkip>0,"skipping "+Kit.Clock(debugSkip*Duel.dt));
            Add(debugFrozen,"frozen");
            Add(debugSpeed!=1,"speed x"+debugSpeed.ToString("0.#",System.Globalization.CultureInfo.InvariantCulture));
            var c=d.cheats;
            if(c!=null){
                Add(c.richProbe||c.richHunter,"infinite resources");
                Add(c.safeProbe||c.safeBase||c.safeHunter,"invulnerable");
                Add(c.hold,"opponent frozen");Add(c.instant,"instant build");Add(c.ready,"no cooldowns");
            }
        }
        Add(Revealed,"map revealed");
        Add(Sound.MuteAll,"sound off");Add(Sound.MuteMusic&&!Sound.MuteAll,"music off");
        return text==""?"":"Debug: "+text;
    }
}

// Simulation side. Nothing here runs unless a cheat was used in this match.
public partial class Duel {
    /// <summary>Set by the view around drawing and mouse picking only, so the rules never see it.</summary>
    public bool debugSee;
    /// <summary>Null until the debug menu changes something in this match.</summary>
    public Cheats cheats;
    public sealed class Cheats {
        public const double Plenty=1e9;
        public bool safeProbe,safeBase,safeHunter,hold,instant,ready,richProbe,richHunter;
        double gas,ore,credits;long vespene;
        public void Infinite(Duel d,bool hunter){
            var r=d.rules;
            if(hunter){
                richHunter=!richHunter;
                if(richHunter){credits=r.credits;vespene=r.gas;}else{r.credits=credits;r.gas=vespene;}
            }else{
                richProbe=!richProbe;
                if(richProbe){gas=r.minerals;ore=d.ore;}else{r.minerals=gas;d.ore=ore;}
            }
            TopUp(d);
        }
        public void TopUp(Duel d){
            var r=d.rules;
            if(richProbe){r.minerals=Math.Max(r.minerals,Plenty);d.ore=Math.Max(d.ore,Plenty);}
            if(richHunter){r.credits=Math.Max(r.credits,Plenty);r.gas=Math.Max(r.gas,(long)Plenty);}
        }
        /// <summary>Right before a step.</summary>
        public void Prepare(Duel d,bool foeIsHunter){
            TopUp(d);
            if(ready)d.DebugReady();
            if(instant)foreach(var b in d.buildings.Values){
                // The next step finishes the work the normal way.
                if(b.build>.001f)b.build=.001f;
                if(b.upgrade>.001f)b.upgrade=.001f;
                if(b.train>.001f)b.train=.001f;
            }
            if(hold){
                d.DebugHalt(foeIsHunter);
                if(foeIsHunter)d.hunter.reload=Mathf.Max(d.hunter.reload,.2f);
            }
            if(safeHunter&&d.doom>0&&d.doom<=dt*1.5f)d.doom=0;
        }
    }
    bool Spared(Unit u)=>cheats!=null&&(u==hunter?cheats.safeHunter:u==runner?cheats.safeProbe:cheats.safeBase);
    /// <summary>Ends the head start with the next step. False when it is over.</summary>
    public bool DebugRelease(){
        int last=Mathf.RoundToInt(Rules.HeadStart/dt)-1;
        if(active||winner!=0||stepNumber>=last)return false;
        stepNumber=last;return true;
    }
    public void DebugHalt(bool red){
        if(red){Halt(hunter,17);return;}
        if(runner.path.Count>0||runner.pending.Count>0)Halt(runner,17);
        foreach(var u in forces)if(u.kind!=Merc&&(u.path.Count>0||u.pending.Count>0))Halt(u,17);
    }
    public void DebugReady(){
        primaryCD=secondaryCD=scanCD=scan2CD=returnCD=stealthCD=shadowCD=shadowWait=marketCD=0;
        charges=MaxCharges;shadows=MaxShadows;
        foreach(var u in forces)u.skill=0;
    }
    public void DebugUnlearn(){
        primary=secondary=-1;charges=MaxCharges;primaryCD=secondaryCD=channel=0;
    }
    public void DebugHeal(){
        void Mended(Unit u){if(u.build>0||u.hp<=0)return;u.hp=MaxLife(u);u.shield=MaxShield(u);}
        Mended(runner);
        foreach(var u in workers)Mended(u);
        foreach(var u in forces)Mended(u);
        foreach(var u in buildings.Values)Mended(u);
        if(hunter.hp>0)hunter.hp=rules.MaxHP;
    }
    public void DebugKill(bool red){
        if(winner!=0)return;
        if(!red&&ride!=null){runner.p=ride.p;ride=null;}
        var u=red?hunter:runner;
        u.hp=0;Raise(Fx.Killed,u.p,u,0,u.kind,true);
        Win(red?1:2);
    }
    // Closest free ground around a cell. For wide units the result is a grid corner.
    int DebugSpot(int cell,bool wide,List<Vector2> taken,float level=float.NaN){
        for(int r=0;r<=10;r++){
            int best=-1,near=int.MaxValue;
            for(int y=-r;y<=r;y++)for(int x=-r;x<=r;x++){
                if(Mathf.Max(Mathf.Abs(x),Mathf.Abs(y))!=r||x*x+y*y>=near)continue;
                int u=(cell&255)+x,v=(cell>>8)+y,c=u+256*v;
                if((uint)u>255||(uint)v>255||(wide?!Route.WideOpen(c,blocks):!Open(c)))continue;
                Vector2 p=wide?Route.Vertex(c):Route.At(c);
                if(!float.IsNaN(level)&&Mathf.Abs(H(p)-level)>.5f)continue;
                bool free=true;
                foreach(var other in taken)free&=(other-p).sqrMagnitude>=(wide?4:.9f);
                if(free){best=c;near=x*x+y*y;}
            }
            if(best>=0)return best;
        }
        return -1;
    }
    public bool DebugMove(Unit u,int cell,List<Vector2> taken){
        if(winner!=0||cell<0||cell>65535||u.hp<=0||u.kind>=0)return false;
        bool wide=Wide(u);
        int spot=DebugSpot(cell,wide,taken);
        if(spot<0)return false;
        Vector2 dest=wide?Route.Vertex(spot):Route.At(spot);
        taken.Add(dest);
        if(u.kind==Miner){
            Vector2 from=u.p;
            u.p=dest;u.path.Clear();
            Raise(Fx.Teleport,from,u,0,173,false,dest);
            // The normal scout order: on a field it mines, elsewhere it stands watch.
            Order(false,182,u.id);Order(false,183,spot);
            return true;
        }
        if(u==runner)channel=0;
        u.foe=null;u.engaged=false;u.scan=0;
        Jump(u,dest,u==hunter?71:173);
        if(ride==u)runner.p=dest;
        return true;
    }
    /// <summary>Free unit for the runner's side by its training order. Returns why not, "" when it worked.</summary>
    public string DebugSpawn(int op,Unit depot){
        if(winner!=0||Offer(op)==null)return "Not available";
        bool miner=op>=82&&op<=90,vehicle=op>=154&&op<=156;
        if(miner?workers.Count>=60:forces.Count>=60)return "Enough of those on the field";
        if(miner){
            if(depot==null||depot.hp<=0||depot.kind!=4||depot.build>0){
                depot=null;float near=float.MaxValue;
                foreach(var b in buildings.Values){
                    float far=(b.p-runner.p).sqrMagnitude;
                    if(b.kind==4&&b.build<=0&&far<near){near=far;depot=b;}
                }
            }
            int exit=depot==null?-1:Landing(Route.Cell(depot.p));
            if(exit>=0){SpawnMiner(depot,op-82,exit);return "";}
        }
        var taken=new List<Vector2>{runner.p};
        foreach(var u in forces)taken.Add(u.p);
        int spot=DebugSpot(vehicle?Route.VertexCell(runner.p):Route.Cell(runner.p),vehicle,taken,H(runner.p));
        if(spot<0)return "No room beside the runner";
        if(miner)SpawnMiner(null,op-82,spot);else Deploy(op,spot);
        return "";
    }
}
