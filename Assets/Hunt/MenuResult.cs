using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

// Pause and the result of a match.
public partial class Hunt {
    VisualElement pauseBox,pauseBody,endBox;
    bool pauseHome;
    void TogglePause(){
        if(!playing||d.winner!=0)return;
        if(listening!=null){StopListening();Sound.Close();return;}
        // From a page back to the menu first.
        if(menuOpen&&!pauseHome&&pauseBox!=null){Sound.Close();PauseHome();return;}
        menuOpen=!menuOpen;dragging=false;
        if(menuOpen){Sound.Open();PauseHome();}else{Sound.Close();ClosePause();}
    }
    void ClosePause(){
        pageTabs=null;menuOpen=false;StopListening();navs.Clear();Push.Hovered=null;hoverZone=null;pauseBody=null;
        if(pauseBox!=null){var old=pauseBox;pauseBox=null;Unblock(old);Motion.Play(old,0,.16f,p=>old.style.opacity=1-p,0,old.RemoveFromHierarchy);}
    }
    /// <summary>Lets clicks through while a screen fades out.</summary>
    static void Unblock(VisualElement e){e.pickingMode=PickingMode.Ignore;foreach(var c in e.Query<VisualElement>().ToList())c.pickingMode=PickingMode.Ignore;}
    /// <summary>The dark glass column behind every pause page. It stays while pages change and only changes its width.</summary>
    VisualElement PauseSheet(float w,float h){
        pageTabs=null;navs.Clear();nav=-1;Push.Hovered=null;hoverZone=null;StopListening();
        if(pauseBox==null){
            var cover=pauseBox=new VisualElement().Fill(screenLayer);cover.style.backgroundColor=Dark(.74f);cover.style.opacity=0;
            Motion.Play(cover,0,.18f,p=>cover.style.opacity=p);
            var glass=new VisualElement{name="glass"}.Ghost().Pin(cover,float.NaN,0,float.NaN,0,w+400);glass.style.left=Length.Percent(50);glass.style.marginLeft=-(w+400)/2;
            new Grad(false,(0,Dark(0)),(.15f,Dark(.95f)),(.85f,Dark(.95f)),(1,Dark(0))){night=true}.Fill(glass);
        }
        var pane=pauseBox.Q("glass");float from=pane.style.width.value.value;
        Motion.Play(pane,6,.24f,p=>{float now=Mathf.Lerp(from,w+400,p);pane.style.width=now;pane.style.marginLeft=-now/2;});
        if(pauseBody!=null){pauseBody.Leave(-20*turn);PageCue();}
        var box=pauseBody=new VisualElement().Ghost().Pin(pauseBox,float.NaN,float.NaN,float.NaN,float.NaN,w,h);
        box.style.left=Length.Percent(50);box.style.top=Length.Percent(50);box.style.marginLeft=-w/2;box.style.marginTop=-h/2;
        wave=.04f;return box;
    }
    void PauseHome(){
        turn=pauseBody==null?0:-1;pauseHome=true;
        const float w=460;
        var box=PauseSheet(w,560);
        Rise(Ink.Caps(box,link==null?"Paused":"Menu",0,0,w,46,Color.white,TextAnchor.MiddleCenter,60,.18f),.02f);
        var rule=new Grad(false,(0,Ink.teal.Fade(0)),(.5f,Ink.teal.Fade(.9f)),(1,Ink.teal.Fade(0))).At(box,0,70,w,1.5f);rule.style.scale=new Scale(new Vector2(0,1));Motion.Play(rule,9,.4f,p=>rule.style.scale=new Scale(new Vector2(p,1)),.05f);
        Rise(Ink.Say(box,arenas[arena]+"     "+speeds[speed]+(link==null?"     "+levels[level]:"     The match keeps running"),0,82,w,16,Ink.dim,TextAnchor.MiddleCenter,24));
        float y=130;turn=1;
        void Item(string t,Action go,bool bad=false){var n=new Nav(t,go,25,bad,true).At(box,0,y,w,58);n.Enter(wave,0,12);wave+=.03f;y+=62;navs.Add(n);n.hover=on=>{if(on){nav=navs.IndexOf(n);foreach(var o in navs)if(o!=n)o.Point(false);}};}
        Item("Resume",()=>{Sound.Close();ClosePause();});
        nav=0;navs[0].Prime();
        Item("Options",()=>{pauseHome=false;turn=1;Options(PauseHome);});
        Item("How to play",()=>{pauseHome=false;turn=1;Help(PauseHome);});
        Item("Concede",()=>{Issue(8);ClosePause();},true);
        Item("Leave match",()=>Exit(),true);
        DebugButton(new VisualElement().Ghost().At(box,-131,490,430,60));
    }

    // ---- result
    bool wantRematch,peerRematch,swapSides;
    Txt endNote;Btn rematch,swapped;float endAt;
    void TickScreens(){
        Motion.Tick();if(menuOpen)TickPageKeys();TickListen();TickPictureAsk();TickBooths();
        if(menuOpen&&pauseBox!=null&&navs.Count>0&&Keyboard.current!=null&&Application.isFocused)NavKeys(Keyboard.current);
        if(d.winner==0)return;
        if(endAt<=0){endAt=Time.unscaledTime+OutroTime;ClosePause();mode=0;page=Page.Main;return;}
        if(Time.unscaledTime<endAt)return;
        if(endBox==null)BuildEnd();
        if(rematch!=null)rematch.Breathe();TickGain();
        if(link!=null&&slow)endNote.Set(peerRematch&&!wantRematch?swapSides?"Your opponent wants a rematch with sides swapped":"Your opponent wants a rematch":wantRematch?"Waiting for your opponent":"");
    }
    /// <summary>One word and the ways on. The numbers wait behind their own button.</summary>
    void BuildEnd(){
        endBox?.RemoveFromHierarchy();
        bool won=d.winner==1!=red;var tone=won?Ink.gold:Ink.ember;
        endBox=new VisualElement().Fill(screenLayer);endBox.style.backgroundColor=Color.clear;
        Motion.Play(endBox,0,.8f,p=>endBox.style.backgroundColor=Dark(.52f*p));
        var wash=new Orb(tone.Fade(.10f)).Pin(endBox,float.NaN,float.NaN,float.NaN,float.NaN,2100,900);wash.style.left=Length.Percent(50);wash.style.top=Length.Percent(50);wash.style.marginLeft=-1050;wash.style.marginTop=-620;
        wash.style.opacity=0;Motion.Play(wash,0,1.4f,p=>wash.style.opacity=p);
        const float w=1240,h=770,key=360;
        // A dark band right across the screen carries the word, whatever the battlefield behind it shows.
        var strip=new VisualElement().Ghost().Fill(endBox);strip.style.top=Length.Percent(50);strip.style.bottom=float.NaN;strip.style.height=230;strip.style.marginTop=-h/2+20;
        var night=new Grad(false,(0,Dark(0)),(.24f,Dark(.88f)),(.76f,Dark(.88f)),(1,Dark(0))){night=true}.Fill(strip);night.style.opacity=0;Motion.Play(night,0,.5f,p=>night.style.opacity=p);
        for(int i=0;i<2;i++){var l=new Grad(false,(0,tone.Fade(0)),(.5f,tone.Fade(.9f)),(1,tone.Fade(0))).Pin(strip,0,i==0?0:float.NaN,0,i==0?float.NaN:0,float.NaN,1.5f);l.style.scale=new Scale(new Vector2(0,1));Motion.Play(l,9,.9f,p=>l.style.scale=new Scale(new Vector2(p,1)),.30f);}
        var box=new VisualElement().Ghost().Pin(endBox,float.NaN,float.NaN,float.NaN,float.NaN,w,h);
        box.style.left=Length.Percent(50);box.style.top=Length.Percent(50);box.style.marginLeft=-w/2;box.style.marginTop=-h/2;
        const float tall=250;float broad=tall*Wordmark.Wide(won);
        var word=new Wordmark(won?"victory":"defeat").At(box,(w-broad)/2,10,broad,tall);word.style.opacity=0;
        Motion.Play(word,0,.42f,p=>{word.style.opacity=p;word.style.scale=new Scale(Vector2.one*Mathf.Lerp(1.6f,1,p));},.12f,word.Glint);
        float y=284+GainStrip(box,284,w),wait=.75f;
        Btn Row(Btn e){e.At(box,(w-key)/2,y,key,58).Enter(wait,0,14);y+=70;wait+=.07f;return e;}
        rematch=Row(new Btn("Rematch",()=>Rematch(),true,null,21));
        swapped=link!=null?Row(new Btn("Rematch, swap sides",()=>Rematch(true),false,"next")):null;
        Row(new Btn("Score screen",BuildScore,false,"income"));
        if(bot!=null)Row(new Btn("Change setup",()=>{Exit();Show(Form.Practice);},false,"options"));
        Row(new Btn("Main menu",()=>Exit(),false,"exit"));
        endNote=new Txt(18,Ink.gold,TextAnchor.MiddleCenter,false).At(box,0,y+6,w,30);
        Left();Sound.Open();
    }
    /// <summary>Without an opponent there is no rematch.</summary>
    void Left(){
        if(wantRematch){rematch.Off(true);swapped?.Off(true);}
        if(bot==null&&link==null){rematch.Off(true);swapped?.Off(true);endNote.Set("Your opponent left");}
    }
    /// <summary>Everything about the match in numbers.</summary>
    void BuildScore(){
        endBox?.RemoveFromHierarchy();
        bool won=d.winner==1!=red;var tone=won?Ink.gold:Ink.ember;
        endBox=new VisualElement().Fill(screenLayer);endBox.style.backgroundColor=Color.clear;
        Motion.Play(endBox,0,.7f,p=>endBox.style.backgroundColor=Dark(.90f*p));
        const float w=1240,h=880;
        // A wash of light in the colour of the outcome falls from the top.
        var wash=new Orb(tone.Fade(.13f)).Pin(endBox,float.NaN,-420,float.NaN,float.NaN,2100,1150);wash.style.left=Length.Percent(50);wash.style.marginLeft=-1050;wash.style.opacity=0;Motion.Play(wash,0,1.4f,p=>wash.style.opacity=p);
        var box=new VisualElement().Ghost().Pin(endBox,float.NaN,float.NaN,float.NaN,float.NaN,w,h);
        box.style.left=Length.Percent(50);box.style.top=Length.Percent(50);box.style.marginLeft=-w/2;box.style.marginTop=-h/2;
        // The word lands from far too large, a line of light opens under it.
        var band=new Grad(false,(0,tone.Fade(0)),(.5f,tone.Fade(.045f)),(1,tone.Fade(0))).At(box,0,6,w,128);band.style.scale=new Scale(new Vector2(0,1));
        Motion.Play(band,9,.7f,p=>band.style.scale=new Scale(new Vector2(p,1)),.30f);
        for(int i=0;i<2;i++){var l=new Grad(false,(0,tone.Fade(0)),(.5f,tone),(1,tone.Fade(0))).At(box,120,i==0?6:133,w-240,1.5f);l.style.scale=new Scale(new Vector2(0,1));Motion.Play(l,9,.8f,p=>l.style.scale=new Scale(new Vector2(p,1)),.36f);}
        new Grad(false,(0,Dark(0)),(.5f,Dark(.80f)),(1,Dark(0))){night=true}.At(box,0,7,w,126);
        const float tall=176;float broad=tall*Wordmark.Wide(won);
        var word=new Wordmark(won?"victory":"defeat").At(box,(w-broad)/2,-10,broad,tall);word.style.opacity=0;
        Motion.Play(word,0,.42f,p=>{word.style.opacity=p;word.style.scale=new Scale(Vector2.one*Mathf.Lerp(1.7f,1,p));},.12f,word.Glint);
        string how=d.winner==1?d.hunter.hp<=0?"The "+HunterName+" has fallen":"The "+HunterName+" conceded":d.runner.hp<=0?"The "+ProbeName+" was destroyed":"The "+ProbeName+" conceded";
        Ink.Say(box,how+"      "+arenas[arena]+"      "+Kit.Clock(d.time),0,144,w,18,Ink.text,TextAnchor.MiddleCenter,28).Enter(.62f,0,10);

        const float half=596;
        void Side(float x,bool hunter,string name,string glyph,(string name,double v,Func<double,string> say)[] rows){
            var c=SideTone(hunter);bool mine=hunter==red;float at=.80f+(hunter?.10f:0);
            var head=new VisualElement().Ghost().At(box,x,178,half,42);head.Enter(at,0,14);
            new Grad(false,(0,c.Fade(mine?.12f:.05f)),(1,c.Fade(0))).Fill(head);new Grad(false,(0,c),(1,c.Fade(0))).Pin(head,0,float.NaN,0,0,float.NaN,1.5f);
            Kit.Icon(head,"Glyphs/"+glyph,12,9,24,c);Ink.Caps(head,name,48,0,300,20,Color.white,TextAnchor.MiddleLeft,42,.12f);
            Ink.Caps(head,mine?"You":"",0,0,half-14,14,c,TextAnchor.MiddleRight,42);
            for(int i=0;i<rows.Length;i++){
                var row=new VisualElement().Ghost().At(box,x,226+i*33,half,32);float wait=at+.10f+i*.05f;row.Enter(wait,0,10);
                if(i%2==1)new Grad(false,(0,new Color(.5f,.75f,.85f,.030f)),(1,new Color(.5f,.75f,.85f,.008f))).Fill(row);
                Ink.Say(row,rows[i].name,14,0,320,17,Ink.text,TextAnchor.MiddleLeft,32);
                var value=Ink.Say(row,"",half-234,0,220,18,Color.white,TextAnchor.MiddleRight,32);value.style.unityFontDefinition=Kit.Head;
                var r=rows[i];value.Set(r.say(0));Motion.Play(value,12,.9f,p=>value.Set(r.say(p>=1?r.v:r.v*p)),wait+.05f);
            }
        }
        var t=tally;Func<double,string> n=v=>Kit.Compact(v),rate=v=>Kit.Rate(v)+" /s";
        Side(0,false,ProbeName,"runner",new[]{("Structures built",(double)t.built,n),("Upgrades finished",t.upgrades,n),("Structures lost",t.razed,n),("Units trained",t.hired,n),("Best gas income",t.peak,rate),("Damage to the "+HunterName,t.taken,n),("Salvaged",t.gained,n)});
        var best=0;foreach(int id in d.rules.bag)if(id>=0)best++;
        Side(w-half,true,HunterName,"hunter",new[]{("Minerals earned",(double)d.hunterIncome,n),("Total worth",d.rules.Wealth,n),("Items bought",t.bought,n),("Items carried",best,v=>Math.Floor(v)+" / 6"),("Attack damage",d.rules.Damage,n),("Damage to the "+ProbeName+" side",t.dealt,n),("Structures destroyed",t.razed,n)});
        // Economy over time, each side against its own best.
        var well=new VisualElement().Ghost().At(box,0,480,w,300);well.Enter(1.25f,0,14,.3f);
        Ink.Caps(well,"Economy over time",0,0,400,14,Ink.dim,TextAnchor.MiddleLeft,24,.20f);
        void Key(float x,string name,Color c){new Grad(false,(0,c),(1,c)).At(well,x,11,22,3);Ink.Say(well,name,x+32,0,240,15,Ink.text,TextAnchor.MiddleLeft,24);}
        Key(w-520,"Gas per second",Ink.teal);Key(w-300,HunterName+" minerals earned",Ink.ember);
        var bed=Ink.Part("m_fill",28).At(well,0,32,w,232);bed.style.unityBackgroundImageTintColor=Ink.deep.Fade(.72f);
        const float cw=w-40,ch=196;
        var glow=new[]{new Underglow(Ink.teal.Fade(.10f),120).At(bed,20,20,cw,ch),new Underglow(Ink.ember.Fade(.08f),120).At(bed,20,20,cw,ch)};
        var chart=new Quads().At(bed,20,20,cw,ch);var trace=new List<Vector2>();
        float maxA=1,maxB=1;foreach(var p in t.econ){maxA=Mathf.Max(maxA,p.x);maxB=Mathf.Max(maxB,p.y);}
        int count=t.econ.Count,step=Mathf.Max(1,count/300);
        // Square root scale keeps the early game readable next to exponential growth.
        Vector2 At(int i,bool b)=>new(cw*i/Mathf.Max(1,count-1),ch-2-(ch-8)*Mathf.Pow((b?t.econ[i].y/maxB:t.econ[i].x/maxA),.35f));
        void Plot(float part){
            chart.Clean();
            for(int i=0;i<=4;i++)chart.Box(0,ch/4*i,cw,1,new Color32(110,150,170,34));
            for(int k=0;k<2;k++){
                bool b=k==1;Color c=b?Ink.ember:Ink.teal;trace.Clear();if(count>0)trace.Add(At(0,b));
                for(int i=step;i<count&&i<=count*part+step;i+=step){
                    Vector2 p=At(i-step,b),q=At(i,b);
                    chart.Line(p,q,2.5f,(Color32)c);trace.Add(q);
                }
                glow[k].Set(trace);
            }
            chart.Commit();
        }
        Plot(0);Motion.Play(chart,9,1.1f,Plot,1.45f);
        for(int i=0;i<=4;i+=d.time<12?4:1)Ink.Say(well,Kit.Clock(d.time*i/4),i==0?20:i==4?w-120:20+cw*i/4-50,268,100,14,Ink.dim,i==0?TextAnchor.MiddleLeft:i==4?TextAnchor.MiddleRight:TextAnchor.MiddleCenter,22);

        void Foot(VisualElement e,float wait)=>e.Enter(wait,0,14);
        Foot(new Btn("Back",BuildEnd,false,"back").Pin(box,0,float.NaN,float.NaN,0,190,58),1.6f);
        Foot(new Btn("Main menu",()=>Exit(),false,"exit").Pin(box,206,float.NaN,float.NaN,0,210,58),1.63f);
        rematch=new Btn("Rematch",()=>Rematch(),true,null,21).Pin(box,float.NaN,float.NaN,0,0,280,58);Foot(rematch,1.72f);
        if(bot!=null)Foot(new Btn("Change setup",()=>{Exit();Show(Form.Practice);},false,"options").Pin(box,float.NaN,float.NaN,296,0,250,58),1.66f);
        swapped=null;
        endNote=new Txt(18,Ink.gold,TextAnchor.MiddleRight,false).Pin(box,float.NaN,float.NaN,304,14,420,30);
        Left();Sound.Open();
    }
    /// <summary>Sides change when either player asks for it.</summary>
    void Rematch(bool swap=false){
        if(link==null){if(bot!=null)Practice(red);return;}
        if(wantRematch)return;
        wantRematch=true;swapSides|=swap;rematch.Off(true);swapped?.Off(true);link.Send(Again|1|(swap?4:0));
        if(!link.guest&&peerRematch)StartAgain();
    }
}
