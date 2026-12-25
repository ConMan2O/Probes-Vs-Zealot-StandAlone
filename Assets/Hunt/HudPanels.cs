using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

// The slim strips at the top of the screen: guidance on the left, mines and Depots (Probe) or the
// next purchase and the last sighting (Zealot) on the right. They only read the simulation.
public partial class Hunt {
    void BuildPanels(){
        BuildCoach();
        netBox=preyBox=trailBox=null;
        if(red)BuildPrey();else BuildNetwork();
    }
    void TickPanels(){
        TickCoach();
        if(red)TickPrey();else{TickBoarding();TickNetwork();}
    }
    VisualElement Strip(float top,float width){
        var box=new VisualElement().Skin("tag",18).Pin(matchLayer,float.NaN,top,12,float.NaN,width,34);
        box.name=Side;return box;
    }
    void Look(Vector2 at){SetLock(false);focus=at;}
    void Visit(Duel.Unit u){
        selection.Clear();selection.Add(u);mode=0;page=Page.Main;dirty=true;Look(Smooth(u));Sound.Select(red);
    }

    // ---- transport
    /// <summary>The transport U means: the one ridden, else the selected one, else the closest.</summary>
    Duel.Unit Vehicle{get{
        if(d.ride!=null)return d.ride;
        if(selected!=null&&selected.kind==Duel.Transport)return selected;
        Duel.Unit best=null;float near=float.MaxValue;
        foreach(var u in d.forces){
            if(u.kind!=Duel.Transport)continue;
            float far=(u.p-me.p).sqrMagnitude;if(far<near){near=far;best=u;}
        }
        return best;
    }}
    /// <summary>Vehicle the runner is walking to. Boards by itself on arrival, any other order cancels it.</summary>
    Duel.Unit boarding;
    void BoardKey(){
        if(d.ride!=null){Issue(176);Sound.Click();return;}
        Board(Vehicle);
    }
    void Board(Duel.Unit v){
        if(v==null){Refuse("No vehicle. A Collection Depot can build one");return;}
        if(d.SeatsUsed(v)>=Duel.Capacity(v.level)){Refuse("Transport full");return;}
        if(Duel.Sight(me.p,v.p,3)){Issue(175,v.id);Sound.Click();return;}
        Issue(1,Route.Cell(v.p));Follow(v,false);Tell("Heading for the "+Duel.Title(v));Sound.Ack(false);
    }
    bool fetching;
    Vector2 boardAt;
    float boardNext;
    void Follow(Duel.Unit v,bool fetch){boarding=v;fetching=fetch;boardAt=v.p;boardNext=Time.unscaledTime+.5f;}
    /// <summary>The vehicle drives up while the Probe walks to meet it.</summary>
    void Fetch(Duel.Unit v){
        if(d.SeatsUsed(v)>=Duel.Capacity(v.level)){Refuse("Transport full");return;}
        if(Duel.Sight(me.p,v.p,3)){Issue(175,v.id);Sound.Click();return;}
        squadSent.Clear();Issue(166);Issue(167,v.id);Issue(168,Route.Cell(me.p));
        Issue(1,Route.Cell(v.p));Follow(v,true);Tell("Picking up the "+ProbeName);Sound.Ack(false);
    }
    // Miners on their way to a vehicle.
    readonly Dictionary<Duel.Unit,(Duel.Unit bus,float until)> lifts=new();
    readonly List<Duel.Unit> lifted=new();
    void Lift(List<Duel.Unit> who,Duel.Unit bus,bool drives){
        int free=Duel.Capacity(bus.level)-d.SeatsUsed(bus);
        if(free<=0){Refuse("Transport full");return;}
        foreach(var w in who){
            if(w.kind!=Duel.Miner||w.carrier!=null||free--<=0)continue;
            lifts[w]=(bus,d.time+25);
            if(!drives&&Vector2.Distance(w.p,bus.p)>2.8f){Issue(182,w.id);Issue(183,Route.Cell(bus.p));}
        }
        Sound.Ack(false);
    }
    void TickLifts(){
        if(lifts.Count==0)return;
        lifted.Clear();
        foreach(var (w,trip) in lifts){
            if(w.hp<=0||w.carrier!=null||trip.bus.hp<=0||d.time>trip.until)lifted.Add(w);
            else if(Vector2.Distance(w.p,trip.bus.p)<2.8f&&d.NearestVehicle(w.p)!=null){Issue(181,w.id);lifted.Add(w);}
        }
        foreach(var w in lifted)lifts.Remove(w);
    }
    void TickBoarding(){
        TickLifts();
        if(boarding==null)return;
        if(d.ride!=null||boarding.hp<=0||!d.forces.Contains(boarding))boarding=null;
        else if(Duel.Sight(me.p,boarding.p,2.9f)){
            Issue(175,boarding.id);
            if(fetching){squadSent.Clear();Issue(166);Issue(167,boarding.id);Issue(171);}
            boarding=null;
        }else if(Time.unscaledTime>boardNext&&(boarding.p-boardAt).sqrMagnitude>4){
            // The vehicle moved on: keep after it.
            Issue(1,Route.Cell(boarding.p));Follow(boarding,fetching);
        }
    }

    // ---- mines and Depots
    VisualElement netBox;
    readonly Tile[] stops=new Tile[6];
    readonly List<Duel.Unit> depots=new(),mines=new();
    Txt mineText;int depotTurn=-1,mineTurn=-1;
    /// <summary>One row: mines with their income, then the Depots. Hidden until there is something to show.</summary>
    void BuildNetwork(){
        netBox=Strip(102,SideWide);
        var zone=Explain(new VisualElement(),t=>{
            t.title="Automated mines";t.body="Gas and vision from every corner of the map. Click to visit the next one.";
            t.Row("Standing",mines.Count.ToString());t.Row("Gas per second",Kit.Rate(MineIncome));
        }).At(netBox,0,0,146,34);
        zone.RegisterCallback<PointerDownEvent>(e=>{NextMine();e.StopPropagation();});
        Kit.Icon(zone,"Glyphs/mines",9,7,20,mint);
        mineText=Kit.Text(zone,"",38,0,108,15,pale,TextAnchor.MiddleLeft,false,34);
        for(int i=0;i<6;i++){
            var t=stops[i]=new Tile(30).At(netBox,206+i*35,2,30,30);t.index=i;
            t.click=c=>{if(c.index<depots.Count)Visit(depots[c.index]);};
            t.tip=(c,tip)=>{
                if(c.index>=depots.Count)return;var b=depots[c.index];
                tip.title="Collection Depot "+(c.index+1);tip.key=Keys.Name("depot");tip.body=b.build>0?"Under construction.":"Click to go there. "+Keys.Name("depot")+" visits the next Depot.";
                tip.Row("Life",Kit.Compact(Mathf.Ceil(b.hp))+" / "+Kit.Compact(MaxHealth(b)));tip.Row("Miners",b.staff.ToString());tip.Row("Queue",b.queue.Count.ToString());
            };
        }
    }
    double MineIncome{get{double n=0;foreach(var b in d.buildings.Values)if(b.kind==9&&b.build<=0)n+=b.yieldRate*d.Pace(b);return n;}}
    void NextMine(){if(mines.Count==0)return;mineTurn=(mineTurn+1)%mines.Count;Visit(mines[mineTurn]);}
    void NextDepot(){
        if(depots.Count==0){Refuse("No Depot yet");return;}
        depotTurn=(depotTurn+1)%depots.Count;Visit(depots[depotTurn]);
    }
    void TickNetwork(){
        if(!slow)return;
        depots.Clear();mines.Clear();float hit=-99;
        foreach(var b in d.buildings.Values){
            if(b.kind==4)depots.Add(b);
            else if(b.kind==9){mines.Add(b);hit=Mathf.Max(hit,b.lastHurt);}
        }
        depots.Sort((a,b)=>a.id.CompareTo(b.id));mines.Sort((a,b)=>a.id.CompareTo(b.id));
        netBox.Show(depots.Count+mines.Count>0);
        float beat=.5f+.5f*Mathf.Sin(Time.unscaledTime*8);
        mineText.Set(mines.Count+"   +"+Kit.Rate(MineIncome),d.time-hit<4?fire:pale);
        for(int i=0;i<6;i++){
            // Aligned to the right edge, whatever the number.
            bool on=i<depots.Count;stops[i].Show(on);if(!on)continue;
            stops[i].style.left=SideWide-4-35*(Mathf.Min(6,depots.Count)-i);
            var b=depots[i];
            stops[i].Put("Icons/miner","",b.build>0,b==selected);
            stops[i].Health(b.hp/MaxHealth(b));stops[i].Wait(b.build,b.buildTime);stops[i].Pulse(d.time-b.lastHurt<4?beat:0);
        }
    }

    // ---- the hunt
    VisualElement preyBox,trailBox;
    Tile nextTile;Txt nextText,nextNote,trailText;
    readonly Queue<(float at,double sum)> feed=new();
    Vector2? trail;float trailTime;bool trailVehicle;
    void ResetTrail(){trail=null;trailTime=-99;feed.Clear();boarding=null;lifts.Clear();under=flashed=null;coachStep=0;coachDone.Clear();coachShut=false;coachShown=-1;depotTurn=mineTurn=-1;}
    /// <summary>Minerals per second over the last ten seconds.</summary>
    double FeedRate{get{
        if(feed.Count<2)return 0;
        var (at,sum)=feed.Peek();return d.time-at<.5f?0:(d.hunterIncome-sum)/(d.time-at);
    }}
    /// <summary>Quick-buy row to save for: the best one affordable now, else the cheapest.</summary>
    int NextBuy(out bool ready){
        int best=-1;long price=0;ready=false;
        for(int i=0;i<4;i++){
            var item=d.rules.Next(i);if(item==null)continue;
            bool can=item.gas>0?d.rules.gas>=item.gas&&d.rules.credits>=item.minerals:d.rules.credits>=item.minerals;
            long cost=d.rules.Price(i);
            if(best<0||can&&!ready||can==ready&&(can?cost>price:cost<price)){best=i;price=cost;ready=can;}
        }
        return best;
    }
    void BuildPrey(){
        preyBox=Strip(102,SideWide);
        nextTile=new Tile(30).At(preyBox,2,2,30,30);
        nextTile.click=_=>{int n=NextBuy(out bool ready);if(n>=0&&ready&&d.AtShop)Issue(10+n);else OpenPage(Page.Shop);};
        nextTile.tip=(_,t)=>{int n=NextBuy(out bool ready);if(n<0)return;ItemTip(d.rules.Next(n),t);t.note=ready?d.AtShop?"Click to buy.":"Affordable. Return to the shop.":"Click to open the shop.";};
        nextText=Kit.Text(preyBox,"",40,0,150,15,pale,TextAnchor.MiddleLeft,false,34);
        nextNote=Kit.Text(preyBox,"",SideWide-150,0,140,15,mint,TextAnchor.MiddleRight,true,34);
        trailBox=Strip(140,SideWide);
        Kit.Icon(trailBox,"Glyphs/sight",10,7,20,fire);
        trailText=Kit.Text(trailBox,"",40,0,220,15,pale,TextAnchor.MiddleLeft,false,34);
        Explain(trailBox,t=>{t.title="Last sighting";t.body="Marked on the minimap. Click to look at the place.";});
        trailBox.RegisterCallback<PointerDownEvent>(e=>{if(trail.HasValue)Look(trail.Value);e.StopPropagation();});
    }
    void TickPrey(){
        // Only what the hunter really sees leaves a trail. A sighted vehicle does not say who is inside.
        if(d.Visible(d.runner,true)){trail=d.runner.p;trailTime=d.time;trailVehicle=false;}
        else foreach(var u in d.forces)if(u.kind==Duel.Transport&&d.Visible(u,true)){trail=u.p;trailTime=d.time;trailVehicle=true;break;}
        if(feed.Count==0||d.time-lastFeed>=.5f){lastFeed=d.time;feed.Enqueue((d.time,d.hunterIncome));while(feed.Count>0&&d.time-feed.Peek().at>10)feed.Dequeue();}
        if(!slow)return;
        int n=NextBuy(out bool ready);
        preyBox.Show(n>=0&&page!=Page.Shop);
        if(n>=0){
            var item=d.rules.Next(n);
            nextTile.Put(ItemIcon(item));
            nextTile.Pulse(ready?.4f+.4f*Mathf.Sin(Time.unscaledTime*4):0);
            nextText.Set(item.name);
            double have=item.gas>0?d.rules.gas+d.rules.credits/Rules.GasPrice:d.rules.credits,want=item.gas>0?item.gas:item.minerals;
            nextNote.Set(ready?d.AtShop?"Buy now":"Affordable":Kit.Compact(System.Math.Floor(have))+" / "+Kit.Compact(want),ready?mint:slate);
        }
        trailBox.Show(trail.HasValue);
        if(trail.HasValue)trailText.Set((trailVehicle?"Vehicle":ProbeName)+(d.time-trailTime<1?" in sight":" seen "+Kit.Clock(d.time-trailTime)+" ago"),d.time-trailTime<1?fire:pale);
    }
    float lastFeed=-9;

    // ---- guidance
    static bool guide=true;
    VisualElement coachBox;Txt coachText;
    readonly HashSet<int> coachDone=new();
    int coachStep,coachShown=-1;bool coachShut;float coachSince;Step coachNow;
    void BuildCoach(){
        coachBox=Explain(new VisualElement(),CoachTip).Skin("tag",18).Pin(matchLayer,14,66,float.NaN,float.NaN,420,34);
        Kit.Icon(coachBox,"Glyphs/event",9,7,20,amber);
        coachText=Kit.Text(coachBox,"",38,0,346,15,pale,TextAnchor.MiddleLeft,false,34);
        var shut=Explain(new VisualElement(),t=>{t.title="Hide this step";t.body="Point at the clock to read it again. Options has a switch for all guidance.";}).At(coachBox,392,6,22,22);var cross=Kit.Icon(shut,"Glyphs/cancel",4,4,14,steel);
        shut.RegisterCallback<PointerEnterEvent>(_=>cross.style.unityBackgroundImageTintColor=Color.white);shut.RegisterCallback<PointerLeaveEvent>(_=>cross.style.unityBackgroundImageTintColor=steel);
        shut.RegisterCallback<PointerDownEvent>(e=>{e.StopPropagation();coachShut=true;Sound.Close();});
        coachShown=-1;
    }
    void CoachTip(Tip t){t.title=coachNow.head;t.body=coachNow.text;}
    /// <summary>head is the one line on screen, text the detail in its tooltip.</summary>
    readonly struct Step { public readonly string head,text;public readonly bool done;public Step(string h,string t,bool ok){head=h;text=t;done=ok;} }
    int MinersAboard{get{int n=0;foreach(var w in d.workers)if(w.carrier!=null)n++;return n;}}
    bool NearField(Vector2 p){foreach(var m in World.Minerals)if((new Vector2(m.x,m.z)-p).sqrMagnitude<64)return true;return false;}
    Step ProbeStep(int i){
        int guns=d.Count(2),walls=d.Count(1),pits=d.Count(9),hubs=d.Count(4);bool gen=d.Count(0)>0;
        return i switch{
            0=>new("Right click your truck to get in, or press "+Keys.Name("board"),"It is faster than you and hides you inside.",d.ride!=null||gen),
            1=>new("Drive to a mineral base with right click","Mineral fields are blue on the minimap. Keep away from the shop in the centre.",gen||NearField(me.p)&&Vector2.Distance(me.p,d.home)>18),
            2=>new("Leave with "+Keys.Name("board")+", then "+Keys.Slot(10)+", "+Keys.Slot(0)+": free Generator","It earns 32 gas per second.",gen),
            3=>new("Build a Collection Depot by the minerals","Place it beside a mineral field. It costs 256 gas, trains miners and replaces lost vehicles.",hubs>0),
            4=>new("Select the Depot and train three miners","Press "+Keys.Slot(0)+" for a Simple Miner. Miners stay at the field and earn the minerals that mines cost.",d.workers.Count>=3),
            5=>new("Train Automated Miners, spread mines",Keys.Slot(4)+" on the Depot trains one. Select it, press "+Keys.Slot(0)+" and place Mine 1 far out for gas and vision.",pits>=2),
            6=>new("Ride near your miners, load them with "+Keys.Slot(1),"They draw the first strikes if the vehicle is lost.",MinersAboard>=3),
            7=>new("Build a second Depot at another base","If one falls, the other still replaces your vehicle.",hubs>=2),
            8=>new("Upgrade the Generator with "+Keys.Slot(0),"Four times the gas, more life and better mines. The "+HunterName+" learns the region, so pick a quiet moment.",d.Count(0,2)>0),
            9=>new("Wall off a ramp, put turrets behind it","Turret points raise income in up to 8 steps. Low tiers stop counting later.",guns>=4&&walls>=4),
            _=>new("Kill the "+HunterName,"Raise turrets and walls together, hire mercenaries, and make it come to you.",false)};
    }
    const int ProbeSteps=11,PreySteps=6;
    Step PreyStep(int i)=>i switch{
        0=>new("Press "+Keys.Slot(14)+" and buy a Copper Blade","A Copper Blade costs 100 minerals. "+(d.active?"Everything sells for its full price.":"You are released at 0:40."),tally.bought>0||d.rules.weapon>0),
        1=>new("Scan a mineral base with "+Keys.Slot(0)+", then go there","The "+ProbeName+" needs minerals too.",tally.dealt>0||trail.HasValue),
        2=>new("Find and destroy an automated mine","Mines are its eyes and its income. Attack with "+Keys.Slot(5)+" or a right click.",tally.razed>0),
        3=>new("Hit weak walls and Depots for minerals","Every hit pays minerals equal to its damage. Stay on weak walls and Depots, away from turrets.",d.hunterIncome>=600),
        4=>new("Recall with "+Keys.Slot(1)+" and buy better gear","Better blades and armour must outgrow the turrets.",tally.bought>=3),
        _=>new("Hunt the "+ProbeName,"Destroy its vehicle, then strike the "+ProbeName+". Nothing else has to die.",false)};
    /// <summary>Something urgent that replaces the current step for a moment.</summary>
    bool Urgent(out Step s){
        s=default;
        if(!d.active)return false;
        if(!red){
            bool close=d.Visible(d.hunter,false)&&Vector2.Distance(d.hunter.p,me.p)<14;
            if(close&&d.ride!=null){s=new(d.ride.skill>0?"Drive for cover, Blink in "+Mathf.CeilToInt(d.ride.skill)+"s":Keys.Slot(0)+": Blink away from the "+HunterName,"Blink jumps up to 8 with everyone aboard.",false);return true;}
            if(close&&d.Count(2)<3){s=new(Vehicle!=null?"Right click your vehicle or press "+Keys.Name("board"):HunterName+" is close, break line of sight","The "+HunterName+" is within 14 of you.",false);return true;}
            if(Vehicle==null&&d.Count(4)>0){
                bool coming=false;foreach(var b in d.buildings.Values)if(b.kind==4)foreach(int op in b.queue)coming|=op>=154&&op<=156;
                if(!coming){s=new("Select a Depot and order a new vehicle",Keys.Slot(10)+", "+Keys.Slot(11)+" and "+Keys.Slot(12)+" on the Depot card. "+Keys.Name("depot")+" goes to the next Depot.",false);return true;}
            }
        }else{
            if(d.hunter.hp<d.rules.MaxHP*.3f&&!d.AtShop){s=new(d.returnCD<=0?"Badly hurt: recall with "+Keys.Slot(1):"Badly hurt: walk back to the shop","The shop heals and shields you.",false);return true;}
            if(d.Visible(d.runner,true)){s=new("The "+ProbeName+" is on foot, right click it","Killing it wins the match, whatever else survives.",false);return true;}
        }
        return false;
    }
    void TickCoach(){
        if(!slow)return;
        int all=red?PreySteps:ProbeSteps;
        // Later steps can finish first, so each one is remembered on its own.
        for(int i=0;i<all;i++)if(!coachDone.Contains(i)&&(red?PreyStep(i):ProbeStep(i)).done)coachDone.Add(i);
        int step=0;while(step<all-1&&coachDone.Contains(step))step++;
        coachStep=step;
        bool now=Urgent(out var s);if(!now)s=red?PreyStep(step):ProbeStep(step);
        // The detail may carry a countdown, so the identity is the kind of step.
        int id=now?100+(s.head.Length>0?s.head[0]:0):step;
        if(id!=coachShown){
            // A finished step clears the screen for a moment before the next one appears.
            coachSince=Time.unscaledTime+(now||coachShown<0||coachShown>=100?0:3);
            coachShown=id;coachShut=false;
        }
        coachNow=s;
        float age=Time.unscaledTime-coachSince;
        coachBox.Show(guide&&!coachShut&&age>=0&&(now||age<20)&&d.winner==0);
        coachText.Set(s.head,now?fire:pale);
    }
}
