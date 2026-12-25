using System.Collections.Generic;
using UnityEngine;

// What the hunter remembers. A building that was in sight or under a scan stays on the ground and on the minimap as it was last seen,
// in the dark of the fog, until its place is seen again. Presentation only: the rules know nothing of it.
public partial class Hunt {
    sealed class Ghost {public Duel.Unit unit;public GameObject root;public int key;}
    readonly Dictionary<int,Ghost> ghosts=new();
    readonly List<int> faded=new();
    void Forget(){
        foreach(var g in ghosts.Values)Destroy(g.root);
        ghosts.Clear();spans.Clear();veins.Clear();
    }
    void TickMemory(){
        if(!playing||!red)return;
        foreach(var v in views.Values){
            var u=v.unit;if(u.kind<0)continue;
            if(v.visible){v.key=d.Anchor(Route.Cell(u.p));if(ghosts.Remove(Route.Cell(u.p),out var old))Destroy(old.root);v.seen=(v.model,u.level,u.build>0?1-u.build/Mathf.Max(.01f,u.buildTime):1,v.damage,true);continue;}
            if(!v.seen.known)continue;
            // Cloaked in plain sight is not the same as out of sight.
            if(!d.Seen(u.p,true))Recall(u,v);
            v.seen.known=false;
        }
        foreach(var pair in ghosts)if(d.Seen(pair.Value.unit.p,true))faded.Add(pair.Key);
        foreach(int key in faded){Destroy(ghosts[key].root);ghosts.Remove(key);}
        faded.Clear();
    }
    /// <summary>Things on the ground: a cloaked Zealot does not hide them from the Probe.</summary>
    bool Bright(Vector2 p)=>red?d.Seen(p,true):d.Lit(p);
    void Recall(Duel.Unit u,UnitView v){
        int key=Route.Cell(u.p);
        if(ghosts.TryGetValue(key,out var old))Destroy(old.root);
        var root=HuntArt.Spawn(v.seen.model,Pos(u.p));root.name="Remembered "+v.seen.model;
        root.transform.SetParent(transform,true);
        root.transform.localScale=ModelScale(u.plan);root.transform.rotation=v.at.rotation;
        var rig=root.GetComponent<ModelRig>();rig.size=v.rig.size;rig.Look(v.seen.wear,Color.white);
        if(v.seen.build<1)rig.Scrub(Clip.Spawn,v.seen.build);else rig.Loop(Clip.Idle);
        rig.Tick(.02f);rig.Pose();
        ghosts[key]=new Ghost{root=root,key=v.key,unit=new Duel.Unit(u.p,u.kind,1){plan=u.plan,level=v.seen.level}};
    }
    /// <summary>Does a remembered building cover this cell?</summary>
    bool Recalls(int cell,out Duel.Unit found){
        var at=Route.At(cell);found=null;
        foreach(var g in ghosts.Values){
            float half=Duel.Width(g.unit.plan)*.5f;var off=at-g.unit.p;
            if(Mathf.Abs(off.x)<=half&&Mathf.Abs(off.y)<=half){found=g.unit;return true;}
        }
        return false;
    }

    // ---- time left on everything that runs out, drawn as grey bars that drain
    readonly List<(string name,float left,float part)> running=new();
    readonly Dictionary<(Duel.Unit,string),(float full,float last)> spans=new();
    static readonly Color32 timeLeft=new(186,193,199,255),timeGone=new(33,37,41,255);
    /// <summary>Collects what is running on a unit. The full length is the value it started with.</summary>
    void Timers(Duel.Unit u){
        running.Clear();
        void Add(string name,float left){
            var key=(u,name);
            if(left<=0){spans.Remove(key);return;}
            if(!spans.TryGetValue(key,out var s)||left>s.last+.01f)s.full=left;
            s.last=left;spans[key]=s;running.Add((name,left,left/s.full));
        }
        if(!Own(u))return;
        if(u==d.hunter){Add(d.steady?"Shadow Strike":"Cloaked",d.stealth);Add("Speed",d.dash);return;}
        if(u==d.runner){Add("Cloaked",d.cloak);Add("Teleporting",d.channel);Add("Start boost",Rules.BurstTime-d.time);}
        Add("Chrono Boost",u.boost);Add("Psi Shield",d.Warded(u)?d.ward:0);
    }
    void TimeBar(Vector3 at,float part,float w,float h){
        if(part>0&&Project(at,out var p))Segments(p.x-w/2,p.y,w,h,1,part,timeLeft,timeGone);
    }
}
