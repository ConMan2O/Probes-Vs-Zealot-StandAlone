using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

public partial class Hunt {
    readonly List<LineRenderer> strokes=new();
    int used,blueprint;
    GameObject preview;
    Material tracer;
    void ResetEffects(){
        heading=0;tilt=53;distance=10;
        cameraCenter=me.p;lockHeight=1.55f;lockOffset=Vector2.zero;
        if(!tracer){
            tracer=new Material(Resources.Load<Shader>("Tactical"));
        }
        OpenVfx();
    }
    LineRenderer Stroke(int count,float width,Color color){
        if(strokes.Count==used){
            var go=new GameObject("Tactical overlay");
            go.transform.SetParent(transform);
            var line=go.AddComponent<LineRenderer>();
            line.sharedMaterial=tracer;
            line.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            line.receiveShadows=false;
            strokes.Add(line);
        }
        var s=strokes[used++];
        s.enabled=true;s.loop=false;s.positionCount=count;
        s.widthMultiplier=width;s.startColor=s.endColor=color;
        return s;
    }
    void Ring(Vector2 p,float radius,Color color,float width=.044f){
        // Projected onto the ground, so it follows decks and ramps without floating.
        fx.Draw(Vfx.Mark.Ring,Pos(p),Lit(color),radius,width,0,0,null,radius>2?5:.7f);
    }
    /// <summary>A still, thin line that fits the model: a circle under heroes, a capsule under vehicles, the footprint of a building.</summary>
    void Outline(Duel.Unit u,Color tone,float bold=1){
        float line=.058f*bold*Mathf.Clamp(distance/16,.6f,1.25f);
        if(u.kind>=0){float half=Duel.Width(u.plan)*.5f+.05f;fx.Draw(Vfx.Mark.Select,Pos(u.p),Lit(tone),half,line,1,half,null,.7f);return;}
        float r=Around(u),wide=0;Vector2? way=null;
        if(u.kind==Duel.Transport&&views.TryGetValue(u,out var v)){
            float yaw=v.yaw*Mathf.Deg2Rad;way=new Vector2(Mathf.Sin(yaw),Mathf.Cos(yaw));
            wide=(u.level==1?.62f:.76f)*Scale(u);r=(u.level==1?.98f:u.level==2?1.5f:1.7f)*Scale(u);
        }
        fx.Draw(Vfx.Mark.Select,Pos(RenderPoint(u)),Lit(tone),r,line,0,wide,way);
    }
    // Overlay colours are chosen by eye; the projector works in linear light.
    static Color Lit(Color c){var l=c.linear*1.5f;l.a=c.a;return l;}
    void Trail(Vector2 a,Vector2 b,Color color,float width=.06f){
        var way=b-a;float n=way.magnitude;if(n<.05f)return;
        // Deep enough for every cliff and pit it crosses.
        float low=1e9f,high=-1e9f;int steps=Mathf.CeilToInt(n);
        for(int i=0;i<=steps;i++){float h=Duel.H(a+way*((float)i/steps));low=Mathf.Min(low,h);high=Mathf.Max(high,h);}
        var mid=(Pos(a)+Pos(b))*.5f;mid.y+=(low+high-Duel.H(a)-Duel.H(b))*.5f;
        fx.Draw(Vfx.Mark.Line,mid,Lit(color),n*.5f+width,width,0,.1f,way/n,(high-low)*.5f+.6f);
    }
    void Effects(){
        used=0;
        OpenVfx();
        fx.Begin(cam);
        if(preview)preview.SetActive(false);
        UpdateDrops();
        if(playing){
            if(!Scene)foreach(var picked in selection){
                var u=picked==d.runner&&d.ride!=null?d.ride:picked;
                if(u!=picked&&selection.Contains(u))continue;
                if(!models.TryGetValue(u,out var obj)||!obj.activeSelf)continue;
                Outline(u,new Color(.16f,.95f,.38f,.92f));
                if(u.kind==2&&selected==u)fx.Draw(Vfx.Mark.Reach,Pos(u.p),Lit(new Color(.95f,.74f,.16f,.8f)),Rules.Reach(u.level),.07f,0,0,null,5);
                if(Own(u)&&Duel.Rallies(u.kind))DrawRally(u);
                if(!Own(u)||(u!=me&&u.kind!=Duel.Transport&&u.kind!=Duel.Miner&&u.kind!=Duel.Constructor))continue;
                DrawRoute(u);
            }
            // The pointer lights up what a click would take. A clicked target blinks.
            if(under!=null&&under.hp>0&&!selection.Contains(under)){
                var tone=Enters(under)?amber:Own(under)?goTone:hitTone;tone.a=.5f;
                Outline(under,tone);
            }
            if(under==null&&mode==0&&!dragging&&!menuOpen&&Mouse.current!=null&&OverWorld(Mouse.current.position.ReadValue())&&OverShop(Mouse.current.position.ReadValue()))
                Ring(d.home,2.9f,new Color(1,.72f,.24f,.75f),.07f);
            DrawFields();
            float since=Time.unscaledTime-flashFrom;
            if(flashed!=null&&since<.6f&&flashed.hp>0&&since%.2f<.12f)
                Outline(flashed,flashTone,1.6f);
            DrawPlans();
            var mouse=Mouse.current;
            if(mode==71&&Blinking&&mouse!=null){
                int landing=d.ProbeLanding(Route.At(hover));
                Ring(me.p,Duel.CastRange[d.secondary],new Color(.28f,.78f,1,.52f),.035f);
                if(landing>=0)Ring(Route.At(landing),.55f,ice,.075f);
            }
            if(ScanAim(out var scanAt,out float reach)){
                // The exact area the scan will show: a clear rim and a mark in the middle.
                fx.Draw(Vfx.Mark.Reach,Pos(scanAt),Lit(new Color(1,.72f,.24f,.95f)),reach,.085f,0,0,null,5);
                Ring(scanAt,.5f,new Color(1,.78f,.34f,.9f),.05f);
            }
            if(mode==173&&mouse!=null){
                var caster=selected==me?d.ride:selected;
                if(caster!=null&&Own(caster)){
                    int cell=d.BlinkLanding(caster,Route.At(hover));
                    Ring(caster.p,Duel.BlinkRange,new Color(.28f,.78f,1,.52f),.035f);
                    if(cell>=0)Ring(d.Waypoint(caster,cell),.6f,ice,.085f);
                }
            }
            if((Duel.Planned(mode)||mode>=2&&mode<=4)&&mouse!=null&&OverWorld(mouse.position.ReadValue())){
                int id=Duel.PlanIndex(mode),size=Duel.Width(id);
                var plan=Duel.Plans[id];
                if(blueprint!=mode){
                    if(preview)Destroy(preview);
                    preview=HuntArt.Spawn(HuntArt.ModelFor(plan.kind,plan.tier,plan.model),Vector3.zero);
                    preview.transform.localScale=ModelScale(id);
                    blueprint=mode;
                }
                Vector2 p=Duel.Center(hover,size);
                preview.transform.position=Pos(p);preview.SetActive(true);
                bool ok=PlacementValid(id);
                HuntArt.Hologram(preview,ok);
                DrawSite(id,p,ok);
                if(Duel.Plans[Duel.PlanIndex(mode)].kind==2)fx.Draw(Vfx.Mark.Reach,Pos(p),Lit(new Color(1,.66f,0,.85f)),Rules.Reach(Duel.Plans[Duel.PlanIndex(mode)].tier),.07f,0,0,null,5);
            }
            foreach(var kv in models){
                var u=kv.Key;
                if(!kv.Value.activeSelf)continue;
                if(u.kind<0&&u.boost>0)Ring(RenderPoint(u),.89f,new Color(.5f,.37f,1),.07f);
            }
        }
        StepVfx();
        fx.End(Time.deltaTime);
        for(int i=used;i<strokes.Count;i++)strokes[i].enabled=false;
    }
}
