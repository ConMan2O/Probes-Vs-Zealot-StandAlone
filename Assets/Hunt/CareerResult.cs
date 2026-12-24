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
        gainEnds.Clear();gainRuns=false;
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
        var small=Ink.Say(a,"",110,68,half-128,14,Ink.text,TextAnchor.MiddleLeft,22);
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
        var note=Ink.Say(b,"",110,68,half-128,14,Ink.text,TextAnchor.MiddleLeft,22);
        int rankAt=rankFrom;
        void PutRank(double p,bool loud){
            int r=Ladder.Rank((int)p);line.Put((float)(p-r*100)/100);
            delta.Set((move<0?"":"+")+Math.Round(p-g.pointsFrom)+" points");
            note.Set(why!=""?why:Math.Max(0,Math.Ceiling(100-(p-r*100)))+" to rank "+Ladder.Name(r+1));
            if(r==rankAt)return;
            bool up=r>rankAt;rankAt=r;emblem.Set(r);line.Tone(GradeTone(r));name.Set("RANK "+Ladder.Name(r));
            if(!loud)return;
            if(up){Burst(emblemAt,GradeTone(r),260);Pop(emblem,1.9f);Sound.Play(Ladder.Grade(r)>Ladder.Grade(r-1)?"victory":"upgrade_done",.5f);}
            else emblem.Enter(0,0,-14,.4f);
        }
        void Finish(){Put(g.to);PutRank(g.pointsTo,false);}
        if(still){Finish();Gifts(true);return h+22;}
        Put(g.from);PutRank(g.pointsFrom,false);
        Motion.Play(a,16,time,p=>Climb(p>=1?g.to:g.from+(g.to-g.from)*(double)p),1.0f,null,true);
        Motion.Play(b,16,move==0?.1f:1.1f,p=>PutRank(p>=1?g.pointsTo:g.pointsFrom+move*(double)p,true),1.15f+time*.6f,null,true);
        float gifts=1.6f+time;Motion.Play(box,17,.01f,_=>Gifts(false),gifts,()=>gainRuns=false);
        gainEnds.Add(()=>{Motion.Stop(a,16);Motion.Stop(b,16);Motion.Stop(box,17);bool up=at<to||rankAt<rankTo;Finish();if(up)Sound.Play("upgrade_done",.4f);Gifts(false);});
        return h+22;

        // ---- rewards, right of the buttons
        void Gifts(bool quick){
            if(g.rewards.Count==0)return;
            var order=new List<Reward>(g.rewards);order.Sort((p,q)=>(q.Skin?1:0)-(p.Skin?1:0));
            int shown=Mathf.Min(3,order.Count);float gx=wide/2+208,gy=y+h+24;
            for(int i=0;i<shown;i++){
                var r=order[i];
                var card=new Pick(r.kind==Reward.Kind.Hunter?Ink.ember:Ink.gold,()=>{hangarTab=Array.IndexOf(hangarKinds,r.kind);Exit("",Form.Hangar);}){body=.92f,line=.55f}.At(box,gx,gy+i*92,304,84);
                Thumb(r,68,false).At(card,8,8,68,68);
                Ink.Caps(card,"New "+(r.Skin?"skin":r.Sort.Replace("Portrait ","")),88,10,206,13,Ink.gold,TextAnchor.MiddleLeft,20,.12f);
                var t=Ink.Say(card,r.name,88,30,206,20,Color.white,TextAnchor.MiddleLeft,28);t.style.unityFontDefinition=Kit.Head;
                Ink.Say(card,(r.kind==Reward.Kind.Hunter?HunterName+", ":r.kind==Reward.Kind.Runner?ProbeName+", ":"")+(r.Skin?r.Where:r.Price),88,56,206,14,Ink.text,TextAnchor.MiddleLeft,20);
                if(!quick){card.Enter(i*.14f,60,0,.32f);if(i==0)Sound.Learn();}
            }
            if(order.Count>shown)Ink.Say(box,"and "+(order.Count-shown)+" more in the hangar",gx,gy+shown*92,304,15,Ink.text,TextAnchor.MiddleLeft,24);
        }
    }
    void TickGain(){
        if(!gainRuns||Time.unscaledTime-gainSince<.35f||!Pressed())return;
        gainRuns=false;foreach(var end in gainEnds)end();gainEnds.Clear();
    }
}
