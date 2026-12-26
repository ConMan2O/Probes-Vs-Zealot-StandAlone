using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

// Under Victory or Defeat: experience fills, rank points move, and new rewards slide in. Any key jumps to the end.
public partial class Hunt {
    readonly List<Action> gainEnds=new();
    bool gainRuns;float gainSince;
    /// <summary>Adds the strip to the end screen. Returns the height it takes.</summary>
    float GainStrip(VisualElement box,float y,float wide){
        gainEnds.Clear();gainRuns=false;promoted=null;
        if(gain==null)return 0;
        if(!gain.counted){
            Ink.Say(box,gain.note,0,y,wide,17,Ink.dim,TextAnchor.MiddleCenter,28).Enter(.7f,0,10);return 44;
        }
        const float w=940,half=458,h=104;float x=(wide-w)/2;var g=gain;bool still=gainShown;gainShown=true;
        gainSince=Time.unscaledTime;gainRuns=!still;
        VisualElement Half(float at,Color tone){
            var p=new VisualElement().Ghost().At(box,at,y,half,h);p.Enter(still?0:.62f,0,12);
            var bed=Ink.Part("m_fill",28).Pin(p,-2,-2,-2,-2);bed.style.unityBackgroundImageTintColor=Ink.deep.Fade(.90f);
            var edge=Ink.Part("m_edge",28).Pin(p,-2,-2,-2,-2);edge.style.unityBackgroundImageTintColor=new Color(.55f,.72f,.80f,.18f);return p;
        }
        // ---- experience
        var a=Half(x,xpTone);
        int from=Ladder.Level(g.from,out int fromInto),to=Ladder.Level(g.to,out int toInto);
        var hexAt=new VisualElement().Ghost().At(a,10,9,86,86);var hex=new LevelPlate(from,86).Fill(hexAt);
        var head=Ink.Caps(a,"Level "+from,110,14,230,20,Color.white,TextAnchor.MiddleLeft,28,.06f);
        var plus=Ink.Say(a,"",half-190,14,172,18,xpTone,TextAnchor.MiddleRight,28);plus.style.unityFontDefinition=Kit.Head;
        var bar=new Meter(xpTone,10).At(a,110,50,half-128,12);bar.Put((float)fromInto/Ladder.Cost(from));
        var small=Ink.Say(a,"",110,68,half-128,16,Ink.text,TextAnchor.MiddleLeft,22);
        void Put(double xp){
            int lv=Ladder.Level((long)xp,out int into);hex.Set(lv);head.Set("LEVEL "+lv);bar.Put((float)into/Ladder.Cost(lv));
            plus.Set("+"+Math.Round(xp-g.from).ToString("N0")+" experience");small.Set((Ladder.Cost(lv)-into).ToString("N0")+" to level "+(lv+1));
        }
        int at=from;
        void Climb(double xp){Put(xp);int now=Ladder.Level((long)xp);if(now>at){at=now;Burst(hexAt,xpTone,220);Pop(hex);Sound.Play("upgrade_done",.55f);}}
        float time=Mathf.Clamp(.9f+.5f*(to-from),.9f,2.4f);
        // ---- rank
        var b=Half(x+w-half,Ink.gold);
        int rankFrom=Ladder.Rank(g.pointsFrom),rankTo=Ladder.Rank(g.pointsTo),move=g.pointsTo-g.pointsFrom;
        var emblemAt=new VisualElement().Ghost().At(b,8,4,96,96);var emblem=new Emblem(rankFrom,96).Fill(emblemAt);
        var name=Ink.Caps(b,"Rank "+Ladder.Name(rankFrom),110,14,220,20,Color.white,TextAnchor.MiddleLeft,28,.06f);
        var delta=Ink.Say(b,"",half-190,14,172,18,move<0?Ink.red:Ink.gold,TextAnchor.MiddleRight,28);delta.style.unityFontDefinition=Kit.Head;
        var line=new Meter(GradeTone(rankFrom),10).At(b,110,50,half-128,12);
        string why=g.note!=""?g.note:move==0&&!g.won?"A D rank cannot be lost":g.won&&g.streak>2?g.streak+" wins in a row":"";
        var note=Ink.Say(b,"",110,68,half-128,16,Ink.text,TextAnchor.MiddleLeft,22);
        int rankAt=rankFrom;
        void PutRank(double p,bool loud){
            int r=Ladder.Rank((int)p);line.Put((float)(p-r*100)/100);
            delta.Set((move<0?"":"+")+Math.Round(p-g.pointsFrom)+" points");
            note.Set(why!=""?why:Math.Max(0,Math.Ceiling(100-(p-r*100)))+" to rank "+Ladder.Name(r+1));
            if(r==rankAt)return;
            bool up=r>rankAt;rankAt=r;emblem.Set(r);line.Tone(GradeTone(r));name.Set("RANK "+Ladder.Name(r));
            if(!loud)return;
            why=up?"Promoted from "+Ladder.Name(r-1):"Dropped from "+Ladder.Name(r+1);note.Set(why);
            if(up){Burst(emblemAt,GradeTone(r),260);Pop(emblem,1.9f);if(r==rankTo)Promotion(rankFrom,r);}
            else emblem.Enter(0,0,-14,.4f);
        }
        void Finish(){Put(g.to);PutRank(g.pointsTo,false);}
        if(still){Finish();Gifts(true);return h+22;}
        Put(g.from);PutRank(g.pointsFrom,false);
        Motion.Play(a,16,time,p=>Climb(p>=1?g.to:g.from+(g.to-g.from)*(double)p),1.0f,null,true);
        Motion.Play(b,16,move==0?.1f:1.1f,p=>PutRank(p>=1?g.pointsTo:g.pointsFrom+move*(double)p,true),1.15f+time*.6f,null,true);
        float gifts=1.6f+time+(rankTo>rankFrom?PromotionTime(rankFrom,rankTo):0);Motion.Play(box,17,.01f,_=>{},gifts,()=>{gainRuns=false;Gifts(false);});
        gainEnds.Add(()=>{Motion.Stop(a,16);Motion.Stop(b,16);Motion.Stop(box,17);bool up=at<to||rankAt<rankTo;promoted?.Leave(0,-14);promoted=null;Finish();if(up)Sound.Play("upgrade_done",.4f);Gifts(false);});
        return h+22;

        // ---- rewards, right of the buttons
        void Gifts(bool quick){
            if(g.rewards.Count==0)return;
            var order=new List<Reward>(g.rewards);order.Sort((p,q)=>(q.Skin?1:0)-(p.Skin?1:0));
            int shown=Mathf.Min(3,order.Count);float gx=wide/2+208,gy=y+h+24;
            for(int i=0;i<shown;i++){
                var r=order[i];
                var card=new Pick(r.kind==Reward.Kind.Hunter?Ink.ember:Ink.gold,()=>{hangarTab=HangarTab(r.kind);Exit("",Form.Hangar);}){body=.92f,line=.55f}.At(box,gx,gy+i*92,304,84);
                Thumb(r,68,false).At(card,8,8,68,68);
                Ink.Caps(card,"New "+(r.Skin?"skin":r.Sort.Replace("Portrait ","")),88,10,206,16,Ink.gold,TextAnchor.MiddleLeft,20,.12f);
                var t=Ink.Say(card,r.name,88,30,206,20,Color.white,TextAnchor.MiddleLeft,28);t.style.unityFontDefinition=Kit.Head;
                Ink.Say(card,(r.Skin?r.Sort+", ":"")+(r.Skin?r.Where:r.Price),88,56,206,16,Ink.text,TextAnchor.MiddleLeft,20);
                if(!quick){
                    card.Enter(i*.22f,70,0,.36f);if(i==0)Sound.Learn();
                    Motion.Play(card,19,.01f,_=>{},.30f+i*.22f,card.Shine);
                }
            }
            if(order.Count>shown)Ink.Say(box,"and "+(order.Count-shown)+" more in the hangar",gx,gy+shown*92,304,17,Ink.text,TextAnchor.MiddleLeft,24);
        }
    }
    VisualElement promoted;
    static float PromotionTime(int from,int to)=>Ladder.Grade(to)>Ladder.Grade(from)||to>=Ladder.StepS?3.4f:2.6f;
    /// <summary>The big moment: the old emblem burns away, the new one lands where the word stood. The buttons below stay free.</summary>
    void Promotion(int from,int to){
        if(endBox==null)return;
        promoted?.RemoveFromHierarchy();
        bool grade=Ladder.Grade(to)>Ladder.Grade(from);var tone=GradeTone(to);float stay=PromotionTime(from,to);const float tall=310,big=270;
        var band=promoted=new VisualElement().Ghost().Fill(endBox);band.style.top=Length.Percent(50);band.style.bottom=float.NaN;band.style.height=tall;band.style.marginTop=-412;band.style.overflow=Overflow.Hidden;
        // The dark band closes over the word first and opens last, so the two are never read through each other.
        band.style.opacity=0;Motion.Play(band,0,.16f,p=>band.style.opacity=p);
        new Grad(false,(0,Dark(.55f)),(.22f,Dark(.985f)),(.78f,Dark(.985f)),(1,Dark(.55f))){night=true}.Fill(band);
        var over=new VisualElement().Ghost().Fill(band);over.style.opacity=0;Motion.Play(over,0,.16f,p=>over.style.opacity=p,.15f);
        VisualElement Mid(VisualElement e,float x,float w,float h){e.At(over,0,(tall-h)/2,w,h);e.style.left=Length.Percent(50);e.style.marginLeft=x-w/2;return e;}
        const float ex=-230;
        // Rays turn slowly behind the emblem, only once it has landed.
        var rays=new VisualElement().Ghost();Mid(rays,ex,900,900);rays.style.opacity=0;int count=grade?16:10;
        for(int i=0;i<count;i++){
            var ray=new Grad(true,(0,tone.Fade(0)),(1,tone.Fade(i%2==0?.20f:.10f))).At(rays,450-(i%2==0?17:9),0,i%2==0?34:18,450);
            ray.style.transformOrigin=new TransformOrigin(Length.Percent(50),Length.Percent(100));ray.style.rotate=new Rotate(360f/count*i);
        }
        var glow=Mid(new Orb(tone.Fade(grade?.55f:.38f)),ex,640,640);glow.style.opacity=0;
        var old=Mid(new Emblem(from,big*.8f),ex,big*.8f,big*.8f);
        var flash=Mid(new Orb(Color.white),ex,520,520);flash.style.opacity=0;
        var dust=new Quads();Mid(dust,ex,1100,tall);
        var fresh=Mid(new Emblem(to,big),ex,big,big);fresh.style.opacity=0;
        // The old one trembles and heats up.
        Motion.Play(old,16,.55f,p=>{old.style.translate=new Translate(Mathf.Sin(p*70)*4*p,Mathf.Cos(p*57)*3*p);old.style.scale=new Scale(Vector2.one*(1-.14f*p));flash.style.opacity=.55f*p*p;flash.style.scale=new Scale(Vector2.one*(.25f+.25f*p));},.25f,()=>{
            old.RemoveFromHierarchy();Sound.Play(grade||to>=Ladder.StepS?"victory":"upgrade_done",.6f);
            Motion.Play(flash,16,.5f,p=>{flash.style.opacity=1-p;flash.style.scale=new Scale(Vector2.one*(.5f+1.1f*p));});
            Motion.Play(fresh,16,.34f,p=>{fresh.style.opacity=Mathf.Min(1,p*2.5f);fresh.style.scale=new Scale(Vector2.one*Mathf.Lerp(2.4f,1,p));},0,()=>{Burst(fresh,tone,560);fresh.BringToFront();});
            Motion.Play(rays,16,stay,p=>{rays.style.opacity=Mathf.Min(1,p*6);rays.style.rotate=new Rotate(26*p);},0,null,false);
            Motion.Play(glow,16,.5f,p=>glow.style.opacity=p);
            int n=grade?90:44;var seed=new System.Random(to*7+3);var fly=new Vector4[n];
            for(int i=0;i<n;i++){float a=(float)seed.NextDouble()*6.283f,v=140+420*(float)seed.NextDouble();fly[i]=new Vector4(Mathf.Cos(a)*v,Mathf.Sin(a)*v*.6f,1.2f+2.2f*(float)seed.NextDouble(),.45f+.55f*(float)seed.NextDouble());}
            Motion.Play(dust,16,1.7f,p=>{
                dust.Clean();
                foreach(var s in fly){float life=p/s.w;if(life>=1)continue;float go=1-(1-life)*(1-life);var at=new Vector2(550+s.x*go,tall/2+s.y*go+70*life*life);var dir=new Vector2(s.x,s.y+90*life).normalized;dust.Line(at-dir*(16*(1-life)+2),at,s.z,Color.Lerp(tone,Color.white,1-life).Fade(1-life));}
                dust.Commit();
            },.05f,null,false);
        });
        // Words to the right of it.
        var words=new VisualElement().Ghost().At(over,0,0,620,tall);words.style.left=Length.Percent(50);words.style.marginLeft=-50;
        Ink.Caps(words,grade?"New grade":"Promoted",0,72,600,24,Ink.gold,TextAnchor.MiddleLeft,34,.32f).Enter(.95f,46,0,.4f);
        Ink.Caps(words,"Rank "+Ladder.Name(to),0,106,620,88,Color.white,TextAnchor.MiddleLeft,100,.05f).Enter(1.02f,70,0,.4f);
        var rule=new Grad(false,(0,tone),(1,tone.Fade(0))).At(words,2,214,480,2);rule.style.width=0;Motion.Play(rule,9,.7f,p=>rule.style.width=480*p,1.15f);
        Ink.Say(words,to<Ladder.StepS?"Next: rank "+Ladder.Name(to+1):to==Ladder.StepS?"From here on there is no end.":"The number has no end.",2,224,560,20,Ink.text,TextAnchor.MiddleLeft,30).Enter(1.25f,30,0,.4f);
        for(int i=0;i<2;i++){var l=new Grad(false,(0,tone.Fade(0)),(.5f,tone),(1,tone.Fade(0))).Pin(over,0,i==0?0:float.NaN,0,i==0?float.NaN:0,float.NaN,2);l.style.scale=new Scale(new Vector2(0,1));Motion.Play(l,9,.7f,p=>l.style.scale=new Scale(new Vector2(p,1)),.1f);}
        Motion.Play(over,18,.01f,_=>{},stay,()=>{Motion.Play(over,0,.18f,p=>over.style.opacity=1-p,0,()=>{if(promoted==band)promoted=null;band.Leave(0,0,.22f);});});
    }
    void TickGain(){
        if(!gainRuns||Time.unscaledTime-gainSince<.35f||!Pressed())return;
        gainRuns=false;foreach(var end in gainEnds)end();gainEnds.Clear();
    }
}
