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
    // Overlay colours are chosen by eye; the projector works in linear light.
    static Color Lit(Color c){var l=c.linear*1.5f;l.a=c.a;return l;}
    void Trail(Vector2 a,Vector2 b,Color color,float width=.06f){
        var way=b-a;float n=way.magnitude;if(n<.05f)return;
        fx.Draw(Vfx.Mark.Line,(Pos(a)+Pos(b))*.5f,Lit(color),n*.5f+width,width,0,.1f,way/n,Mathf.Abs(Duel.H(a)-Duel.H(b))*.5f+.6f);
    }
    void Effects(){
        used=0;
        OpenVfx();
        fx.Begin(cam);
        if(preview)preview.SetActive(false);
        UpdateDrops();
        if(playing){
            DrawIndustry();
            if(!Scene)foreach(var picked in selection){
                var u=picked==d.runner&&d.ride!=null?d.ride:picked;
                if(u!=picked&&selection.Contains(u))continue;
                if(!models.TryGetValue(u,out var obj)||!obj.activeSelf)continue;
                fx.Draw(Vfx.Mark.Select,Pos(RenderPoint(u)),Lit(new Color(.11f,1,.33f)),Around(u),.075f);
                if(u.kind==2&&selected==u)fx.Draw(Vfx.Mark.Reach,Pos(u.p),Lit(new Color(.95f,.74f,.16f,.8f)),Rules.Reach(u.level),.07f,0,0,null,5);
                if(Own(u)&&Duel.Rallies(u.kind))DrawRally(u);
                if(!Own(u)||(u!=me&&u.kind!=Duel.Transport&&u.kind!=Duel.Miner&&u.kind!=Duel.Constructor))continue;
                DrawRoute(u);
            }
            // The pointer lights up what a click would take. A clicked target blinks.
            if(under!=null&&under.hp>0&&!selection.Contains(under)){
                var tone=Enters(under)?amber:Own(under)?goTone:hitTone;tone.a=.5f;
                Ring(RenderPoint(under),Around(under),tone,.05f);
            }
            if(rockHover>=0&&rockHover!=rockPicked&&!Scene)Ring(Duel.Rock(rockHover),1.18f,new Color(.35f,.85f,1,rockUnder>=0?.95f:.5f),rockUnder>=0?.07f:.05f);
            DrawFields();
            float since=Time.unscaledTime-flashFrom;
            if(flashed!=null&&since<.6f&&flashed.hp>0&&since%.2f<.12f)
                fx.Draw(Vfx.Mark.Ring,Pos(RenderPoint(flashed)),Lit(flashTone),Around(flashed)+.06f,.11f,0,0,null,1.2f);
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
                if(u.kind<0&&u.boost>0||u==me&&(!red?d.hidden:d.stealth>0))
                    Ring(RenderPoint(u),.89f,new Color(.5f,.37f,1),.085f);
            }
        }
        StepVfx();
        fx.End(Time.deltaTime);
        for(int i=used;i<strokes.Count;i++)strokes[i].enabled=false;
    }
}
