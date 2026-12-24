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
    static Vector2 Stop((int op,int cell) next)=>
        Duel.Construction(next.op)?Duel.Center(next.cell,Duel.Width(Duel.PlanOf(next.op))):Route.At(next.cell);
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
    readonly Dictionary<Duel.Unit,(int cell,int version,Vector2 at,Vector2[] line)> rallies=new();
    /// <summary>The way from a building to its rally point, with a circle at the end.</summary>
    void DrawRally(Duel.Unit b){
        if(b.rally<0){rallies.Remove(b);return;}
        if(!rallies.TryGetValue(b,out var way)||way.cell!=b.rally||way.version!=d.structureVersion||(way.at-b.p).sqrMagnitude>.2f){
            var line=new List<Vector2>();
            var path=d.RallyPath(b,out var from);
            foreach(int cell in path)line.Add(Route.At(cell&65535));
            int rock=d.FieldAt(b.rally);Vector2 stop=rock<0?Route.At(b.rally):Duel.Rock(rock);
            if(line.Count==0||rock>=0)line.Add(stop);
            // It leaves the edge of a building right where it heads. Only a way out on another side shows the door.
            if(b.kind>=0){
                Vector2 way1=line[0]-b.p,out1=from-b.p;float half=Duel.Width(b.plan)*.5f;
                if(Vector2.Dot(way1.normalized,out1.normalized)<.5f){line.Insert(0,from);way1=out1;}
                line.Insert(0,b.p+way1*Mathf.Min(1,half/Mathf.Max(.01f,Mathf.Max(Mathf.Abs(way1.x),Mathf.Abs(way1.y)))));
            }else line.Insert(0,b.p);
            rallies[b]=way=(b.rally,d.structureVersion,b.p,line.ToArray());
        }
        if(b.kind<0)way.line[0]=RenderPoint(b);
        var tone=new Color(.2f,1,.45f,.75f);
        for(int i=1;i<way.line.Length;i++)Trail(way.line[i-1],way.line[i],tone,.07f);
        var end=way.line[^1];
        Ring(end,.62f+.05f*Mathf.Sin(Time.time*4),tone,.09f);
        Ring(end,.16f,tone,.1f);
    }
    // Units on a queue given with Shift, and the stop that comes next. Their line stays until the queue is done.
    readonly Dictionary<Duel.Unit,int> chained=new();
    bool Chained(Duel.Unit u){
        if(u.pending.TryPeek(out var next)){chained[u]=next.cell;return true;}
        if(!chained.TryGetValue(u,out int last))return false;
        if(u.path.Count>0&&u.goal==last)return true;    // the last leg of the queue
        chained.Remove(u);return false;
    }
    readonly Dictionary<(int from,int to,bool wide),Vector2[]> legs=new();
    int legsFor=-1;
    /// <summary>The way a waiting order will take, round every wall.</summary>
    Vector2[] Leg(Vector2 from,Vector2 to,bool wide){
        if(legsFor!=d.structureVersion||legs.Count>200){legs.Clear();legsFor=d.structureVersion;}
        var key=(Route.Cell(from),Route.Cell(to),wide);
        if(legs.TryGetValue(key,out var line))return line;
        var points=new List<Vector2>();
        foreach(int cell in d.Way(from,key.Item2,wide))points.Add(Route.Point(cell,wide));
        if(points.Count==0)points.Add(to);
        return legs[key]=points.ToArray();
    }
    /// <summary>The way and every queued stop: while Shift is held, and as long as a queue given with Shift lasts. A plain order just marks the click.</summary>
    void DrawRoute(Duel.Unit u){
        bool queue=Chained(u);
        if(!Shift&&!queue)return;
        if(u.path.Count==0&&u.pending.Count==0)return;
        var trail=new Color(.13f,.92f,.49f,.5f);
        Vector2 end=RenderPoint(u),bend=end;Vector2 along=default;
        void Go(Vector2 next){
            // Straight stretches become one segment.
            var way=(next-end).normalized;
            if(along!=default&&Vector2.Dot(way,along)<.999f){Trail(bend,end,trail);bend=end;}
            along=way;end=next;
        }
        void Finish(){Trail(bend,end,trail);bend=end;along=default;}
        foreach(var cell in u.path)Go(d.Waypoint(u,cell));
        Finish();
        if(!Builds(u)&&u.path.Count>0)Ring(end,.3f,Color.green);
        foreach(var next in u.pending){
            foreach(var point in Leg(end,Stop(next),Duel.Wide(u)))Go(point);
            Finish();
            if(!Duel.Construction(next.op))Ring(end,.3f,Color.green);
        }
    }
}
