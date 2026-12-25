using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

// Selection, control groups, camera and orders on the ground.
public partial class Hunt {
    readonly List<Duel.Unit> selection=new();
    Duel.Unit selected=>selection.Count==0?null:selection[0];
    readonly List<Duel.Unit>[] groups=new List<Duel.Unit>[10];
    readonly Vector2?[] bookmarks=new Vector2?[4];
    Vector2 dragStart;
    bool dragging;
    int recalled=-1;
    float lastRecall,lastPick;
    Duel.Unit lastPicked;
    static bool Shift=>Keyboard.current!=null&&Keyboard.current.shiftKey.isPressed;
    static bool Ctrl=>Keyboard.current!=null&&Keyboard.current.ctrlKey.isPressed;
    /// <summary>Miners, buildings and hired units of the local side, never the enemy.</summary>
    static bool Squad(Duel.Unit u)=>u!=null&&u.kind<=Duel.Merc;
    bool HasSquad{get{foreach(var u in selection)if(Squad(u)&&Own(u))return true;return false;}}

    void ResetSelection(){
        dragging=false;selection.Clear();selection.Add(me);squadSent.Clear();
        for(int i=0;i<groups.Length;i++)groups[i]=new();
        System.Array.Clear(bookmarks,0,bookmarks.Length);
        lastPicked=null;recalled=-1;armedOp=0;trackingMap=false;chasing=false;wasAboard=false;
    }
    // The camera rides along with the vehicle. Any manual pan lets go at once,
    // and Space, F1 or boarding again picks it up. The Y lock is separate and stays until released.
    static bool rideCam=true;
    bool chasing,wasAboard;
    bool Aboard=>!red&&d.ride!=null;
    /// <summary>Inside a vehicle the vehicle is what you control, so it stands in for the Probe in every selection.</summary>
    void AsVehicle(){
        if(red)return;
        if(d.ride!=null){
            int i=selection.IndexOf(me);if(i<0)return;
            if(selection.Contains(d.ride))selection.RemoveAt(i);else selection[i]=d.ride;
            lastRide=d.ride;dirty=true;
        }else if(lastRide!=null){
            // Back on foot the Probe is in hand again.
            if(selection.Count==1&&selected==lastRide){selection[0]=me;mode=0;dirty=true;}
            lastRide=null;
        }
    }
    Duel.Unit lastRide;
    // ---- workers with nothing to do: Automated Miners without a mine to build, miners that do not dig
    readonly List<Duel.Unit> idlers=new();int idleTurn=-1;
    void FindIdle(){
        idlers.Clear();if(red)return;
        foreach(var u in d.forces)if(u.kind==Duel.Constructor&&u.path.Count==0&&!HasPlans(u))idlers.Add(u);
        foreach(var w in d.workers)if(w.carrier==null&&w.path.Count==0&&d.RockOf(w)<0)idlers.Add(w);
    }
    /// <summary>Selects the next idle worker and looks at it. With all, every one of them.</summary>
    void NextIdle(bool all){
        FindIdle();
        if(idlers.Count==0){Refuse("No idle workers");return;}
        selection.Clear();mode=0;page=Page.Main;dirty=true;
        if(all){
            // One kind at a time, so the card fits all of them.
            foreach(var u in idlers)if(u.kind==idlers[0].kind)selection.Add(u);
        }else{idleTurn=(idleTurn+1)%idlers.Count;selection.Add(idlers[idleTurn]);}
        SetLock(false);focus=Smooth(selected);Sound.Select(false);
    }
    // ---- mineral fields under the pointer
    /// <summary>Key cell of the mineral field the pointer is on, while an order for one could be given. Judged by the crystals on screen, not the ground behind them.</summary>
    int rockUnder=-1;
    /// <summary>The field the pointer is on, order or not, and the one picked with a click.</summary>
    int rockHover=-1,rockPicked=-1;
    bool WantsRock=>!red&&(mode==185||selected!=null&&Own(selected)&&(mode is 0 or 1&&selected.kind<0||mode==0&&selected.kind>=0&&Duel.Rallies(selected.kind)));
    int RockAt(Vector2 cursor){
        int hit=-1;float best=1,wide=Screen.height/(2*Mathf.Max(1,distance));
        foreach(var m in World.Minerals){
            if(Mathf.Abs(m.x-hoverAt.x)>4||Mathf.Abs(m.z-hoverAt.y)>4)continue;
            Vector2 off=cursor-(Vector2)cam.WorldToScreenPoint(new Vector3(m.x,World.Height(m.x,m.z)+.4f,m.z));
            float score=Mathf.Max(Mathf.Abs(off.x)/(1.02f*wide),Mathf.Abs(off.y)/(.72f*wide));
            if(score<best){best=score;hit=Route.Cell(new(m.x,m.z));}
        }
        return hit;
    }
    void Center(){
        if(rideCam&&Aboard){Chase();return;}
        SetLock(false);focus=Smooth(me);
    }
    void Chase(){SetLock(true);chasing=true;}
    void ToggleLock(){bool on=!follow||chasing;chasing=false;SetLock(on);}
    void TickRideCam(){
        if(!follow)chasing=false;
        bool aboard=Aboard;
        if(aboard!=wasAboard){
            wasAboard=aboard;
            if(aboard&&rideCam&&!follow)Chase();
            else if(!aboard&&chasing){chasing=false;SetLock(false);}
        }
    }
    void SelectHero(bool center){
        selection.Clear();selection.Add(me);mode=0;page=Page.Main;dirty=true;
        Sound.Select(red);
        if(center)Center();
    }
    void Recall(int index){
        if(groups[index].Count==0)return;
        if(recalled==index&&Time.unscaledTime-lastRecall<.4f){SetLock(false);focus=Smooth(groups[index][0]);}
        selection.Clear();selection.AddRange(groups[index]);
        mode=0;page=Page.Main;dirty=true;lastRecall=Time.unscaledTime;recalled=index;
        Sound.Select(red);
    }
    void SaveGroup(int index,bool add){
        if(selection.Count==0||!Own(selected))return;
        if(!add)groups[index].Clear();
        foreach(var u in selection)if(Own(u)&&!groups[index].Contains(u))groups[index].Add(u);
        dirty=true;Sound.Toggle();
    }

    // Squad membership travels over the wire, so it is sent only when it changed.
    readonly List<Duel.Unit> squadSent=new();
    void SendSquad(){
        int n=0;bool same=true;
        foreach(var u in selection)if(Squad(u)&&Own(u)){if(n>=squadSent.Count||squadSent[n]!=u)same=false;n++;}
        if(same&&n==squadSent.Count)return;
        squadSent.Clear();Issue(166);
        foreach(var u in selection)if(Squad(u)&&Own(u)){squadSent.Add(u);Issue(167,u.id);}
    }
    // ---- answers to a click, shown at once and only on this screen
    Duel.Unit under,flashed;
    Vector2 hoverAt;
    float flashFrom=-9;
    Color flashTone;
    static readonly Color goTone=new(.25f,1,.42f),hitTone=new(1,.24f,.12f);
    /// <summary>Arrows closing in on the spot that was clicked.</summary>
    void Point(int cell,bool attack){
        Vector2 at=Route.At(cell);
        if((hoverAt-at).sqrMagnitude<1.2f)at=hoverAt;
        fx.Leave(Vfx.Mark.Order,Pos(at),Lit(attack?hitTone:goTone),.72f,.45f,.10f,0,0,null,1.2f,.18f,-1.05f);
    }
    /// <summary>The ring of the clicked unit blinks.</summary>
    void Blinks(Duel.Unit u,bool attack){flashed=u;flashFrom=Time.unscaledTime;flashTone=attack?hitTone:goTone;}
    static float Around(Duel.Unit u)=>u.kind>=0?.62f*Duel.Width(u.plan):u.kind==Duel.Hunter?.92f*Scale(u):u.kind==Duel.Transport?1.35f*Scale(u):u.kind==Duel.Runner?.66f:.52f*SizeOf(u);
    /// <summary>What lies under the pointer. Judged on screen by the size of the unit, so a big vehicle is easy to hit.</summary>
    Duel.Unit UnitAt(Vector2 cursor){
        Duel.Unit hit=null;float best=1,wide=Screen.height/(2*Mathf.Max(1,distance));
        void Consider(Duel.Unit u,float handicap=0){
            if(u==me&&u.kind==Duel.Runner&&d.ride!=null)return;
            float away=Vector2.Distance(cursor,ProjectUnit(u));
            float score=u.kind>=0?away/(38*scale):away/((u.kind==Duel.Transport?.95f+.2f*u.level:u.kind==Duel.Hunter?.8f:.45f)*wide+14*scale);
            if(u.kind>=0&&Route.Cell(u.p)==d.Anchor(hover))score=Mathf.Min(score,.6f);
            score+=handicap;
            if(score<best){best=score;hit=u;}
        }
        foreach(var u in Mine())Consider(u);
        if(!red)foreach(var w in d.workers)if(w.carrier==null)Consider(w,.12f);
        if(red){
            if(d.Visible(d.runner,true))Consider(d.runner);
            foreach(var b in d.buildings.Values)if(d.Visible(b,true))Consider(b);
            foreach(var u in d.Prey())if(u!=d.runner&&d.Visible(u,true))Consider(u);
        }else if(d.Visible(d.hunter,false))Consider(d.hunter);
        return hit;
    }
    /// <summary>Would a right click on this unit put the Probe into a vehicle?</summary>
    bool Enters(Duel.Unit u)=>!red&&u!=null&&d.ride==null&&Own(u)&&
        (u.kind==Duel.Transport?selection.Contains(me):u==me&&selected!=null&&selected.kind==Duel.Transport);
    void Enter(Duel.Unit u){
        if(u==me)Fetch(selected);else Board(u);
        Blinks(u,false);
    }
    /// <summary>Move, attack-move, patrol, stop or hold (1, 15-18) for everything selected.</summary>
    void Drive(int op,int cell=0,bool later=false){
        boarding=null;
        if(op is 1 or 15 or 16)Point(cell,op==15);
        int queue=later?Duel.Queued:0;
        if(selection.Contains(me)){
            if(!red&&d.ride!=null){
                // On board the vehicle takes the orders.
                if(!selection.Contains(d.ride)){
                    squadSent.Clear();Issue(166);Issue(167,d.ride.id);
                    Issue((op==1?168:op+154)+queue,cell);
                }
            }else Issue(op+queue,cell);
        }
        if(HasSquad){SendSquad();Issue((op==1?168:op+154)+queue,cell);}
        Sound.Ack(red,op==15);
    }
    bool Friendly(int cell,out Duel.Unit found){
        if(d.buildings.TryGetValue(d.Anchor(cell),out found))return !red;
        if(red)return false;
        float best=1.1f;
        foreach(var u in d.forces){
            float far=Vector2.Distance(u.p,Route.At(cell));
            if(far<best){best=far;found=u;}
        }
        foreach(var u in d.workers){
            if(u.carrier!=null)continue;
            float far=Vector2.Distance(u.p,Route.At(cell));
            if(far<best){best=far;found=u;}
        }
        return found!=null;
    }
    /// <summary>Every selected Depot and Mercenary Center sends its new units there, a vehicle the miners it drops.</summary>
    void SetRally(int cell,bool later=false){
        if(red)return;
        bool any=false,field=d.FieldAt(cell)>=0,own=false;
        foreach(var b in selection)if(Own(b)&&Duel.Rallies(b.kind)){any=true;own|=b.kind>=0?Route.Cell(b.p)==d.Anchor(cell):Vector2.Distance(b.p,Route.At(cell))<1.3f;}
        if(!any)return;
        if(!own&&!field&&!World.Walkable(cell&255,cell>>8)){Refuse("Choose open ground or minerals");return;}
        foreach(var b in selection)if(Own(b)&&Duel.Rallies(b.kind)){if(b.kind>=0)Issue(184,Route.Cell(b.p));else Issue(188,b.id);Issue(185+(later&&!own?Duel.Queued:0),own?Route.Cell(b.p):cell);}
        Point(cell,false);
        Tell(own?"Rally point removed":later?field?"Then on to this mineral field":"One more rally point":field?"Rally point set on this mineral field":"Rally point set");
        Sound.Ack(false);
    }
    static bool Hurt(Duel.Unit u)=>u.build<=0&&(u.hp<Duel.MaxLife(u)||u.shield<Duel.MaxShield(u));
    void GroundOrder(int cell,Duel.Unit target=null){
        int op=mode;boarding=null;
        // While looking at an enemy or a mineral field, a right click still steers your own hero.
        if(op==0&&!selection.Exists(Own)){selection.Clear();selection.Add(me);rockPicked=-1;page=Page.Main;dirty=true;}
        if(op==0&&target!=null&&!red){
            if(Enters(target)){Enter(target);return;}
            // Miners and vehicles find each other the same way.
            if(selected!=null&&selected.kind==Duel.Miner&&target.kind==Duel.Transport){
                Lift(selection,target,false);Blinks(target,false);return;
            }
            if(selected!=null&&selected.kind==Duel.Transport&&target.kind==Duel.Miner){
                var bus=selected;Drive(1,Route.Cell(target.p));Lift(new List<Duel.Unit>{target},bus,true);Blinks(target,false);return;
            }
            if(target.kind>=0&&!Duel.Rallies(selected?.kind??0))cell=d.Anchor(Route.Cell(target.p));
        }
        if(!red&&selected!=null&&selected.kind==Duel.Miner&&(op==0||op==1)){
            Point(cell,false);
            foreach(var w in selection)lifts.Remove(w);
            foreach(var w in selection)if(w.kind==Duel.Miner&&w.carrier==null){
                Issue(182,w.id);Issue(183+(Shift?Duel.Queued:0),cell);if(!Shift)chained.Remove(w);
            }
            if(!Shift)mode=0;Sound.Ack(false);return;
        }
        bool hero=selection.Contains(me);
        if(op==0){
            if(!hero&&!HasSquad){SetRally(cell,Shift);return;}
            op=1;
            if(red&&d.active){
                int anchor=d.Anchor(target!=null&&target.kind>=0?Route.Cell(target.p):cell);
                if(target!=null&&target.kind<0&&!Own(target)){cell=Route.Cell(target.p);op=target==d.runner?20:15;}
                else if(d.buildings.TryGetValue(anchor,out var prey)&&d.Visible(prey,true)){cell=anchor;op=20;target=prey;}
                // A building remembered in the fog: go there and fight whatever stands there.
                else if(target==null&&Recalls(cell,out var old)){op=15;target=old;}
                if(op!=1){
                    Blinks(target,true);
                    if(op==15){Issue(15,cell);Sound.Ack(true,true);return;}
                }
            }
            else if(hero&&Friendly(cell,out var ally)){
                if(ally.kind==Duel.Transport&&d.ride==null){
                    Enter(ally);return;
                }
                if(Hurt(ally)&&ally.kind!=Duel.Miner){Blinks(ally,false);Issue(6,cell);Sound.Ack(false);return;}
            }
            Drive(op,cell,Shift&&op!=20);return;
        }
        if(op==6){
            if(Friendly(cell,out var broken)&&Hurt(broken)){Issue(6,cell);Sound.Ack(red);if(!Shift)mode=0;}
            else Refuse("Choose a damaged structure or transport");
            return;
        }
        if(op==173||op==177){
            var caster=selected==me?d.ride:selected;
            if(caster==null||!Own(caster)){mode=0;return;}
            if(op==173&&(selected==me||selection.Count==1)&&d.BlinkLanding(caster,Route.At(cell))<0){
                Refuse("No open ground that way");return;
            }
            if(selected==me){squadSent.Clear();Issue(166);Issue(167,caster.id);}
            else SendSquad();
            Issue(op,cell);Sound.Ack(red);if(!Shift)mode=0;return;
        }
        if(op==70||op==71||op==Duel.BootScan){
            string why=CastNeed(op,cell);
            if(why!=""){Refuse(why);return;}
            Issue(op,cell);Sound.Ack(red,true);mode=0;return;
        }
        if(Duel.Planned(op)){
            int plan=op-Duel.PlanBase;
            string why=d.GoldLocked(Route.At(cell))?"Gold ground opens at 5:00":!d.Footprint(plan,cell)||!d.ClearSite(plan,cell,true)?"Cannot build there":PlanTaken(plan,cell,Shift)?"Already planned there":d.Requirement(plan);
            if(why!=""){Refuse(why);return;}
            bool mine=Duel.Plans[plan].kind==9;
            if(mine){
                // Every selected Automated Miner builds one, so Shift hands out one site each.
                int idle=0;foreach(var u in selection)if(u.kind==Duel.Constructor&&!Builds(u))idle++;
                if(Shift&&idle==0){Refuse("Every selected Automated Miner has a mine to build");return;}
                SendSquad();
            }
            Issue(Shift?op+Duel.Queued:op,cell);
            Sound.Ack(red);
            if(!Shift)mode=0;
            return;
        }
        if(op==185)SetRally(cell,Shift);
        if(op==1||op==15||op==16)Drive(op,cell,Shift);
        if(!Shift)mode=0;
    }
    string CastNeed(int op,int cell){
        Vector2 at=Route.At(cell);
        if(red)return World.Inside(cell&255,cell>>8)?"":"Choose a spot on the map"; // a scan reaches walls and rock too
        float far=Vector2.Distance(me.p,at);
        if(op==70){
            if(d.primary==6)return far>6?"Out of range":World.Walkable(cell&255,cell>>8)?"":"Choose open ground";
            float reach=Duel.CastRange[d.primary];
            if(cell==Route.Cell(me.p))return "";
            return !Friendly(cell,out _)?"Choose the "+ProbeName+", a structure or a unit":far>reach+.5f?"Out of range":"";
        }
        if(d.secondary is 5 or 8)return d.ProbeLanding(at)<0?"No open ground that way":"";
        if(d.secondary==4)return !Friendly(cell,out _)?"Choose a structure or a unit":far>80?"Out of range":"";
        return "";
    }
    static readonly string[] places={"place1","place2","place3","place4"};
    void Shortcuts(Keyboard k){
        for(int i=0;i<10;i++){
            int n=(i+1)%10;
            if(!k[(Key)((int)Key.Digit1+i)].wasPressedThisFrame)continue;
            if(page==Page.Shop&&i<shopKinds.Length){ShowShelf(i);continue;}
            if(Ctrl||Shift)SaveGroup(n,!Ctrl);else Recall(n);
        }
        for(int i=0;i<4;i++){
            if(!Keys.Down(places[i]))continue;
            if(Ctrl){bookmarks[i]=focus;Tell("Camera position "+(i+1)+" saved");}
            else if(bookmarks[i].HasValue){SetLock(false);focus=bookmarks[i].Value;}
        }
        if(Keys.Down("hero"))SelectHero(true);
        if(Keys.Down("mercs")&&!red){
            selection.Clear();foreach(var u in d.forces)if(u.kind==Duel.Merc)selection.Add(u);
            if(selection.Count==0){selection.Add(me);Refuse("No mercenaries yet");}
            mode=0;page=Page.Main;dirty=true;
        }
        if(Keys.Down("alert")&&lastAlertAt.HasValue){SetLock(false);focus=lastAlertAt.Value;}
        if(Keys.Down("depot")&&!red)NextDepot();
        if(Keys.Down("idle")&&!red)NextIdle(Ctrl);
        if(Keys.Down("pause"))TogglePause();
        if(Keys.Down("cycle")&&selection.Count>1){
            // Cycle to the next type so its command card comes up.
            var first=selected;int turns=0;
            do{selection.Add(selection[0]);selection.RemoveAt(0);}while(selected.kind==first.kind&&++turns<selection.Count);
            mode=0;page=Page.Main;dirty=true;Sound.Toggle();
        }
        if(Keys.Down("pick"))SelectHero(false);
        if(page!=Page.Shop&&Keys.Down("follow"))ToggleLock();
        if(Keys.Down("center")||Keys.Held("center")&&!follow)Center();
        if(!Ctrl)CardKeys(k);
    }
    Rect DragRect(Vector2 cursor){
        var min=Vector2.Min(cursor,dragStart);var max=Vector2.Max(cursor,dragStart);
        return Rect.MinMaxRect(min.x,min.y,max.x,max.y);
    }
    Vector2 ProjectUnit(Duel.Unit u)=>cam.WorldToScreenPoint(Pos(Smooth(u))+Vector3.up*.55f);
    IEnumerable<Duel.Unit> Mine(){
        yield return me;
        if(red)yield break;
        foreach(var u in d.forces)yield return u;
        foreach(var b in d.buildings.Values)yield return b;
    }
    void Pick(Vector2 cursor){
        var rect=DragRect(cursor);
        var before=selected;
        if(rect.width+rect.height>6*scale){
            var caught=new List<Duel.Unit>();bool mobile=false;
            foreach(var u in Mine())if(rect.Contains(ProjectUnit(u))){caught.Add(u);mobile|=u.kind<0;}
            // Units win over structures, as in every strategy game.
            if(caught.Count==0&&!red)foreach(var w in d.workers)
                if(w.carrier==null&&rect.Contains(ProjectUnit(w)))caught.Add(w);
            if(caught.Count==0)return;      // an empty box keeps what you have
            page=Page.Main;dirty=true;
            if(mobile)caught.RemoveAll(u=>u.kind>=0);
            if(!Shift||!Own(selected))selection.Clear();
            foreach(var u in caught)if(!selection.Contains(u))selection.Add(u);
            if(selected!=null&&selected!=before)Sound.Select(red);
            return;
        }
        // Clicking an enemy in sight inspects it.
        var hit=UnitAt(cursor);
        bool twice=lastPicked==hit&&Time.unscaledTime-lastPick<.35f;
        lastPicked=hit;lastPick=Time.unscaledTime;
        if(hit==null&&OverShop(cursor)){if(page!=Page.Shop)OpenPage(Page.Shop);return;}
        if(hit==null){
            int rock=RockAt(cursor);
            // A click on bare ground is a slip of the hand and keeps the selection.
            if(rock<0&&rockPicked<0)return;
            page=Page.Main;dirty=true;
            if(rock<0){rockPicked=-1;selection.Clear();selection.Add(me);return;}
            selection.Clear();
            if(rock!=rockPicked&&rock>=0)Sound.Click();
            rockPicked=rock;return;
        }
        page=Page.Main;dirty=true;
        if(!Own(hit)||!Own(selected)){selection.Clear();selection.Add(hit);Sound.Click();return;}
        if(hit.kind!=me.kind&&(Ctrl||twice)){
            if(!Shift)selection.Clear();
            if(!selection.Contains(hit))selection.Add(hit);
            foreach(var u in Mine()){
                var p=ProjectUnit(u);
                if(u.kind==hit.kind&&p.x>=0&&p.x<Screen.width&&p.y>=0&&p.y<Screen.height&&!selection.Contains(u))selection.Add(u);
            }
            if(hit.kind==Duel.Miner)foreach(var w in d.workers){
                var p=ProjectUnit(w);
                if(w.carrier==null&&p.x>=0&&p.x<Screen.width&&p.y>=0&&p.y<Screen.height&&!selection.Contains(w))selection.Add(w);
            }
        }else if(!Shift){selection.Clear();selection.Add(hit);}
        else if(!selection.Remove(hit))selection.Add(hit);
        if(selected!=null)Sound.Select(red);
    }
    /// <summary>Is the pointer on the shop? A click opens it for the hunter.</summary>
    bool OverShop(Vector2 cursor){
        if(!red||!playing)return false;
        float wide=Screen.height/(2*Mathf.Max(1,distance));
        Vector2 off=cursor-(Vector2)cam.WorldToScreenPoint(Pos(d.home)+Vector3.up*1.1f);
        return Mathf.Abs(off.x)<2.3f*wide&&Mathf.Abs(off.y)<2.1f*wide;
    }
    /// <summary>The centre and radius of the scan that is being aimed.</summary>
    bool ScanAim(out Vector2 at,out float reach){
        at=default;reach=0;
        if(!red||mode!=70&&mode!=Duel.BootScan||Mouse.current==null)return false;
        reach=mode==70?d.rules.ScanRadius:d.rules.Scan2Radius;
        var cursor=Mouse.current.position.ReadValue();
        if(OverRadar(cursor)){
            var local=UnityEngine.UIElements.VisualElementExtensions.WorldToLocal(radarMap,new Vector2(cursor.x,Screen.height-cursor.y)/scale);
            at=Route.At(RadarCell(local,out _));return reach>0;
        }
        if(!OverWorld(cursor))return false;
        at=Route.At(hover);return reach>0;
    }
    /// <summary>Is a Blink waiting for its direction?</summary>
    bool Blinking=>mode==173||mode==71&&!red&&d.secondary is 5 or 8;
    Duel.Unit Blinker=>mode==173?selected==me?d.ride:selected:me;
    /// <summary>Pulls a point beyond the edge of the grid back along the line from the unit, so the direction stays true.</summary>
    Vector3 Trimmed(Vector3 hit){
        if(Blinker==null)return hit;
        Vector2 from=Blinker.p,way=new Vector2(hit.x,hit.z)-from;float t=1;
        for(int i=0;i<2;i++){
            if(from[i]+way[i]>254.5f)t=Mathf.Min(t,(254.5f-from[i])/way[i]);
            if(from[i]+way[i]<1.5f)t=Mathf.Min(t,(1.5f-from[i])/way[i]);
        }
        return new(from.x+way.x*t,hit.y,from.y+way.y*t);
    }
    /// <summary>In full screen the pointer stays on the game's monitor during a match, else edge scrolling runs off to the next one.</summary>
    void HoldPointer(){
        var want=playing&&!menuOpen&&d.winner==0&&edgePan&&Screen.fullScreen&&Application.isFocused&&!Application.isEditor?CursorLockMode.Confined:CursorLockMode.None;
        if(Cursor.lockState!=want)Cursor.lockState=want;
    }
    static float panSpeed=1;
    static bool edgePan=true;
    void Controls(){
        var m=Mouse.current;var k=Keyboard.current;
        if(m==null||k==null)return;
        int before=selection.Count;
        selection.RemoveAll(u=>u.carrier!=null||u.hp<=0||!Own(u)&&!d.Visible(u,red));
        if(before!=selection.Count){dirty=true;if(selection.Count==0)selection.Add(me);}
        foreach(var g in groups)g.RemoveAll(u=>u.hp<=0);
        if(selection.Count>0&&rockPicked>=0){rockPicked=-1;dirty=true;}
        TickRideCam();
        Shortcuts(k);
        if(menuOpen)return;
        var cursor=m.position.ReadValue();
        if(!Application.isFocused){dragging=false;return;}
        bool world=OverWorld(cursor);
        if(world)zoom=Mathf.Clamp(zoom-m.scroll.ReadValue().y*.015f*(Mathf.Abs(m.scroll.ReadValue().y)<5?60:1),4,FarView);
        Vector2 pan=new((Keys.Held("right")?1:0)-(Keys.Held("left")?1:0),
                        (Keys.Held("up")?1:0)-(Keys.Held("down")?1:0));
        // Aiming a Blink may throw the pointer against the screen edge.
        if(edgePan&&!Blinking&&(!follow||chasing)&&!Keys.Held("center")&&!dragging&&!trackingMap&&!m.middleButton.isPressed&&cursor.x>=0&&cursor.x<=Screen.width&&cursor.y>=0&&cursor.y<=Screen.height){
            if(cursor.x<5)pan.x=-1;
            if(cursor.x>Screen.width-5)pan.x=1;
            if(cursor.y<5)pan.y=-1;
            if(cursor.y>Screen.height-5)pan.y=1;
        }
        if(pan!=Vector2.zero){
            follow=false;focus+=CameraAxes(pan.normalized)*distance*1.65f*panSpeed*Mathf.Min(Time.unscaledDeltaTime,.04f);
        }
        if(m.middleButton.isPressed&&!k.altKey.isPressed){
            follow=false;
            var drag=m.delta.ReadValue();
            drag.y/=Mathf.Sin(tilt*Mathf.Deg2Rad);
            focus-=CameraAxes(drag)*(2*distance/Screen.height);
        }
        var ray=cam.ScreenPointToRay(cursor);
        Vector3 hit=ray.GetPoint(-ray.origin.y/ray.direction.y);
        if(Physics.Raycast(ray,out var ground,500))hit=ground.point;
        hoverAt=new Vector2(hit.x,hit.z);
        if(Blinking)hit=Trimmed(hit);
        rockHover=world&&!dragging&&mode is 0 or 1 or 185?RockAt(cursor):-1;
        rockUnder=WantsRock?rockHover:-1;
        float snap=Duel.Planned(mode)&&Duel.Width(Duel.PlanIndex(mode))%2==0?.5f:0;
        hover=Route.Cell(new Vector2(hit.x+snap,hit.z+snap));
        if(rockUnder>=0)hover=rockUnder;
        if(Duel.Planned(mode))hover=Settle(Duel.PlanIndex(mode),hover);
        if(dragging&&!m.leftButton.isPressed){
            dragging=false;
            if(m.leftButton.wasReleasedThisFrame)Pick(cursor);
        }
        under=world&&!dragging&&mode==0?UnitAt(cursor):null;
        // A miner at work never hides the field behind it from an order.
        if(rockUnder>=0&&under!=null&&under.kind==Duel.Miner)under=null;
        // A Blink only needs a direction, so a click on the empty parts of the panels counts too.
        if(!world&&!(Blinking&&Tile.Hovered==null&&Push.Hovered==null&&!OverRadar(cursor)))return;
        if(m.rightButton.wasPressedThisFrame){
            dragging=false;
            if(mode!=0){mode=0;dirty=true;Sound.Close();}
            else GroundOrder(hover,under??(rockUnder>=0?null:UnitAt(cursor)));
        }
        if(m.leftButton.wasPressedThisFrame){
            if(mode!=0){GroundOrder(hover);dirty=true;}
            else{dragStart=cursor;dragging=true;}
        }
    }
}
