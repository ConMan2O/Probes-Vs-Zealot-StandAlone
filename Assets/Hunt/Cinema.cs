using UnityEngine;
using UnityEngine.UIElements;

// Short camera moves at the start and the end of a match. They only change the picture: the match
// runs on underneath, and any key or click ends the opening at once.
public partial class Hunt {
    const float OpenTime=3.4f,OutroTime=3.6f;
    float introAt=-99,outroAt=-99,cineLead,cineTilt,cineReach,clearTilt;
    VisualElement cineBox,cineTop,cineLow,cineCard;
    Wordmark cineWord;Txt cineTitle,cineLine;VisualElement cineRule;
#if NIGHTFALL_PAIR_TESTS
    static readonly bool noCinema=string.IsNullOrEmpty(System.Environment.GetEnvironmentVariable("NF_CINEMA")+System.Environment.GetEnvironmentVariable("NF_FLOW"));
#else
    const bool noCinema=false;
#endif
    // Counts shown frames, so a slow first load cannot swallow a scene.
    float CineNow=100;
    bool Opening=>playing&&CineNow-introAt<OpenTime;
    /// <summary>A scene has the screen: no rings, bars or panels.</summary>
    bool Scene=>playing&&(CineNow-introAt<OpenTime-1.1f||outroAt>0&&d.winner!=0);
    static float Ease(float t){t=Mathf.Clamp01(t);return t*t*t*(t*(t*6-15)+10);}
    void StartIntro(){
        cineReach=0;outroAt=-99;introAt=noCinema?-99:CineNow;cineLead=Clearest(me.p,red?38:-42,13,red?10:8);cineTilt=clearTilt;
        BuildCinema();
        cineTitle.Set(arenas[arena].ToUpperInvariant());cineTitle.Tone(Color.white);
        cineLine.Set(red?"Find the "+ProbeName+". Destroy it.":"Stay alive. Grow. Strike back.");cineLine.Tone(red?fire:ice);
        cineRule.style.backgroundColor=red?fire:ice;
        IntroPlates();
    }
    Duel.Unit Fallen=>d.runner.hp<=0?d.runner:d.hunter.hp<=0?d.hunter:me;
    /// <summary>Top of what stands on a place. Walls and tree lines rise well above their ground.</summary>
    static float Cover(float x,float z){
        int a=Mathf.Clamp(Mathf.FloorToInt(x),0,255),b=Mathf.Clamp(Mathf.FloorToInt(z),0,255);
        return World.Height(a+.5f,b+.5f)+(World.IsWall(a,b)?.8f:!World.Inside(a,b)||World.Solid(a,b)||World.IsRock(a,b)?3:0);
    }
    /// <summary>How far the view is free behind a unit: ground, crystals and buildings all count.</summary>
    float Free(Vector3 aim,Quaternion look,float reach){
        for(float r=1.2f;r<reach;r+=.4f){
            var q=aim-look*Vector3.forward*r;var flat=new Vector2(q.x,q.z);
            if(Cover(q.x,q.z)>q.y-.35f)return r;
            foreach(var m in World.Minerals)if((new Vector2(m.x,m.z)-flat).sqrMagnitude<3.6f&&World.Height(m.x,m.z)+2.6f>q.y)return r;
            foreach(var b in d.buildings.Values)if((b.p-flat).sqrMagnitude<2.6f&&Duel.H(b.p)+2.6f>q.y)return r;
            // Vehicles and the other hero stand in the way as well.
            foreach(var f in d.forces)if(f.kind==Duel.Transport&&Blocks(f,aim,flat,1.9f+.3f*f.level)&&Duel.H(f.p)+2.2f>q.y)return r;
            if(d.active&&Blocks(d.hunter,aim,flat,1.3f)&&Duel.H(d.hunter.p)+3>q.y)return r;
            if((d.home-flat).sqrMagnitude<8.5f&&Duel.H(d.home)+4>q.y)return r;
        }
        return reach;
    }
    static bool Blocks(Duel.Unit u,Vector3 aim,Vector2 at,float wide)=>u.hp>0&&(u.p-new Vector2(aim.x,aim.z)).sqrMagnitude>.1f&&(u.p-at).sqrMagnitude<wide*wide;
    /// <summary>How much of a unit is hidden from a camera at this place, from the feet to the horns: 0 is all in view.</summary>
    float Hidden(Vector3 eye,Vector2 p,float tall){
        float ground=Duel.H(p);int hit=0;
        for(int k=0;k<4;k++){
            var to=new Vector3(p.x,ground+.2f+tall*k/3,p.y);float far=(eye-to).magnitude;
            for(float r=.8f;r<=far;r+=.25f){var q=Vector3.Lerp(to,eye,r/far);if(Cover(q.x,q.z)>q.y-.1f||Parked(q,p)){hit++;break;}}
        }
        return hit/4f;
    }
    /// <summary>Does a vehicle, a building or the shop fill this place?</summary>
    bool Parked(Vector3 q,Vector2 own){
        var flat=new Vector2(q.x,q.z);
        foreach(var f in d.forces)if(f.kind==Duel.Transport&&f.hp>0&&(f.p-own).sqrMagnitude>.1f&&(f.p-flat).sqrMagnitude<1.6f+.5f*f.level&&Duel.H(f.p)+1.9f>q.y)return true;
        foreach(var b in d.buildings.Values)if((b.p-flat).sqrMagnitude<1.4f&&Duel.H(b.p)+2>q.y)return true;
        return (d.home-flat).sqrMagnitude<6&&Duel.H(d.home)+3>q.y;
    }
    /// <summary>The angle nearest to the wanted one from which nothing stands in front of the unit.</summary>
    float Clearest(Vector2 p,float wish,float pitch,float reach){
        var aim=new Vector3(p.x,Duel.H(p)+.75f,p.y);float best=wish,most=-99,low=pitch;
        // Low if there is room for it. In a narrow place the camera climbs until it sees over the walls.
        for(int step=0;step<4&&most<reach-1;step++,pitch+=11)for(int i=0;i<18;i++){
            float turn=(i+1)/2*20*(i%2==0?1:-1)*(wish<0?-1:1),room=9999;
            for(int k=-1;k<=1;k++)room=Mathf.Min(room,Free(aim,Quaternion.Euler(pitch,heading+wish+turn+k*17,0),reach));
            // The camera never comes closer than this, so look from there.
            bool big=p==d.hunter.p;var look=Quaternion.Euler(pitch,heading+wish+turn,0);var from=aim+Vector3.up*(big?.7f:0);
            room-=Mathf.Abs(turn)*.004f+step*.3f+20*Hidden(from-look*Vector3.forward*Mathf.Max(big?6.2f:4.4f,Free(from,look,reach)-.4f),p,big?2.4f:1.1f);
            if(room>most){most=room;best=wish+turn;low=pitch;}
        }
        clearTilt=low;return best;
    }
    bool Crowded(Duel.Unit u){
        if(u!=d.hunter&&d.active&&(d.hunter.p-u.p).sqrMagnitude<7)return true;
        foreach(var f in d.forces)if(f.kind==Duel.Transport&&f.hp>0&&(f.p-u.p).sqrMagnitude<7)return true;
        return false;
    }
    void StartOutro(){
        cineReach=0;outroAt=CineNow;introAt=-99;cineLead=Clearest(Fallen.p,14,21,11);cineTilt=clearTilt;
        BuildCinema();
        bool won=d.winner==1!=red;
        cineTitle.Set("");
        const float tall=150;float broad=tall*Wordmark.Wide(won);
        cineWord=new Wordmark(won?"victory":"defeat").Pin(cineCard,float.NaN,-34,float.NaN,float.NaN,broad,tall);
        cineWord.style.left=Length.Percent(50);cineWord.style.marginLeft=-broad/2;cineWord.DrawIn(1.1f,.7f);cineRule.style.backgroundColor=won?gold:fire;
        cineLine.Set(d.winner==1?d.hunter.hp<=0?"The "+HunterName+" has fallen":"The "+HunterName+" conceded":d.runner.hp<=0?"The "+ProbeName+" was destroyed":"The "+ProbeName+" conceded");cineLine.Tone(pale);
    }
    void BuildCinema(){
        cineBox?.RemoveFromHierarchy();
        cineBox=new VisualElement().Ghost().Fill(screenLayer);
        cineTop=new VisualElement().Ghost().Pin(cineBox,0,0,0,float.NaN,float.NaN,0);cineTop.style.backgroundColor=Color.black;
        cineLow=new VisualElement().Ghost().Pin(cineBox,0,float.NaN,0,0,float.NaN,0);cineLow.style.backgroundColor=Color.black;
        cineCard=new VisualElement().Ghost().Pin(cineBox,0,float.NaN,0,float.NaN,float.NaN,160);cineCard.style.top=Length.Percent(67);
        // A dark footing under the words, so they read over any picture.
        var night=new Color(0,.008f,.015f);
        new Grad(true,(0,night.Fade(0)),(.42f,night.Fade(.78f)),(1,night.Fade(.92f))).Pin(cineCard,0,-130,0,-190);
        cineTitle=new Txt(74,Color.white,TextAnchor.MiddleCenter,true).Pin(cineCard,0,0,0,float.NaN,float.NaN,92);
        cineRule=new VisualElement().Ghost().Pin(cineCard,float.NaN,100,float.NaN,float.NaN,10,2);cineRule.style.left=Length.Percent(50);
        cineLine=new Txt(27,pale,TextAnchor.MiddleCenter,false).Pin(cineCard,0,112,0,float.NaN,float.NaN,36);
        cineBox.Show(false);
    }
    /// <summary>Moves the camera off its game position while a scene plays. Runs right after the normal camera.</summary>
    void DirectCamera(){
        CineNow+=Mathf.Min(.05f,Time.unscaledDeltaTime);
        var c=cam.transform;float now=CineNow;
        if(Opening){
            var k=UnityEngine.InputSystem.Keyboard.current;var m=UnityEngine.InputSystem.Mouse.current;
            float t=now-introAt;
            bool cut=t>.25f&&(k!=null&&k.anyKey.wasPressedThisFrame||m!=null&&(m.leftButton.wasPressedThisFrame||m.rightButton.wasPressedThisFrame||m.scroll.ReadValue().y!=0));
            // A cut still glides the last third of a second, so the picture never jumps.
            if(cut&&t<OpenTime-.45f)introAt=now-(OpenTime-.45f);
            // Hold low beside the hero, then rise and turn into the game view.
            float rise=Ease((t-.7f)/(OpenTime-.7f));
            Stand(me,heading+cineLead*(1-t*.05f),cineTilt,2.7f+t*.2f,1-rise);
            cam.fieldOfView=Mathf.Lerp(30,40,rise);
        }else if(outroAt>0&&d.winner!=0){
            float t=now-outroAt;
            Stand(Fallen,heading+cineLead+t*3.2f,cineTilt,(Fallen==d.hunter?4.4f:2.7f)-Mathf.Min(t,6)*.1f,Ease(t/1.7f));
            cam.fieldOfView=Mathf.Lerp(40,34,Ease(t/1.7f));
        }
        void Stand(Duel.Unit u,float yaw,float pitch,float far,float weight){
            var p=Smooth(u);var look=Quaternion.Euler(pitch,yaw,0);var aim=new Vector3(p.x,Duel.H(p)+(u==d.hunter?1.45f:.75f),p.y);if(u==d.hunter)far*=1.45f;
            // Stay in front of cliffs and tall buildings: come closer rather than look through them.
            float least=u==d.hunter?6.2f:4.4f;
            // Whoever fell beside a vehicle or at the feet of the Zealot: step back, or the picture is all wheels and cloak.
            if(d.winner!=0&&Crowded(u))least=9;
            float reach=Mathf.Max(least,Free(aim,look,Mathf.Max(least,far*2.4f))-.4f);
            cineReach=reach=cineReach<=0?reach:Mathf.Lerp(cineReach,reach,1-Mathf.Exp(-Time.unscaledDeltaTime*4));
            // First up, then away, so the way out passes over crystals and cliffs. Turn around a point that slides from the unit to what the game camera looks at.
            float back=distance*2.74f;var goal=c.position+c.forward*back;
            var turn=Quaternion.Slerp(c.rotation,look,weight*weight);
            // The unit stands above the words. Once the menu opens it moves out to the left, clear of the buttons.
            float slide=outroAt>0&&d.winner!=0?Ease((now-outroAt-OutroTime+.5f)/1.5f):0;
            aim+=look*new Vector3(.30f*slide,Mathf.Lerp(u==d.hunter?-.045f:-.075f,.03f,slide),0)*reach;
            c.position=Vector3.Lerp(goal,aim,weight)-turn*Vector3.forward*Mathf.Lerp(reach,back,Mathf.Pow(1-weight,2.6f));
            c.rotation=turn;
        }
    }
    void TickCinema(){
        if(cineBox==null)return;
        float now=CineNow;
        if(d.winner!=0&&outroAt<0&&playing)StartOutro();
        bool open=Opening,close=outroAt>0&&d.winner!=0;
        cineBox.Show(open||close);
        if(!open&&!close){matchLayer.style.opacity=worldLayer.style.opacity=StyleKeyword.Null;return;}
        float bar,card,t;
        if(open){
            t=now-introAt;
            bar=1-Ease((t-1.9f)/1.1f);card=Ease((t-.25f)/.55f)*(1-Ease((t-2.1f)/.7f));
            matchLayer.style.opacity=worldLayer.style.opacity=Ease((t-2.3f)/.9f);
        }else{
            t=now-outroAt;
            bar=Ease(t/.7f);card=Ease((t-.55f)/.5f)*(1-Ease((t-OutroTime+.35f)/.35f));
            matchLayer.style.opacity=worldLayer.style.opacity=1-Ease(t/.45f);
        }
        float h=Screen.height/scale*.105f*bar;
        cineTop.style.height=cineLow.style.height=h;
        cineCard.style.opacity=card;
        // The words drift apart a little while they stand.
        cineTitle.style.letterSpacing=6+t*3.2f;
        cineRule.style.width=520*Ease((t-.35f)/.9f);cineRule.style.marginLeft=-260*Ease((t-.35f)/.9f);
    }
}
