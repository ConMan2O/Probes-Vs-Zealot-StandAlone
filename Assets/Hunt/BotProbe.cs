using System.Collections.Generic;
using UnityEngine;

// The runner's side. Drive to a hidden base, grow, spread mines for income and
// sight, leave by truck before the hunter arrives, and wall itself in on a
// choke once it can afford turrets that beat the hunter it has seen.
public sealed partial class Bot
{
    Camp camp;
    Fort fort;
    readonly Dictionary<Camp,float> raided = new();
    readonly List<Fort> failed = new();
    readonly double[] spent = new double[3];    // economy, walls, turrets since the fort was founded
    float foeSeen, foeDps, foeLife, foeGap, foeClosing, busy, settled, fled, loaded, sortie, wander, steer, fortTry;
    bool alarmed, hurtMe, vanished;
    Vector2 foeAt;
    /// <summary>Bases left behind, forts founded and vehicles lost so far.</summary>
    public int moves, forts, wrecks;
    int fleet;

    void BeginRun(Duel d)
    {
        camp = null; fort = null;
        raided.Clear(); failed.Clear(); barred.Clear(); balked = -1; balks = 0;
        System.Array.Clear(spent,0,3);
        foeSeen = fled = -99;
        foeDps = 3.4f; foeLife = 500; foeGap = 99;
        foeClosing = busy = settled = loaded = sortie = wander = steer = fortTry = cleared = 0;
        alarmed = hurtMe = false;
        moves = forts = wrecks = fleet = 0;
        foeAt = d.home;
    }

    int Post => fort != null ? fort.center : camp.center;

    void Run(Duel d)
    {
        if (d.runner.hp <= 0) return;
        if (d.primary < 0) Say(false,Duel.Learn+0,0);
        if (d.secondary < 0) Say(false,Duel.Learn+(level == 2 ? 8 : 5),0);
        Watch(d);
        Cash(d);
        if (camp == null) camp = PickCamp(d);
        if (camp == null) return;
        if (d.ride != null)
        {
            bool here = !alarmed && Far(Post,d.ride.p) < 3.5f && d.ride.path.Count == 0;
            float near = Seeing(d) ? Vector2.Distance(foeAt,d.runner.p) : 99;
            if (!here) { Drive(d); return; }
            if (Alarm(d,near)) Pack(d);
            else Base(d);
            return;
        }
        float gap = Seeing(d) ? Vector2.Distance(foeAt,d.runner.p) : 99;
        if (Alarm(d,gap)) { Flee(d,gap); return; }
        if (alarmed && d.time-fled < 6) { Flee(d,gap); return; }
        alarmed = false;
        // On foot and far from the base: the truck is quicker.
        float away = Far(Post,d.runner.p);
        if (away > 10 && d.runner.action < 256)
        {
            var v = Bus(d);
            if (v != null && Vector2.Distance(v.p,d.runner.p) < 16) { if (Join(d,v)) Drive(d); return; }
            note = "walk";
            if (d.runner.path.Count == 0 || d.runner.goal != Post) Say(false,1,Post);
            Produce(d);
            return;
        }
        Base(d);
    }

    bool Seeing(Duel d) => d.time-foeSeen < .7f;

    void Watch(Duel d)
    {
        int now = 0;
        foreach (var v in d.forces) if (v.kind == Duel.Transport) now++;
        if (now < fleet) wrecks++;
        fleet = now;
        if (!d.Visible(d.hunter,false))
        {
            // Our eyes still cover the ground where it was, but it is not there.
            if (d.time-foeSeen < .7f && !vanished && Watched(d,foeAt)) vanished = true;
            return;
        }
        vanished = false;
        float gap = Vector2.Distance(d.hunter.p,d.runner.p);
        foeClosing = d.time-foeSeen < 1.5f ? (foeGap-gap)/Mathf.Max(.3f,d.time-foeSeen) : 0;
        foeGap = gap;
        foeSeen = d.time;
        foeAt = d.hunter.p;
        foeLife = d.rules.MaxHP;
        foeHp = d.hunter.hp;
        // Its blows and what our own shots do to it show how strong it is.
        if (d.time-d.lastHit < 2) foeDps = d.rules.Damage/d.rules.Interval;
        if (d.time-d.hurt < 2) { hurtMe = true; foeTaken = d.rules.Taken; }
    }
    // Do our eyes cover this spot and everywhere it could have stepped since?
    static bool Watched(Duel d, Vector2 at)
    {
        for (int i=0; i<4; i++)
        {
            Vector2 p = at+new Vector2(i < 2 ? 2 : -2,i%2 == 0 ? 2 : -2);
            bool lit = Duel.Sight(d.runner.p,p,11);
            foreach (var b in d.buildings.Values) if (lit) break; else lit = Duel.Sight(b.p,p,7);
            foreach (var w in d.workers) if (lit) break; else lit = w.carrier == null && Duel.Sight(w.p,p,4);
            if (!lit) return false;
        }
        return true;
    }
    float foeHp, foeTaken = 1;
    float FoeTaken(Duel d) => hurtMe ? foeTaken : 1;
    // It keeps growing while nobody looks.
    float FoeDps(Duel d) => Mathf.Max(foeDps,1+d.time*d.time/6000)*Mathf.Pow(2,Mathf.Clamp(d.time-foeSeen,0,240)/120);
    float FoeLife(Duel d) => Mathf.Max(foeLife,300+d.time*2)/FoeTaken(d)*Mathf.Pow(2,Mathf.Clamp(d.time-foeSeen,0,240)/150);

    static int Cell(Duel d, int kind)
    {
        foreach (var pair in d.buildings) if (pair.Value.kind == kind) return pair.Key;
        return -1;
    }

    // What the hunter is about to eat is worth more sold.
    void Cash(Duel d)
    {
        if (level == 0 || !Seeing(d) && d.time-d.lastHit > 1.5f) return;
        for (int guard=0; guard<4; guard++)
        {
            int sell = -1;
            foreach (var pair in d.buildings)
            {
                var b = pair.Value;
                if (b.kind > 4 || b.kind == 1 && fort != null || b.build > 0 || b.sacred) continue;
                float life = b.hp/Rules.Armour(Mathf.Min(b.kind,2),b.level), near = Seeing(d) ? Vector2.Distance(foeAt,b.p) : 99;
                bool hit = d.time-b.lastHurt < 1.2f;
                if (hit && life < foeDps*2.5f || level == 2 && near < 4.2f && life < foeDps*2 && fort == null) { sell = pair.Key; break; }
            }
            if (sell < 0) return;
            Say(false,150,sell);
        }
    }

    Camp PickCamp(Duel d)
    {
        Camp best = null;
        float top = float.MinValue;
        Vector2 me = d.runner.p;
        bool early = !d.active, hunted = d.time-foeSeen < 25;
        foreach (var c in map.camps)
        {
            Vector2 p = Route.At(c.center);
            float score = 40*Mathf.Min(1,map.walk[c.center]/(map.farthest*.8f))+Mathf.Min(c.banks,24)*.6f+random.Next(level == 0 ? 30 : 16);
            float trip = Vector2.Distance(p,me);
            score -= early ? .35f*Mathf.Max(0,trip-60) : .12f*trip;
            if (raided.TryGetValue(c,out float when)) score -= 60*Mathf.Clamp01(1-(d.time-when)/240);
            if (hunted)
            {
                float far = Vector2.Distance(p,foeAt);
                score += Mathf.Min(45,far)-(far < 20 ? 60 : 0);
                // Not through the hunter.
                Vector2 way = p-me;
                float along = Mathf.Clamp01(Vector2.Dot(foeAt-me,way)/Mathf.Max(1,way.sqrMagnitude));
                if (Vector2.Distance(me+way*along,foeAt) < 9 && along > .02f) score -= 40;
            }
            foreach (var b in d.buildings.Values) if (b.kind == 4 && Vector2.Distance(b.p,p) < 8) score += 14;
            if (score > top) { top = score; best = c; }
        }
        return best;
    }

    Duel.Unit Bus(Duel d)
    {
        if (d.ride != null) return d.ride;
        Duel.Unit best = null;
        float top = float.MinValue;
        foreach (var v in d.forces)
        {
            if (v.kind != Duel.Transport) continue;
            float score = 6*v.level-Vector2.Distance(v.p,d.runner.p);
            if (score > top) { top = score; best = v; }
        }
        return best;
    }

    void Steer(Duel d, Duel.Unit v, int cell)
    {
        if (v.goal == cell && v.path.Count > 0) return;
        if (d.squad.Count != 1 || d.squad[0] != v) { Say(false,166,0); Say(false,167,v.id); }
        Say(false,168,cell);
        steer = d.time;
    }

    // Walk to the vehicle while it drives over. True once aboard.
    bool Join(Duel d, Duel.Unit v)
    {
        note = "board";
        if (Duel.Sight(d.runner.p,v.p,3)) { Say(false,175,v.id); if (d.ride != null) return true; }
        if (d.time-steer > .8f) Steer(d,v,Route.Cell(d.runner.p));
        if (d.runner.path.Count == 0 || Far(d.runner.goal,v.p) > 3) Say(false,1,Route.Cell(v.p));
        return false;
    }

    bool Walled(Duel d)
    {
        if (fort == null || !fort.inside.Contains(Route.Cell(d.runner.p))) return false;
        foreach (int w in fort.walls) if (!d.buildings.ContainsKey(w)) return false;
        return true;
    }

    bool Alarm(Duel d, float gap)
    {
        if (!d.active) return false;
        bool walled = Walled(d);
        if (walled && fort.walls.Count == 0)
        {
            // Open ground holds as long as the turrets kill faster than it arrives.
            float fire = Defence(d)*FoeTaken(d);
            return Seeing(d) && gap < 10 && foeHp > fire*(gap < 3 ? .7f : 3) || Hit(d) && fire*4 < FoeLife(d);
        }
        if (walled)
        {
            if (Seeing(d) && fort.inside.Contains(Route.VertexCell(foeAt))) return true;
            // Leave a wall that will not hold while there is still time.
            var worst = WeakWall(d);
            return level > 0 && worst != null && d.time-worst.lastHurt < 2 && worst.level < 11 &&
                worst.hp+worst.shield < foeDps*2.5f && Defence(d) < FoeLife(d)/14;
        }
        if (Seeing(d))
        {
            float speed = d.HuntSpeed, reach = level == 0 ? 7 : level == 1 ? 10 : foeClosing > .3f ? 12.5f : 9;
            if (gap < reach) return true;
            if (level > 0 && foeClosing > .5f && gap/speed < (level == 2 ? 5.5f : 4)) return true;
            return false;
        }
        // Struck from the shadows.
        if (Hit(d)) return true;
        // It was close and is gone: expect it cloaked.
        return level > 0 && d.time-foeSeen < 6 && Vector2.Distance(foeAt,d.runner.p) < (level == 2 ? 24 : 17) && vanished;
    }

    bool Hit(Duel d) => d.time-d.lastHit < 1 && Vector2.Distance(d.raid,d.runner.p) < 9;
    // Damage per second our finished turrets deal at the walls.
    float Defence(Duel d)
    {
        float sum = 0;
        foreach (var b in d.buildings.Values)
            if (b.kind == 2 && b.build <= 0) sum += Rules.TowerDamage(b.level)/Rules.Period(b.level);
        return sum;
    }

    void Leave(Duel d)
    {
        moves++;
        if (camp != null) raided[camp] = d.time;
        if (fort != null) { if (fort.walls.Count > 0) failed.Add(fort); fort = null; fortTry = d.time+60; }
        System.Array.Clear(spent,0,3);
        camp = PickCamp(d) ?? camp;
    }

    // Give the base up: sell it and pick the next one.
    void Pack(Duel d)
    {
        if (!alarmed)
        {
            alarmed = true;
            fled = d.time;
            Leave(d);
            // Everything but the depot goes with us. The slow way takes five seconds.
            if (level == 1) Say(false,74,0);
            if (level == 2)
                for (int guard=0; guard<60; guard++)
                {
                    int sell = -1;
                    foreach (var pair in d.buildings) if (pair.Value.kind < 4 && pair.Value.build <= 0 && !pair.Value.sacred) { sell = pair.Key; break; }
                    if (sell < 0) break;
                    int count = d.buildings.Count;
                    Say(false,150,sell);
                    if (d.buildings.Count == count) break;
                }
        }
        if (d.ride != null) Drive(d);
    }

    void Flee(Duel d, float gap)
    {
        note = "flee";
        Pack(d);
        if (gap < 20) fled = Mathf.Max(fled,d.time-3);
        var v = Bus(d);
        if (v != null && (Vector2.Distance(v.p,d.runner.p) < Mathf.Max(4,gap) || gap > 8))
        {
            if (gap > (level == 2 ? 5 : 7) && Duel.Sight(d.runner.p,v.p,4)) Load(d,v);
            if (Join(d,v)) Drive(d);
            return;
        }
        // On foot: blink when it is close, then run for the next base.
        if (gap < 5.5f && d.charges > 0 && d.channel <= 0)
        {
            Vector2 way = Away(d.runner.p);
            int landing = d.ProbeLanding(d.runner.p+way*8);
            if (landing >= 0) { Say(false,71,Route.Cell(d.runner.p+way*8)); Say(false,1,Post); return; }
        }
        if (d.runner.path.Count == 0 || d.runner.goal != Post) Say(false,1,Post);
        Produce(d);
    }

    // The open direction that gains the most distance.
    Vector2 Away(Vector2 from)
    {
        Vector2 best = Vector2.up;
        float top = float.MinValue;
        for (int i=0; i<16; i++)
        {
            var way = new Vector2(Mathf.Cos(i*Mathf.PI/8),Mathf.Sin(i*Mathf.PI/8));
            int c = Route.Cell(from+way*8);
            if (map.walk[c] < 0) continue;
            Vector2 p = Route.At(c);
            // A cliff between the hunter and the landing is worth a detour.
            float score = Vector2.Distance(p,foeAt)+.25f*Mathf.Abs(map.walk[c]-map.walk[Route.Cell(foeAt)])-.15f*Far(Post,p);
            if (score > top) { top = score; best = way; }
        }
        return best;
    }

    // Simple Miners aboard shield the runner when the vehicle is wrecked.
    void Load(Duel d, Duel.Unit v)
    {
        if (loaded > d.time) return;
        loaded = d.time+.5f;
        int near = 0, aboard = 0;
        foreach (var w in d.workers)
            if (w.carrier == v) aboard++;
            else if (w.carrier == null && w.level == 1 && Duel.Sight(v.p,w.p,5)) near++;
        int want = level == 0 ? 0 : level == 1 ? 3 : 5;
        if (near > 0 && aboard < want && d.SeatsUsed(v)+Mathf.Min(5,near) <= Duel.Capacity(v.level)-(d.ride == v ? 0 : 1)) Say(false,178,v.id);
        if (!alarmed || level == 0) return;
        // Dear miners ride too.
        int pick = -1;
        for (int n=0; n<4; n++)
        {
            pick = -1;
            foreach (var w in d.workers) if (w.carrier == null && w.level > 3 && Duel.Sight(v.p,w.p,3)) { pick = w.id; break; }
            if (pick < 0 || d.SeatsUsed(v) >= Duel.Capacity(v.level)-1) return;
            Say(false,181,pick);
        }
    }

    void Drive(Duel d)
    {
        var v = d.ride;
        note = "drive";
        Produce(d);
        float gap = Seeing(d) ? Vector2.Distance(foeAt,v.p) : 99;
        if (gap < (level == 0 ? 4 : 6.5f) && v.skill <= 0)
        {
            Vector2 way = Away(v.p);
            int landing = d.BlinkLanding(v,v.p+way*8);
            if (landing >= 0 && Far(landing,foeAt) > gap+2)
            {
                if (d.squad.Count != 1 || d.squad[0] != v) { Say(false,166,0); Say(false,167,v.id); }
                Say(false,173,Route.Cell(v.p+way*8));
                Say(false,168,Post);
                return;
            }
        }
        bool hunted = d.time-foeSeen < 4;
        if (hunted && Far(Post,foeAt) < 18 || hunted && gap < 9 && foeClosing > 0 && d.time-wander > 3)
        {
            // The way ahead is watched: turn off.
            if (fort != null) { fort = null; fortTry = d.time+60; }
            raided[camp] = d.time;
            wander = d.time;
            camp = PickCamp(d) ?? camp;
        }
        if (Far(Post,v.p) < 2.6f || v.path.Count == 0 && Far(Post,v.p) < 6)
        {
            if (d.time-foeSeen < (level == 0 ? 2 : 5) && Vector2.Distance(foeAt,v.p) < 24 && d.active)
            {
                raided[camp] = d.time; if (fort != null) { fort = null; fortTry = d.time+60; }
                camp = PickCamp(d) ?? camp;
            }
            else { settled = d.time; alarmed = false; if (v.path.Count > 0) Steer(d,v,Route.Cell(v.p)); if (level == 0) Say(false,176,0); else Base(d); return; }
        }
        if (v.path.Count == 0 || v.goal != Post && d.time-steer > .5f)
        {
            int before = Post;
            Steer(d,v,Post);
            if (v.path.Count == 0 && Far(before,v.p) > 6) { raided[camp] = d.time+200; if (fort != null) { failed.Add(fort); fort = null; fortTry = d.time+20; } camp = PickCamp(d) ?? camp; }
        }
    }
}
