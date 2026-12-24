using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Hunter half of the economy: two currencies and a six-slot bag.</summary>
public sealed partial class Rules
{
    public const float HunterSpeed = 3.75f;
    public const int GasPrice = 64000;
    public double credits = 100;
    public long gas;
    /// <summary>Item ids, -1 when empty. Slot 0 only takes boots and rings.</summary>
    public readonly int[] bag = { -1,-1,-1,-1,-1,-1 };
    // Set per arena by HunterInit.
    public float baseSpeed = HunterSpeed, baseSight = 9.5f, scanBase = 13;

    public float Speed { get; private set; } = HunterSpeed;
    public float Damage { get; private set; } = 5;
    public float MaxHP { get; private set; } = Arsenal.BaseLife;
    /// <summary>Fraction of incoming damage that gets through the armor.</summary>
    public float Taken { get; private set; } = 1;
    public float Regen { get; private set; }
    public float Interval { get; private set; } = Arsenal.BasePeriod;
    public float Sight { get; private set; } = 10.5f;
    /// <summary>Cloaked units this close are visible.</summary>
    public float Detect { get; private set; } = NearSight;
    /// <summary>Every Zealot sees through a cloak this close: a step beyond the reach of its blades.</summary>
    public const float NearSight = 2.6f;
    /// <summary>Second scan granted by magic boots or the last ring. Radius 0: not owned.</summary>
    public float Scan2Radius { get; private set; }
    public float Scan2Delay { get; private set; } = 30;
    public float Immunity { get; private set; } = 12;
    public bool Final { get; private set; }
    /// <summary>Game speed mode 0-2: faster games pay and hit 25% or 50% harder.</summary>
    public int pace;
    public float ScanRadius => scanBase;
    public float ScanDelay => 25;

    // Highest tier carried per category, 0 when none.
    readonly int[] best = new int[7];
    public int Tier(Arsenal.Kind kind) => best[(int)kind];
    public int weapon => Tier(Arsenal.Kind.Blade);
    public int gloves => Tier(Arsenal.Kind.Gloves);
    public int armor => Tier(Arsenal.Kind.Armor);
    public int boots => Tier(Arsenal.Kind.Boots);

    public void Refresh()
    {
        Array.Clear(best,0,best.Length);
        double damage = 5, life = Arsenal.BaseLife, regen = 0;
        bool swift = false;
        Final = false;
        foreach (int id in bag)
        {
            if (id < 0) continue;
            var item = Arsenal.Items[id];
            best[(int)item.kind] = Math.Max(best[(int)item.kind],item.tier);
            if (item.kind == Arsenal.Kind.Blade)
            {
                damage += item.power;
                swift |= item.swift;
                Final |= id == Arsenal.FinalBlade;
            }
            else if (item.kind == Arsenal.Kind.Amulet) life += item.power;
            else if (item.kind == Arsenal.Kind.Regen) regen += item.power;
        }
        if (Tier(Arsenal.Kind.Regen) == 12)
        {
            // The last potion switches every lesser one off.
            regen = 0;
            foreach (int id in bag)
                if (id >= 0 && Arsenal.Items[id].kind == Arsenal.Kind.Regen && Arsenal.Items[id].tier == 12) regen += Arsenal.Items[id].power;
        }
        double bonus = Math.Floor(damage*.25*pace);
        Damage = (float)Math.Min(damage+bonus < Arsenal.DamageCap ? damage+bonus : damage,Arsenal.DamageCap);
        MaxHP = (float)Math.Min(life,Arsenal.LifeCap);
        Regen = (float)regen;
        var shoes = Arsenal.Get(Arsenal.Kind.Boots,boots);
        var ring = Arsenal.Get(Arsenal.Kind.Ring,Tier(Arsenal.Kind.Ring));
        var hands = Arsenal.Get(Arsenal.Kind.Gloves,gloves);
        var plate = Arsenal.Get(Arsenal.Kind.Armor,armor);
        Taken = plate?.power ?? 1;
        Interval = (Final ? .3f : Arsenal.BasePeriod) / (swift ? 5 : hands?.power ?? 1);
        Speed = baseSpeed + (shoes?.power ?? 0) + (Final ? .25f : 0) + (pace == 1 ? .25f : pace == 2 ? .75f : 0);
        Sight = baseSight + (ring?.sight ?? 1) + (shoes?.sight ?? 0);
        Detect = Math.Max(NearSight,Math.Max(ring?.detect ?? 0,shoes?.detect ?? 0));
        Scan2Radius = Math.Max(ring?.scan ?? 0,shoes?.scan ?? 0);
        Scan2Delay = shoes != null && shoes.scan > 0 ? shoes.scanWait : 30;
        int level = boots == 0 ? 0 : boots == 1 ? 1 : boots + 2;
        Immunity = level == 0 ? 12 : 15 + (level-1)*.5f;
    }

    public int Free(Arsenal.Kind kind)
    {
        bool feet = kind == Arsenal.Kind.Boots || kind == Arsenal.Kind.Ring;
        for (int i = feet ? 0 : 1; i < bag.Length; i++) if (bag[i] < 0) return i;
        return -1;
    }
    /// <summary>Would this carried item stop counting once the new one is bought?</summary>
    public static bool Replaces(Arsenal.Item fresh, Arsenal.Item old) =>
        fresh.kind == old.kind && !fresh.Stacks && old.tier < fresh.tier ||
        fresh.kind == Arsenal.Kind.Blade && fresh.swift && old.kind == Arsenal.Kind.Gloves;

    /// <summary>Why the item cannot be bought now, or "" when it can. Outclassed gear is traded in at full value.</summary>
    public string Refuse(int id)
    {
        if ((uint)id >= Arsenal.Items.Length) return "Not sold here";
        var item = Arsenal.Items[id];
        double money = credits;
        long vespene = gas;
        bool room = Free(item.kind) >= 0, feet = item.kind == Arsenal.Kind.Boots || item.kind == Arsenal.Kind.Ring;
        for (int i=0; i<bag.Length; i++)
        {
            if (bag[i] < 0) continue;
            var old = Arsenal.Items[bag[i]];
            if (!item.Stacks && old.kind == item.kind && old.tier >= item.tier && !(item.kind == Arsenal.Kind.Regen && old.tier == 12))
                return "Already carrying "+(old.tier == item.tier ? "it" : "better");
            if (item.kind == Arsenal.Kind.Regen && item.tier < 12 && old.kind == item.kind && old.tier == 12) return "Already carrying better";
            if (item.kind == Arsenal.Kind.Gloves && old.swift) return "Your blade is already faster";
            if (!Replaces(item,old)) continue;
            money += old.minerals;
            vespene += old.gas;
            if (feet || i > 0) room = true;
        }
        if (item.tier >= 11 && item.kind == Arsenal.Kind.Boots && !Final) return "Requires the Final Blade";
        if (money < item.minerals) return "Need minerals";
        if (vespene < item.gas) return "Need gas";
        return room ? "" : "Bag is full";
    }

    public bool Buy(Arsenal.Item item)
    {
        if (Refuse(item.id) != "") return false;
        for (int i=0; i<bag.Length; i++)
            if (bag[i] >= 0 && Replaces(item,Arsenal.Items[bag[i]])) Sell(i);
        credits -= item.minerals;
        gas -= item.gas;
        bag[Free(item.kind)] = item.id;
        Refresh();
        return true;
    }

    public bool Sell(int slot)
    {
        if ((uint)slot >= bag.Length || bag[slot] < 0) return false;
        var item = Arsenal.Items[bag[slot]];
        credits += item.minerals;
        gas += item.gas;
        bag[slot] = -1;
        Refresh();
        return true;
    }
    /// <summary>Everything the hunter owns, in minerals.</summary>
    public double Wealth
    {
        get
        {
            double sum = credits + (double)gas*GasPrice;
            foreach (int id in bag) if (id >= 0) sum += Arsenal.Items[id].minerals + (double)Arsenal.Items[id].gas*GasPrice;
            return sum;
        }
    }

    // One-button purchase of the next tier: 0 blade, 1 armor, 2 boots, 3 gloves.
    static readonly Arsenal.Kind[] quick = { Arsenal.Kind.Blade,Arsenal.Kind.Armor,Arsenal.Kind.Boots,Arsenal.Kind.Gloves };
    public Arsenal.Item Next(int slot) => (uint)slot < quick.Length ? Arsenal.Get(quick[slot],Tier(quick[slot])+1) : null;
    public int Price(int slot)
    {
        var item = Next(slot);
        return item == null ? int.MaxValue : item.gas > 0 ? (int)Math.Min(int.MaxValue,(long)item.gas*GasPrice) : item.minerals;
    }
    public string BootName => Arsenal.Get(Arsenal.Kind.Boots,Math.Max(1,boots)).name;
}

public partial class Duel
{
    // Hunter ops. Buying is ItemOp+id, selling slot i is SellSlot+i.
    public const int ItemOp = 384, SellSlot = 192, SellAll = 200, BuyGas = 201, BuyGas10 = 202, Shadow = 203, BootScan = 204;
    public const float ShopRange = 7, ShelterRange = 5.9f;

    public const float DashTime = 5;
    public float immune, dash;
    public float HuntSpeed => (rules.Speed + (dash > 0 ? 1 : 0)) * (stealth > 0 && !steady ? 1.5f : 1);
    /// <summary>Speed arrows: walking onto one gives +1 speed for DashTime. pads holds the centres of padAreas.</summary>
    public readonly List<Vector2> pads = new();
    public readonly List<Rect> padAreas = new();
    int onPad = -1;
    float mend, wage;
    /// <summary>Minerals the hunter ever earned.</summary>
    public double hunterIncome;
    public bool AtShop => Vector2.Distance(hunter.p,home) <= ShopRange;
    /// <summary>The shop heals and shields the hunter this close to it.</summary>
    public bool Sheltered => Vector2.Distance(hunter.p,home) <= ShelterRange;

    void HunterInit()
    {
        // Map 9 of the source: the three small arenas joined, with a faster hunter.
        if (home == centers[5]) rules.baseSpeed = 4.5f;
        if (home == centers[3])
        {
            rules.baseSpeed = 4.75f;
            rules.baseSight = 13;
            rules.scanBase = 17;
            rules.bag[0] = Arsenal.Get(Arsenal.Kind.Boots,1).id;
        }
        foreach (var area in Arrows(Array.IndexOf(centers,home))) { padAreas.Add(area); pads.Add(area.center); }
        rules.Refresh();
        hunter.hp = rules.MaxHP;
    }

    // Speed regions of the source map as x, y, right, top: 1-4 on the outer lanes of the joined arena, 5-13 on the Triplefield.
    static readonly float[] laneArrows = {
        79.6f,193.5f,88.2f,202.9f, 80.2f,216.8f,88.8f,226.2f, 160.3f,214.3f,168.8f,223.8f, 160.1f,184.7f,168.7f,194.2f },
        fieldArrows = {
        56.2f,109.8f,61.4f,116.7f, 56.7f,75.6f,78.3f,82.8f, 57.9f,30.8f,64.1f,47.9f,
        158f,39.6f,164.4f,47.2f, 164.5f,53.9f,186.8f,58.4f, 185.2f,88.2f,206.5f,96f,
        163f,115.8f,180.1f,124.2f, 117.8f,36.6f,122.7f,47.6f, 86.8f,53.9f,109.1f,58.4f };
    /// <summary>Where the speed arrows of an arena lie. World builds a platform on each.</summary>
    public static IEnumerable<Rect> Arrows(int arena)
    {
        var r = arena == 5 ? laneArrows : arena == 3 ? fieldArrows : Array.Empty<float>();
        for (int i=0; i<r.Length; i+=4) yield return Rect.MinMaxRect(r[i],r[i+1],r[i+2],r[i+3]);
    }

    // Changing gear keeps the life percentage, as the source's life items do.
    bool Regear(Func<bool> change)
    {
        float part = hunter.hp/rules.MaxHP;
        if (!change()) return false;
        hunter.hp = Mathf.Max(1,part*rules.MaxHP);
        return true;
    }

    bool HunterOrder(int op, int cell)
    {
        if (op >= 10 && op <= 13)
        {
            var next = rules.Next(op-10);
            return next != null && HunterOrder(ItemOp+next.id,cell);
        }
        if (op >= 70 && op <= 72 || op == Shadow || op == BootScan) return HunterCast(op,cell);
        bool done = false;
        if (AtShop)
        {
            if (op >= ItemOp && op-ItemOp < Arsenal.Items.Length)
            {
                var item = Arsenal.Items[op-ItemOp];
                done = Regear(() => rules.Buy(item));
                if (done) Raise(Fx.Purchased,hunter.p,hunter,item.gas > 0 ? item.gas : item.minerals,item.id,true);
            }
            else if (op >= SellSlot && op < SellSlot+Arsenal.Slots)
            {
                int id = rules.bag[op-SellSlot];
                done = Regear(() => rules.Sell(op-SellSlot));
                if (done) Raise(Fx.Trade,hunter.p,hunter,0,id,true);
            }
            else if (op == SellAll || op == 73)
            {
                done = Regear(() => {
                    bool any = false;
                    for (int i=0; i<Arsenal.Slots; i++) any |= rules.Sell(i);
                    return any;
                });
                if (done) Raise(Fx.Trade,hunter.p,hunter,0,-1,true);
            }
        }
        if (op == BuyGas || op == BuyGas10)
        {
            int n = op == BuyGas ? 1 : 10;
            if (AtShop && rules.credits >= (double)n*Rules.GasPrice)
            {
                rules.credits -= (double)n*Rules.GasPrice;
                rules.gas += n;
                Raise(Fx.Trade,hunter.p,hunter,n,-2,true);
                done = true;
            }
        }
        if (!done) Raise(Fx.Denied,hunter.p,hunter,0,op,true);
        return done;
    }

    public void HunterEarn(double minerals, double vespene, Vector2 at)
    {
        rules.credits += minerals;
        rules.gas += (long)vespene;
        hunterIncome += minerals;
    }

    /// <summary>All damage to the hunter passes here. Returns the life lost.</summary>
    float HurtHunter(float raw, Unit source)
    {
        if (winner != 0 || hunter.hp <= 0 || raw <= 0 || Spared(hunter)) return 0;
        float damage = Mathf.Min(hunter.hp,raw*rules.Taken*(Sheltered ? .0005f : 1));
        hunter.hp -= damage;
        hurt = time;
        Raise(Fx.Hit,hunter.p,hunter,damage,-2,false,source?.p,source);
        if (hunter.hp > 0) return damage;
        hunter.hp = 0;
        Raise(Fx.Killed,hunter.p,hunter,0,-2,true,null,source);
        Win(1);
        return damage;
    }
    /// <summary>Last time the hunter lost life.</summary>
    public float hurt = -99;

    void HunterStep()
    {
        if (rules.pace != pace) { rules.pace = pace; rules.Refresh(); }
        if (!active || winner != 0) return;
        wage += dt;
        while (wage >= .9999f) { wage -= 1; HunterEarn(1,0,hunter.p); }
        if (rules.Regen > 0) hunter.hp = Mathf.Min(rules.MaxHP,hunter.hp+dt*rules.Regen);
        mend -= dt;
        if (Sheltered && mend <= 0)
        {
            mend = .4167f+Mathf.Max(mend,-dt);
            if (hunter.hp < rules.MaxHP)
            {
                float gain = Mathf.Min(rules.MaxHP-hunter.hp,rules.MaxHP*.1f);
                hunter.hp += gain;
                Raise(Fx.Heal,hunter.p,hunter,gain,0,true);
            }
        }
        dash = Decay(dash);
        if (prison > 0) return;
        hunter.reload = Mathf.Max(hunter.reload-dt,-dt);
        Move(hunter,HuntSpeed);
        int here = -1;
        for (int i=0; i<padAreas.Count; i++) if (padAreas[i].Contains(hunter.p)) { here = i; break; }
        if (here >= 0 && here != onPad)
        {
            dash = DashTime;
            Raise(Fx.Ability,hunter.p,hunter,DashTime,0,true);
        }
        onPad = here;
        for (int blows=0; hunter.reload <= 0 && blows < 2 && winner == 0; blows++) if (!Strike()) break;
    }

    const float Reach = 1.65f;
    Unit Victim()
    {
        // A cloaked hunter on a plain move order does not give itself away.
        bool travelling = hunter.path.Count > 0 && hunter.action == 1 && hunter.target < 0;
        if (travelling && stealth > 0 && !steady) return null;
        var guard=Screen(Reach);if(guard!=null)return guard;
        if (runner.hp > 0 && Visible(runner,true) && !Warded(runner) && Sight(hunter.p,runner.p,Reach)) return runner;
        if (hunter.target >= 0 && buildings.TryGetValue(hunter.target,out var chosen) && Visible(chosen,true) && !Warded(chosen) && Near(hunter.p,chosen,Reach)) return chosen;
        foreach (var u in Prey())
            if (u != runner && u.hp > 0 && Visible(u,true) && !Warded(u) && Sight(hunter.p,u.p,Reach)) return u;
        Unit found = null;
        int cell = 0;
        float score = float.MaxValue;
        foreach (var pair in buildings)
        {
            var b = pair.Value;
            float far = (b.p-hunter.p).sqrMagnitude + (b.kind == 1 ? 10 : 0);
            // The cell breaks ties, so the choice never depends on dictionary order.
            if (far > score || far == score && pair.Key > cell || Warded(b) || !Visible(b,true) || !Near(hunter.p,b,Reach)) continue;
            found = b; score = far; cell = pair.Key;
        }
        return found;
    }

    bool Strike()
    {
        var victim = Victim();
        if (victim == null) return false;
        if (!steady) stealth = 0;
        hunter.reload += rules.Interval;
        hunter.shot = victim.p;
        float damage = rules.Damage;
        Raise(Fx.Shot,hunter.p,hunter,damage,-2,true,victim.p,victim);
        // The Final Blade adds a second cut worth 260,000 plus half the target's full life.
        float blow = rules.Final ? damage+260000+.5f*(victim.kind >= 0 ? MaxLife(victim) : victim.hp) : damage;
        if (!Spared(victim)) HurtField(victim,blow,hunter);
        // Every blow pays its damage, even beyond what the victim had left.
        double pay = damage;
        bool massive = victim.kind == 0 || victim.kind == 9 || victim.kind == -4 || victim.kind == -5 && victim.level < 3;
        if (victim.hp <= 0 && (massive || damage >= 32000)) pay += damage;
        HunterEarn(pay,0,victim.p);
        Raise(Fx.Income,victim.p,hunter,(float)pay,0,true);
        return true;
    }
}
