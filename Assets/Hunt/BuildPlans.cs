using System.Collections.Generic;
using UnityEngine;

// Everything the Probe side has ordered but not placed yet: a hologram on each site and the
// route through them. Read from the order queue, so it disappears when built, stopped or replaced.
public partial class Hunt {
    readonly Dictionary<int,GameObject> planned=new();
    readonly HashSet<int> plannedNow=new();
    readonly List<int> plannedOld=new();
    static bool Builds(Duel.Unit u)=>Duel.Construction(u.action);
    static bool HasPlans(Duel.Unit u){
        if(Builds(u))return true;
        foreach(var next in u.pending)if(Duel.Construction(next.op))return true;
        return false;
    }
    Vector2 Stop((int op,int cell) next)=>
        Duel.Construction(next.op)?Duel.Center(next.cell,Duel.Width(Duel.PlanOf(next.op))):StopAt(next.cell);
    /// <summary>Would this site run into one that is already ordered? A plain click replaces the Probe's own queue.</summary>
    bool PlanTaken(int plan,int cell,bool later){
        if(later&&Taken(d.runner))return true;
        foreach(var u in d.forces)if(u.kind==Duel.Constructor&&Taken(u))return true;
        return false;
        bool Taken(Duel.Unit u){
            if(Builds(u)&&Meets(u.action,u.goal))return true;
            foreach(var next in u.pending)if(Duel.Construction(next.op)&&Meets(next.op,next.cell))return true;
            return false;
        }
        bool Meets(int op,int other){
            int a=Duel.Width(plan),b=Duel.Width(Duel.PlanOf(op));
            Vector2 gap=Duel.Center(cell,a)-Duel.Center(other,b);float reach=(a+b)*.5f-.01f;
            return Mathf.Abs(gap.x)<reach&&Mathf.Abs(gap.y)<reach;
        }
    }
    void ClearPlans(){foreach(var go in planned.Values)if(go)Destroy(go);planned.Clear();}
    void DrawPlans(){
        plannedNow.Clear();
        if(!red&&d.winner==0){
            Collect(d.runner);
            foreach(var u in d.forces)if(u.kind==Duel.Constructor)Collect(u);
        }
        plannedOld.Clear();
        foreach(int key in planned.Keys)if(!plannedNow.Contains(key))plannedOld.Add(key);
        foreach(int key in plannedOld){if(planned[key])Destroy(planned[key]);planned.Remove(key);}
        void Collect(Duel.Unit u){
            if(!HasPlans(u))return;
            if(Builds(u))Show(Duel.PlanOf(u.action),u.goal);
            foreach(var next in u.pending)if(Duel.Construction(next.op))Show(Duel.PlanOf(next.op),next.cell);
            // Shift shows the route even while something else is selected.
            if(Shift&&!selection.Contains(u))DrawRoute(u);
        }
    }
    void Show(int id,int cell){
        int key=cell|id<<16;plannedNow.Add(key);
        int size=Duel.Width(id);Vector2 p=Duel.Center(cell,size);
        if(!planned.TryGetValue(key,out var go)||!go){
            var plan=Duel.Plans[id];
            go=planned[key]=HuntArt.Spawn(HuntArt.ModelFor(plan.kind,plan.tier,plan.model),Pos(p));
            go.name="Planned "+plan.title;
            go.transform.SetParent(transform,true);
            go.transform.localScale=ModelScale(id);
            if(plan.kind==1)go.transform.rotation=WallFacing(p);
            HuntArt.Hologram(go,true,true);
        }
        fx.Draw(Vfx.Mark.Cell,Pos(p),Lit(new Color(.25f,.75f,1,.5f)),size*.5f,.05f,0,0,null,.35f);
    }
    /// <summary>Where a stop is shown: the middle of a mineral field, or the point itself.</summary>
    Vector2 StopAt(int cell){int rock=d.FieldAt(cell);return rock<0?Route.At(cell):Duel.Rock(rock);}
    /// <summary>Straight lines from a building or vehicle to every rally point in turn, with a circle at each.</summary>
    void DrawRally(Duel.Unit b){
        if(b.rally<0)return;
        var tone=new Color(.2f,1,.45f,.75f);
        Vector2 at=b.kind<0?RenderPoint(b):b.p,first=StopAt(b.rally);
        if(b.kind>=0){
            // It starts at the edge of the building.
            Vector2 way=first-at;float half=Duel.Width(b.plan)*.5f;
            at+=way*Mathf.Min(1,half/Mathf.Max(.01f,Mathf.Max(Mathf.Abs(way.x),Mathf.Abs(way.y))));
        }
        void Go(Vector2 to,bool last){
            Trail(at,to,tone,.07f);at=to;
            Ring(to,last?.62f+.05f*Mathf.Sin(Time.time*4):.34f,tone,.09f);
            if(last)Ring(to,.16f,tone,.1f);
        }
        Go(first,b.stops.Count==0);
        for(int i=0;i<b.stops.Count;i++)Go(StopAt(b.stops[i]),i==b.stops.Count-1);
    }
    // Units on a queue given with Shift, and the stop that comes next. Their line stays until the queue is done.
    readonly Dictionary<Duel.Unit,int> chained=new();
    bool Chained(Duel.Unit u){
        if(u.pending.TryPeek(out var next)){chained[u]=next.cell;return true;}
        if(!chained.TryGetValue(u,out int last))return false;
        if(u.path.Count>0&&(u.goal==last||u.kind==Duel.Miner))return true;    // the last leg of the queue
        chained.Remove(u);return false;
    }
    /// <summary>Straight lines to where it goes and to every queued stop: while Shift is held, and as long as a queue given with Shift lasts. A plain order just marks the click.</summary>
    void DrawRoute(Duel.Unit u){
        bool queue=Chained(u);
        if(!Shift&&!queue)return;
        if(u.path.Count==0&&u.pending.Count==0)return;
        var tone=new Color(.13f,.92f,.49f,.5f);Vector2 at=RenderPoint(u);
        void Go(Vector2 to,bool site){Trail(at,to,tone);at=to;if(!site)Ring(to,.3f,Color.green);}
        if(Builds(u))Go(Stop((u.action,u.goal)),true);
        else if(u.path.Count>0){
            int last=0;foreach(int cell in u.path)last=cell;
            Go(d.Waypoint(u,last),false);
        }
        foreach(var next in u.pending)Go(Stop(next),Duel.Construction(next.op));
    }
}
