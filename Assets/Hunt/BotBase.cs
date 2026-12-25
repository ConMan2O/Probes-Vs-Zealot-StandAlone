using System.Collections.Generic;
using UnityEngine;

// The runner's economy and its fortress.
public sealed partial class Bot
{
    void Base(Duel d)
    {
        var u = d.runner;
        var v = Bus(d);
        bool walled = Walled(d);
        note = fort != null ? walled ? "fort" : "wall" : "camp";
        if (v != null)
        {
            // Keep the vehicle within boarding range.
            if (v.path.Count == 0 && Vector2.Distance(v.p,u.p) > 2.3f && d.time-steer > 1) Steer(d,v,Far(Post,u.p) < 3 ? Post : Route.Cell(u.p));
            if (level > 0 && d.Used >= 4) Load(d,v);
        }
        // Back to work: dear miners that rode along get out, survivors of a wreck stop standing around.
        if (!alarmed) foreach (var w in d.workers)
        {
            if (w.carrier != null && w.level > 3 && Far(Post,w.carrier.p) < 4) { Say(false,187,w.id); break; }
            if (w.carrier == null && w.held && w.screenUntil < d.time) { Say(false,180,w.id); break; }
        }
        if (d.doom <= 0 && d.ore >= Duel.DoomPrice && Cell(d,5) >= 0) Say(false,91,Cell(d,5));
        Yard();
        bool aboard = d.ride != null, closing = false;
        bool working = Working(d);
        if (fort != null)
        {
            Guard(d,walled);
            closing = Walls(d,working);
        }
        else if (!working && d.time > fortTry && Ahead(d)) return;
        for (int i=0; !closing && i<(level == 0 ? 1 : 4) && Grow(d,Working(d)); i++) { }
        Produce(d);
        Sortie(d);
        if (aboard)
        {
            if (onFoot > d.time && Quiet(d)) { Say(false,176,0); settled = d.time; }
            return;
        }
        if (working || u.action == 6 || u.path.Count > 0) { settled = d.time; return; }
        // Waiting is safer inside the vehicle.
        if (level > 0 && v != null && fort == null && d.active && onFoot < d.time && d.time-settled > 1 && !Hurt(d,v))
        { Join(d,v); return; }
        if (Far(Post,u.p) > 2.4f) Say(false,1,Post);
    }

    float onFoot;
    bool Quiet(Duel d) => !d.active || d.time-foeSeen > 3 || Vector2.Distance(foeAt,d.runner.p) > 16;
    // The runner mends its vehicle from outside.
    bool Hurt(Duel d, Duel.Unit v) => v.hp < Duel.MaxLife(v)*.9f && Quiet(d) && d.time-foeSeen > 6;
    bool Working(Duel d) => d.runner.action >= 256 && d.runner.action < 512 && d.runner.path.Count > 0 || busy > d.time;

    // ---- placing ----

    // Level ground around the post that can be walked to.
    readonly HashSet<int> yard = new();
    readonly Queue<int> spread = new();
    int yardOf = -1;
    void Yard()
    {
        int post = Post;
        if (yardOf == post) return;
        yardOf = post;
        yard.Clear(); spread.Clear();
        yard.Add(post); spread.Enqueue(post);
        float height = Duel.H(Route.At(post));
        while (spread.Count > 0)
        {
            int a = spread.Dequeue(), x = a&255, y = a>>8;
            for (int s=0; s<4; s++)
            {
                int b = a+(s == 0 ? 1 : s == 1 ? -1 : s == 2 ? 256 : -256);
                if (yard.Contains(b) || Far(b,Route.At(post)) > 13 || !World.CanStep(x,y,b&255,b>>8) || Mathf.Abs(Duel.H(Route.At(b))-height) > .1f) continue;
                yard.Add(b); spread.Enqueue(b);
            }
        }
    }

    bool Free(Duel d, int plan, int cell, bool lanes)
    {
        if (!d.Footprint(plan,cell)) return false;
        int size = Duel.Width(plan), start = Duel.Corner(cell,size);
        for (int y=-1; y<=size; y++) for (int x=-1; x<=size; x++)
        {
            int c = start+x+256*y;
            if ((uint)c > 65535) return false;
            bool rim = x < 0 || y < 0 || x == size || y == size;
            if (rim ? lanes && (d.buildings.ContainsKey(c) || d.Anchor(c) != c) : map.bank[c] > 0) return false;
            if (!rim && fort != null && !fort.inside.Contains(c)) return false;
        }
        return true;
    }

    int Spot(Duel d, int plan, Vector2 near, int radius = 9)
    {
        int middle = Route.Cell(near), best = -1, size = Duel.Width(plan);
        float top = float.MaxValue, height = Duel.H(Route.At(Post));
        Vector2 post = Route.At(Post);
        for (int y=-radius; y<=radius; y++) for (int x=-radius; x<=radius; x++)
        {
            int cx = (middle&255)+x, cy = (middle>>8)+y, c = cx+256*cy;
            if ((uint)cx > 255 || (uint)cy > 255 || !yard.Contains(c)) continue;
            Vector2 p = Duel.Center(c,size);
            float score = (p-near).sqrMagnitude;
            if (score >= top || Mathf.Abs(Duel.H(p)-height) > .1f || barred.TryGetValue(c,out float until) && until > d.time) continue;
            // The runner and its truck wait at the post.
            if (Mathf.Max(Mathf.Abs(p.x-post.x),Mathf.Abs(p.y-post.y)) < size*.5f+1.6f) continue;
            if (!Free(d,plan,c,true)) continue;
            top = score; best = c;
        }
        return best;
    }

    readonly Dictionary<int,float> barred = new();
    int balked = -1, balks;
    bool PutAt(Duel d, int plan, int cell)
    {
        if (cell < 0) return false;
        // Aboard: ask to get out first.
        if (d.ride != null) { onFoot = d.time+1.5f; return false; }
        int before = d.buildings.Count;
        Say(false,Duel.PlanBase+plan,cell);
        if (d.buildings.Count > before) return true;
        if (d.runner.path.Count > 0 && d.runner.action >= 256) { busy = d.time+.25f; return true; }
        // Somebody stands on the plot. After a few tries look for another one.
        if (cell != balked) { balked = cell; balks = 0; }
        if (++balks > 4) { barred[cell] = d.time+45; balks = 0; }
        int aside = Far(Post,d.runner.p) > 1 ? Post : Post+(random.Next(3)-1)*2+512*(random.Next(3)-1);
        Say(false,1,aside);
        busy = d.time+.8f;
        return false;
    }
    bool Put(Duel d, int plan, Vector2 near) => d.Requirement(plan) == "" && PutAt(d,plan,Spot(d,plan,near));

    // Middle of the mineral cells around the base.
    Vector2 Field(Duel d)
    {
        Vector2 sum = default, post = Route.At(Post);
        int n = 0;
        for (int y=-8; y<=8; y++) for (int x=-8; x<=8; x++)
        {
            int c = Post+x+256*y;
            if ((uint)c > 65535 || map.bank[c] == 0 || Mathf.Abs(Duel.H(Route.At(c))-Duel.H(post)) > .1f) continue;
            float w = 1/(4f+x*x+y*y);
            sum += Route.At(c)*w*1000; n += (int)(w*1000);
        }
        return n == 0 ? post : Vector2.Lerp(sum/n,post,.35f);
    }

    // ---- economy ----

    static double Income(Duel d)
    {
        double sum = 0;
        foreach (var b in d.buildings.Values)
            if (b.build <= 0) sum += b.kind == 0 ? d.GasRate(b.level) : b.kind == 9 ? b.yieldRate : 0;
        return sum*d.GasMultiplier;
    }
    static double OreRate(Duel d)
    {
        double sum = 0;
        foreach (var w in d.workers) if (d.Mining(w)) sum += w.yieldRate;
        return sum;
    }

    bool Upgrade(Duel d, Duel.Unit b)
    {
        if (b == null || b.build > 0 || b.upgrade > 0 || b.level >= Rules.Limit(b.kind)) return false;
        double lack = Rules.OreCost(b.kind,b.level+1)-d.ore;
        int market = Cell(d,3);
        // A few missing minerals are worth buying.
        if (lack > 0 && lack <= (d.rules.minerals > 20000 ? 600 : 260) && market >= 0 && d.buildings[market].build <= 0 && Rules.Cost(b.kind,b.level+1) <= d.rules.minerals*.8)
        {
            bool big = lack > 60 && d.marketCD <= 0;
            if (d.BuyPrice(big ? 1 : 0) < d.rules.minerals*.8 && d.BuyRate < 2500) Say(false,big ? 77 : 76,market);
        }
        if (!d.CanUpgrade(b)) return false;
        Say(false,5,Route.Cell(b.p));
        return b.upgrade > 0;
    }

    // Next step on the way to a better generator: the generator, or what it requires.
    bool Generator(Duel d, Duel.Unit gen, bool working, out double price)
    {
        price = 0;
        Vector2 post = Route.At(Post);
        if (gen == null)
        {
            if (working) return false;
            return Put(d,0,post);
        }
        if (gen.level >= Rules.Limit(0) || gen.build > 0 || gen.upgrade > 0) return false;
        string tech = d.UpgradeTech(0,gen.level+1);
        if (tech != "")
        {
            // A milestone asks for miners first.
            var need = Duel.Foreman(gen.level+1);
            price = Duel.Wages[need.tier-1];
            var depot = Depot(d,false);
            int op = 81+need.tier, coming = d.Crew(need.tier);
            foreach (var b in d.buildings.Values) foreach (int o in b.queue) if (o == op) coming++;
            if (depot == null || depot.build > 0 || coming >= need.count || depot.queue.Count > 1) { price = 0; return false; }
            if (d.TrainNeed(op) == "Supply blocked")
            {
                // All places taken: the weakest makes room once its successor is paid for.
                Duel.Unit weak = null;
                foreach (var w in d.workers) if (w.level < need.tier && (weak == null || w.level < weak.level)) weak = w;
                price = 0;
                if (weak == null || d.rules.minerals < Duel.Wages[need.tier-1]) return false;
                Say(false,186,weak.id);
            }
            if (d.TrainNeed(op) != "") return false;
            Say(false,op,Route.Cell(depot.p));
            return true;
        }
        price = Rules.Cost(0,gen.level+1);
        return Upgrade(d,gen);
    }
    Duel.Unit Depot(Duel d, bool here)
    {
        Duel.Unit best = null;
        foreach (var b in d.buildings.Values)
            if (b.kind == 4 && (!here || Far(Post,b.p) < 13) && (best == null || b.build <= 0 && b.queue.Count < best.queue.Count)) best = b;
        return best;
    }

    /// <summary>The miners can pay for Doom within the next half hour.</summary>
    static bool Saving(Duel d) => d.ore+1800*OreRate(d) > Duel.DoomPrice;

    float cleared;
    /// <summary>Doom is nearly paid for and only the Library is missing.</summary>
    static bool Shelf(Duel d) => d.ore > Duel.DoomPrice*.8 && Cell(d,5) < 0;
    // One purchase. True when something was bought.
    bool Grow(Duel d, bool working)
    {
        double gas = d.rules.minerals, income = Income(d);
        int g = Cell(d,0);
        var gen = g < 0 ? null : d.buildings[g];
        if (gen == null && !d.sacrificed) return Generator(d,gen,working,out _);
        int tier = gen?.level ?? Rules.Limit(0);
        var depot = Depot(d,true);
        if (depot == null && tier >= 1 && !working)
        {
            if (gas < 256) return false;
            return Put(d,4,Field(d));
        }
        bool ready = depot != null && depot.build <= 0;
        int crew = 0;
        foreach (var w in d.workers) if (w.carrier == null) crew++;
        // A new base needs its first miner before anything dear.
        if (ready && crew == 0 && gas < 512 && depot.queue.Count == 0) return false;
        if (Shelf(d) && !working)
        {
            if (Put(d,5,Route.At(Post))) return true;
            // No room for the Library: something smaller in the way goes.
            if (busy <= d.time && onFoot <= d.time && d.ride == null && d.time > cleared)
            {
                cleared = d.time+4;
                Duel.Unit spare = null;
                foreach (var b in d.buildings.Values)
                    if ((b.kind == 2 || b.kind == 7) && b.build <= 0 && !b.sacred && (spare == null || Far(Post,b.p) < Far(Post,spare.p))) spare = b;
                if (spare != null) Say(false,150,Route.Cell(spare.p));
            }
            return false;
        }
        // Coin in the bank calls for turrets, and those for a better market.
        int stall = Cell(d,3);
        if (level > 0 && gas > 900 && stall < 0 && !working) return Put(d,3,Route.At(Post));
        if (level > 0 && stall >= 0 && (gas > 2200 && d.buildings[stall].level < 2 || gas > 7000 && d.buildings[stall].level < 3)) return Upgrade(d,d.buildings[stall]);
        if (gen != null && tier < Rules.Limit(0) && gen.upgrade <= 0 && Share(0))
        {
            if (Generator(d,gen,working,out double price)) { spent[0] += price; return true; }
            if (price > gas && price < gas+income*60) return false;
        }
        return false;
    }

    int Hiring(Duel d, double gas, double income)
    {
        int crew = 0, cheap = 0, g = Cell(d,0), tier = g < 0 ? 3 : d.buildings[g].level;
        foreach (var w in d.workers) if (w.carrier == null) { crew++; if (w.level < 5) cheap++; }
        if (tier < 1) return -1;
        int free = d.Supply-d.Used;
        if (free <= 0) return -1;
        double rate = OreRate(d);
        // The best miner the purse allows. Dear ones wait until the generator is strong.
        int pick = -1;
        double purse = gas*(rate < 30 ? .95 : fort != null ? .5 : .75);
        for (int i=0; i<9; i++)
            if (Duel.Wages[i] <= (i == 0 ? gas : purse) && d.TrainNeed(82+i) == "") pick = i;
        if (pick < 0) return -1;
        int screens = 0;
        foreach (var w in d.workers) if (w.level == 1) screens++;
        if (crew == 0) return Mathf.Min(pick,3);
        // Cheap crews cover the generator's minerals and the first mines.
        if (cheap < (tier < 3 ? 1 : tier < 4 ? 2 : 3) && pick < 4) return pick;
        if (level > 0 && tier >= 4 && screens < (pick >= 7 ? 0 : Screens)) return 0;
        // Seats are few: keep some for the best.
        int low = 0, mid = 0;
        foreach (var w in d.workers) if (w.level == 5) low++; else if (w.level == 6) mid++;
        if (pick == 4 && low >= 3 || pick == 5 && mid >= 3) return -1;
        if (pick >= 4 && (tier >= 5 || gas > 1.3*Duel.Wages[pick]) && crew < (pick >= 7 ? 99 : 13))
        {
            // Rather save for the next tier when it is close.
            if (pick < 7 && Duel.Wages[pick+1] < gas+income*(level == 2 ? 60 : 25) && rate > Duel.Yields[pick]) return -1;
            return pick;
        }
        return -1;
    }

    // All places taken and gas to spare: the weakest miner makes room for one that brings far more.
    void Promote(Duel d, double gas)
    {
        if (d.Supply > d.Used) return;
        int best = -1;
        bool star = false;
        foreach (var w in d.workers) star |= w.level == 9;
        for (int i=7; i<9; i++) if (Duel.Wages[i] <= gas*.4 && (i < 8 || !star)) best = i;
        if (best < 0) return;
        Duel.Unit weak = null;
        int low = 0, simple = 0;
        foreach (var w in d.workers) if (w.level == 1) simple++;
        foreach (var w in d.workers)
        {
            if (w.level < 5) low++;
            // Not a cheap one that would be hired again at once.
            if (w.level <= best && (w.level > 1 || best >= 7 || simple > Screens) && (weak == null || w.level < weak.level)) weak = w;
        }
        // A few cheap ones stay as a shield until the best are affordable.
        if (weak == null || best < 7 && weak.level < 5 && low <= Screens) return;
        Say(false,186,weak.id);
    }
    int Screens => level == 0 ? 0 : level == 1 ? 4 : 6;

    // Orders that need no runner: constructors, mines, vehicles.
    void Produce(Duel d)
    {
        var depot = Depot(d,false);
        if (depot == null || depot.build > 0) return;
        int cell = Route.Cell(depot.p);
        double gas = d.rules.minerals;
        if (depot.queue.Count == 0)
        {
            Promote(d,gas);
            int pick = Hiring(d,gas,Income(d));
            if (pick >= 0) { Say(false,82+pick,cell); return; }
        }
        int stall = Cell(d,3);
        if (fort != null && stall >= 0 && d.ore < 10500 && gas > 1.6*d.BuyPrice(2) && d.marketCD <= 0) Say(false,78,stall);
        // Replace a lost vehicle, or trade up once it is small change.
        bool any = false, train = false;
        foreach (var v in d.forces) if (v.kind == Duel.Transport) { any = true; train |= v.level == 3; }
        if (depot.queue.Count < 2 && (!any || !train && gas > 60000))
        {
            int op = gas > 60000 ? 156 : gas > (alarmed ? 4096 : 5000) ? 155 : 154;
            bool queued = false;
            foreach (var b in d.buildings.Values) foreach (int o in b.queue) queued |= o >= 154 && o <= 156;
            if (!queued && d.TrainNeed(op) == "") { Say(false,op,cell); return; }
        }
        // Minerals the next steps need stay in the bank.
        int g = Cell(d,0), tier = g < 0 ? 0 : d.buildings[g].level;
        double ore = d.ore-1, keep = tier > 0 && tier < Rules.Limit(0) && d.UpgradeTech(0,tier+1) == "" ? Rules.OreCost(0,tier+1) : 0;
        int mines = 0;
        foreach (var b in d.buildings.Values) if (b.kind == 9) mines++;
        if (mines < (level == 0 ? 1 : 2)) keep = 0;     // the first ones are for the eyes
        // Doom in sight: every mineral counts, and gas is plenty.
        if (Saving(d) && mines >= 4) return;
        double most = mines < 2 ? ore : (ore-keep)*(OreRate(d) > 12 && ore < 14000 ? .25 : .55);
        int plan = -1;
        foreach (int id in Duel.MinePlans) if (Duel.Plans[id].ore <= most && Duel.Plans[id].ore >= ore*.04) plan = id;
        if (plan < 0 || mines > 24+8*level) return;
        // Small change is better saved for a mine that matters.
        if (mines >= 5 && Duel.Plans[plan].ore < 20*OreRate(d)) return;
        Duel.Unit idle = null;
        int crews = 0;
        foreach (var u in d.forces) if (u.kind == Duel.Constructor) { crews++; if (u.action < 256) idle = u; }
        if (idle == null)
        {
            if (crews < 1+level && depot.queue.Count < 2 && !depot.queue.Contains(153) && d.TrainNeed(153) == "") Say(false,153,cell);
            return;
        }
        int at = MineSpot(d,plan,idle.p,mines);
        if (at >= 0) Say(false,Duel.PlanBase+plan,at);
    }

    // Small mines watch the ways to the base. Dear ones hide where the hunter has no reason to go.
    int MineSpot(Duel d, int plan, Vector2 from, int mines)
    {
        int best = -1;
        float top = float.MinValue;
        Vector2 post = Route.At(Post), toShop = (d.home-post).normalized;
        bool eyes = Duel.Plans[plan].tier < 6 && mines < 7;
        foreach (int point in map.points)
        {
            Vector2 p = Route.At(point);
            float base_ = Vector2.Distance(p,post), trip = Vector2.Distance(p,from);
            if (trip > 70 || Vector2.Distance(p,d.home) < 14) continue;
            float score = random.Next(level == 0 ? 24 : 8);
            if (eyes) score += 30-2*Mathf.Abs(base_-15)+8*Vector2.Dot((p-post).normalized,toShop);
            else score += 30*map.walk[point]/map.farthest-.35f*trip+(base_ < 9 ? -20 : 0);
            if (d.time-foeSeen < 40) score += .8f*Mathf.Min(25,Vector2.Distance(p,foeAt));
            float near = 99;
            foreach (var b in d.buildings.Values) if (b.kind == 9 || b.kind == 4) near = Mathf.Min(near,(b.p-p).sqrMagnitude);
            foreach (var u in d.forces) if (u.kind == Duel.Constructor && u.action >= 256) near = Mathf.Min(near,(Route.At(u.goal)-p).sqrMagnitude);
            if (near < 81) score -= 40;
            if (score <= top) continue;
            int cell = -1;
            var hold = fort; fort = null;
            for (int y=-2; y<=2 && cell<0; y++) for (int x=-2; x<=2 && cell<0; x++) if (Free(d,plan,point+x+256*y,true)) cell = point+x+256*y;
            fort = hold;
            if (cell < 0) continue;
            top = score; best = cell;
        }
        return best;
    }

    // ---- fortress ----

    // Is there enough to close a choke and out-shoot the hunter?
    bool Ahead(Duel d)
    {
        int g = Cell(d,0);
        if (g < 0 || level < 2 && d.buildings[g].level < 7-level || d.Count(3) == 0) return false;
        double purse = d.rules.minerals+Refund(d)*.8;
        float need = FoeLife(d)/(level == 2 ? 7 : 9), hold = FoeDps(d)*1.6f;
        int wall = 6;
        while (wall < 15 && (Duel_Life(wall)/Rules.RepairTime(1,wall) < hold || Duel_Life(wall) < 6*hold)) wall++;
        // The fort's market can still be raised.
        int gun = d.Count(3,3) > 0 || purse > 9000 ? 10 : d.Count(3,2) > 0 || purse > 1500 ? 6 : 4;
        if (d.ore > 12500) gun = 11;
        // The smallest turrets that do it, eight at most.
        while (gun > 3 && gun < 11 && Rules.TowerDamage(gun-1)*8 >= need) gun--;
        if (Rules.TowerDamage(gun)*8 < need) return false;
        double guns = System.Math.Ceiling(need/Rules.TowerDamage(gun))*Rules.TotalGas(2,gun);
        Fort best = null;
        float top = float.MinValue;
        foreach (var f in map.forts)
        {
            if (failed.Contains(f) || purse < f.walls.Count*Rules.TotalGas(1,wall)+guns) continue;
            float far = Vector2.Distance(Route.At(f.center),d.runner.p);
            // Walls take a moment: the hunter must not be there first.
            if (d.time-foeSeen < 12 && Far(f.center,foeAt) < far+14) continue;
            float score = Mathf.Min(f.room,320)*.06f+Mathf.Min(f.banks,20)-7*f.walls.Count-1.2f*Mathf.Max(0,f.span-6)-.25f*far+random.Next(8);
            if (d.time-foeSeen < 30) score += .4f*Mathf.Min(40,Far(f.center,foeAt))-(Far(f.center,foeAt) < 22 ? 50 : 0);
            if (score > top) { top = score; best = f; }
        }
        if (best == null)
        {
            // No choke in reach: enough turrets hold open ground against a weak hunter.
            if (level == 0 || !Quiet(d) || Far(Post,d.runner.p) > 5) return false;
            need = FoeLife(d)/3;
            gun = d.Count(3,3) > 0 ? 10 : d.Count(3,2) > 0 ? 6 : 4;
            while (gun > 3 && Rules.TowerDamage(gun-1)*8 >= need) gun--;
            if (Rules.TowerDamage(gun)*8 < need || System.Math.Ceiling(need/Rules.TowerDamage(gun))*Rules.TotalGas(2,gun) > d.rules.minerals) return false;
            best = new Fort { center=camp.center };
            best.inside.UnionWith(yard);
        }
        fort = best;
        forts++;
        System.Array.Clear(spent,0,3);
        if (Far(best.center,d.runner.p) < 9) return true;
        // Take the old base along.
        Say(false,74,0);
        alarmed = false;
        var v = Bus(d);
        if (v != null) { Load(d,v); Join(d,v); }
        return true;
    }
    static float Duel_Life(int tier) => Rules.HP(1,tier)/Rules.Armour(1,tier);
    static double Refund(Duel d)
    {
        double sum = 0;
        foreach (var b in d.buildings.Values) if (b.kind < 4 && b.build <= 0) sum += Rules.TotalGas(b.kind,b.level);
        return sum;
    }

    Duel.Unit WeakWall(Duel d)
    {
        Duel.Unit worst = null;
        float part = 2;
        foreach (int w in fort.walls)
            if (d.buildings.TryGetValue(w,out var b) && b.hp/Duel.MaxLife(b) < part) { part = b.hp/Duel.MaxLife(b); worst = b; }
        return worst;
    }

    // Spending inside a fort: does this purse deserve the next coin?
    readonly float[] idle = new float[3];
    bool Share(int purse)
    {
        if (fort == null) return true;
        double least = double.MaxValue, mine = 0;
        for (int i=0; i<3; i++)
        {
            double part = spent[i]/(i == 0 ? .45 : i == 1 ? .3 : .25);
            if (i == purse) mine = part;
            // A purse with nothing to buy does not hold the others back.
            if (idle[i] < match.time) least = System.Math.Min(least,part);
        }
        return mine <= least*1.5+600;
    }

    // Keep the walls up, trap the hunter in front of the turrets.
    void Guard(Duel d, bool walled)
    {
        var u = d.runner;
        if (Seeing(d) && d.primaryCD <= 0 && d.immune <= 0 && Vector2.Distance(foeAt,u.p) < 8)
        {
            float fire = -d.rules.Regen;
            foreach (var b in d.buildings.Values)
                if (b.kind == 2 && b.build <= 0 && Duel.Sight(b.p,foeAt,Rules.Reach(b.level))) fire += Rules.TowerDamage(b.level)/Rules.Period(b.level)*FoeTaken(d);
            if (foeHp < fire*(level == 0 ? 2.5f : 4)) Say(false,70,Route.Cell(foeAt));
        }
        if (!walled) return;
        var worst = WeakWall(d);
        if (worst != null && worst.build <= 0 && worst.hp < Duel.MaxLife(worst)*.97f && u.action != 6) Say(false,6,Route.Cell(worst.p));
    }

    // Founding and strengthening. True while nothing else may be bought.
    bool Walls(Duel d, bool working)
    {
        int gaps = 0, best = -1;
        float near = float.MaxValue;
        Duel.Unit thin = null, weak = null;
        foreach (int w in fort.walls)
        {
            if (d.buildings.TryGetValue(w,out var b))
            {
                if (b.build <= 0 && b.upgrade <= 0 && (thin == null || Rank(d,b) < Rank(d,thin))) thin = b;
                continue;
            }
            gaps++;
            float far = Far(w,d.runner.p);
            if (d.Footprint(1,w) && far < near) { near = far; best = w; }
        }
        double gas = d.rules.minerals, income = Income(d);
        int guns = 0;
        foreach (var b in d.buildings.Values)
        {
            if (b.kind != 2) continue;
            guns++;
            if (b.build <= 0 && b.upgrade <= 0 && (weak == null || b.level < weak.level)) weak = b;
        }
        if (gaps > 0)
        {
            if (working || best < 0) return best >= 0;
            int plan = 1;
            for (int id=15; id>=11; id--)
                if (gas > Duel.Plans[id].gas*gaps*1.4 && d.ore >= Duel.Plans[id].ore*gaps && d.Requirement(id) == "") { plan = id; break; }
            if (d.Requirement(plan) != "") return true;
            PutAt(d,plan,best);
            spent[1] += Duel.Plans[plan].gas;
            return true;
        }
        float hold = FoeDps(d);
        if (thin != null && d.UpgradeTech(1,thin.level+1) != "" || thin != null && Rules.OreCost(1,thin.level+1) > d.ore+260) idle[1] = d.time+5;
        if (thin != null)
        {
            float life = Duel_Life(thin.level)+Rules.Shield(thin.level);
            bool frail = life/Rules.RepairTime(1,thin.level)*.8f < hold || life < 6*hold;
            double price = Rules.Cost(1,thin.level+1);
            if ((frail || Share(1)) && Upgrade(d,thin)) { spent[1] += price; return false; }
            if (frail && d.time-thin.lastHurt < 8 && price < gas+income*12) return true;
        }
        // Library for the great turrets.
        if (Cell(d,5) < 0 && d.ore >= 512+(d.ore < 3000 ? 700 : 0) && !working && Cell(d,3) >= 0) Put(d,5,Route.At(Post));
        float want = FoeLife(d)/5;
        if (!Shelf(d) && (Share(2) || Defence(d) < want))
        {
            int most = Mathf.Min(14,3+level+(int)(d.time/240));
            if (weak != null && weak.level < 10)
            {
                double price = Rules.Cost(2,weak.level+1);
                if (Upgrade(d,weak)) { spent[2] += price; return false; }
                int market = Cell(d,3);
                if (d.UpgradeTech(2,weak.level+1) != "" && market >= 0) Upgrade(d,d.buildings[market]);
                if (Defence(d) < want && price > gas && price < gas+income*20) return true;
            }
            else if (guns >= most) idle[2] = d.time+5;
            int plan = d.ore > 45000 && d.Requirement(19) == "" ? 19 : d.Requirement(18) == "" ? 18 : 2;
            if (d.ore > (Saving(d) ? 6000000 : 2000000) && d.Count(2,13) < (Saving(d) ? 3 : 99) && d.Requirement(20) == "") plan = 20;
            if ((guns < most || plan > 17 && guns < most+6) && !working && gas > Duel.Plans[plan].gas)
            {
                int at = GunSpot(d,plan);
                if (at < 0)
                {
                    // Make room for a great turret.
                    if (plan > 17 && weak != null && weak.level < 11) { Say(false,150,Route.Cell(weak.p)); return false; }
                    idle[2] = d.time+5;
                }
                else if (PutAt(d,plan,at)) { spent[2] += Duel.Plans[plan].gas; return false; }
            }
        }
        return false;
    }
    // Walls rise evenly, except that the one under attack comes first.
    static float Rank(Duel d, Duel.Unit wall) => wall.level-(d.time-wall.lastHurt < 4 ? 20 : 0);

    // A plot that covers the walls with the least cover.
    int GunSpot(Duel d, int plan)
    {
        int bare = -1;
        float least = float.MaxValue;
        foreach (int w in fort.walls)
        {
            Vector2 p = Duel.Center(w,2);
            float cover = 0;
            foreach (var b in d.buildings.Values) if (b.kind == 2 && Duel.Sight(b.p,p,Rules.Reach(b.level)-2)) cover += Rules.TowerDamage(b.level);
            if (d.buildings.TryGetValue(w,out var wall) && d.time-wall.lastHurt < 20) cover *= .3f;
            if (cover < least) { least = cover; bare = w; }
        }
        Vector2 post = Route.At(Post);
        if (bare < 0) return Spot(d,plan,post+(d.home-post).normalized*2,8);
        Vector2 at = Duel.Center(bare,2);
        return Spot(d,plan,at+(post-at).normalized*3,5);
    }

    // Mercenaries finish what the turrets cannot reach.
    void Sortie(Duel d)
    {
        if (fort == null || level == 0 || d.time < sortie) return;
        sortie = d.time+2;
        int center = Cell(d,7);
        if (center < 0)
        {
            if (d.ore > 25000 && d.rules.minerals > 60000 && busy <= d.time) Put(d,7,Route.At(Post));
            return;
        }
        int crew = 0;
        foreach (var u in d.forces) if (u.kind == Duel.Merc) crew++;
        if (crew < 6+3*level && d.buildings[center].queue.Count < 2)
        {
            if (d.ore > 50000 && d.rules.minerals > 200000) { if (d.TrainNeed(93) == "") Say(false,93,center); }
            else if (d.ore > 27000 && d.rules.minerals > 50000 && crew < 6 && d.TrainNeed(92) == "") Say(false,92,center);
        }
        // March only with the force to kill what was last seen.
        if (crew*30000f*8 < FoeLife(d) || d.time-foeSeen > 20 || crew < 3) return;
        Say(false,166,0);
        foreach (var u in d.forces) if (u.kind == Duel.Merc) Say(false,167,u.id);
        Say(false,169,Route.Cell(foeAt));
    }
}
