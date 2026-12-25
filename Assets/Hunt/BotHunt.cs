using System.Collections.Generic;
using UnityEngine;

// The hunter's side: scout, feed on what it can afford to hit, shop, break in.
public sealed partial class Bot
{
    struct Sighting { public int kind, level, plan; public Vector2 p; public float time; }
    readonly Dictionary<int,Sighting> seen = new();
    readonly Dictionary<int,float> checkedAt = new();
    readonly HashSet<int> covered = new(), shop = new();
    readonly List<int> gone = new();
    readonly Dictionary<int,float> spurned = new();     // out of reach for now: units by id, pallets by -1-cell
    readonly Rules mind = new();
    bool homeward, wounded, jailed;
    int prey = -1, scoutGoal = -1, quarry = -1;
    float choose, lastLife, bleeding, runnerSeen, stuck, chaseFrom, chaseGap, giveUp, repath;
    double wish;
    Vector2 runnerAt, runnerWay;

    void BeginHunt()
    {
        seen.Clear(); checkedAt.Clear(); shun.Clear(); spurned.Clear(); covered.Clear(); shop.Clear();
        homeward = wounded = jailed = false;
        prey = scoutGoal = quarry = -1;
        stuck = choose = bleeding = lastLife = chaseFrom = chaseGap = giveUp = repath = 0;
        runnerSeen = -99;
        wish = 200;
        for (int i=-1; i<=1; i++) for (int j=-1; j<=1; j++) shop.Add(Route.Cell(match.home+new Vector2(i,j)));
    }

    static bool Touch(Vector2 p, Vector2 center, int plan, float reach = 1.62f)
    {
        float half = (Duel.Width(plan)-1)*.5f;
        Vector2 o = p-center;
        return Duel.Sight(p,center+new Vector2(Mathf.Clamp(o.x,-half,half),Mathf.Clamp(o.y,-half,half)),reach);
    }

    // Damage per second the known turrets deal to a hunter standing here.
    float Danger(Duel d, Vector2 p)
    {
        float sum = 0;
        foreach (var s in seen.Values)
            if (s.kind == 2 && (s.p-p).sqrMagnitude <= 121 && Duel.Sight(s.p,p,Rules.Reach(s.level)))
                sum += Rules.TowerDamage(s.level)/Rules.Period(s.level);
        return sum*d.rules.Taken;
    }

    // The shimmer of something cloaked in plain sight, as a player sees it. The best one notices it from afar, the usual one close by.
    bool Glimpse(Duel d, Duel.Unit u) => level > 0 && d.Glimpsed(u) && (level == 2 || Vector2.Distance(u.p,d.hunter.p) < 6);
    bool Spot(Duel d, Duel.Unit u) => d.Visible(u,true) || Glimpse(d,u);

    void Cover(Sighting s, bool add)
    {
        int size = Duel.Width(s.plan), start = Duel.Corner(Route.Cell(s.p),size);
        for (int y=0; y<size; y++) for (int x=0; x<size; x++) if (add) covered.Add(start+x+256*y); else covered.Remove(start+x+256*y);
    }

    void Observe(Duel d)
    {
        foreach (var pair in d.buildings)
        {
            var b = pair.Value;
            bool clear = d.Visible(b,true);
            if (!clear && !Glimpse(d,b)) continue;
            bool fresh = !seen.TryGetValue(pair.Key,out var old) || old.plan != b.plan;
            var s = new Sighting { kind=b.kind,level=b.level,plan=b.plan,p=b.p,time=d.time };
            // A shimmer does not tell what it is. Most are mines.
            if (!clear) { s.kind = fresh ? 9 : old.kind; s.level = fresh ? 1 : old.level; }
            if (fresh) { if (old.time > 0) Cover(old,false); Cover(s,true); }
            seen[pair.Key] = s;
        }
        gone.Clear();
        foreach (var pair in seen)
            if (pair.Value.time < d.time && d.Seen(pair.Value.p,true)) gone.Add(pair.Key);
        foreach (int c in gone) { Cover(seen[c],false); seen.Remove(c); }
        var mark = Mark(d);
        if (mark != null)
        {
            if (d.time-runnerSeen < 2 && d.time > runnerSeen) runnerWay = (mark.p-runnerAt)/(d.time-runnerSeen);
            // A parked vehicle may be empty: it does not prove itself.
            if (mark == d.runner || mark.path.Count > 0) { runnerSeen = d.time; runnerAt = mark.p; }
        }
        foreach (int c in map.points) if (d.Seen(Route.At(c),true)) checkedAt[c] = d.time;
        float loss = Mathf.Max(0,lastLife-d.hunter.hp)/(level == 0 ? 1.5f : level == 1 ? .6f : .3f);
        bleeding = Mathf.Max(loss,bleeding*.7f);
        lastLife = d.hunter.hp;
    }

    // The runner, or a vehicle on the move that must be carrying it.
    Duel.Unit Mark(Duel d)
    {
        if (Spot(d,d.runner)) return d.runner;
        Duel.Unit best = null;
        float near = float.MaxValue;
        foreach (var v in d.forces)
        {
            if (v.kind != Duel.Transport || !Spot(d,v) || v.path.Count == 0 && d.time-runnerSeen > 6) continue;
            float far = Vector2.Distance(v.p,d.hunter.p);
            if (far < near) { near = far; best = v; }
        }
        return best;
    }

    void Go(Duel d, int op, int cell) { Say(true,op,cell); repath = d.time+.45f; }

    void GoHome(Duel d) { homeward = true; prey = -1; quarry = -1; }

    void Hunt(Duel d)
    {
        var h = d.hunter;
        var r = d.rules;
        if (!d.active) { if (d.time > 1 && uses[Duel.ItemOp] == 0 && r.credits >= 100) Shop(d); return; }
        Observe(d);
        if (d.prison > 0) { jailed = true; return; }
        var mark = Mark(d);
        if (homeward)
        {
            note = "home";
            // A runner in arm's reach is worth any shopping trip.
            if (!(mark == d.runner && Duel.Sight(h.p,mark.p,3)))
            {
                if (d.AtShop)
                {
                    Shop(d);
                    if (h.hp >= r.MaxHP*.95f) homeward = wounded = false;
                    else if (!d.Sheltered && h.path.Count == 0) Go(d,1,Route.Cell(d.spawn));
                    return;
                }
                if (level > 0 && bleeding > 0 && d.stealth <= 0 && d.stealthCD <= 0 && h.hp < r.MaxHP*.6f) Say(true,72,0);
                if (d.returnCD <= 0 && Vector2.Distance(h.p,d.home) > 25 && (level > 0 || h.hp < r.MaxHP*.2f || h.path.Count == 0 && h.goal == Route.Cell(d.spawn))) { Say(true,71,0); return; }
                if (h.path.Count == 0 || h.goal != Route.Cell(d.spawn)) Go(d,1,Route.Cell(d.spawn));
                return;
            }
            homeward = false;
        }
        // Leave while there is still life for the way out of turret range.
        float danger = Mathf.Max(bleeding,d.stealth > 0 ? 0 : Danger(d,h.p)*.8f);
        float reserve = danger*2.4f*(4/d.HuntSpeed)+r.MaxHP*(level == 0 ? .05f : .12f);
        // One that has been imprisoned before keeps some life for the next time.
        if (jailed && level > 0 && d.immune <= 0) reserve += danger*(level == 2 ? 3 : 1.5f);
        bool last = mark == d.runner && Duel.Sight(h.p,mark.p,1.65f);
        if (h.hp < reserve && danger > r.Regen && !d.Sheltered && !last ||
            h.hp < r.MaxHP*.3f && danger <= r.Regen && r.Regen*20 < r.MaxHP)
        {
            wounded = true;
            GoHome(d);
            return;
        }
        if (mark != null && Chase(d,mark)) return;
        if (mark == null && d.time-runnerSeen < 7 && giveUp < d.time)
        {
            // Lost it a moment ago: follow the way it went, and light it up.
            Vector2 guess = Clear(runnerAt+Vector2.ClampMagnitude(runnerWay,5)*(d.time-runnerSeen+1));
            if (level > 0 && d.time-runnerSeen > .6f && Light(d,guess)) return;
            note = "search";
            if (repath < d.time) Go(d,1,Route.Cell(guess));
            return;
        }
        // Passengers thrown from a wreck stand between the blade and the runner.
        // Go shopping once the next worthwhile purchase is paid for.
        if (r.credits >= wish && !Breaking(d)) { GoHome(d); return; }
        foreach (var drop in d.drops)
            if (!(spurned.TryGetValue(-1-Route.Cell(drop.p),out float skip) && skip > d.time) && d.Seen(drop.p,true) && Vector2.Distance(drop.p,h.p) < 18 && Danger(d,drop.p)*4 < h.hp)
            {
                note = "pallet";
                if (h.goal != Route.Cell(drop.p) || h.path.Count == 0) Go(d,1,Route.Cell(drop.p));
                if (h.path.Count > 0 && Vector2.Distance(End(h),drop.p) < 1.5f) return;
                spurned[-1-Route.Cell(drop.p)] = d.time+15;
            }
        if (Cull(d)) return;
        if (seen.Count > 0 && Feed(d)) return;
        Scout(d);
    }

    static Vector2 Clear(Vector2 p) => new(Mathf.Clamp(p.x,1,254),Mathf.Clamp(p.y,1,254));

    // Either scan, whichever is ready.
    bool Light(Duel d, Vector2 p)
    {
        int cell = Route.Cell(p);
        if (!World.Walkable(cell&255,cell>>8)) return false;
        if (d.scan2CD <= 0 && d.rules.Scan2Radius > 0) { Say(true,Duel.BootScan,cell); return true; }
        if (d.scanCD <= 0) { Say(true,70,cell); return true; }
        return false;
    }

    // Run down the runner or its vehicle. False when that is hopeless for now.
    bool Chase(Duel d, Duel.Unit mark)
    {
        var h = d.hunter;
        float gap = Vector2.Distance(h.p,mark.p);
        if (Duel.Sight(h.p,mark.p,1.5f)) { note = "kill"; giveUp = 0; chaseGap = gap; chaseFrom = d.time; return true; }
        if (giveUp > d.time && gap > 6) return false;
        if (quarry != mark.id || gap < chaseGap-.8f) { quarry = mark.id; chaseGap = gap; chaseFrom = d.time; }
        // It is not getting any closer: eat, and come back faster.
        if (d.time-chaseFrom > (level == 0 ? 14 : 8)) { giveUp = d.time+12; quarry = -1; return false; }
        if (Danger(d,mark.p)*(gap/d.HuntSpeed+3) > h.hp && !(Danger(d,mark.p)*2 < h.hp && gap < 3)) return false;
        note = "chase"; prey = -1;
        if (repath > d.time && h.path.Count > 0) return true;
        // Aim ahead of a vehicle.
        Vector2 at = mark.p;
        if (level > 0 && mark != d.runner && gap > 4)
        {
            Vector2 ahead = Clear(mark.p+Vector2.ClampMagnitude(runnerWay,5)*Mathf.Min(1.5f,gap/8));
            if (World.Walkable((int)ahead.x,(int)ahead.y) && Duel.Sight(mark.p,ahead,9)) at = ahead;
        }
        Go(d,1,Route.Cell(at));
        Vector2 end = End(h);
        if (Vector2.Distance(end,at) > 2.2f)
        {
            // Walled off. Break the way in, or look for other food.
            if (h.path.Count == 0 || !Walled(d,Route.Cell(mark.p))) return false;
            return Feed(d);
        }
        if (d.stealth <= 0 && gap > 3 && Deadly(d)) { Say(true,17,0); giveUp = d.time+8; quarry = -1; return false; }
        // Cloak covers the last stretch and is faster.
        if (level > 0 && gap > 5 && gap < 26 && d.stealth <= 0 && d.stealthCD <= 0) Say(true,72,0);
        return true;
    }

    // Would the known turrets kill the hunter on this path, or right where it ends?
    readonly Dictionary<int,float> shun = new();
    bool Deadly(Duel d)
    {
        if (level == 0 || seen.Count == 0) return false;
        var h = d.hunter;
        float pain = 0, step = 1/d.HuntSpeed, worst = 0;
        Vector2 last = h.p;
        foreach (int v in h.path)
        {
            Vector2 p = Route.Point(v,true);
            float far = Vector2.Distance(p,last);
            int samples = Mathf.Max(1,Mathf.CeilToInt(far/2));
            for(int i=1;i<=samples;i++){
                float danger = Danger(d,Vector2.Lerp(last,p,(float)i/samples));
                worst = Mathf.Max(worst,danger);
                pain += danger*far*step/samples;
            }
            last = p;
        }
        // Everything fires at once on arrival.
        return pain+worst > h.hp*(level == 2 ? .55f : .75f);
    }

    static Vector2 End(Duel.Unit h)
    {
        Vector2 end = h.p;
        foreach (int c in h.path) end = Route.Point(c,true);
        return end;
    }
    bool Walled(Duel d, int target) => Bar(d,target,out _) >= 0;

    // First known structure on the open way to a cell, -1 when there is none.
    int Bar(Duel d, int target, out int reach)
    {
        reach = -1;
        foreach (int v in Route.WidePath(d.hunter.p,target,shop))
        {
            for (int i=0; i<4; i++)
            {
                int c = v-(i&1)-256*(i>>1);
                if (!covered.Contains(c)) continue;
                int key = d.Anchor(c);
                if (seen.ContainsKey(key)) return key;
            }
            if (reach < 0 || Vector2.Distance(Route.Vertex(v),d.hunter.p) < 10) reach = v;
        }
        return -1;
    }

    // Miners, constructors and hired guns in sight are food, and eyes of the runner.
    bool Cull(Duel d)
    {
        var h = d.hunter;
        Duel.Unit best = null;
        float near = 13;
        void Weigh(Duel.Unit u)
        {
            float far = Vector2.Distance(u.p,h.p)-(u.kind == Duel.Transport ? 3 : 0);
            if (far >= near || spurned.TryGetValue(u.id,out float until) && until > d.time || !Spot(d,u) || Danger(d,u.p)*5 > h.hp) return;
            near = far; best = u;
        }
        foreach (var w in d.workers) if (w.carrier == null) Weigh(w);
        foreach (var u in d.forces) if (u.kind != Duel.Merc) Weigh(u);
        if (best == null) return false;
        note = "cull";
        if (Duel.Sight(h.p,best.p,1.4f)) return true;
        if (repath > d.time && h.path.Count > 0) return true;
        Go(d,1,Route.Cell(best.p));
        if (Deadly(d)) { Say(true,17,0); spurned[best.id] = d.time+15; return false; }
        if (Vector2.Distance(End(h),best.p) < 2) return true;
        spurned[best.id] = d.time+15;
        return false;
    }

    bool Breaking(Duel d) => prey >= 0 && d.buildings.TryGetValue(prey,out var b) && d.Visible(b,true) &&
        Touch(d.hunter.p,b.p,b.plan) && b.hp < 6*d.rules.Damage/d.rules.Interval;

    bool Feed(Duel d)
    {
        var h = d.hunter;
        var r = d.rules;
        note = "feed";
        if (prey >= 0 && !seen.ContainsKey(prey)) prey = -1;
        float dps = r.Damage/r.Interval;
        if (prey < 0 || choose <= d.time)
        {
            choose = d.time+3;
            int best = -1;
            float top = float.MinValue;
            foreach (var pair in seen)
            {
                var s = pair.Value;
                if (shun.TryGetValue(pair.Key,out float until) && until > d.time) continue;
                Vector2 stand = s.p+(h.p-s.p).normalized*(Duel.Width(s.plan)*.5f+.9f);
                float danger = Mathf.Max(0,Danger(d,stand)-r.Regen);
                float last = Mathf.Min(60,.75f*h.hp/Mathf.Max(.01f,danger));
                if (last < 2.5f) continue;
                float life = d.buildings.TryGetValue(pair.Key,out var b) && d.Visible(b,true) ? b.hp+b.shield : s.kind <= 2 ? Rules.HP(s.kind,s.level) : 50;
                if (s.kind <= 2) life /= Rules.Armour(s.kind,s.level);
                float trip = 5+Vector2.Distance(s.p,h.p)/d.HuntSpeed;
                float score = last/(last+trip);
                // Whatever falls before it has to leave is worth more. Mines are eyes and income.
                if (life < dps*last) score += .5f+(s.kind == 1 ? .1f : s.kind == 9 || s.kind == 4 ? .45f : .3f);
                score -= .012f*Vector2.Distance(s.p,h.p);
                // The runner stays near its generator.
                if (s.kind == 0 && d.time-s.time < 20) score += level*.25f;
                if (pair.Key == prey) score += .15f;
                if (score > top) { top = score; best = pair.Key; }
            }
            if (best < 0) return false;
            if (best != prey || h.path.Count == 0 && !Touch(h.p,seen[best].p,seen[best].plan)) {
                Approach(d,best);
                if (d.stealth <= 0 && Deadly(d)) { shun[best] = d.time+(level == 2 ? 25 : 15); if (prey >= 0) shun[prey] = shun[best]; prey = -1; choose = 0; Say(true,17,0); return false; }
            }
        }
        if (prey < 0 || !seen.TryGetValue(prey,out var goal)) return h.path.Count > 0;
        bool close = Touch(h.p,goal.p,goal.plan);
        // Arrive unseen where the runner should be.
        float gap = Vector2.Distance(h.p,goal.p);
        if (level > 0 && goal.kind != 9 && !homeward && gap > 10 && gap < 32 && d.stealth <= 0 && d.stealthCD <= 0 && d.time-goal.time < 20 && h.path.Count > 0) Say(true,72,0);
        // Turrets cannot answer blows from the shadows.
        if (close && level > 0 && d.stealth <= 0 && d.shadowCD <= 0 && d.shadows > (level == 2 ? 0 : 1) &&
            Danger(d,h.p)*12 > h.hp && h.hp > r.MaxHP*.4f) Say(true,Duel.Shadow,0);
        if (close || h.path.Count > 0) stuck = d.time;
        else if (d.time-stuck > 2) { Cover(goal,false); seen.Remove(prey); prey = -1; return false; }
        return true;
    }

    // Walk to a structure, or to the wall that bars the only way there.
    void Approach(Duel d, int target)
    {
        var h = d.hunter;
        var s = seen[target];
        prey = target;
        Go(d,1,target);
        if (Touch(End(h),s.p,s.plan)) return;
        int bar = Bar(d,target,out int reach);
        if (bar >= 0 && bar != target) { prey = bar; Go(d,1,bar); return; }
        // Nothing seen on the way yet: walk on and look.
        if (reach >= 0) { Go(d,1,reach); choose = d.time+1; }
    }

    // Nearest unseen ground first, so the search spreads from the shop outwards.
    void Scout(Duel d)
    {
        note = "scout";
        var h = d.hunter;
        bool open = scoutGoal >= 0 && !d.Seen(Route.At(scoutGoal),true);
        if (level > 0 && open && d.time > 45 && Far(scoutGoal,h.p) > 14) Light(d,Route.At(scoutGoal));
        if (scoutGoal >= 0 && h.path.Count > 0 && (!checkedAt.TryGetValue(scoutGoal,out float at) || d.time-at > 5)) return;
        int best = -1;
        float top = float.MinValue;
        foreach (int c in map.points)
        {
            float age = d.time-(checkedAt.TryGetValue(c,out float t) ? t : -60);
            float score = Mathf.Min(age,240)-2.2f*Far(c,h.p)+random.Next(level == 2 ? 10 : 30);
            // A runner that got away is not far yet.
            float since = d.time-runnerSeen;
            if (since < 60) score += 30-Mathf.Abs(Vector2.Distance(runnerAt,Route.At(c))-Mathf.Min(40,3*since));
            if (level > 0) score += Likely(c);
            if (score > top) { top = score; best = c; }
        }
        scoutGoal = best;
        if (best < 0) return;
        checkedAt[best] = d.time-6;
        Go(d,seen.Count > 0 ? 1 : 15,best);
        if (Deadly(d)) { Say(true,17,0); checkedAt[best] = d.time; scoutGoal = -1; return; }
        if (h.path.Count == 0) checkedAt[best] = d.time;
    }

    // Bases need room and minerals.
    readonly Dictionary<int,float> likely = new();
    Survey likelyOf;
    float Likely(int point)
    {
        if (likelyOf != map) { likely.Clear(); likelyOf = map; }
        if (likely.TryGetValue(point,out float v)) return v;
        float near = 99;
        foreach (var c in map.camps) near = Mathf.Min(near,Vector2.Distance(Route.At(c.center),Route.At(point)));
        return likely[point] = near < 5 ? 25 : near < 8 ? 10 : 0;
    }

    // Worth of a bag: attack, survival and pace, each on a logarithmic scale.
    float Worth(int[] bag)
    {
        for (int i=0; i<bag.Length; i++) mind.bag[i] = bag[i];
        mind.Refresh();
        return (float)(System.Math.Log(mind.Damage/mind.Interval)+(wounded ? .95 : .6)*System.Math.Log((mind.MaxHP+8*mind.Regen)/mind.Taken)+
            .8*System.Math.Log(mind.Speed)+(level == 0 ? .5 : 2.5)*System.Math.Min(0,System.Math.Log(mind.Speed/4.75))+.01*mind.Sight);
    }

    readonly int[] plan = new int[Arsenal.Slots], trial = new int[Arsenal.Slots];
    // Everything sells back in full, so the best bag for the money is always open.
    void Shop(Duel d)
    {
        var r = d.rules;
        mind.baseSpeed = r.baseSpeed; mind.baseSight = r.baseSight; mind.pace = r.pace;
        double money = r.credits;
        long gas = r.gas;
        r.bag.CopyTo(plan,0);
        float now = Worth(plan);
        wish = double.MaxValue;
        for (int round=0; round<(level == 0 ? 2 : 8); round++)
        {
            int slot = -1, item = -1;
            float top = 0, hope = 0;
            if (round > 0) wish = double.MaxValue;
            for (int i=0; i<plan.Length; i++)
            {
                var old = plan[i] >= 0 ? Arsenal.Items[plan[i]] : null;
                double purse = money+(old?.minerals ?? 0);
                long tank = gas+(old?.gas ?? 0);
                foreach (var fresh in Arsenal.Items)
                {
                    bool feet = fresh.kind == Arsenal.Kind.Boots || fresh.kind == Arsenal.Kind.Ring;
                    if (i == 0 && !feet || old == fresh || fresh.kind == Arsenal.Kind.Boots && fresh.tier >= 11 && !r.Final) continue;
                    double lack = fresh.minerals+System.Math.Max(0,fresh.gas-tank)*(double)Rules.GasPrice-purse;
                    if (lack > 4*(purse+200)) continue;
                    bool twin = false;
                    for (int j=0; j<plan.Length; j++)
                        if (j != i && plan[j] >= 0 && !fresh.Stacks && Arsenal.Items[plan[j]].kind == fresh.kind) twin = true;
                    if (twin) continue;
                    plan.CopyTo(trial,0);
                    trial[i] = fresh.id;
                    float gain = Worth(trial)-now;
                    if (gain < .004f) continue;
                    double cost = System.Math.Max(0,fresh.minerals-(old?.minerals ?? 0))+System.Math.Max(0,fresh.gas-(old?.gas ?? 0))*(double)Rules.GasPrice;
                    float rate = gain/(float)System.Math.Pow(cost+20,.35);
                    if (lack <= 0) { if (rate > top) { top = rate; slot = i; item = fresh.id; } }
                    else if (gain > .12f && rate > hope) { hope = rate; wish = money+lack; }
                }
            }
            if (slot < 0) break;
            var bought = Arsenal.Items[item];
            if (plan[slot] >= 0) { money += Arsenal.Items[plan[slot]].minerals; gas += Arsenal.Items[plan[slot]].gas; }
            money -= bought.minerals;
            gas -= bought.gas;
            while (gas < 0) { gas++; money -= Rules.GasPrice; }
            plan[slot] = item;
            now = Worth(plan);
        }
        for (int i=0; i<plan.Length; i++) if (r.bag[i] >= 0 && r.bag[i] != plan[i]) Say(true,Duel.SellSlot+i,0);
        // Feet first: they may only use the first slot when it is free.
        for (int i=0; i<plan.Length; i++)
        {
            if (plan[i] < 0 || r.bag[i] == plan[i]) continue;
            var fresh = Arsenal.Items[plan[i]];
            // A refused trade changes nothing: stop asking.
            for (double had=-1; r.gas < fresh.gas && r.credits >= Rules.GasPrice && r.gas != had; ) { had = r.gas; Say(true,Duel.BuyGas,0); }
            Say(true,Duel.ItemOp+plan[i],0);
        }
        // Never leave a fight for pennies.
        wish = System.Math.Min(System.Math.Max(wish,r.credits+r.Wealth*.15+60),r.credits+r.Wealth*.4+100);
    }
}
