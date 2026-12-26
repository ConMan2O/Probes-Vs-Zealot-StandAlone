using System.Collections.Generic;
using UnityEngine;
using Mark=Vfx.Mark;

// Turns simulation events and unit states into effects. Reads the match, never writes to it.
public partial class Hunt {
    Vfx fx;
    Duel fxDuel;
    // Calm battlefield: no ambient motes, driving dust, tread marks or idle sparkle.
    static readonly bool calm=global::Stage.Calm;
    int fxCursor,fxStructures;
    float fxDrift,arrival=-1;
    sealed class Wheels{public Vector2 at,face=Vector2.up;public float way,dust,speed;public int stamp;}
    readonly Dictionary<Duel.Unit,Wheels> wheels=new();
    readonly Dictionary<Duel.Unit,Duel.Unit> aboard=new();
    readonly Vector4[] actors=new Vector4[8];
    static readonly Color plasma=new(.45f,2.4f,2.9f),amberHot=new(3.4f,1.75f,.45f),emberHot=new(4,1.15f,.28f),mintHot=new(.5f,2.7f,1.4f),violet=new(1.7f,.85f,3.6f),psi=new(.85f,1.5f,3.8f);
    static Color Dim(Color c,float k)=>new(c.r*k,c.g*k,c.b*k,c.a);
    static Color Fade(Color c,float a)=>new(c.r,c.g,c.b,a);
    bool Shows(Vector2 p,bool theirs)=>theirs==red||d.Seen(p,red);
    static Vector3 High(Vector2 p,float y)=>Pos(p)+Vector3.up*y;
    static float Span(Duel.Unit u)=>u.kind>=0?Duel.Width(u.plan):1;
    static float Pulse(float speed,float phase=0)=>.5f+.5f*Mathf.Sin(Time.time*speed+phase);

    void OpenVfx(){
        if(fx==null)fx=new Vfx(transform);
        if(fxDuel==d)return;
        fxDuel=d;fxCursor=0;fxStructures=-1;arrival=-1;
        fx.Clear();wheels.Clear();aboard.Clear();
    }
    readonly Dictionary<int,Duel.Unit> plots=new();

    void StepVfx(){
        float dt=Mathf.Min(.05f,Time.deltaTime);
        // The ground under a building is shaded. The hunter gets that only for buildings it sees or remembers.
        int key=d.structureVersion*4096+d.buildings.Count;var shown=d.buildings;
        if(red&&playing){
            plots.Clear();
            foreach(var b in d.buildings)if(Visible(b.Value)){plots[b.Key]=b.Value;key=unchecked(key*31+b.Key);}
            foreach(var g in ghosts.Values)if(plots.TryAdd(g.key,g.unit))key=unchecked(key*31+g.key);
            shown=plots;
        }
        if(fxStructures!=key){fxStructures=key;global::Stage.Occupy(shown,d.home);}
        while(d.Next(ref fxCursor,out var e))Happen(e);
        if(playing){
            Structures(dt);Movers(dt);Powered(dt);Field(dt);
        }
        Air(dt);Bend();Lanterns();
    }
    // A soft key light travels with every important unit, so it stands off the ground even in the shade of a cliff.
    readonly Light[] lanterns=new Light[10];
    void Lanterns(){
        int n=0;
        void Carry(Duel.Unit u,Color tint,float size){
            if(n>=lanterns.Length||!playing||u.hp<=0||!Visible(u))return;
            ref var l=ref lanterns[n];
            if(!l){
                l=new GameObject("Unit light").AddComponent<Light>();l.transform.SetParent(transform,false);
                l.type=LightType.Point;l.shadows=LightShadows.None;
            }
            // Between unit and camera, a little to the left: faces the player sees are the lit ones.
            var back=cam.transform.forward;back.y=0;back.Normalize();
            var here=Pos(Smooth(u));var lit=here+Vector3.up*(1.9f*size)-back*(1.5f*size)-cam.transform.right*(.8f*size);
            // Close behind a cliff the light would burn a white spot into its edge: then it hangs straight above.
            bool tight=Duel.H(new Vector2(lit.x,lit.z))>here.y+.8f;if(tight)lit=here+Vector3.up*(2.6f*size);
            l.transform.position=lit;
            l.color=tint;l.range=3.9f*size;l.intensity=(calm?3.2f:4.6f)*size*size*(tight?.6f:1);l.enabled=true;n++;
        }
        Carry(d.hunter,new Color(1,.86f,.74f),1.25f);
        if(d.ride==null)Carry(d.runner,new Color(.86f,.97f,1),.85f);
        foreach(var f in d.forces)Carry(f,new Color(.90f,.97f,1),f.kind==Duel.Transport?1.2f:.8f);
        for(;n<lanterns.Length;n++)if(lanterns[n])lanterns[n].enabled=false;
    }
    // Grass leans away from whoever walks through it.
    void Bend(){
        int n=0;
        void Push(Vector2 p,float r){if(n<8&&(p-cameraCenter).sqrMagnitude<900){actors[n++]=new Vector4(p.x,p.y,r,0);}}
        if(Visible(d.hunter))Push(Smooth(d.hunter),1.5f);
        if(Visible(d.runner))Push(Smooth(d.runner),1);
        foreach(var f in d.forces)if(Visible(f))Push(Smooth(f),1.2f);
        while(n<8)actors[n++]=Vector4.zero;
        Shader.SetGlobalVectorArray("_HuntActors",actors);
    }

    // ---- one-off events ----
    void Happen(in Duel.Event e){
        var u=e.unit;
        switch(e.type){
            case Fx.Shot:if(Shows(e.p,e.red)||d.Seen(e.to,red))Fired(e);break;
            case Fx.Hit:if(Shows(e.p,u==d.hunter))Struck(e);break;
            case Fx.Built:if(Shows(e.p,false))Placed(u);break;
            case Fx.Spawned:if(u!=null&&u.kind>=0&&Shows(e.p,false))Finished(u);break;
            case Fx.UpgradeStarted:if(Shows(e.p,false))Rise(High(e.p,.1f),Span(u)*.55f,14,plasma,2.2f);break;
            case Fx.UpgradeDone:if(u!=null&&Shows(e.p,false)){
                float w=Span(u);var p=Pos(u.p);
                fx.Leave(Mark.Wave,p,Dim(plasma,.45f),w*.45f,.45f,.12f,0,0,null,1,.4f,w*1.1f);fx.Flash(Vfx.Star,p+Vector3.up*w*.5f,plasma,w*.5f,w*1.5f,.4f);
                Rise(p,w*.6f,22,Color.Lerp(plasma,Color.white,.3f),3.4f);fx.Light(p+Vector3.up,new Color(.4f,.95f,1),20,4+w*2,.6f);
            }break;
            case Fx.Destroyed:if(Shows(e.p,false))Ruin(u);break;
            case Fx.Killed:if(u!=null&&Shows(e.p,u==d.hunter))Slain(u);break;
            case Fx.Salvaged:if(u!=null&&Shows(e.p,false)){
                float w=Span(u);var p=Pos(u.p);
                fx.Leave(Mark.Wave,p,Dim(mintHot,.45f),w*1.1f,.45f,.12f,0,0,null,1,.3f,-w*2);
                Rise(p,w*.6f,26,mintHot,4);fx.Light(p+Vector3.up,new Color(.4f,1,.7f),14,4+w,.5f);
                for(int i=0;i<4;i++)fx.Smoke(p+fx.Ball()*w*.3f,Vector3.up*.6f,new Color(.35f,.42f,.42f,.35f),w*.5f,w*1.1f,1.1f);
            }break;
            case Fx.Income:
                if(e.red){
                    // Feed: what the hunter tears off a victim streams into its blade arm.
                    if(!Visible(d.hunter))break;
                    Bone(d.hunter,"Chest",out var heart);var from=High(e.p,.7f);
                    int n=Mathf.Clamp(3+(int)Mathf.Log(Mathf.Max(1,e.value),4),3,12);
                    for(int i=0;i<n;i++){
                        float life=.28f+.22f*fx.R();var start=from+fx.Ball()*.45f;
                        fx.Mote(start,(heart-start)/life,i%3==0?amberHot:emberHot,.16f+.08f*fx.R(),life,0,Vfx.Core);
                    }
                    fx.Flash(Vfx.Glow,heart,Dim(emberHot,.35f),.6f,1.1f,.3f);
                }break;
            case Fx.PickedUp:if(Shows(e.p,e.red)){
                var p=High(e.p,.4f);fx.Shock(Pos(e.p),amberHot,1.6f,.4f);fx.Flash(Vfx.Star,p,amberHot,.5f,1.8f,.35f);Rise(Pos(e.p),.5f,16,amberHot,3);
            }break;
            case Fx.DropSpawned:if(Bright(e.p)){
                var p=Pos(e.p);fx.Beam(p+Vector3.up*9,p,amberHot,.35f,.6f);fx.Shock(p,amberHot,2,.5f);Dust(p,8,1.6f);
            }break;
            case Fx.Heal:if(u!=null&&Visible(u))Rise(Pos(Smooth(u)),.5f,5,mintHot,1.6f);break;
            case Fx.Repaired:if(u!=null&&Shows(e.p,false))Rise(High(u.p,.3f),Span(u)*.45f,3,mintHot,1.4f);break;
            case Fx.Purchased:if(Visible(d.hunter)){
                var p=Pos(Smooth(d.hunter));fx.Shock(p,amberHot,1.7f,.45f);Rise(p,.7f,18,amberHot,3.2f);fx.Light(p+Vector3.up,new Color(1,.7f,.3f),16,5,.5f);
            }break;
            case Fx.Hired:if(u!=null&&Shows(e.p,false)){
                float w=u.kind==Duel.Transport?1.5f:.8f;var p=Pos(e.p);
                fx.Shock(p,plasma,w*1.5f,.45f);fx.Beam(p+Vector3.up*3,p,plasma,w*.5f,.4f);Rise(p,w*.5f,12,plasma,2.6f);
            }break;
            case Fx.Ability:Cast(e);break;
            case Fx.Teleport:Leap(e);break;
            case Fx.Warning:Alarm(e);break;
        }
    }
    // Gas is being made here: one soft green blink above the building, with a wisp that drifts off. The only sign of income in the field.
    void Vapour(Vector3 at,Duel.Unit b,float dt,float size){
        const float every=3.6f;float t=Time.time/every-(b.p.x+b.p.y)*.021f;
        if(Mathf.Floor(t)==Mathf.Floor(t-dt/every))return;
        fx.Glare(Vfx.Glint,at,new Color(.5f,2.8f,1.3f),.34f*size,.85f*size,.5f,Vector3.up*1.1f);
        fx.Smoke(at,Vector3.up*.55f,new Color(.22f,.85f,.45f,.30f),.22f*size,.75f*size,1.3f);
        for(int i=0;i<2;i++)fx.Mote(at+fx.Ball()*.3f*size,Vector3.up*(.8f+.6f*fx.R()),new Color(.5f,2.6f,1.2f),.11f,.8f);
    }
    void Rise(Vector3 p,float radius,int n,Color c,float speed){
        n=Vfx.Some(n);
        for(int i=0;i<n;i++){
            float a=fx.R()*6.28f,r=radius*Mathf.Sqrt(fx.R());
            fx.Mote(p+new Vector3(Mathf.Cos(a)*r,fx.R()*.3f,Mathf.Sin(a)*r),Vector3.up*(speed*(.35f+.7f*fx.R())),c,.10f+.10f*fx.R(),.5f+.5f*fx.R(),1.2f);
        }
    }
    bool jetting;
    void Dust(Vector3 p,int n,float radius){
        n=Vfx.Some(n);if(calm)radius*=.7f;
        var tone=global::Stage.Now.soil;var c=new Color(.30f+tone.r*.25f,.29f+tone.g*.25f,.27f+tone.b*.25f,.34f);
        for(int i=0;i<n;i++){
            float a=(i+fx.R())/n*6.28f;var way=new Vector3(Mathf.Cos(a),.18f,Mathf.Sin(a));
            fx.Smoke(p+way*radius*.35f+Vector3.up*.12f,way*radius*1.5f,c,radius*.35f,radius*(.8f+.4f*fx.R()),.8f+.5f*fx.R());
        }
    }
    Vector3 Aimed(in Duel.Event e){
        var v=e.other;
        if(v==null)return High(e.to,.7f);
        if(v.kind>=0)return High(v.p,.35f+.35f*Mathf.Sqrt(Span(v)));
        return High(Smooth(v),Mathf.Max(.45f,ViewHeight(v)*.55f));
    }
    void Fired(in Duel.Event e){
        var u=e.unit;var to=Aimed(e);
        if(u==null)return;
        if(u==d.hunter){Slash(e,to);return;}
        Bone(u,"Muzzle",out var from);
        var way=(to-from).normalized;
        if(u.kind==Duel.Merc){
            var c=u.level>=3?amberHot:plasma;
            fx.Beam(from,to,c,.06f+.02f*u.level,.10f);fx.Flash(Vfx.Star,from,c,.25f,.6f,.08f);fx.Sparks(to,-way,.7f,4,c,3,.07f,.3f);return;
        }
        int tier=u.level;float t=tier/14f;
        if(tier<=4){
            // Light guns: a snapping tracer.
            var c=Color.Lerp(plasma,new Color(.9f,2.9f,2.2f),.3f);
            fx.Beam(from,to,c,.075f+.012f*tier,.10f);fx.Flash(Vfx.Star,from,Dim(c,1.2f),.35f,.8f,.08f);
            fx.Flash(Vfx.Core,to,c,.5f,.9f,.13f);fx.Sparks(to,-way,.8f,3+tier,Color.Lerp(c,Color.white,.4f),3.6f,.07f,.32f);
            fx.Light(from,new Color(.4f,.9f,1),5+tier,3.2f,.10f);
        }else if(tier<=10){
            var c=tier<=8?new Color(.5f,2.7f,3.5f):new Color(1.1f,1.9f,4.6f);float w=.13f+.02f*(tier-5);
            fx.Beam(from,to,c,w,.17f);fx.Beam(from,to,Dim(c,.45f),w*2.3f,.24f);
            fx.Flash(Vfx.Burst,from,c,.7f,1.5f,.11f);fx.Smoke(from,way*.8f+Vector3.up*.4f,new Color(.4f,.46f,.5f,.22f),.25f,.8f,.7f);
            fx.Flash(Vfx.Burst,to,c,.9f,2,.14f);fx.Flash(Vfx.Crackle,to,c,.8f,1.4f,.2f);fx.Sparks(to,-way,.9f,8+tier,Color.Lerp(c,Color.white,.4f),5,.09f,.42f);
            fx.Shock(Pos(e.to),Dim(c,.6f),1.5f,.25f);
            fx.Light(from,new Color(.45f,.85f,1),16,5,.14f);fx.Light(to,new Color(.45f,.85f,1),22,6,.18f);
        }else{
            // Fortress guns. 11-12 hammer once a second, 13-14 merge into a standing lance.
            bool lance=tier>=13;var c=tier>=13?new Color(2.2f,3.2f,5.4f):new Color(1.7f,1.6f,5);
            float w=lance?.26f+.10f*(tier-13):.34f+.05f*(tier-11),life=lance?.17f:.34f;
            fx.Beam(from,to,c,w,life);fx.Beam(from,to,Dim(c,.4f),w*2.6f,life*1.3f);
            var side=Vector3.Cross(way,Vector3.up)*w*.8f;
            fx.Beam(from+side,to,Dim(psi,.7f),w*.35f,life*.8f);fx.Beam(from-side,to,Dim(psi,.7f),w*.35f,life*.8f);
            fx.Flash(Vfx.Burst,from,c,1.2f,2.5f+t,.12f);fx.Flash(Vfx.Glow,from,Dim(c,.6f),1.8f,2.6f,.18f);
            fx.Flash(Vfx.Burst,to,Dim(c,1.2f),1.6f,3.6f,.15f);fx.Flash(Vfx.Crackle,to+fx.Ball()*.3f,c,1.4f,2.4f,.22f);
            fx.Sparks(to,-way*.5f+Vector3.up*.6f,1,lance?9:26,new Color(3.2f,3.4f,5),7.5f,.12f,.55f);
            fx.Shock(Pos(e.to),Dim(c,.8f),lance?2.2f:3.6f,.3f);
            if(!lance||fx.R()<.25f)fx.Leave(Mark.Scorch,Pos(e.to),new Color(.7f,1.1f,3,.6f),1.0f+.5f*t,9,0,2,0,null,.35f,4);
            if(!lance)for(int i=0;i<3;i++)fx.Smoke(from+fx.Ball()*.2f,way*(1+i)+Vector3.up*.5f,new Color(.42f,.44f,.52f,.3f),.5f,1.6f,1.1f);
            fx.Light(from,new Color(.6f,.75f,1),lance?26:46,8,.2f);fx.Light(to,new Color(.6f,.75f,1),lance?34:60,9,.25f);
        }
    }
    void Slash(in Duel.Event e,Vector3 to){
        int blade=Mathf.Max(0,d.rules.Tier(0));
        // The edge burns from ember through gold to white violet as the blade improves.
        var c=blade>=17?new Color(3.2f,1.7f,5.4f):blade>=9?new Color(4.6f,2.5f,.8f):emberHot;
        // A glow of one's own colours the cut as well.
        var flash=new Color(1,.55f,.25f);
        if(HeroTone is {} own){float hot=blade>=17?1.35f:blade>=9?1.15f:1;c=own.linear*4.4f*hot;c.a=1;flash=own;}
        Vector2 a=Smooth(d.hunter),w=e.to-a;float yaw=Mathf.Atan2(w.y,w.x);
        float size=2.5f+.05f*blade;var mid=High(a,1.0f)+new Vector3(w.x,0,w.y).normalized*.35f;
        bool flip=(e.serial&1)==0;
        fx.Flat(Vfx.Arc,mid,c,size*.9f,size*1.15f,.17f,yaw-1.35f+(flip?.5f:-.2f),0,flip?-5:5);
        fx.Flat(Vfx.Arc,mid+Vector3.up*.18f,Dim(c,.45f),size,size*1.3f,.26f,yaw-1.35f+(flip?.3f:0),.02f,flip?-4:4);
        var way=(to-mid).normalized;
        fx.Flash(Vfx.Burst,to,c,.5f,1.5f+.03f*blade,.12f,.03f);
        fx.Sparks(to,way*.4f+Vector3.up*.5f,.9f,8+blade/2,Color.Lerp(c,Color.white,.25f),5,.09f,.45f,.03f);
        fx.Light(to,flash,14+blade,4.5f,.18f);
        if(blade>=9)fx.Shock(Pos(e.to),Dim(c,.5f),1.6f,.25f);
    }
    void Struck(in Duel.Event e){
        var v=e.unit;if(v==null)return;
        if(v.kind>=0){
            float w=Span(v);var p=High(v.p,.35f+.4f*w);
            if(v.shield>0||v.sacred){fx.Flash(Vfx.Hex,p+fx.Ball()*.3f*w,psi,w*.5f,w*1.1f,.22f);fx.Flash(Vfx.Ring,p,Dim(psi,.6f),w*.6f,w*1.7f,.25f);}
            else{fx.Debris(p,1,2,.16f);fx.Smoke(p+fx.Ball()*w*.3f,Vector3.up*.5f,new Color(.3f,.29f,.28f,.3f),.35f,1,.8f);}
        }else if(v==d.hunter&&Visible(v)&&fx.R()<.5f){
            Bone(v,"Chest",out var p);fx.Sparks(p,Vector3.up*.4f,1,3,emberHot,2.6f,.07f,.35f);
        }else if(v==d.runner)fx.Sparks(High(v.p,.5f),Vector3.up*.5f,1,10,plasma,4,.09f,.5f);
    }
    void Placed(Duel.Unit u){
        if(u==null)return;
        float w=Span(u);var p=Pos(u.p);
        Dust(p,6+(int)w*3,w*.8f);
        if(u.kind==9){
            // Mine planting: the constructor unfolds into the building.
            fx.Leave(Mark.Wave,p,Dim(mintHot,.4f),w*.4f,.45f,.10f,0,0,null,1,.4f,w*1.1f);
            fx.Sparks(p,Vector3.up,.7f,8,mintHot,4,.07f,.7f);fx.Leave(Mark.Scorch,p,new Color(.3f,1.4f,.8f,.5f),w*.9f+.4f,40,0,1.6f,0,null,.35f,10);
            fx.Light(p+Vector3.up*.6f,new Color(.45f,1,.65f),18,5,.6f);
        }else fx.Leave(Mark.Cell,p,Fade(plasma,.7f),w*.5f,.6f,.05f,0,0,null,.5f,.5f);
    }
    void Finished(Duel.Unit u){
        float w=Span(u);var p=Pos(u.p);var c=u.kind==9?mintHot:plasma;
        // A finished building lights up itself; the ground round it only answers with one thin, short ring.
        fx.Leave(Mark.Wave,p,Dim(c,.45f),w*.45f,.45f,.12f,0,0,null,1,.4f,w*1.1f);fx.Flash(Vfx.Star,p+Vector3.up*w*.45f,c,w*.4f,w*1.3f,.35f);fx.Light(p+Vector3.up,Color.Lerp(c/c.maxColorComponent,Color.white,.2f),18,4+w*2,.5f);
        // The network answers: a pulse out to the edge of the new sight.
        if(u.kind==9)fx.Leave(Mark.Wave,p,Dim(mintHot,.22f),.5f,1.5f,.14f,0,0,null,5,1.2f,d.Vision(u)/1.5f);
    }
    void Ruin(Duel.Unit u){
        if(u==null)return;
        float w=Span(u);var p=High(u.p,.3f+.2f*w);
        fx.Explode(p,.85f+.55f*w,u.kind==0?plasma:amberHot,4+(int)(w*2.5f));
        // Secondary bursts while the frame collapses.
        for(int i=0;i<(int)w;i++){
            var q=p+new Vector3(fx.S()*w*.4f,fx.R()*.5f,fx.S()*w*.4f);float late=.18f+.17f*i;
            fx.Fire(q,Vector3.up*.8f,new Color(1.4f,1.2f,1),w*.3f,w*.75f,.7f,late);fx.Flash(Vfx.Burst,q,amberHot,w*.3f,w*.9f,.12f,late);fx.Sparks(q,Vector3.up,1,6,amberHot,4,.09f,.6f,late);
        }
        if(u.kind==0){
            fx.Flash(Vfx.Crackle,p,plasma,w,w*2,.5f,.05f);fx.Leave(Mark.Wave,Pos(u.p),plasma,.4f,.8f,.5f,0,0,null,2,.6f,w*2.6f);
            fx.Beam(Pos(u.p),Pos(u.p)+Vector3.up*11,plasma,w*.32f,.5f);
        }
        if(u.kind==9){
            // Losing a mine closes an eye: its sight circle snaps shut and the dark rolls in slowly.
            float r=d.Vision(u);var ground=Pos(u.p);
            var lost=red?amberHot:new Color(4,.55f,.35f);
            fx.Leave(Mark.Wave,ground,lost,r,.75f,.35f,0,0,null,5,.25f,-r/.75f);
            fx.Leave(Mark.Ring,ground,Fade(lost,.5f),r,2.6f,.05f,0,0,null,5,2.4f);
            fx.Flash(Vfx.Glow,p,Dim(lost,.8f),3,6,.45f);
            if(!red)global::Stage.Darken();
        }
    }
    void Slain(Duel.Unit u){
        var p=High(u.p,.6f);
        if(u==d.hunter){
            // The effects follow its fall: struck upright, first on its knees, then on its face. It stays in view all the time.
            var body=Skins.Suit(HeroModel(true));float knee=body=="Hunter_Harrow"?.6f:.75f,face=body switch{"Hunter_Harrow"=>1.35f,"Hunter_Anvil"=>1.8f,"Hunter_Oni"=>1.95f,_=>1.65f};
            var chest=High(u.p,1.7f);var ground=Pos(u.p);
            fx.Flash(Vfx.Burst,chest,emberHot,1.2f,3.4f,.16f);fx.Sparks(chest,Vector3.up*.5f,1,34,amberHot,7,.11f,.8f);fx.Debris(chest,7,4.5f,.32f);
            fx.Leave(Mark.Wave,ground,Dim(emberHot,.5f),.6f,.6f,.16f,0,0,null,1.2f,.5f,8);fx.Light(chest,new Color(1,.55f,.25f),70,9,.5f);
            for(int i=0;i<7;i++){
                float late=.18f+.15f*i;var q=chest+fx.Ball()*.6f+Vector3.down*(1.1f*late);
                fx.Flash(i%2==0?Vfx.Crackle:Vfx.Star,q,i%3==0?emberHot:amberHot,.35f,1,.14f,late);fx.Sparks(q,Vector3.up*.3f,1,7,amberHot,4.5f,.08f,.55f,late);
            }
            for(int i=0;i<8;i++)fx.Smoke(ground+new Vector3(fx.S(),.15f,fx.S()),new Vector3(fx.S()*1.6f,.4f,fx.S()*1.6f),new Color(.30f,.28f,.27f,.34f),.6f,2,1.2f,i<3?knee:face);
            fx.Flash(Vfx.Burst,ground+Vector3.up*.4f,emberHot,.9f,2.8f,.16f,face);fx.Sparks(ground+Vector3.up*.3f,Vector3.up*.8f,1,26,amberHot,6,.10f,.8f,face);
            // The husk burns out.
            for(int i=0;i<Vfx.Some(16);i++){
                float late=face+.2f+.34f*i;var q=ground+new Vector3(fx.S()*.7f,.35f,fx.S()*.7f);
                if(i<10)fx.Fire(q,Vector3.up*.6f,new Color(1.3f,1,.8f),.3f,.8f,.8f,late);
                fx.Smoke(q+Vector3.up*.3f,new Vector3(.3f,1.2f,.15f),new Color(.09f,.08f,.08f,.42f),.5f,1.9f,2.2f,late);
            }
        }else if(u==d.runner){
            fx.Explode(p,2.6f,plasma,10);fx.Beam(Pos(u.p),Pos(u.p)+Vector3.up*24,Dim(plasma,.45f),.5f,1.1f);
        }else if(u.kind==Duel.Transport){
            fx.Explode(p,2.3f+.35f*u.level,amberHot,18);
            for(int i=0;i<3;i++){
                var q=p+new Vector3(fx.S()*1.4f,.2f,fx.S()*1.4f);float late=.2f+.2f*i;
                fx.Fire(q,Vector3.up*1.2f,new Color(1.5f,1.3f,1),.8f,2.1f,.9f,late);fx.Flash(Vfx.Burst,q,amberHot,.7f,2.2f,.13f,late);fx.Sparks(q,Vector3.up,1.2f,12,amberHot,6,.1f,.8f,late);
            }
            // A burning wreck smokes for a while.
            for(int i=0;i<Vfx.Some(12);i++)fx.Smoke(p+fx.Ball()*.5f,new Vector3(.4f,1.6f,.2f),new Color(.09f,.085f,.085f,.55f),.8f,2.8f,2.6f,.4f+i*.33f);
            for(int i=0;i<7;i++)fx.Fire(Pos(u.p)+new Vector3(fx.S()*.8f,.2f,fx.S()*.8f),Vector3.up*.5f,new Color(1.2f,1,.9f),.5f,1.1f,.9f,.6f+i*.4f);
        }else fx.Explode(p,u.kind==Duel.Miner?.75f:1.1f,plasma,3);
    }
    void Cast(in Duel.Event e){
        var at=e.unit!=null?Smooth(e.unit):e.p;
        if(e.red){
            switch(e.id){
                case 70:case 204:
                    if(red||d.Seen(e.to,false)){
                        float r=e.id==70?d.rules.ScanRadius:d.Sweep2Radius;var p=Pos(e.to);
                        // One quiet ring opens to the full radius. The rim that stays marks what is seen.
                        fx.Leave(Mark.Wave,p,Dim(scanGold,.6f),.4f,.7f,.3f,0,0,null,6,.5f,r/.7f);fx.Flash(Vfx.Star,p+Vector3.up*.4f,Dim(scanGold,.7f),.6f,1.8f,.4f);
                    }break;
                case 72:case 203:
                    if(red||d.Seen(at,false)){
                        var p=Pos(at);for(int i=0;i<12;i++)fx.Smoke(p+new Vector3(fx.S()*.6f,fx.R()*1.6f,fx.S()*.6f),fx.Ball()*.7f,new Color(.13f,.10f,.17f,.5f),.6f,1.5f,.8f);
                        fx.Leave(Mark.Wave,p,violet,2,.4f,.25f,0,0,null,1,.2f,-4);fx.Sparks(p+Vector3.up,Vector3.up*.2f,1,14,violet,2.5f,.08f,.6f);
                    }break;
                case 0:
                    if(Visible(d.hunter)){fx.Shock(Pos(at),amberHot,2,.4f);Rise(Pos(at),.7f,16,amberHot,4);}break;
            }
            return;
        }
        if(!Shows(at,false)&&!(e.other!=null&&d.Seen(e.to,red)))return;
        // A cast is seen where it lands. The beam would point back at a caster out of sight.
        bool caster=Visible(d.runner);
        switch(e.id){
            case 128:{ // Void Prison
                var p=Pos(e.other!=null?Smooth(e.other):e.to);Bone(d.runner,"Core",out var hand);
                if(caster)fx.Beam(hand,p+Vector3.up,violet,.22f,.35f);fx.Leave(Mark.Wave,p,violet,3.4f,.35f,.4f,0,0,null,2,.15f,-9);
                fx.Beam(p+Vector3.up*9,p,violet,.8f,.5f);fx.Flash(Vfx.Burst,p+Vector3.up,violet,1.5f,3.5f,.3f);fx.Light(p+Vector3.up,new Color(.65f,.4f,1),40,7,.7f);
            }break;
            case 129:{ // Chrono Boost
                var t=e.other;var p=Pos(e.to);float w=t!=null?Span(t):1;Bone(d.runner,"Core",out var hand);
                if(caster)fx.Beam(hand,p+Vector3.up*.6f*w,amberHot,.14f,.4f);fx.Shock(p,amberHot,w*1.7f,.5f);fx.Flat(Vfx.Reticle,p+Vector3.up*.1f,amberHot,w*2.4f,w*1.4f,.7f,0,0,6);Rise(p,w*.6f,18,amberHot,3.4f);
            }break;
            case 134:{ // Force Field
                var p=Pos(e.to);Bone(d.runner,"Core",out var hand);
                if(caster)fx.Beam(hand,p+Vector3.up*.6f,psi,.16f,.35f);fx.Shock(p,psi,3,.4f);fx.Flash(Vfx.Hex,p+Vector3.up,psi,1,3.6f,.4f);fx.Light(p+Vector3.up,new Color(.4f,.65f,1),26,6,.5f);
            }break;
            case 135:{ // Psi Shield
                var p=Pos(e.other!=null&&e.other.kind<0?Smooth(e.other):e.to);Bone(d.runner,"Core",out var hand);
                if(caster)fx.Beam(hand,p+Vector3.up*.7f,psi,.14f,.35f);fx.Flash(Vfx.Hex,p+Vector3.up*.7f,psi,3,1.2f,.35f);fx.Shock(p,psi,2.4f,.4f);
            }break;
            case 130:{ // Cloak
                var p=Pos(at);fx.Leave(Mark.Wave,p,plasma,1.8f,.35f,.2f,0,0,null,1,.2f,-4);fx.Flash(Vfx.Ripple,p+Vector3.up*.5f,Dim(plasma,.5f),.5f,2,.4f);Rise(p,.5f,12,plasma,1.6f);
            }break;
            case 132:fx.Shock(Pos(at),plasma,2,.6f);if(Shows(e.to,false))fx.Shock(Pos(e.to),plasma,2,.6f);break;
            case 151:{ // Sacrifice
                var a=High(e.p,1.5f);var b=High(e.to,1);fx.Beam(a,b,new Color(2.4f,3,5),.5f,1.2f);fx.Explode(a,2.2f,psi,6);fx.Shock(Pos(e.to),psi,4,.8f);fx.Light(b,new Color(.5f,.7f,1),50,9,1.2f);
            }break;
            case 175:case 176:{ // boarding and leaving a vehicle
                var car=e.other!=null?Pos(Smooth(e.other)):Pos(e.p);bool board=e.id==175;
                fx.Leave(Mark.Wave,car,plasma,board?1.9f:.4f,.35f,.18f,0,0,null,1,.2f,board?-4.2f:4.2f);
                fx.Flash(Vfx.Star,car+Vector3.up*.8f,plasma,.4f,1.6f,.3f);
                for(int i=0;i<10;i++){
                    float a=i*.628f;var q=car+new Vector3(Mathf.Cos(a)*1.3f,.4f,Mathf.Sin(a)*1.3f);var core=car+Vector3.up*.8f;
                    if(board)fx.Mote(q,(core-q)/.35f,plasma,.14f,.35f);else fx.Mote(core,(q-core)/.35f,plasma,.14f,.35f);
                }
                if(!board)Dust(Pos(e.p),6,.7f);
            }break;
        }
    }
    void Leap(in Duel.Event e){
        bool mine=e.red==red;var car=e.unit!=null&&e.unit.kind==Duel.Transport;
        var c=e.red?emberHot:car?new Color(.7f,2.3f,4.2f):plasma;float w=car?1.7f:e.red?1.6f:1;
        bool gone=mine||d.Seen(e.p,red),here=mine||d.Seen(e.to,red);
        var a=Pos(e.p);var b=Pos(e.to);var way=e.to-e.p;var axis=way.sqrMagnitude>.01f?way.normalized:Vector2.right;
        if(gone){
            // Departure: space folds shut behind the traveller.
            fx.Leave(Mark.Wave,a,c,w*2,.32f,.3f,0,0,null,2,.12f,-w*6);
            fx.Flash(Vfx.Glow,a+Vector3.up*.7f,Dim(c,.8f),w*2.4f,.2f,.28f);fx.Flash(Vfx.Star,a+Vector3.up*.7f,c,w*2.6f,.3f,.24f);
            for(int i=0;i<(car?22:12);i++){var q=a+new Vector3(fx.S()*w,fx.R()*1.2f,fx.S()*w);fx.Mote(q,(a+Vector3.up*.7f-q)*3+new Vector3(axis.x,0,axis.y)*5,c,.15f,.32f);}
            if(car){Dust(a,8,1.4f);fx.Leave(Mark.Scorch,a,new Color(.4f,1.6f,3,.55f),1.5f,14,0,2.4f,0,null,.35f,5);}
            fx.Light(a+Vector3.up,c/c.maxColorComponent,9*w,6,.3f);
        }
        if(gone&&here&&way.sqrMagnitude<400){
            var from=a+Vector3.up*.7f;var to=b+Vector3.up*.7f;
            fx.Beam(from,to,c,.20f*w,.28f);fx.Beam(from,to,Dim(c,.35f),.7f*w,.42f);
        }
        if(here){
            // Arrival: a hard flash, an outward front and grit thrown forward.
            fx.Flash(Vfx.Burst,b+Vector3.up*.7f,Dim(c,1.3f),w*1.2f,w*3.6f,.2f,.05f);fx.Flash(Vfx.Glow,b+Vector3.up*.7f,Dim(c,.4f),w*2.4f,w*1.2f,.35f,.05f);
            fx.Shock(b,c,w*2.7f,.45f);fx.Leave(Mark.Ring,b,Fade(c,.7f),w*.9f,.9f,.06f,0,0,null,1,.8f,.5f);
            fx.Sparks(b+Vector3.up*.3f,new Vector3(axis.x,.5f,axis.y),.8f,car?26:12,Color.Lerp(c,Color.white,.3f),5.5f,.10f,.55f,.05f);
            Dust(b,car?12:6,w);
            if(car){fx.Flash(Vfx.Crackle,b+Vector3.up*.8f,c,2.4f,3.2f,.35f,.06f);fx.Leave(Mark.Scorch,b,new Color(.4f,1.6f,3,.6f),1.7f,16,0,2.6f,0,null,.35f,5);}
            fx.Light(b+Vector3.up,c/c.maxColorComponent,15*w,7,.4f);
            if(mine)Shake(car?.3f:.12f,b);
        }
        if(e.unit!=null&&wheels.TryGetValue(e.unit,out var track)){track.at=e.to;track.way=0;}
    }
    void Alarm(in Duel.Event e){
        switch(e.id){
            case 0:{ // The hunter lands.
                arrival=Time.time;
                if(!red&&!d.Seen(d.hunter.p,false)&&!Visible(d.hunter))break;
                var p=Pos(d.hunter.p);
                fx.Beam(p+Vector3.up*30,p,new Color(1.7f,.34f,.08f),.55f,.6f);
                fx.Explode(p+Vector3.up*.4f,1.3f,emberHot,6);
                fx.Shock(p,Dim(emberHot,.5f),3.4f,.5f);
                fx.Leave(Mark.Scorch,p,new Color(4,1,.15f,1),3.2f,45,0,3,0,null,.4f,12);
                Dust(p,20,3);for(int i=0;i<16;i++)fx.Spark(p+Vector3.up*.3f,new Vector3(fx.S()*4,3+5*fx.R(),fx.S()*4),emberHot,.11f,1.2f,7,.5f);
                fx.Light(p+Vector3.up*2,new Color(1,.36f,.14f),46,12,1.3f);Shake(.5f,p);
            }break;
            case 2:{foreach(var g in Duel.GoldBases){var p=Pos(g.center);if(d.Seen(g.center,red))fx.Shock(p,amberHot,9,1);}}break;
            case 6:if(d.hunter.hp>0)fx.Leave(Mark.Wave,Pos(d.hunter.p),violet,9,2,.5f,0,0,null,5,.4f,-4.3f);break;
        }
    }

    // ---- continuous states ----
    void Structures(float dt){
        foreach(var b in d.buildings.Values){
            if((b.p-cameraCenter).sqrMagnitude>1100||!Visible(b))continue;
            float w=Span(b),h=ViewHeight(b);var p=Pos(b.p);
            if(b.build>0){
                // Assembly: a scan plane climbs with progress and welders work along it.
                float k=1-b.build/Mathf.Max(.01f,b.buildTime);var c=b.kind==9?mintHot:plasma;
                // The bar above it shows how far it is. On the ground only its plot is marked, dim and still.
                fx.Draw(Mark.Cell,p,Fade(c,.34f),w*.5f+.03f,.045f,0,0,null,.4f);
                float y=.1f+h*k;
                if(fx.R()<dt*(9+w*4)){
                    var q=p+new Vector3(fx.S()*w*.45f,y,fx.S()*w*.45f);
                    fx.Flash(Vfx.Star,q,Color.Lerp(c,Color.white,.4f),.25f,.7f,.1f);fx.Sparks(q,Vector3.up*.2f,1,4,amberHot,2.4f,.06f,.4f);
                }
                if(fx.R()<dt*14){float s=w*.5f;var q=p+(fx.R()<.5f?new Vector3(fx.R()<.5f?-s:s,y,fx.S()*s):new Vector3(fx.S()*s,y,fx.R()<.5f?-s:s));fx.Mote(q,Vector3.up*.8f,c,.10f,.5f);}
                continue;
            }
            int hurt=Damage(b);
            if(hurt>0&&fx.R()<dt*(hurt==2?7:3)*Mathf.Sqrt(w)){
                var q=p+new Vector3(fx.S()*w*.3f,h*(.4f+.4f*fx.R()),fx.S()*w*.3f);
                fx.Smoke(q,new Vector3(.3f,1.2f,.1f),new Color(.12f,.115f,.115f,hurt==2?.5f:.32f),.35f,1.2f+.3f*w,1.7f);
                if(hurt==2){fx.Fire(q,Vector3.up*.6f,new Color(1.1f,.95f,.8f),.3f,.65f+.12f*w,.7f);if(fx.R()<.25f)fx.Sparks(q,Vector3.up*.5f,1,5,amberHot,3,.07f,.5f);}
            }
            if(b.upgrade>0){
                fx.Draw(Mark.Cell,p,Fade(plasma,.34f),w*.5f+.03f,.045f,0,0,null,.4f);
                if(fx.R()<dt*8)Rise(p,w*.55f,1,plasma,2);
            }
            if(b.boost>0){
                fx.Draw(Mark.Select,p,Fade(amberHot,.6f),w*.72f+.2f,.07f);
                if(fx.R()<dt*12)Rise(p,w*.55f,1,amberHot,3.4f);
            }
            if(b.kind==0){
                // Plasma heart, stronger with every tier.
                Bone(b,"Core",out var core);float s=(0.55f+.09f*b.level)*Mathf.Sqrt(w),beat=.85f+.15f*Pulse(.8f,b.id);
                var c=new Color(.5f,2.6f,1.1f);
                fx.Glowing(Vfx.Glow,core,Fade(Dim(c,.07f),beat),s);
                if(b.upgrade<=0)Vapour(p+Vector3.up*(h+.25f),b,dt,1.5f);
                if(!calm&&b.upgrade>0&&fx.R()<dt*2)fx.Flash(Vfx.Crackle,core+fx.Ball()*.15f*w,c,s*.8f,s*1.5f,.16f);
            }else if(b.kind==9){
                Vapour(p+Vector3.up*(h+.15f),b,dt,1);
            }
            if(b.sacred&&d.time-b.lastHurt<99999)fx.Shield(p+Vector3.up*.3f,new Vector3(w*1.7f,h*2.3f,w*1.7f),psi,.55f,Mathf.Clamp01(1-(d.time-b.lastHurt)*3));
            if(d.Warded(b))fx.Shield(p+Vector3.up*.3f,new Vector3(w*1.75f,h*2.4f,w*1.75f),psi,1,Mathf.Clamp01(1-(d.time-b.lastHurt)*3));
        }
        // Mending: a welding beam from the runner to its patient.
        var sick=d.mending;
        if(sick!=null&&d.runner.action==6&&Visible(d.runner)&&d.runner.path.Count==0){
            Bone(d.runner,"Muzzle",out var a);float w=Span(sick);float t=Time.time*2.1f;
            var b=Pos(sick.kind<0?Smooth(sick):sick.p)+new Vector3(Mathf.Sin(t)*w*.35f,.3f+.3f*w+.2f*Mathf.Sin(t*1.7f),Mathf.Cos(t*1.3f)*w*.35f);
            fx.Beam(a,b,mintHot,.09f);fx.Glowing(Vfx.Star,b,mintHot,.5f+.3f*Pulse(31),t);
            if(fx.R()<dt*16)fx.Sparks(b,Vector3.up*.4f,1,2,mintHot,2.6f,.06f,.4f);
        }
    }
    void Movers(float dt){
        foreach(var v in d.forces){
            if(!wheels.TryGetValue(v,out var k))wheels[v]=k=new Wheels{at=v.p};
            Vector2 now=Smooth(v),step=now-k.at;k.at=now;
            if(!Visible(v))continue;
            float gone=step.magnitude;if(gone>2)gone=0;
            k.speed=Mathf.Lerp(k.speed,gone/Mathf.Max(.0001f,dt),1-Mathf.Exp(-dt*10));
            if(gone>.002f)k.face=Vector2.Lerp(k.face,step/gone,1-Mathf.Exp(-dt*12)).normalized;
            var p=Pos(now);var f=new Vector3(k.face.x,0,k.face.y);
            if(v.kind!=Duel.Transport){if(!calm&&k.speed>1&&fx.R()<dt*4)fx.Smoke(p-f*.3f+Vector3.up*.1f,-f*.4f+Vector3.up*.25f,Grit(.2f),.25f,.8f,.8f);continue;}
            float size=.9f+.12f*v.level;var rear=p-f*(.8f*size);var side=new Vector3(-f.z,0,f.x);
            if(!calm&&k.speed>.6f){
                k.way+=gone;k.dust-=dt*k.speed;
                if(k.way>.5f){fx.Leave(Mark.Tread,p-f*.2f,new Color(0,0,0,.42f),.30f,11,.17f,.40f*size,.7f*size,k.face,.3f,6);k.way=0;}
                if(k.dust<0){
                    k.dust=.55f;
                    for(int s=-1;s<=1;s+=2)fx.Smoke(rear+side*(s*.4f*size)+Vector3.up*.12f,-f*(.5f+.2f*k.speed)+side*(s*.35f)+Vector3.up*.45f,Grit(.36f),.35f,1.25f+.5f*fx.R(),1.0f+.5f*fx.R());
                    if(fx.R()<.35f)fx.Sparks(rear+Vector3.up*.1f,-f+Vector3.up*.4f,.5f,2,Dim(amberHot,.5f),2.5f,.05f,.35f);
                }
            }
            // Lamps throw a pool ahead, engines glow behind.
            if(!calm)fx.Draw(Mark.Lamp,p+f*2.6f*size,new Color(1.15f,1.0f,.72f,.20f),2.2f*size,0,0,1.5f*size,k.face,1);
            for(int s=-1;s<=1;s+=2){
                fx.Glowing(Vfx.Core,p+f*.82f*size+side*(s*.30f*size)+Vector3.up*.42f,new Color(3.2f,2.8f,2,.8f),.34f);
                fx.Glowing(Vfx.Glow,rear+side*(s*.28f*size)+Vector3.up*.4f,new Color(2.4f,.5f,.15f,.35f+.1f*Mathf.Min(4,k.speed)),.30f);
            }
            if(v.hp<Duel.MaxLife(v)*.4f&&fx.R()<dt*8)fx.Smoke(p+Vector3.up*.8f,new Vector3(.2f,1.3f,.1f),new Color(.1f,.095f,.095f,.45f),.4f,1.5f,1.5f);
            if(d.Warded(v))fx.Shield(p+Vector3.up*.4f,Vector3.one*2.9f,psi,1);
            // Blink ready: a faint cyan ring turns under the owner's vehicle.
            if(!red&&v.skill<=0&&v==d.ride)fx.Draw(Mark.Disc,p,new Color(.10f,.45f,.6f,.35f+.15f*Pulse(2.2f)),1.9f*size);
        }
        foreach(var w in d.workers){
            aboard.TryGetValue(w,out var before);
            if(before!=w.carrier){
                aboard[w]=w.carrier;
                var bus=w.carrier??before;
                if(w.carrier==null&&w.screenUntil>d.time){
                    // Thrown from a wreck.
                    var a=High(before.p,.9f);var b=Pos(w.p);float out1=fx.R()*6.28f;var way=new Vector3(Mathf.Cos(out1),1.5f,Mathf.Sin(out1));
                    if(Shows(w.p,false)){for(int i=0;i<6;i++)fx.Spark(a,way*(3+.5f*i)+fx.Ball()*.4f,plasma,.13f,.6f,9,.4f);fx.Smoke(a,way*2,new Color(.2f,.2f,.2f,.5f),.4f,1.2f,1);fx.Shock(b,plasma,1,.35f);}
                }else if(Visible(bus)||Visible(w)){
                    var p=High(Smooth(bus),.8f);fx.Flash(Vfx.Glint,p,plasma,.4f,1.1f,.3f);fx.Shock(Pos(Smooth(bus)),Dim(plasma,.6f),1.5f,.3f);
                    if(w.carrier==null)Dust(Pos(w.p),4,.5f);
                }
            }
            if(!Visible(w))continue;
            Vector2 at=Smooth(w);var foot=Pos(at);
            if(Duel.Jets(w)){
                if(w.leap!=jetting){
                    jetting=w.leap;Dust(Pos(w.leap?w.leapFrom:w.p),10,1.1f);
                    if(w.leap){fx.Shock(Pos(w.leapFrom),new Color(3,1.3f,.4f),1.4f,.3f);fx.Light(Pos(w.leapFrom)+Vector3.up,new Color(1,.6f,.25f),2.2f,5,.4f);}
                    Sound.World(w.leap?"blink_2":"hunter_land",w.p,w.leap?.35f:.3f);
                }
                if(w.leap&&w.path.Count>0){
                    // Two flames under the pack push it up the cliff.
                    foot.y=JetHeight(w,at);Vector2 way=(Route.At(w.path.Peek()&65535)-w.leapFrom).normalized;
                    var side=new Vector3(way.y,0,-way.x);
                    for(int s=-1;s<=1;s+=2){
                        var jet=foot+side*(s*.34f)-new Vector3(way.x,0,way.y)*.42f+Vector3.up*.55f;
                        fx.Beam(jet,jet+Vector3.down*(.75f+.2f*Pulse(37,s)),new Color(4,1.7f,.45f),.13f);
                        fx.Glowing(Vfx.Glow,jet,new Color(3,1.2f,.3f,.7f),.6f);
                        if(fx.R()<dt*40)fx.Spark(jet,Vector3.down*3+fx.Ball()*.7f,new Color(4,1.6f,.4f),.09f,.35f,3,.6f);
                        if(fx.R()<dt*16)fx.Smoke(jet+Vector3.down*.6f,Vector3.down*.8f+fx.Ball()*.3f,new Color(.3f,.29f,.28f,.22f),.25f,.8f,.7f);
                    }
                }
            }
            if(w.screenUntil>d.time){
                // Four seconds as a living shield: a shrinking arc shows how long.
                float k=(w.screenUntil-d.time)/4;var c=Color.Lerp(new Color(4,.7f,.3f),amberHot,k);
                fx.Draw(Mark.Progress,foot,c,.72f,.12f,k);fx.Draw(Mark.Disc,foot,Fade(Dim(c,.3f),.6f+.4f*Pulse(14)),1.0f);
                fx.Glowing(Vfx.Reticle,foot+Vector3.up*1.35f,Fade(c,.8f),.55f,Time.time*2);
            }
            if(!d.Digging(w))continue;
            var ore=Vein(d.RockOf(w));if(ore.x<0)continue;
            Bone(w,"Muzzle",out var tip);
            var face=new Vector3(ore.x+.5f*Mathf.Sin(w.id*2.4f),foot.y+.35f+.12f*Mathf.Sin(Time.time*5+w.id),ore.z);
            bool gold=ore.y>.5f;var beam=gold?amberHot:new Color(.4f,1.6f,3.6f);
            fx.Beam(tip,face,Fade(beam,.7f+.3f*Pulse(23,w.id)),.055f+.006f*w.level);fx.Glowing(Vfx.Star,face,beam,.45f+.2f*Pulse(29,w.id),Time.time*3);
            if(fx.R()<dt*7)fx.Sparks(face,(tip-face).normalized*.4f+Vector3.up*.5f,.8f,2,beam,2.4f,.07f,.5f);
        }
    }
    Color Grit(float a){var t=global::Stage.Now.soil;return new Color(.24f+t.r*.24f,.23f+t.g*.23f,.22f+t.b*.22f,a);}
    /// <summary>A mineral field by its key cell. y is 1 on a rich one, x -1 without a field.</summary>
    Vector3 Vein(int rock){
        if(rock>=0)foreach(var m in World.Minerals)if((int)m.x+256*(int)m.z==rock)return new(m.x,d.RichField(m)?1:0,m.z);
        return new(-1,0,0);
    }
    void Powered(float dt){
        var h=d.hunter;var r=d.runner;
        if(d.scanTime>0&&(red||d.Seen(d.sweep,false)))Sweep(d.sweep,d.rules.ScanRadius,d.scanTime,dt);
        if(d.scan2Time>0&&(red||d.Seen(d.sweep2,false)))Sweep(d.sweep2,d.Sweep2Radius,d.scan2Time,dt);
        if(d.fieldTime>0&&Shows(d.fieldAt,false)){
            var p=Pos(d.fieldAt);float k=Mathf.Clamp01(d.fieldTime*2);
            fx.Shield(p,new Vector3(4.3f,4.2f,4.3f)*(.9f+.1f*k),psi,.7f*k);fx.Draw(Mark.Cell,p,Fade(psi,.6f*k),1.5f,.08f);
        }
        if(Visible(h)&&h.hp>0){
            Vector2 at=Smooth(h);var p=Pos(at);
            if(d.prison>0){
                // Void Prison: violet cage, orbiting shards and a countdown arc.
                fx.Shield(p+Vector3.up,new Vector3(2.9f,3.5f,2.9f),violet,1.25f);fx.Draw(Mark.Progress,p,violet,1.7f,.12f,d.prison/Duel.Span[0]);
                for(int i=0;i<5;i++){float a=Time.time*2.6f+i*1.257f;fx.Glowing(Vfx.Glint,p+new Vector3(Mathf.Cos(a)*1.45f,.6f+.9f*Pulse(2,i),Mathf.Sin(a)*1.45f),violet,.55f,a);}
                if(fx.R()<dt*7)fx.Flash(Vfx.Crackle,p+Vector3.up+fx.Ball()*.7f,violet,.8f,1.4f,.16f);
            }
            if(!wheels.TryGetValue(h,out var k))wheels[h]=k=new Wheels{at=at};
            Vector2 step=at-k.at;k.at=at;float gone=step.magnitude;if(gone>2)gone=0;k.way+=gone;
            if(k.way>.85f){
                k.way=0;if(!calm&&!(d.stealth>0))fx.Smoke(p+Vector3.up*.08f,Vector3.up*.3f,Grit(.22f),.3f,.9f,.7f);
                if(d.dash>0||d.stealth>0&&red)fx.Flash(Vfx.Streak,p+Vector3.up*.9f,Dim(d.dash>0?amberHot:violet,.7f),1,.5f,.35f);
            }
            if(d.dash>0&&fx.R()<dt*20)fx.Mote(p+new Vector3(fx.S()*.5f,fx.R()*1.6f,fx.S()*.5f),Vector3.up*.4f,amberHot,.15f,.5f);
            if(d.doom>0){float q=1-d.doom/2;fx.Beam(p+Vector3.up*30,p,Fade(violet,q),.3f+1.8f*q);fx.Draw(Mark.Scan,p,Fade(violet,q),3.2f,.1f);}
        }
        if(Visible(r)&&r.hp>0&&d.ride==null){
            Vector2 at=Smooth(r);var p=Pos(at);
            if(!wheels.TryGetValue(r,out var k))wheels[r]=k=new Wheels{at=at};
            Vector2 step=at-k.at;k.at=at;float gone=step.magnitude;if(gone>2)gone=0;k.way+=gone;
            bool quick=d.secondary==3||d.time<Rules.BurstTime;
            if(k.way>.55f){
                k.way=0;if(!calm)fx.Smoke(p+Vector3.up*.06f,Vector3.up*.2f,Grit(.14f),.25f,.75f,.6f);
                if(quick)fx.Flash(Vfx.Glow,p+Vector3.up*.4f,Dim(plasma,.35f),.8f,.25f,.4f);
            }
            if(d.Warded(r))fx.Shield(p+Vector3.up*.45f,Vector3.one*2.1f,psi,1);
            if(d.channel>0){
                float q=1-d.channel/Duel.Span[4];
                void Gate(Vector2 where){var g=Pos(where);fx.Beam(g,g+Vector3.up*(2+5*q),Fade(plasma,.3f+.7f*q),.25f+.4f*q);fx.Draw(Mark.Progress,g,plasma,1.2f,.1f,q);if(fx.R()<dt*22)Rise(g,.9f,1,plasma,4);}
                Gate(at);if(d.beacon!=null&&Shows(d.beacon.p,false))Gate(d.beacon.p);
            }
        }
    }
    static readonly Color scanGold=new(1.9f,1.25f,.48f,1);
    void Sweep(Vector2 at,float radius,float left,float dt){
        var p=Pos(at);float k=Mathf.Clamp01(left);
        fx.Draw(Mark.Scan,p,Fade(scanGold,.8f*k),radius,.075f,1,0,null,5);
        if(fx.R()<dt*4){float a=fx.R()*6.28f,r=radius*Mathf.Sqrt(fx.R());fx.Mote(High(at+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*r,.2f),Vector3.up*.8f,Dim(scanGold,.8f),.08f,1);}
    }
    void Field(float dt){
        for(int i=0;i<d.drops.Count;i++){
            var o=d.drops[i];if(!Bright(o.p))continue;
            var p=Pos(o.p);float k=Mathf.Clamp01(o.until-d.time)*(o.until-d.time<10?.5f+.5f*Pulse(9):1);
            fx.Beam(p+Vector3.up*3.6f,p,Fade(amberHot,.32f*k),.26f);fx.Glowing(Vfx.Glow,p+Vector3.up*.5f,Fade(Dim(amberHot,.3f),k),1.9f);
            fx.Draw(Mark.Disc,p,Fade(Dim(amberHot,.3f),k),1.4f);
            if(!calm&&fx.R()<dt*5)Rise(p,.5f,1,amberHot,1.6f);
        }
        if(arena!=3)return;
        bool shut=d.time<Duel.GoldOpens;
        if(calm&&!shut)return; // once open, the gold speaks for itself
        foreach(var g in Duel.GoldBases){
            if((g.center-cameraCenter).sqrMagnitude>2200)continue;
            if(calm){
                // Angled like the cliffs, so the line stays on the plateau.
                const float cut=3.2f;var from=new Vector2(g.xMin+cut,g.yMin);
                for(int i=1;i<=8;i++){
                    var to=(i&7) switch{
                        0=>new Vector2(g.xMin+cut,g.yMin),1=>new Vector2(g.xMax-cut,g.yMin),2=>new Vector2(g.xMax,g.yMin+cut),3=>new Vector2(g.xMax,g.yMax-cut),
                        4=>new Vector2(g.xMax-cut,g.yMax),5=>new Vector2(g.xMin+cut,g.yMax),6=>new Vector2(g.xMin,g.yMax-cut),_=>new Vector2(g.xMin,g.yMin+cut)};
                    var way=to-from;float n=way.magnitude;
                    fx.Draw(Mark.Line,Pos((from+to)*.5f),new Color(2.2f,.75f,.2f,.6f),n*.5f,.05f,0,.1f,way/n,4);from=to;
                }
                continue;
            }
            fx.Draw(Mark.Zone,Pos(g.center),shut?new Color(2.2f,.75f,.2f,.35f):new Color(2.4f,1.7f,.6f,.16f),g.width*.5f,.07f,shut?1:0,g.height*.5f,Vector2.right,4);
        }
    }
    // Loose particles in the air: pollen, sand, embers, snow or spores depending on the arena.
    void Air(float dt){
        if(!playing||calm)return; // the title has a stage of its own
        fxDrift+=dt*(playing?26:14);
        var look=global::Stage.Now;int theme=global::Stage.Theme;
        Vector2 mid=playing?cameraCenter:d.home;float reach=playing?distance*1.7f:11;
        while(fxDrift>1){
            fxDrift--;
            Vector2 at=mid+new Vector2(fx.S()*reach*1.5f,fx.S()*reach);
            if(!World.Inside((int)at.x,(int)at.y)||playing&&pixels[Route.Cell(at)].r<200)continue;
            var p=High(at,.2f+3.4f*fx.R());
            switch(theme){
                case 1:fx.Mote(p,new Vector3(1.6f+fx.R(),.05f,.5f),new Color(1.1f,.72f,.40f,.40f),.05f,2.6f);break;
                case 2:if(fx.R()<.6f)fx.Mote(p,new Vector3(.3f*fx.S(),.6f+.6f*fx.R(),.3f*fx.S()),new Color(3,.8f,.16f,.75f),.055f,2.4f);break;
                case 3:fx.Mote(p+Vector3.up*2,new Vector3(.5f+.4f*fx.S(),-.75f,.2f*fx.S()),new Color(.85f,.95f,1.1f,.55f),.06f,3.4f,0,Vfx.Glow);break;
                case 4:fx.Mote(p,new Vector3(.2f*fx.S(),.22f,.2f*fx.S()),fx.R()<.5f?new Color(1.2f,.55f,2.4f,.7f):new Color(.3f,1.9f,1.5f,.7f),.075f,3.6f);break;
                default:fx.Mote(p,new Vector3(.35f+.2f*fx.S(),.08f*fx.S(),.2f*fx.S()),new Color(1.0f,.95f,.62f,.42f),.05f,3.6f);break;
            }
            // Vents breathe where the deck is grated.
            if(fx.R()<.10f&&global::Stage.Kind((int)at.x,(int)at.y)==2)
                for(int i=0;i<3;i++)fx.Smoke(High(at,.05f),new Vector3(.25f,.9f,.1f),new Color(.55f,.6f,.62f,.13f),.4f,1.6f,2,i*.18f);
        }
    }
}
