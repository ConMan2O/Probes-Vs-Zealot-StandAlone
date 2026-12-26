using System.Collections.Generic;
using UnityEngine;

public partial class Hunt {
    readonly Dictionary<Duel.Unit,GameObject> miners=new();
    readonly Dictionary<Duel.Drop,GameObject> crates=new();
    readonly List<Duel.Drop> expired=new();
    float pingTime=-99;
    void UpdateDrops(){
        foreach(var pair in crates)if(!d.drops.Contains(pair.Key))expired.Add(pair.Key);
        foreach(var key in expired){Destroy(crates[key]);crates.Remove(key);}
        expired.Clear();
        foreach(var drop in d.drops){
            if(!crates.TryGetValue(drop,out var obj)){
                obj=HuntArt.Spawn("Pallet",Pos(drop.p));crates.Add(drop,obj);
                obj.transform.localScale*=.75f;
            }
            bool visible=Bright(drop.p);
            obj.SetActive(visible);
            if(!visible)continue;
            obj.transform.position=Pos(drop.p)+Vector3.up*(.33f+.1f*Mathf.Sin(Time.time*3));
            obj.transform.rotation=Quaternion.Euler(0,Time.time*45,0);
            Ring(drop.p,.73f,drop.level>=3?amber:ice,.07f);
        }
    }
}
public enum ViewEvent { Spawn, Attack, Hit, Death, Cast, Tier, Upgrade, Build }

/// <summary>Presentation state for every unit: smoothing, facing, clips, tiers, damage and cloak.</summary>
public partial class Hunt {
    sealed class UnitView {
        /// <summary>Where a building stands in the list of buildings, kept for the memory of it.</summary>
        public int key;
        public Duel.Unit unit;
        public GameObject root;
        public Transform at;
        public ModelRig rig;
        public string model;
        public Vector2 prev,shown;
        public Vector3 flow;        // smoothed velocity in world space
        public float yaw,yawVel,aim,aimHold,speed,nextHit,died=-1,hover;
        public int level,damage,stamp,strikes;
        // Vehicles: drive feel, trailing wagons and who sits on board.
        public float accel,pace,car1,car2,rough;
        public List<Rider> riders;
        public Duel.Unit aboard;   // vehicle this unit was in last frame
        public Vector3 seat;       // where it sat
        public float hop=-9,hopHigh;
        public float roomAt;public Vector2 room; // how far a vehicle is drawn from its true spot to clear a cliff
        public Vector2 scatter;    // survivors of a wreck share one spot in the rules; shown spread around it
        public (string model,int level,float build,int wear,bool known) seen; // how the hunter last saw a building
        public bool glimpsed;public float glint;
        public bool visible,mover,upgrading,building,released;
    }
    // A passenger shown on a vehicle's seat. Capacity counts everyone; only as many as there are seats are drawn.
    sealed class Rider {
        public Duel.Unit unit;
        public GameObject root;
        public ModelRig rig;
        public Vector3 from;
        public float time;
        public int stamp;
    }
    readonly Dictionary<Duel.Unit,UnitView> views=new();
    readonly List<(GameObject root,float time,Vector3 scale)> echoes=new();
    readonly List<UnitView> gone=new();
    readonly List<(UnitView view,float until)> corpses=new();
    int viewStamp,viewCursor;
    float viewTime=-1;
    bool snapped;
    /// <summary>Raised only for things the local player can see.</summary>
    public event System.Action<Duel.Unit,ViewEvent> Viewed;

    // Ground speed in metres per second at which each Move clip was authored.
    static float Stride(string model)=>Skins.Suit(model)=="Hunter_Harrow"?5.1f:Skins.Suit(model) is "Hunter_Anvil" or "Hunter_Oni"?4.1f:Skins.Plain(model) switch{"Runner"=>4.5f,"Hunter"=>4.1f,"Miner" or "MinerElite"=>6,"TransportCar"=>3.5f,"TransportTruck"=>4.5f,"TransportTrain"=>5,"Constructor"=>3,"MercLight" or "MercHeavy"=>3.2f,"MercMech"=>3.35f,_=>4.5f};
    static bool Hovers(string model)=>model.StartsWith("Runner")&&Skins.Suit(model)!="Runner_Strider"||model=="Constructor";

    /// <summary>Call right before every simulation step so frames can blend between steps.</summary>
    void Snapshot(){
        snapped=true;
        foreach(var v in views.Values)v.prev=v.unit.p;
    }
    /// <summary>Unit position for this frame, between the last two simulation steps.</summary>
    Vector2 Smooth(Duel.Unit u){
        if(u.kind>=0||!views.TryGetValue(u,out var v))return u.p;
        if((u.p-v.prev).sqrMagnitude>2.3f)return u.p+v.scatter;
        return Vector2.Lerp(v.prev,u.p,elapsed/Duel.dt)+v.scatter+(u==d.hunter&&d.winner!=0&&outroAt>0?Aside()*Ease((CineNow-outroAt)/.9f):Vector2.zero);
    }
    Vector2 aside;float asideFor=-1;
    /// <summary>The match is over with the Zealot in the middle of a vehicle: it steps out beside it for the last picture. Only looks.</summary>
    Vector2 Aside(){
        if(asideFor==outroAt)return aside;
        asideFor=outroAt;aside=Vector2.zero;
        const float room=2.7f;var h=d.hunter.p;
        if(d.hunter.hp<=0)return aside;
        foreach(var f in d.forces){
            if(f.kind!=Duel.Transport||f.hp<=0||(f.p-h).sqrMagnitude>=room*room)continue;
            float first=Mathf.Atan2(h.y-f.p.y,h.x-f.p.x);
            // The nearest free side at the same height.
            for(int i=0;i<12;i++){
                float turn=first+(i+1)/2*(i%2==0?1:-1)*30*Mathf.Deg2Rad;var to=f.p+new Vector2(Mathf.Cos(turn),Mathf.Sin(turn))*room;
                if(!World.Walkable(Mathf.FloorToInt(to.x),Mathf.FloorToInt(to.y))||Mathf.Abs(Duel.H(to)-Duel.H(h))>.5f)continue;
                aside=to-h;return aside;
            }
        }
        return aside;
    }
    /// <summary>The Zealot towers over everything and vehicles look their weight. Only looks: the rules keep their own radius.</summary>
    static float Scale(Duel.Unit u)=>u.kind==Duel.Hunter?1.44f:u.kind==Duel.Transport?1.18f:1;
    // Smaller machines share a model with a larger sibling.
    static float SizeOf(Duel.Unit u)=>u.kind==Duel.Hunter?.87f*Scale(u):u.kind==Duel.Transport?Scale(u):u.kind==-3?Duel.Jets(u)?2.1f:.9f+.02f*u.level:u.kind==-4&&u.level==1?.88f:1;
    public bool Visible(Duel.Unit u)=>views.TryGetValue(u,out var v)&&v.visible;
    /// <summary>0 healthy, 1 below 60%, 2 below 28%.</summary>
    public int Damage(Duel.Unit u)=>views.TryGetValue(u,out var v)?v.damage:0;
    public float ViewHeight(Duel.Unit u)=>views.TryGetValue(u,out var v)?v.rig.height*v.rig.size*v.at.localScale.y:1;
    static readonly string[] stateNames=System.Enum.GetNames(typeof(Clip));
    public string VisualState(Duel.Unit u)=>views.TryGetValue(u,out var v)?stateNames[(int)v.rig.State]:"None";
    /// <summary>World position of "Muzzle", "Core" or "Chest", with a sensible height when a model lacks it.</summary>
    public bool Bone(Duel.Unit u,string bone,out Vector3 world){
        if(!views.TryGetValue(u,out var v)){world=Pos(u.p)+Vector3.up;return false;}
        world=v.rig.Bone(bone);return true;
    }

    void ResetUnits(){
        foreach(var v in views.Values)Destroy(v.root);
        foreach(var c in corpses)Destroy(c.view.root);
        foreach(var e in echoes)Destroy(e.root);
        echoes.Clear();
        Forget();ClearPlans();views.Clear();models.Clear();miners.Clear();corpses.Clear();gone.Clear();
        viewCursor=0;viewTime=-1;
        Sound.Weight=Skins.Suit(HeroModel(true)) switch{"Hunter_Anvil"=>.74f,"Hunter_Harrow"=>1.12f,"Hunter_Oni"=>1.04f,_=>1};
        Track(d.runner,HeroModel(false));Track(d.hunter,HeroModel(true));
    }
    UnitView Track(Duel.Unit u,string model){
        if(views.TryGetValue(u,out var v)){
            v.stamp=viewStamp;
            if(v.model!=model)Swap(v,model);
            return v;
        }
        v=new UnitView{unit=u,prev=u.p,shown=u.p,level=u.level,stamp=viewStamp,mover=u.kind<0,yaw=180,car1=180,car2=180,aim=180};
        views.Add(u,v);
        Mount(v,model);
        if(u.kind>=0){
            if(u.build<=0)v.rig.Fire(Clip.Spawn);
            // The runner assembles what it places.
            if(playing&&views.TryGetValue(d.runner,out var builder)&&d.runner.hp>0)builder.rig.Fire(Clip.Build);
            v.visible=Sees(v);
            if(v.visible)Viewed?.Invoke(u,ViewEvent.Spawn);
        }
        return v;
    }
    void Mount(UnitView v,string model){
        v.model=model;
        v.root=HuntArt.Spawn(model,Pos(v.unit.p));
        v.at=v.root.transform;
        if(v.unit.kind>=0)v.at.localScale=ModelScale(v.unit.plan);
        v.rig=v.root.GetComponent<ModelRig>();
        v.damage=0;v.rig.size=SizeOf(v.unit);
        // Walls tile in every direction: turning each by a hash of its cell gives four variants.
        if(v.unit.kind==1)v.at.rotation=WallFacing(v.unit.p);
        models[v.unit]=v.root;
        if(v.unit.kind==-3)miners[v.unit]=v.root;
    }
    /// <summary>Miners wear the colour of their button, so a tier is known at a glance.</summary>
    static readonly Color[] MinerTones={Color.white,new(.36f,.88f,.45f),new(.25f,.80f,.92f),new(.34f,.47f,1),new(.62f,.36f,1),new(1,.50f,.22f),new(1,.80f,.26f),new(1,.27f,.36f),new(.72f,1,.94f)};
    static Quaternion WallFacing(Vector2 p)=>Flat(90*(((Route.Cell(p)*2654435761u)>>13)&3));
    void Swap(UnitView v,string model){
        var old=v.root;var rotation=v.at.rotation;bool on=old.activeSelf;
        Mount(v,model);
        v.at.rotation=rotation;
        v.root.SetActive(on);
        Destroy(old);
        v.rig.Fire(Clip.Spawn,1.7f);
        if(v.visible)Viewed?.Invoke(v.unit,ViewEvent.Tier);
    }
    bool Sees(UnitView v){
        var u=v.unit;
        // On the title the runner rides in the truck.
        if(!playing)return u!=d.runner||d.forces.Count==0;
        if(u.carrier!=null||u==d.runner&&d.ride!=null)return false;
        if(u==d.hunter?red:!red)return true;
        return d.Visible(u,red);
    }
    string ModelOf(Duel.Unit u)=>u.kind>=0?HuntArt.ModelFor(u.kind,u.level,Duel.Plans[u.plan].model):
        u.kind switch{
            -3=>u.level>=6?"MinerElite":"Miner",
            -4=>u.level>=4?"MercMech":u.level>=3?"MercHeavy":"MercLight",
            -5=>u.level>=3?"TransportTrain":u.level==2?"TransportTruck":"TransportCar",-6=>"Constructor",-2=>HeroModel(true),_=>HeroModel(false)
        };

    void SyncUnits(){
        float dt=Mathf.Min(.1f,Time.deltaTime);
        viewStamp++;
        if(!snapped&&d.time!=viewTime)foreach(var v in views.Values)v.prev=v.shown;
        Track(d.runner,HeroModel(false));Track(d.hunter,HeroModel(true));
        foreach(var b in d.buildings.Values)Track(b,ModelOf(b));
        foreach(var w in d.workers)Track(w,ModelOf(w));
        foreach(var f in d.forces)Track(f,ModelOf(f));
        ReadEvents();
        HuntArt.Tick(Time.time);
        foreach(var v in views.Values){
            if(v.stamp!=viewStamp){gone.Add(v);continue;}
            Animate(v,dt);
        }
        foreach(var v in gone)Bury(v);
        gone.Clear();
        for(int i=corpses.Count-1;i>=0;i--){
            var (v,until)=corpses[i];
            float left=until-Time.time;
            if(left<=0){Destroy(v.root);corpses.RemoveAt(i);continue;}
            // Wreckage settles into the deck during its last moments.
            if(left<.7f)v.rig.offset.y-=dt*v.rig.height*1.5f;
            v.rig.Tick(dt);v.rig.Pose();
        }
        TickEchoes();TickMemory();
        if(!snapped)foreach(var v in views.Values)v.shown=v.unit.p;
        viewTime=d.time;
    }
    void Bury(UnitView v){
        views.Remove(v.unit);models.Remove(v.unit);miners.Remove(v.unit);
        if(!v.visible||!v.root.activeSelf){Destroy(v.root);return;}
        Unseat(v);v.rig.Override(null);
        v.rig.Fire(Clip.Death);
        bool vehicle=v.unit.kind==Duel.Transport;
        corpses.Add((v,Time.time+(vehicle?5.5f:1.95f)));
        Viewed?.Invoke(v.unit,ViewEvent.Death);
        Shake(vehicle?.55f:v.unit.kind>=0?.24f:.12f,v.at.position);
    }
    void ReadEvents(){
        while(d.Next(ref viewCursor,out var e)){
            if(e.unit==null||!views.TryGetValue(e.unit,out var v))continue;
            switch(e.type){
                case Fx.Shot:Strike(v,e.to);break;
                case Fx.Hit:Flinch(v,e.value);break;
                case Fx.Ability:
                    v.rig.Fire(Clip.Cast);
                    if(v.visible)Viewed?.Invoke(v.unit,ViewEvent.Cast);
                    break;
                case Fx.Teleport:Warp(v,e.p,e.to);break;
                case Fx.UpgradeDone:v.rig.Pulse(.13f);break;
                case Fx.Repaired:case Fx.Heal:v.rig.Pulse(.05f);break;
            }
        }
    }
    void Strike(UnitView v,Vector2 to){
        Vector2 way=to-v.unit.p;
        if(way.sqrMagnitude>.001f){v.aim=Mathf.Atan2(way.x,way.y)*Mathf.Rad2Deg;v.aimHold=.55f;}
        float period=v.unit==d.hunter?d.rules.Interval:v.unit.kind==2?Rules.Period(v.unit.level):v.unit.kind==-4?Duel.Mercs[v.unit.level-1].period:1;
        bool second=v.strikes++%3==2&&v.rig.Has(Clip.Attack2);
        v.rig.Fire(second?Clip.Attack2:Clip.Attack,1,Mathf.Max(.09f,period/d.TimeScale*.95f));
        if(!v.visible)return;
        Viewed?.Invoke(v.unit,ViewEvent.Attack);
        if(v.unit==d.hunter)Shake(.15f,v.at.position);
        else if(v.unit.kind==2&&v.unit.level>=11)Shake(.09f,v.at.position);
    }
    void Flinch(UnitView v,float amount){
        if(Time.time<v.nextHit)return;
        v.nextHit=Time.time+.45f;
        if(v.unit.kind>=0){v.rig.Jolt(.045f);if(v.rig.Has(Clip.Hit)&&v.rig.Shot==Clip.None)v.rig.Fire(Clip.Hit);}
        else if(v.rig.Shot==Clip.None&&v.speed<.5f)v.rig.Fire(Clip.Hit);
        if(!v.visible)return;
        Viewed?.Invoke(v.unit,ViewEvent.Hit);
        if(v.unit==me)Shake(Mathf.Clamp(amount/Mathf.Max(1,me==d.runner?10:d.rules.MaxHP)*2.5f,.06f,.5f),v.at.position);
    }
    static Quaternion Flat(float yaw)=>Quaternion.Euler(0,yaw,0);

    void Animate(UnitView v,float dt){
        var u=v.unit;var rig=v.rig;
        bool dead=u.hp<=0;
        if(dead&&v.died<0){v.died=Time.time;rig.Override(null);rig.Fire(Clip.Death);if(v.visible){Viewed?.Invoke(u,ViewEvent.Death);Shake(.6f,v.at.position);}}
        if(!dead&&v.died>=0){v.died=-1;rig.Revive();}
        v.visible=dead&&(u==d.hunter||u==d.runner)?v.visible||Sees(v):(!dead||Time.time<v.died+3)&&Sees(v);     // a fallen hero lies there to the end
        v.glimpsed=red&&playing&&!dead&&!v.visible&&d.Glimpsed(u);
        bool shows=v.visible||v.glimpsed;
        if(v.root.activeSelf!=shows)v.root.SetActive(shows);
        // The hunter drops onto the field when the head start ends.
        if(playing&&u==d.hunter&&d.active&&!v.released){
            v.released=true;
            if(d.time<Rules.HeadStart+1){rig.Fire(Clip.Spawn);Shake(.45f,v.at.position);}
        }

        // The train already reserves a wide lane. A second visual correction
        // made it reverse at a wall and steered the follow camera off course.
        if(playing&&u.kind==Duel.Transport&&!Duel.Wide(u))Clear(v,dt);
        Vector3 place=Pos(Smooth(u));
        if(!playing)Stage(v,ref place);
        if(v.mover&&playing)Transfer(v,ref place);
        if(playing&&u.leap&&u.path.Count>0)place.y=JetHeight(u,Smooth(u));
        Vector3 delta=place-v.at.position;delta.y=0;
        bool jumped=delta.sqrMagnitude>4;
        Vector3 velocity=jumped||dt<=0?Vector3.zero:delta/dt;
        v.flow=Vector3.Lerp(v.flow,velocity,1-Mathf.Exp(-dt*14));
        v.speed=playing?v.flow.magnitude:0;
        // Ride ramps smoothly rather than snapping at cell borders.
        if(v.mover&&!jumped&&playing&&Time.time>v.hop+HopTime)place.y=Mathf.Lerp(v.at.position.y,place.y,1-Mathf.Exp(-dt*22));
        v.at.position=place;
        if(!shows)return;

        v.aimHold-=dt;
        if(v.mover&&playing){
            if(u.kind==Duel.Miner&&v.speed<.35f&&d.Digging(u)){
                var face=Vein(d.RockOf(u));
                if(face.x>=0){v.aim=Mathf.Atan2(face.x-u.p.x,face.z-u.p.y)*Mathf.Rad2Deg;v.aimHold=.2f;}
            }
            float want=v.aimHold>0?v.aim:v.speed>.35f?Mathf.Atan2(v.flow.x,v.flow.z)*Mathf.Rad2Deg:v.yaw;
            float ease=v.aimHold>0?.05f:u==d.hunter?.09f:u.kind==Duel.Transport?.1f+.035f*u.level:.07f;
            v.yaw=Mathf.SmoothDampAngle(v.yaw,want,ref v.yawVel,ease,1400,Mathf.Max(dt,.0001f));
            v.at.rotation=Flat(v.yaw);
            if(u.kind==Duel.Transport)Drive(v,dt);else Lean(v,dt);
        }else if(u.kind==2)Slew(v,dt);

        if(v.mover){
            if(u.leap)rig.Loop(Clip.Idle);
            else if(v.speed>.4f||!playing&&u.kind==Duel.Transport)rig.Loop(Clip.Move,Mathf.Clamp(v.speed/Stride(v.model),.35f,2.2f));
            else rig.Loop(u.kind==-3&&playing&&d.Digging(u)?Clip.Work:Clip.Idle);
        }else if(u.build>0){
            // Assembly follows the actual construction progress.
            rig.Scrub(Clip.Spawn,1-u.build/Mathf.Max(.01f,u.buildTime));
            v.building=true;
        }else{
            if(v.building){v.building=false;rig.Release();rig.Pulse(.1f);}
            bool busy=u.kind==0||u.kind==9||u.upgrade>0||u.train>0;
            rig.Loop(busy?Clip.Work:Clip.Idle,(u.boost>0?2.2f:1)*(u.upgrade>0?1.5f:1));
        }
        if(u.upgrade>0!=v.upgrading){
            v.upgrading=u.upgrade>0;
            if(v.upgrading)Viewed?.Invoke(u,ViewEvent.Upgrade);
        }
        if(u.level!=v.level){v.level=u.level;rig.Pulse(.13f);}

        if(u.kind>=0||u.kind==Duel.Transport){
            float part=u.hp/Mathf.Max(1,Duel.MaxLife(u));
            int wear=u.build>0?0:part<.28f?2:part<.6f?1:0;
            if(wear!=v.damage){v.damage=wear;rig.Look(wear,Color.white);}
        }
        // Own units under a cloak show refraction. The enemy never gets this far unless detected.
        bool cloaked=playing&&!dead&&(u==d.hunter?red&&d.stealth>0:!red&&(u==d.runner&&d.cloak>0||d.ninja));
        rig.Override(v.glimpsed?HuntArt.Glimmer:cloaked?u==d.hunter||u==d.runner&&d.cloak>0?HuntArt.Cloak:HuntArt.Field:null,!v.glimpsed);
        if(v.glimpsed){
            // Standing still it is a trace in the air, moving it is plain enough to follow. The nearer the clearer.
            float near=Mathf.InverseLerp(d.rules.Sight,d.rules.Detect,Vector2.Distance(d.hunter.p,u.p));
            v.glint=Mathf.MoveTowards(v.glint,Mathf.Lerp(.24f,.42f,near)+(v.mover?.20f+.75f*Mathf.Clamp01(v.speed/3):0),dt*1.6f);
            rig.Faint(v.glint);
        }else v.glint=0;
        if(u.kind==Duel.Miner)rig.Look(0,MinerTones[Mathf.Clamp(u.level,1,9)-1]);
        if(u.kind==Duel.Miner)rig.cargo=Mathf.MoveTowards(rig.cargo,playing&&d.Digging(u)&&d.Dug(u)>.6f?1:0,dt*6);
        rig.Tick(dt);
        rig.Pose();
        // Nobody is seen sitting in a vehicle that is only a shimmer.
        if(u.kind==Duel.Transport){if(!v.glimpsed)Seat(v,dt);else Unseat(v);}
    }
    const float HopTime=.38f;
    /// <summary>Height of a jet pack jump: over the rim in one arc, from one level to the next.</summary>
    static float JetHeight(Duel.Unit u,Vector2 at){
        Vector2 to=Route.At(u.path.Peek()&65535);float whole=Vector2.Distance(u.leapFrom,to);
        float t=whole<.01f?1:Mathf.Clamp01(Vector2.Distance(u.leapFrom,at)/whole);
        return Mathf.Lerp(Duel.H(u.leapFrom),Duel.H(to),Ease(t))+4*t*(1-t)*1.5f;
    }
    // Boarding and leaving: the passenger arcs between the ground and its seat.
    void Transfer(UnitView v,ref Vector3 place){
        var u=v.unit;
        var bus=u==d.runner?d.ride:u.carrier;
        if(bus==null&&v.aboard!=null){
            bool wreck=!d.forces.Contains(v.aboard);
            v.hop=Time.time;v.hopHigh=wreck?1.9f:.7f;
            v.at.position=v.seat;
            if(wreck){
                v.rig.Fire(Clip.Hit);
                float turn=u.id*2.4f,far=1.15f+.3f*(u.id%3);
                var side=new Vector2(Mathf.Cos(turn),Mathf.Sin(turn))*far;
                if(u!=d.runner&&World.Walkable((int)(u.p.x+side.x),(int)(u.p.y+side.y))&&Mathf.Abs(Duel.H(u.p+side)-Duel.H(u.p))<.3f)v.scatter=side;
                place=Pos(Smooth(u));
            }
        }
        if(bus!=null)v.seat=Pos(Smooth(bus))+Vector3.up*.9f;
        // Walking off closes the gap to the true position.
        if(bus!=null)v.scatter=Vector2.zero;
        else if(u.path.Count>0&&u.kind!=Duel.Transport)v.scatter=Vector2.MoveTowards(v.scatter,Vector2.zero,Time.deltaTime*2);
        v.aboard=bus;
        float t=(Time.time-v.hop)/HopTime;
        if(t>=1||bus!=null)return;
        if(t<0)t=0;
        place=Vector3.Lerp(v.seat,place,t*(2-t))+Vector3.up*(v.hopHigh*4*t*(1-t));
    }
    static void Unseat(UnitView v){if(v.riders==null)return;foreach(var r in v.riders)Destroy(r.root);v.riders.Clear();}
    void Seat(UnitView v,float dt){
        var u=v.unit;
        v.riders??=new List<Rider>();
        int seat=0;
        if(!playing)for(int i=0;i<6;i++)Sit(v,null,i,ref seat,dt);
        else{
            if(d.ride==u)Sit(v,d.runner,0,ref seat,dt);
            foreach(var w in d.workers)if(w.carrier==u)Sit(v,w,-1,ref seat,dt);
        }
        for(int i=v.riders.Count-1;i>=0;i--)if(v.riders[i].stamp!=viewStamp){Destroy(v.riders[i].root);v.riders.RemoveAt(i);}
    }
    void Sit(UnitView v,Duel.Unit who,int index,ref int seat,float dt){
        // The driver's saddle sorts last. The runner takes it; miners fill the benches from the front.
        bool drives=who==d.runner||who==null&&index==0;
        int last=v.rig.Seats-1,place=drives?last:seat;
        if(place<0||place>last||!drives&&place==last&&d.ride==v.unit)return;
        if(!drives)seat++;
        Rider r=null;
        if(who==null){if(index<v.riders.Count)r=v.riders[index];}
        else foreach(var other in v.riders)if(other.unit==who){r=other;break;}
        UnitView own=null;
        if(who!=null)views.TryGetValue(who,out own);
        var spot=v.rig.Seat(place,out var facing);
        if(r==null){
            string model=who==null?(index==0?HeroModel(false):"Miner"):own!=null?own.model:"Miner";
            r=new Rider{unit=who,root=HuntArt.Spawn(model,spot),time=-9};
            r.rig=r.root.GetComponent<ModelRig>();
            r.rig.size=(model.StartsWith("Runner")?.8f:.85f)*(who==null?1:Duel.Jets(who)?1.2f:SizeOf(who))*(who==null||v.unit==null?1:1.1f);
            r.root.transform.SetParent(v.at,true);
            if(own!=null&&own.aboard==null){r.from=own.at.position;r.time=Time.time;}
            if(who!=null&&who.kind==Duel.Miner)r.rig.Look(0,MinerTones[Mathf.Clamp(who.level,1,9)-1]);
            if(who!=null&&who==d.runner&&!red&&finish!=0&&ColorUtility.TryParseHtmlString("#"+colors[finish],out var tint))r.rig.Look(0,tint);
            v.riders.Add(r);
        }
        r.stamp=viewStamp;
        float t=Mathf.Clamp01((Time.time-r.time)/HopTime);
        r.root.transform.SetPositionAndRotation(t<1?Vector3.Lerp(r.from,spot,t*(2-t))+Vector3.up*(3.2f*t*(1-t)):spot,facing);
        r.rig.Override(playing&&!red&&d.ninja?HuntArt.Field:null);
        r.rig.Loop(Clip.Ride);r.rig.Tick(dt);r.rig.Pose();
        if(own!=null)own.seat=spot;
    }
    // A blink leaves an afterimage that folds up while the unit unfolds at the landing.
    void Warp(UnitView v,Vector2 from,Vector2 to){
        if(v.visible&&(Own(v.unit)||d.Seen(from,red))){
            var ghost=HuntArt.Spawn(v.model,Pos(from));
            ghost.transform.rotation=v.at.rotation;
            HuntArt.Hologram(ghost,true);
            echoes.Add((ghost,Time.time,ghost.transform.localScale));
        }
        v.prev=v.shown=v.unit.p;v.flow=Vector3.zero;v.pace=0;
        Vector2 way=to-from;
        if(way.sqrMagnitude>.01f&&v.unit.kind!=Duel.Hunter)v.yaw=v.car1=v.car2=Mathf.Atan2(way.x,way.y)*Mathf.Rad2Deg;
        v.rig.Warp();
        if(v.unit.kind==Duel.Transport)v.rig.Fire(Clip.Cast,1.6f);
    }
    void TickEchoes(){
        for(int i=echoes.Count-1;i>=0;i--){
            var (root,time,scale)=echoes[i];
            float t=(Time.time-time)/.3f;
            if(t>=1){Destroy(root);echoes.RemoveAt(i);continue;}
            float thin=1-t*t;
            root.transform.localScale=Vector3.Scale(scale,new Vector3(thin,1+t*1.3f,thin));
        }
    }
    // The rules treat a vehicle as a small disc, so its hull would sink into cliffs and buildings beside it.
    // Finds the smallest sideways shift that frees the hull and eases the model over.
    static readonly Vector2[] rooms=Rooms();
    static Vector2[] Rooms(){
        var all=new List<Vector2>{Vector2.zero};
        for(int ring=1;ring<=6;ring++)for(int i=0;i<12;i++)all.Add(new Vector2(Mathf.Cos(i*Mathf.PI/6),Mathf.Sin(i*Mathf.PI/6))*ring*.3f);
        return all.ToArray();
    }
    void Clear(UnitView v,float dt){
        var u=v.unit;
        if(Time.time>=v.roomAt){
            v.roomAt=Time.time+.1f;
            float half=(u.level==1?.85f:u.level==2?1.2f:1.5f)*Scale(u),side=(u.level==1?.5f:.64f)*Scale(u),best=float.MaxValue;
            var spot=Vector2.Lerp(v.prev,u.p,.5f);float floor=Duel.H(spot);
            Vector2 way=new(Mathf.Sin(v.yaw*Mathf.Deg2Rad),Mathf.Cos(v.yaw*Mathf.Deg2Rad)),across=new(way.y,-way.x);
            foreach(var shift in rooms){
                float cost=shift.magnitude*.35f+(shift-v.room).magnitude*.1f;
                if(cost>=best)continue;
                for(int i=-2;i<=2&&cost<best;i++)for(int k=-1;k<=1;k+=2)if(!Free(spot+shift+way*(half*.5f*i)+across*(side*k),floor,Mathf.Abs(i)*half*.5f+.3f))cost+=1;
                if(cost<best){best=cost;v.room=shift;}
            }
        }
        v.scatter=Vector2.Lerp(v.scatter,v.room,1-Mathf.Exp(-dt*7));
    }
    bool Free(Vector2 p,float floor,float reach){
        int x=(int)p.x,z=(int)p.y;
        if((uint)x>255||(uint)z>255||!World.Walkable(x,z))return false;
        if(d.buildings.Count>0&&d.buildings.ContainsKey(d.Anchor(x+256*z)))return false;
        // A ramp may rise with distance, a cliff jumps at once.
        return Mathf.Abs(Duel.H(p)-floor)<.25f+reach*.55f;
    }
    // Wheels, body roll and wagons all come from how the vehicle really moves over the ground.
    void Drive(UnitView v,float dt){
        float gain=dt>0?(v.speed-v.pace)/dt:0;
        v.pace=v.speed;
        v.accel=Mathf.Lerp(v.accel,Mathf.Clamp(gain,-22,22),1-Mathf.Exp(-dt*9));
        float go=Mathf.Clamp01(v.speed/3.5f);
        // Squats back when pulling away, dips when braking, rolls out of a corner.
        float pitch=-v.accel*.42f,roll=Mathf.Clamp(v.yawVel*.03f,-7,7)*go;
        v.rough+=v.speed*dt;
        float bump=(Mathf.PerlinNoise(v.rough*.9f,v.unit.id*.37f)-.5f)*go,sway=(Mathf.PerlinNoise(v.rough*.55f,3.1f+v.unit.id)-.5f)*go;
        v.rig.lean=Quaternion.Slerp(v.rig.lean,Quaternion.Euler(pitch+bump*2.4f,0,roll+sway*2.6f),1-Mathf.Exp(-dt*12));
        v.rig.offset=new Vector3(0,bump*.05f,0);
        v.rig.Roll(v.speed*dt/v.rig.size);
        // Each wagon follows the one ahead of it, like a trailer on a hitch.
        // Let the hitch settle after braking, even on a short turn from rest.
        float pull=1-Mathf.Exp(-Mathf.Max(v.speed/1.15f,3f)*dt);
        v.car1=Mathf.LerpAngle(v.car1,v.yaw,pull);v.car1=v.yaw+Mathf.Clamp(Mathf.DeltaAngle(v.yaw,v.car1),-62,62);
        v.car2=Mathf.LerpAngle(v.car2,v.car1,pull);v.car2=v.car1+Mathf.Clamp(Mathf.DeltaAngle(v.car1,v.car2),-62,62);
        v.rig.Tow(v.car1,v.car2);
    }
    void Lean(UnitView v,float dt){
        bool hovers=Hovers(v.model);
        v.hover+=dt;
        float roll=Mathf.Clamp(-v.yawVel*(hovers?.045f:.018f),-24,24)*Mathf.Clamp01(v.speed/3);
        float pitch=Mathf.Clamp(v.speed*(hovers?2.3f:.7f),0,hovers?15:6);
        v.rig.lean=Quaternion.Slerp(v.rig.lean,Quaternion.Euler(pitch,0,roll),1-Mathf.Exp(-dt*9));
        if(hovers)v.rig.offset=new Vector3(0,.1f+.05f*Mathf.Sin(v.hover*2.7f)+.018f*Mathf.Sin(v.hover*6.1f),0);
    }
    void Slew(UnitView v,float dt){
        var u=v.unit;
        float want,reach=Rules.Reach(u.level)+2.5f;
        if(v.aimHold>0)want=v.aim;
        else if(playing&&d.active&&d.hunter.hp>0&&Visible(d.hunter)&&(d.hunter.p-u.p).sqrMagnitude<reach*reach){
            Vector2 way=Smooth(d.hunter)-u.p;
            want=Mathf.Atan2(way.x,way.y)*Mathf.Rad2Deg;
        }
        // At rest the turret sweeps its sector slowly.
        else want=180+58*Mathf.Sin(Time.time*.33f+u.p.x*1.7f+u.p.y*.9f);
        v.yaw=Mathf.SmoothDampAngle(v.yaw,want,ref v.yawVel,v.aimHold>0?.035f:.22f,v.aimHold>0?2000:260,Mathf.Max(dt,.0001f));
        if(v.rig.HasYaw)v.rig.Aim(v.yaw);else v.at.rotation=Flat(v.yaw);
    }

    // Offsets in the title camera's frame: right, then away from the viewer.
    static Vector2 Vista(float right,float away){
        var q=Quaternion.Euler(0,VistaHeading,0)*new Vector3(right,0,away);
        return new(q.x,q.z);
    }
    // Title vista: the truck runs for it with miners aboard, the hunter closes in and the forge burns behind.
    void Stage(UnitView v,ref Vector3 place){
        bool hunter=v.unit==d.hunter,truck=v.unit.kind==Duel.Transport;
        float s=Time.unscaledTime;
        Vector2 at=hunter?Vista(1.45f,-5.1f):Vista(-2.1f+.7f*Mathf.Sin(s*.16f),-4.5f);
        place=Pos(d.home+at);
        v.yaw=VistaHeading+(hunter?232:truck?242:168);
        v.at.rotation=Flat(v.yaw);
        if(hunter)v.rig.size=1.12f;
        if(truck){
            float pace=.12f*Mathf.Cos(s*.16f);
            v.car1=v.yaw+14;v.car2=v.yaw+26;
            v.rig.Roll(-pace*Time.deltaTime);v.rig.Tow(v.car1,v.car2);
            v.rig.lean=Quaternion.Euler(-1.5f+.6f*Mathf.Sin(s*2.3f),0,.7f*Mathf.Sin(s*1.7f));
        }else if(!hunter){
            v.hover+=Time.deltaTime;
            v.rig.offset=new Vector3(0,.12f+.06f*Mathf.Sin(v.hover*1.9f),0);
        }
    }
}
