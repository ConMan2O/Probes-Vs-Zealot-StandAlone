using System;
using System.Collections.Generic;
using System.Text;
using UnityEditor;
using UnityEngine;

/// <summary>Rule checks for the simulation. Runs in edit mode, touches no scene.</summary>
public static partial class SimTests
{
    // Same cell numbering as the simulation's own Route.
    static class Route
    {
        public static int Cell(Vector2 p) => Mathf.Clamp((int)p.x,0,255)+256*Mathf.Clamp((int)p.y,0,255);
        public static Vector2 At(int c) => new Vector2((c&255)+.5f,(c>>8)+.5f);
    }
    static StringBuilder log;
    static int passed, failed;

    [MenuItem("Nightfall/Run Simulation Tests")]
    static void Menu() => Debug.Log(Run());

    public static string Run()
    {
        log = new StringBuilder();
        passed = failed = 0;
        World.SetArena(1);          // the bounds that go with Duel(0)
        var tests = new Action[] { Tables, Travel, Lanes, Blueprints, Choke, Construct, Requirements, Income, Armour, Victory, Salvage, Pallets, Milestones, Trading, Crew,
            Scans, Arrows, Mining, AutoMiners, Rally, Fields, ShortWays, FieldAmounts, StepAside, Chokes,Walls, DropRally, CutCorners, JetPack, Hires, Riding, Convoy, Mending, Cloak, Sacrificed, Turrets, Doom, Gold, Guards, Determinism, BotEscape, BotFair, BotDuel, BotMaps, OpenMatches, Levels, Ranks, Careers, CareerFile, Cards };
        foreach (var test in tests)
        {
            try { test(); }
            catch (Exception e) { failed++; log.AppendLine("CRASH "+test.Method.Name+": "+e); }
        }
        string keys=Keys.SelfTest();Check("key table",keys=="",keys);
        World.SetArena(0);
        return (failed == 0 ? "ALL PASSED " : "FAILED ")+passed+" ok, "+failed+" bad\n"+log;
    }

    static void Check(string what, bool good, object got = null)
    {
        if (good) { passed++; return; }
        failed++;
        log.AppendLine("BAD  "+what+(got == null ? "" : "   got "+got));
    }
    static void Same(string what, double want, double got, double slack = .001) => Check(what+" = "+want,Math.Abs(want-got) <= slack,got);

    static Duel Fresh(double gas = 0, double ore = 0)
    {
        var d = new Duel(0);
        d.rules.minerals = gas;
        d.ore = ore;
        d.autoRepair = false;
        return d;
    }
    static void Wait(Duel d, float seconds) { for (int i = Mathf.RoundToInt(seconds/Duel.dt); i > 0 && d.winner == 0; i--) d.Step(); }
    static void Until(Duel d, float moment) { while (d.time < moment-.001f && d.winner == 0) d.Step(); }
    static int Free(Duel d,int plan=1)
    {
        int here = Route.Cell(d.runner.p);
        for (int r=2; r<=5; r++) for (int y=-r; y<=r; y++) for (int x=-r; x<=r; x++)
        {
            int c = here+x+256*y;
            if (Mathf.Max(Mathf.Abs(x),Mathf.Abs(y)) == r && d.Footprint(plan,c) && d.ClearSite(plan,c) && Duel.Sight(d.runner.p,Duel.Center(c,Duel.Width(plan)),5)) return c;
        }
        return -1;
    }
    static void Camp(Duel d)
    {
        // Walk away from the shop to open ground first.
        for (int r=8; r<40; r++) for (int a=0; a<24; a++)
        {
            var p = d.home+new Vector2(Mathf.Cos(a*Mathf.PI/12),Mathf.Sin(a*Mathf.PI/12))*r;
            int open = 0;
            for (int y=-3; y<=3; y++) for (int x=-3; x<=3; x++) if (World.Buildable((int)p.x+x,(int)p.y+y)) open++;
            if (open < 49) continue;
            d.runner.p = Route.At(Route.Cell(p));
            return;
        }
    }
    /// <summary>Order a building with the runner standing right beside the site, then put the runner back.</summary>
    static void Put(Duel d, int id, int cell)
    {
        if (cell < 0) return;
        var stood = d.runner.p; int size = Duel.Width(id), corner = cell-257*(size/2)-257;
        for (int y=0; y<size+2; y++) for (int x=0; x<size+2; x++)
        {
            if (x > 0 && y > 0 && x <= size && y <= size) continue;
            int c = corner+x+256*y;
            if (!World.Walkable(c&255,c>>8)) continue;
            d.runner.p = Route.At(c);
            if (!d.CanPlace(id,cell)) continue;
            d.Order(false,Duel.PlanBase+id,cell); d.runner.p = stood; return;
        }
        d.runner.p = stood;
        d.Order(false,Duel.PlanBase+id,cell);
    }
    static Duel.Unit Build(Duel d, int id)
    {
        double gas = d.rules.minerals, ore = d.ore;
        int cell = Free(d,id);
        Put(d,id,cell);
        if (!d.buildings.TryGetValue(cell,out var b)) return null;
        for (int i=0; i<900 && b.build > 0; i++) d.Step();
        return b;
    }
    static void Raise(Duel d, Duel.Unit b, int level)
    {
        // Straight to a tier, for tests that are not about the way there.
        b.level = level; b.hp = Duel.MaxLife(b); b.shield = Duel.MaxShield(b);
    }

    static void Tables()
    {
        double gas = 0, ore = 0;
        for (int i=1; i<=6; i++) { gas += Rules.Cost(0,i); ore += Rules.OreCost(0,i); }
        Same("generator total gas",1871500,gas); Same("generator total minerals",263680,ore);
        gas = ore = 0;
        for (int i=1; i<=18; i++) { gas += Rules.Cost(1,i); ore += Rules.OreCost(1,i); }
        Same("wall total gas",1524284,gas); Same("wall total minerals",504040,ore);
        gas = ore = 0;
        for (int i=1; i<=13; i++) { gas += Rules.Cost(2,i); ore += Rules.OreCost(2,i); }
        Same("turret total gas",1008192,gas); Same("turret total minerals",780960,ore);
        Same("turret 11 upgrade gas",0,Rules.Cost(2,11)); Same("turret 12 upgrade minerals",20480,Rules.OreCost(2,12));
        Same("no upgrade to the final turret",int.MaxValue,Rules.Cost(2,14));
        foreach (var plan in Duel.Plans)
        {
            if (plan.kind > 2) continue;
            Same(plan.title+" gas",plan.gas,Rules.TotalGas(plan.kind,plan.tier));
            Same(plan.title+" minerals",plan.ore,Rules.TotalOre(plan.kind,plan.tier));
            Same(plan.title+" life",plan.life,Rules.HP(plan.kind,plan.tier));
        }
    }

    static void Travel(){
        var d=new Duel(0,true);
        d.rules.minerals=100;
        var train=d.forces[0];
        train.level=3;
        train.hp=10000;
        d.autoRepair=false;
        train.p=new Vector2(20,234);
        d.runner.p=new Vector2(21.5f,240.5f);
        void Drive(int cell){
            d.Order(false,166,0);d.Order(false,167,train.id);d.Order(false,168,cell);
        }
        void Raise1(int cell){
            // The builder has to stand beside the site.
            var stood=d.runner.p;
            d.runner.p=Duel.Center(cell,2)+new Vector2(.5f,1.5f);
            d.Order(false,Duel.PlanBase+1,cell);
            d.runner.p=stood;
        }
        int goal=21+242*256;
        Drive(goal);
        Check("open ramp takes one straight train segment",train.path.Count==1);
        Wait(d,3);
        Check("train reaches clicked cell centre",train.p==Route.At(goal),train.p);
        train.p=new Vector2(22,234);
        int wall=20+238*256;
        Raise1(wall);
        Check("wall on sloping ramp",d.buildings.ContainsKey(wall));
        train.p=new Vector2(22.5f,234);
        int blink=d.BlinkLanding(train,new Vector2(22.5f,237.5f));
        Check("train can blink to either half of two-cell lane",blink>=0&&d.Waypoint(train,blink).x==22&&d.Waypoint(train,blink).y>=237);
        train.p=new Vector2(22,234);
        Drive(goal);
        Wait(d,3);
        Check("train clears two-cell ramp opening",train.p.y>240,train.p);
        train.p=new Vector2(22,234);
        d.Order(false,7,wall);
        Raise1(wall+1);
        Check("wall in ramp middle",d.buildings.ContainsKey(wall+1));
        train.p=new Vector2(22.7f,236.7f);
        Check("train corner protected",!d.ClearSite(1,21+235*256));
        train.p=new Vector2(22,234);
        int landing=d.BlinkLanding(train,new Vector2(22,238));
        Check("blink cannot land in single lane",landing<0||d.Waypoint(train,landing).y<=236);
        Drive(goal);
        Wait(d,3);
        Check("train cannot squeeze past middle wall",train.p.y<237,train.p);
        d.runner.p=new Vector2(22.5f,234.5f);
        d.Order(false,1,22+240*256);
        Wait(d,3);
        Check("Probe fits one-cell gap",d.runner.p.y>239,d.runner.p);
        d.Order(false,7,wall+1);
        train.p=new Vector2(21,234);
        Drive(goal);
        Wait(d,.15f);
        Raise1(wall+1);
        Wait(d,3);
        Check("wall built during move stops train",d.buildings.ContainsKey(wall+1)&&train.p.y<=236.13f,train.p);
        d.runner.p=new Vector2(21.5f,243.5f);
        train.p=new Vector2(22,242);
        Until(d,40);
        d.hunter.p=new Vector2(21,236);
        var barrier=d.buildings[wall+1];
        float life=barrier.hp;
        Check("lower face of ramp wall visible",d.Visible(barrier,true));
        d.Order(true,20,wall+1);
        Wait(d,1);
        Check("Zealot attacks ramp wall from below",barrier.hp<life,barrier.hp);
    }

    static void Lanes()
    {
        // One wall in the middle of a four-cell ramp leaves one cell on each side; at the edge it leaves two.
        var names=new[]{"car","truck","train","Zealot"};
        for (int shift=0; shift<2; shift++) for (int who=0; who<4; who++)
        {
            var d=new Duel(0,true); d.rules.minerals=1000; d.autoRepair=false;
            int wall=20+238*256+shift;
            d.runner.p=Duel.Center(wall,2)+new Vector2(.5f,1.5f);
            d.Order(false,Duel.PlanBase+1,wall);
            Check("lane wall stands",d.buildings.ContainsKey(wall));
            if (who == 3) { d.runner.p=new Vector2(40.5f,250.5f); Until(d,40); }
            var u=who == 3 ? d.hunter : d.forces[0];
            if (who < 3) { u.level=who+1; u.hp=Duel.MaxLife(u); }
            u.p=new Vector2(21,234);
            int goal=21+242*256;
            float top=0;
            for (int i=0; i<100; i++)
            {
                if (i%20 == 0)
                {
                    if (who == 3) d.Order(true,1,goal);
                    else { d.Order(false,166,0); d.Order(false,167,u.id); d.Order(false,168,goal); }
                }
                d.Step(); top=Mathf.Max(top,u.p.y);
            }
            if (shift == 1) Check(names[who]+" stopped by one-cell gaps",top < 237,top);
            else Check(names[who]+" passes a two-cell gap",top > 240,top);
        }
        // Every vehicle leaves the Depot onto ground it can drive on, and the first one starts there.
        for (int arena=0; arena<6; arena++)
        {
            World.SetArena(arena+1); var d=new Duel(arena,true); var u=d.forces[0]; var from=u.p; bool moved=false;
            for (int a=0; a<8 && !moved; a++)
            {
                var to=from+new Vector2(Mathf.Cos(a*Mathf.PI/4),Mathf.Sin(a*Mathf.PI/4))*6;
                d.Order(false,166,0); d.Order(false,167,u.id); d.Order(false,168,Route.Cell(to)); Wait(d,1);
                moved=Vector2.Distance(u.p,from) > 1;
            }
            Check("first truck can drive in arena "+arena,moved,from);
        }
        World.SetArena(1);
    }

    static void Blueprints()
    {
        var d=Fresh(1000); Camp(d);
        var from=d.runner.p; int here=Route.Cell(from),far=-1;
        for (int x=6; x>=4 && far<0; x--) foreach (int s in new[]{1,-1,256,-256})
            if (d.Footprint(1,here+x*s)) { far=here+x*s; break; }
        d.Order(false,Duel.PlanBase+1,far);
        Check("far site is only planned",!d.buildings.ContainsKey(far) && Duel.Construction(d.runner.action) && d.runner.goal==far);
        Same("a plan costs nothing yet",1000,d.rules.minerals);
        for (int i=0; i<200 && !d.buildings.ContainsKey(far); i++) d.Step();
        Check("Probe walks over and builds",d.buildings.ContainsKey(far));
        if (d.buildings.ContainsKey(far))
        {
            var gap=d.runner.p-d.buildings[far].p; float reach=Mathf.Max(Mathf.Abs(gap.x),Mathf.Abs(gap.y));
            Check("Probe stands beside its building",reach > 1.3f && reach < 1.85f,reach);
        }
        d=Fresh(1000); Camp(d); here=Route.Cell(d.runner.p);
        d.Order(false,Duel.PlanBase+1,here);
        for (int i=0; i<100 && !d.buildings.ContainsKey(here); i++) d.Step();
        Check("Probe steps off its own site",d.buildings.ContainsKey(here));
        d=Fresh(1000); Camp(d); here=Route.Cell(d.runner.p);
        int one=here+3,two=here+3+512,three=here+3-512;
        d.Order(false,Duel.PlanBase+1,one); d.Order(false,Duel.PlanBase+1+Duel.Queued,two); d.Order(false,Duel.PlanBase+1+Duel.Queued,three);
        Check("queue is kept in order",d.runner.pending.Count >= 2 || d.buildings.Count == 1,d.runner.pending.Count);
        for (int i=0; i<300 && d.buildings.Count<3; i++) d.Step();
        Same("whole queue gets built",3,d.buildings.Count);
        d.Order(false,Duel.PlanBase+1,far); d.Order(false,17,0);
        Check("stop drops the plans",d.runner.pending.Count == 0 && !Duel.Construction(d.runner.action));
    }

    static void Choke()
    {
        // Build4 Camping Trip. The middle ramp stripe at z=237 spans x=19..22.
        var d=Fresh(100);
        d.runner.p=new Vector2(21.5f,243.5f);
        foreach(int choice in new[]{5,8}){
            d.secondary=choice;
            int landing=d.ProbeLanding(d.runner.p+new Vector2(14,-12));
            Check("Probe blink within range "+choice,landing>=0&&Vector2.Distance(Route.At(landing),d.runner.p)<=Duel.CastRange[choice]);
            Same("zero distance Blink "+choice,-1,d.ProbeLanding(d.runner.p));
        }
        // A cloaked Zealot hides itself, not the ground: Blink still finds a landing.
        d.secondary=5;d.stealth=10;Check("Probe blinks while the Zealot is cloaked",d.ProbeLanding(d.runner.p+new Vector2(14,-12))>=0);Check("ground stays in sight",d.Lit(d.runner.p+Vector2.down)&&!d.Seen(d.runner.p+Vector2.down,false));d.stealth=0;
        d.secondary=-1;
        int a=20+240*256,b=a+2;
        Put(d,1,a);
        Check("wall covers all four cells",d.Anchor(a-257)==a&&d.Anchor(a-1)==a&&d.Anchor(a-256)==a);
        Check("overlap rejected",!d.Footprint(1,a+1));
        bool Cross(){
            d.hunter.p=new Vector2(21,234);
            d.Order(true,1,21+242*256);
            Wait(d,3);
            return d.hunter.p.y>=241;
        }
        Until(d,40);
        Check("two-cell gap admits Zealot",Cross());
        d.hunter.p=d.spawn;
        Put(d,1,b);
        Check("two walls seal four-cell ramp",d.buildings.ContainsKey(a)&&d.buildings.ContainsKey(b)&&!Cross());
        d.hunter.p=d.spawn;
        d.Order(false,7,b);
        Check("wreck frees footprint",d.Footprint(1,b));
        // One wall in the middle leaves a single cell free on either side.
        d.Order(false,7,a);Put(d,1,a+1);
        Check("one-cell gap blocks Zealot",d.buildings.ContainsKey(a+1)&&!Cross());
        d.hunter.p=d.spawn;
        d.Order(false,7,a+1);
        Check("route reopens",Cross());
    }

    static void Construct()
    {
        var d = Fresh(100);
        Camp(d);
        int cell = Free(d);
        Put(d,1,cell);
        Check("wall placed",d.buildings.ContainsKey(cell));
        Same("wall paid",96,d.rules.minerals);
        var b = d.buildings[cell];
        Wait(d,4.8f); Check("wall unfinished at 4.8s",b.build > 0,b.build);
        Wait(d,.3f); Check("wall finished after 5s",b.build == 0 && b.hp == 25,b.hp);
        d.Order(false,5,cell); Same("wall 2 paid",88,d.rules.minerals);
        Wait(d,2.8f); Same("still tier 1",1,b.level);
        Wait(d,.3f); Same("tier 2 after 3s",2,b.level);
        d.Order(false,5,cell); d.Order(false,19,cell);
        Same("cancelled upgrade refunded",88,d.rules.minerals);
        int other = Free(d);
        Put(d,1,other); d.Order(false,165,other);
        Check("cancelled construction",!d.buildings.ContainsKey(other)); Same("construction refunded",88,d.rules.minerals);
        d.Order(false,7,cell);
        Check("destroyed",!d.buildings.ContainsKey(cell)); Same("destroying pays nothing",88,d.rules.minerals);
    }

    static void Requirements()
    {
        var d = Fresh(5e6,1e6);
        Camp(d);
        var gen = Build(d,0);
        Check("second generator refused",Build(d,0) == null);
        Check("generator 2 needs an advanced miner",d.UpgradeNeed(gen) == "Requires an Advanced Miner",d.UpgradeNeed(gen));
        Check("generator 6 counts its miners",d.UpgradeTech(0,6) == "Requires 4 Perfect Miners (0/4)",d.UpgradeTech(0,6));
        var wall = Build(d,1); Raise(d,wall,15);
        Check("walls do not open generators",d.UpgradeTech(0,2) != "");
        Check("turret 3 needs a market",d.UpgradeTech(2,3) != "");
        var market = Build(d,3);
        Check("market opens turret 3-4",d.UpgradeTech(2,4) == "" && d.UpgradeTech(2,5) != "");
        d.Order(false,5,Route.Cell(market.p)); Wait(d,3.1f);
        Same("underground market",2,market.level);
        Check("underground opens turret 5-6",d.UpgradeTech(2,6) == "" && d.UpgradeTech(2,7) != "");
        d.Order(false,5,Route.Cell(market.p)); Wait(d,3.1f);
        Check("global opens turret 7-10",d.UpgradeTech(2,10) == "" && d.UpgradeTech(2,11) != "");
        Check("turret 11 blueprint needs the library",d.Requirement(18) != "");
        Build(d,5);
        Check("library opens turret 11-13",d.UpgradeTech(2,13) == "" && d.Requirement(18) == "",d.Requirement(18));
        Check("wall 16 needs a legendary miner",d.UpgradeTech(1,16) != "" && d.UpgradeTech(1,15) == "");
        Check("mine needs a constructor",d.Requirement(22) != "");
    }

    static void Income()
    {
        var d = Fresh(0);
        Camp(d);
        var gen = Build(d,0);
        d.rules.minerals = 0; Wait(d,10); Same("tier 1 pays 32 per second",320,d.rules.minerals,1.7);
        gen.level = 2; d.rules.minerals = 0; Wait(d,10); Same("tier 2 pays 128 per second",1280,d.rules.minerals,7);
        gen.boost = 100; d.rules.minerals = 0; Wait(d,10); Same("Chrono pays x1.7",2176,d.rules.minerals,11);
        gen.boost = 0;
        d.rules.minerals = 8;
        var gun = Build(d,2);
        Check("one early turret gives one stack",d.stacks == 1 && gun != null,d.stacks);
        d.rules.minerals = 0; Wait(d,2); Same("one stack pays +3.5%",264.96,d.rules.minerals,7);
        d.rules.minerals = 50e6; gen.level = 1; Wait(d,1); Same("small income survives a big bank",50e6+33.12,d.rules.minerals,1.8);
    }

    static void Armour()
    {
        var d = Fresh(10000);
        Camp(d);
        var wall = Build(d,1); var gen = Build(d,0);
        Same("wall 1 takes all",10,d.HurtField(wall,10));
        Raise(d,wall,16); Same("wall 16 takes half",50,d.HurtField(wall,100),.01);
        Raise(d,wall,18); Same("wall 18 takes a quarter",25000,d.HurtField(wall,100000),.5);
        Same("the shield takes it first",475000,wall.shield,1); Same("life untouched",500000,wall.hp);
        Wait(d,4.9f); Same("no shield regeneration yet",475000,wall.shield,1);
        Wait(d,.7f); Same("shield back after 5s",500000,wall.shield,1);
        Raise(d,gen,3); Same("generators have no armour",10,d.HurtField(gen,10),.01);
        int cell = Route.Cell(wall.p);
        Raise(d,wall,1); d.HurtField(wall,1000);
        Check("destroyed wall frees its cell",!d.buildings.ContainsKey(cell) && d.CanPlan(cell));
    }

    static void Victory()
    {
        var d = Fresh(1e6);
        Camp(d);
        var depot = Build(d,4);
        d.Order(false,82,Route.Cell(depot.p)); Wait(d,3);
        Same("miner hired",1,d.workers.Count);
        d.HurtField(d.runner,4); Same("runner hurt",6,d.runner.hp); Check("still playing",d.winner == 0);
        Wait(d,7.1f); Check("runner heals after 5s",d.runner.hp > 7.9f,d.runner.hp);
        d.HurtField(d.runner,100); Same("runner death ends the match with miners alive",2,d.winner);
        d = Fresh(); d.Order(false,8,0); Same("runner surrender",2,d.winner);
        d = Fresh(); d.Order(true,8,0); Same("hunter surrender",1,d.winner);
    }

    static void Salvage()
    {
        var d = Fresh(1e6,1e6);
        Camp(d);
        double gas = d.rules.minerals, ore = d.ore;
        var gen = Build(d,0); var wall = Build(d,1); var market = Build(d,3); Build(d,4); Build(d,17); Build(d,14);
        d.Order(false,5,Route.Cell(market.p)); Wait(d,3.2f);
        gen.level = 1;
        d.ore = ore-996; double paid = gas-d.rules.minerals;
        Check("something was paid",paid > 130000,paid);
        d.rules.minerals = gas-paid;
        int before = d.buildings.Count;
        d.Order(false,74,0); Wait(d,4.8f); Same("salvage waits",before,d.buildings.Count);
        Wait(d,.4f); Same("everything salvaged",0,d.buildings.Count);
        Check("gas refunded in full",d.rules.minerals >= gas && d.rules.minerals < gas+2500,d.rules.minerals);
        Same("minerals refunded in full",ore,d.ore);
        Same("tier 1 generator leaves no pallet",0,d.drops.Count);
    }

    static void Pallets()
    {
        int[] worth = { 1000,6000,30000,120000,400000 };
        for (int i=0; i<5; i++) Same("pallet "+(i+1),worth[i],Duel.PalletWorth(i+1));
        var d = Fresh(1000);
        Camp(d);
        var gen = Build(d,0);
        gen.level = 4;
        d.Order(false,150,Route.Cell(gen.p));
        Same("pallet dropped",1,d.drops.Count);
        double ore = d.ore;
        d.runner.p = d.drops[0].p; Wait(d,1);
        Same("the runner cannot take it",1,d.drops.Count); Same("nor its minerals",ore,d.ore);
        d.runner.p = d.home+Vector2.down*30;
        Until(d,41);
        double bank = d.rules.credits;
        d.hunter.p = d.drops[0].p; d.Step();
        Same("the hunter takes it",0,d.drops.Count);
        Check("and is paid 30,000",d.rules.credits-bank >= 30000 && d.rules.credits-bank < 30003,d.rules.credits-bank);
        var e = Fresh(1000); Camp(e);
        gen = Build(e,0); gen.level = 2; e.Order(false,150,Route.Cell(gen.p));
        Until(e,e.time+91); Same("pallet expires",0,e.drops.Count);
    }

    static void Milestones()
    {
        var d = Fresh(1e9,1e9);
        Camp(d);
        var gen = Build(d,0); int at = Route.Cell(gen.p);
        Same("tier 1 life",400,gen.hp); Check("tier 1 survives fifty early blows",400/d.rules.Damage > 50,d.rules.Damage);
        var depot = Build(d,4); int hub = Route.Cell(depot.p);
        // tier, miner it needs, how many
        int[,] steps = { {2,3,1},{3,5,1},{4,6,1},{5,7,1},{6,8,4} };
        for (int i=0; i<5; i++)
        {
            int tier = steps[i,0], skill = steps[i,1], count = steps[i,2];
            d.Order(false,5,at); Check("tier "+tier+" refused without miners",gen.upgrade <= 0 && d.refusal.Contains(Duel.Miners[skill-1]),d.refusal);
            for (int k=0; k<count; k++)
            {
                Check("tier "+tier+" still refused with "+k,d.UpgradeTech(0,tier) != "",d.UpgradeTech(0,tier));
                d.Order(false,81+skill,hub); Wait(d,11);
            }
            Check("tier "+tier+" allowed",d.UpgradeNeed(gen) == "",d.UpgradeNeed(gen));
            double gas = d.rules.minerals, ore = d.ore;
            d.Order(false,5,at); Check("tier "+tier+" started",gen.upgrade > 0);
            Same("tier "+tier+" gas",Rules.Cost(0,tier),gas-d.rules.minerals,1); Same("tier "+tier+" minerals",Rules.OreCost(0,tier),ore-d.ore,1);
            Check("tier "+tier+" costs minerals",Rules.OreCost(0,tier) > 0);
            Wait(d,Rules.UpgradeTime(0,tier)+.2f);
            Same("tier "+tier+" reached",tier,gen.level); Same("tier "+tier+" full life",Rules.HP(0,tier),gen.hp);
        }
        d.Order(false,5,at); Check("tier 6 is the last",gen.upgrade <= 0);
        // A dismissed miner frees its place at once.
        while (d.Used < d.Supply) { d.Order(false,82,hub); Wait(d,3); }
        Check("full house",d.TrainNeed(82) == "Supply blocked");
        int crew = d.workers.Count; d.Order(false,186,d.workers[crew-1].id);
        Same("one dismissed",crew-1,d.workers.Count); Check("place is free",d.TrainNeed(82) == "");
        d.Order(false,186,d.runner.id); Check("only miners can be dismissed",d.runner.hp > 0 && d.winner == 0);
        // Mines gain a tenth per milestone.
        var mine = new Duel.Unit(gen.p,9,1) { level=1 };
        Same("mines +50%",1.5*d.GasMultiplier,d.Pace(mine),.001);
        // Losing it: pallet, then one tier lower for free.
        d.HurtField(gen,Rules.HP(0,6)-1); Check("full blow for blow, no armour",gen.hp > .5f && gen.hp < 1.5f,gen.hp);
        d.HurtField(gen,10); Same("destroyed",0,d.Count(0)); Same("destroyed one drops a pallet",1,d.drops.Count); Same("worth",400000,d.drops[0].value);
        Same("mines back to normal",d.GasMultiplier,d.Pace(mine),.001);
        double before = d.rules.minerals;
        gen = Build(d,0); Same("returns one tier lower",5,gen.level); Same("with that life",300000,gen.hp); Check("for free",d.rules.minerals >= before);
        // Called off while it is going up, it keeps its tier for the next try.
        d.HurtField(gen,Rules.HP(0,5)+10); int spot = Free(d,0); Put(d,0,spot); Same("then tier 4",4,d.buildings[spot].level);
        d.Order(false,165,spot); Check("called off",!d.buildings.ContainsKey(spot)); Same("still tier 4 next",4,d.FirstTier);
        gen = Build(d,0); Same("and it is",4,gen.level); Same("free tiers are worth no gas",0,Duel.Worth(gen).gas); Same("nor minerals",0,Duel.Worth(gen).ore);
        gen.level = 5; Same("a paid tier is",Rules.Cost(0,5),Duel.Worth(gen).gas); gen.level = 4;
        // Chrono Boost runs out for a miner that waits or rides, too.
        var idle = d.workers[0]; d.Order(false,180,idle.id); Check("it waits",idle.held); idle.boost = 5; Wait(d,6); Same("boost runs out",0,idle.boost);
        before = d.rules.minerals; d.Order(false,150,Route.Cell(gen.p)); Same("salvage pays nothing for it",before,d.rules.minerals); gen = Build(d,0); Same("after a salvage it starts again",1,gen.level);
        foreach (int id in new[] { 9,10,24,26,28 }) Check("retired "+id,d.Requirement(id) != "");
    }

    static void Trading()
    {
        var d = Fresh(1e7,1e5);
        Camp(d);
        int cell = Route.Cell(Build(d,3).p);
        double gas = d.rules.minerals;
        d.Order(false,76,cell); Same("ten cost 155",gas-155,d.rules.minerals); Same("price rises",160,d.BuyRate);
        d.Order(false,79,cell); Same("ten sell for 150",gas-5,d.rules.minerals); Same("price falls",155,d.BuyRate);
        gas = d.rules.minerals;
        d.Order(false,77,cell); Same("200 cost 4050",gas-4050,d.rules.minerals); Same("bulk price",255,d.BuyRate);
        d.Order(false,80,cell); Same("bulk cooldown",255,d.BuyRate);
        Wait(d,1.1f); d.Order(false,80,cell); Same("bulk sale",145,d.SellRate);
        Wait(d,1.1f); gas = d.rules.minerals;
        d.Order(false,78,cell); Same("4000 cost 461000",gas-461000,d.rules.minerals);
        for (int i=0; i<40; i++) { d.Order(false,81,cell); Wait(d,1.1f); }
        Check("floors hold",d.BuyRate == 20 && d.SellRate == 10,d.BuyRate+"/"+d.SellRate);
    }

    static void Crew()
    {
        var d = Fresh(1e7,100);
        // A plain field with room for a depot four cells below it.
        Duel.Unit depot = null;
        foreach (var m in World.Minerals)
        {
            var p = new Vector2(m.x-.5f,m.z-4);
            if (d.RichField(m) || !World.Buildable((int)p.x,(int)p.y) || !World.Buildable((int)p.x+2,(int)p.y) || !d.CanPlan(Route.Cell(p)) || Mathf.Abs(Duel.H(p)-Duel.H(new Vector2(m.x,m.z))) > .2f) continue;
            d.runner.p = p+Vector2.right*3;
            Put(d,4,Route.Cell(p)); Wait(d,5.1f);
            if (d.buildings.TryGetValue(Route.Cell(p),out depot)) break;
        }
        Check("depot near a field",depot != null && d.HasBank(depot));
        int cell = Route.Cell(depot.p);
        for (int i=0; i<6; i++) d.Order(false,85,cell);
        Same("queue holds five",5,depot.queue.Count); Same("queued miners use supply",5,d.Used);
        double gas = d.rules.minerals;
        d.Order(false,163,cell); Same("cancelling refunds",gas+4096,d.rules.minerals);
        Wait(d,17); Same("four miners",4,d.workers.Count);
        d.ore = 0; float start = d.time; Until(d,start+60);
        Check("four professionals bring about 240 per minute",d.ore > 200 && d.ore < 270,d.ore);
        // They stay at the field, and go on without the Depot.
        bool still = true; var at = new List<Vector2>(); foreach (var w in d.workers) at.Add(w.p);
        for (int i=0; i<200; i++) { d.Step(); for (int k=0; k<at.Count; k++) still &= d.Digging(d.workers[k]) && d.workers[k].p == at[k]; }
        Check("miners never leave the field",still);
        var spots = new HashSet<int>(); foreach (var w in d.workers) spots.Add(Route.Cell(w.p));
        Same("each has its own place",d.workers.Count,spots.Count);
        d.Order(false,7,cell); Check("depot gone",!d.buildings.ContainsKey(cell));
        d.ore = 0; Wait(d,60); Check("miners earn without a depot",d.ore > 230 && d.ore < 250,d.ore);
        d.runner.p = depot.p+Vector2.right*3; Put(d,4,cell); Wait(d,8); Check("depot again",d.buildings.TryGetValue(cell,out depot),d.refusal);
        d.rules.minerals = 3e7; d.Order(false,90,cell); d.Order(false,90,cell); Same("one ludicrous miner",1,depot.queue.Count);
        Same("supply",15,d.Supply);
    }

    // The Ludicrous Miner jumps cliffs of one level, up and down, and nobody else does.
    static void JetPack() { try { Jumps(); } finally { World.SetArena(1); } }
    static void Jumps()
    {
        World.SetArena(6); var d = new Duel(5); d.Step(); Camp(d);
        var low = new List<int>();
        for (int c=0; c<65536; c+=7) if (World.Walkable(c&255,c>>8)) low.Add(c);
        string said = d.DebugSpawn(90,null)+"/"+d.DebugSpawn(89,null); foreach (var w in d.workers) said += " "+w.level;
        var jet = d.workers.Find(w => w.level == 9); var plain = d.workers.Find(w => w.level == 8);
        Check("a jet pack miner and one without",jet != null && plain != null,said);
        if (jet == null || plain == null) return;
        var random = new System.Random(4);
        int leaps = 0, up = 0, down = 0, wrong = 0, walked = 0, stuck = 0, shorter = 0, missed = 0; string note = "";
        for (int trip=0; trip<60; trip++)
        {
            int goal = low[random.Next(low.Count)];
            foreach (var w in new[]{jet,plain})
            {
                w.path.Clear(); w.leap = false; w.pending.Clear(); w.p = trip%2 == 0 ? jet.p : w.p;
                d.Order(false,182,w.id); d.Order(false,183,goal);
            }
            if (!jet.held) continue;     // sent to minerals, not to open ground
            float a = Length(jet), b = Length(plain); if (trip%2 == 0 && a < b-1) shorter++;
            bool air = false; float from = 0; var off = Vector2.zero;
            for (int i=0; i<4000 && jet.path.Count > 0; i++)
            {
                Tick();
                // Straight from one jump into the next.
                if (air && (!jet.leap || jet.leapFrom != off)) { var at = jet.leap ? jet.leapFrom : jet.p; float rise = World.Height(at.x,at.y)-from; if (Mathf.Abs(rise) > 2.2f || Mathf.Abs(rise) < 1) { wrong++; note += " rise "+rise+" "+off+">"+at; } if (rise > 0) up++; else down++; }
                if (jet.leap && !air || jet.leap && jet.leapFrom != off) { leaps++; from = World.Height(jet.leapFrom.x,jet.leapFrom.y); off = jet.leapFrom; }
                if (!jet.leap && !World.Walkable((int)jet.p.x,(int)jet.p.y)) { wrong++; note += " off "+jet.p; }
                air = jet.leap; if (plain.leap) walked++;
            }
            if (jet.path.Count > 0) { stuck++; note += " stuck trip "+trip+" "+jet.p+" goal "+Route.At(goal)+" n="+jet.path.Count+" leap="+jet.leap+" winner="+d.winner+" t="+d.time+" hp="+jet.hp; } else if (Route.Cell(jet.p) != goal && plain.path.Count == 0 && Route.Cell(plain.p) == goal) missed++;
        }
        Check("it jumps up and down cliffs",up > 5 && down > 5,up+" up, "+down+" down");
        Check("one level at a time, onto firm ground",wrong == 0,wrong+note);
        Check("others never jump",walked == 0,walked);
        Check("it never gets stuck",stuck == 0 && missed == 0,stuck+" stuck, "+missed+" missed");
        Check("jumping is a short cut",shorter > 3,shorter);
        // Told to stop in the air it still comes down on floor.
        for (int trip=0; trip<200 && !jet.leap; trip++)
        {
            d.Order(false,182,jet.id); d.Order(false,183,low[random.Next(low.Count)]);
            for (int i=0; i<4000 && jet.path.Count > 0 && !jet.leap; i++) Tick();
        }
        Check("caught in the air",jet.leap); int landing = jet.leap ? jet.path.Peek()&65535 : -1;
        d.Order(false,180,jet.id); for (int i=0; i<40; i++) Tick();
        Check("a stopped jump still lands",!jet.leap && (landing < 0 || World.Walkable((int)jet.p.x,(int)jet.p.y)));
        // The Zealot stays out of this.
        void Tick() { d.hunter.p = d.spawn+new Vector2(0,-200); d.hunter.path.Clear(); d.Step(); }
        float Length(Duel.Unit u) { float n = 0; var p = u.p; foreach (int c in u.path) { var q = Route.At(c&65535); n += Vector2.Distance(p,q); p = q; } return n; }
    }

    // Cutting the cliff corners must not close a way that the square map had.
    static void CutCorners()
    {
        var none = new HashSet<int>();
        for (int arena=1; arena<=6; arena++)
        {
            HashSet<int> Reach(bool wide)
            {
                var d = new Duel(arena-1);
                int start = wide ? global::Route.VertexCell(d.home) : global::Route.Cell(d.runner.p);
                if (wide && !global::Route.WideOpen(start,none)) start = global::Route.VertexCell(d.spawn);
                var seen = new HashSet<int>{start}; var next = new Queue<int>(seen);
                while (next.Count > 0)
                {
                    int a = next.Dequeue();
                    foreach (int step in new[]{1,-1,256,-256})
                    {
                        int b = a+step;
                        if (b < 0 || b > 65535 || seen.Contains(b)) continue;
                        if (wide ? !global::Route.WideStep(a,b,none) : !World.CanStep(a&255,a>>8,b&255,b>>8)) continue;
                        seen.Add(b); next.Enqueue(b);
                    }
                }
                return seen;
            }
            World.SquareCorners = true; World.SetArena(arena);
            var foot = Reach(false); var wide = Reach(true);
            World.SquareCorners = false; World.SetArena(arena);
            var foot2 = Reach(false); var wide2 = Reach(true);
            int large = 0, small = 0, half = 0, lost = 0, lostWide = 0;
            foreach (var cut in World.Cuts) if (cut.size == 2) large++; else if (cut.size == 1) small++; else half++;
            foreach (int c in foot) if (!foot2.Contains(c) && World.Walkable(c&255,c>>8)) lost++;
            foreach (int c in wide) if (!wide2.Contains(c) && global::Route.WideOpen(c,none)) lostWide++;
            UnityEngine.Debug.Log($"CORNERS arena {arena}: {large} large, {small} small, {half} half; foot {foot.Count}>{foot2.Count}, wide {wide.Count}>{wide2.Count}");
            Check("cut corners keep every footpath in arena "+arena,foot2.Count > 500 && lost == 0,lost);
            Check("cut corners keep every vehicle lane in arena "+arena,wide2.Count > 300 && lostWide == 0,lostWide);
            // Every cell, lane and choke is exactly as wide as in the source map.
            Check("floor equals the source map in arena "+arena,foot.SetEquals(foot2) && wide.SetEquals(wide2),foot.Count-foot2.Count+" / "+(wide.Count-wide2.Count));
            if (arena == 6) foreach (int c in new[]{0,1,2})
            {
                // The three small arenas are one field: their old centres can all be driven to.
                int near = -1; var at = Duel.centers[c];
                foreach (int v in wide2) if (Vector2.Distance(global::Route.Vertex(v),at) < 6) near = v;
                Check("CTC joins the centre of "+(c+1),near >= 0);
            }
        }
        World.SetArena(1);
    }

    static void Rally()
    {
        var d = Fresh(1e9,1e8);
        Camp(d);
        var depot = Build(d,4); int cell = Route.Cell(depot.p);
        // Open ground a short walk away, well clear of any field.
        int ground = -1;
        for (int r=6; r<14 && ground < 0; r++) for (int a=0; a<24 && ground < 0; a++)
        {
            int c = Route.Cell(depot.p+new Vector2(Mathf.Cos(a*Mathf.PI/12),Mathf.Sin(a*Mathf.PI/12))*r);
            if (d.CanPlan(c) && d.FieldAt(c) < 0 && global::Route.Find(d.runner.p,c,new HashSet<int>()).Count > 0) ground = c;
        }
        d.Order(false,184,cell); d.Order(false,185,ground);
        Same("rally point stored",ground,depot.rally);
        d.Order(false,82,cell); d.Order(false,153,cell); d.Order(false,154,cell); Wait(d,24);
        Same("miner, builder and car",3,d.workers.Count+d.forces.Count);
        foreach (var u in d.workers) Check("miner waits at the rally point",u.held && Vector2.Distance(u.p,Route.At(ground)) < 4,Vector2.Distance(u.p,Route.At(ground)));
        foreach (var u in d.forces) Check("unit went to the rally point",Vector2.Distance(u.p,Route.At(ground)) < 5,Duel.Title(u)+" "+Vector2.Distance(u.p,Route.At(ground)));
        // Open ground right beside a field still means waiting there.
        foreach (var m in World.Minerals)
        {
            int rim = -1;
            for (int a=0; a<16 && rim < 0; a++) { int c = Route.Cell(new Vector2(m.x,m.z)+new Vector2(Mathf.Cos(a*Mathf.PI/8),Mathf.Sin(a*Mathf.PI/8))*3); if (d.FieldAt(c) < 0 && d.CanPlan(c)) rim = c; }
            if (rim < 0 || Vector2.Distance(Route.At(rim),depot.p) > 40 || global::Route.Find(d.runner.p,rim,new HashSet<int>()).Count == 0) continue;
            var old = new HashSet<Duel.Unit>(d.workers);
            d.Order(false,184,cell); d.Order(false,185,rim); for (int i=0; i<4; i++) d.Order(false,82,cell);
            Wait(d,40); int digs = 0; foreach (var w in d.workers) if (!old.Contains(w) && !w.held) digs++;
            Check("four hired for the rim",d.workers.Count == old.Count+4,d.workers.Count-old.Count); Same("nobody digs beside the rally point",0,digs);
            foreach (var w in new List<Duel.Unit>(d.workers)) if (!old.Contains(w)) d.workers.Remove(w);
            break;
        }
        // On minerals the miners start to work, each at its own place.
        int field = -1; float near = 9999;
        foreach (var m in World.Minerals)
        {
            int c = d.FieldAt(Route.Cell(new Vector2(m.x,m.z))); if (c < 0) continue;
            float far = Vector2.Distance(Route.At(c),depot.p); if (far >= near || far < 6) continue;
            if (global::Route.Find(d.runner.p,c,new HashSet<int>()).Count == 0) continue;
            near = far; field = c;
        }
        d.Order(false,184,cell); d.Order(false,185,field); Same("rally on minerals",field,depot.rally);
        for (int i=0; i<3; i++) d.Order(false,82,cell);
        Wait(d,10+near/2);
        int busy = 0; foreach (var w in d.workers) if (d.Digging(w)) busy++;
        Same("three miners at work",3,busy);
        var scout = d.workers[0]; d.Order(false,182,scout.id); d.Order(false,183,field); Wait(d,10+near/2);
        Check("a scout sent to minerals mines",d.Digging(scout) && !scout.held);
        // The new one digs the field that was named.
        int near1 = 0; foreach (var w in d.workers) if (d.RockOf(w) == field) near1++;
        Check("miners dig the chosen field",near1 >= 2,near1);
        d.Order(false,184,cell); d.Order(false,185,cell); Same("building clears it",-1,depot.rally);
        d.Order(false,184,Route.Cell(d.runner.p)); d.Order(false,185,ground); Same("no stray rally",-1,depot.rally);
        var center = Build(d,7); int hub = Route.Cell(center.p);
        d.Order(false,184,hub); d.Order(false,185,ground); d.Order(false,92,hub); Wait(d,14);
        var merc = d.forces.Find(u => u.kind == Duel.Merc);
        Check("mercenary rallies",merc != null && Vector2.Distance(merc.p,Route.At(ground)) < 6);
        // Several stops in a row: open ground, a field, back to open ground, and a field to end at.
        const int more = 185+Duel.Queued; int hired = d.workers.Count;
        d.Order(false,184,cell); d.Order(false,more,ground); Same("a first stop given with Shift",ground,depot.rally); Same("nothing behind it",0,depot.stops.Count);
        foreach (int c in new[]{ ground,field,ground,field }) { d.Order(false,184,cell); d.Order(false,more,c); }
        Check("stops kept in order",depot.stops.Count == 3 && depot.stops[0] == field && depot.stops[1] == ground && depot.stops[2] == field,string.Join(" ",depot.stops));
        d.Order(false,82,cell); int waited = 0; while (d.workers.Count == hired && waited++ < 200) Wait(d,.1f);
        var walker = d.workers[^1]; bool ground1 = false, field1 = false, ground2 = false; Same("three stops ahead",3,walker.pending.Count);
        for (int i=0; i<900 && !d.Digging(walker); i++)
        {
            Wait(d,.1f); bool there = Vector2.Distance(walker.p,Route.At(ground)) < 3.5f, rock = Vector2.Distance(walker.p,Duel.Rock(field)) < 3;
            if (!ground1) ground1 = there; else if (!field1) field1 = rock; else if (!ground2) ground2 = there;
        }
        Check("walked every stop and digs at the last",ground1 && field1 && ground2 && d.Digging(walker) && walker.pending.Count == 0,ground1+" "+field1+" "+ground2);
        // A miner takes a queue of its own, and a plain order drops it.
        d.Order(false,182,walker.id); d.Order(false,183,ground); d.Order(false,182,walker.id); d.Order(false,183+Duel.Queued,field); Same("one order waits",1,walker.pending.Count);
        Wait(d,20+near/2); Check("back at work after its queue",d.Digging(walker));
        d.Order(false,182,walker.id); d.Order(false,183,ground); d.Order(false,182,walker.id); d.Order(false,183+Duel.Queued,field);
        d.Order(false,182,walker.id); d.Order(false,183,ground); Same("a plain order drops the queue",0,walker.pending.Count);
        d.Order(false,184,cell); d.Order(false,153,cell); int crew = d.forces.Count; waited = 0; while (d.forces.Count == crew && waited++ < 200) Wait(d,.1f);
        Same("a builder gets the stops too",3,d.forces[^1].pending.Count);
        for (int i=0; i<40; i++) { d.Order(false,184,cell); d.Order(false,more,i%2 == 0 ? ground : field); }
        Same("no endless list",Duel.MostStops-1,depot.stops.Count);
        d.Order(false,184,cell); d.Order(false,185,ground); Same("a plain point starts over",0,depot.stops.Count);
        d.Order(false,184,cell); d.Order(false,more,field); d.Order(false,184,cell); d.Order(false,185,cell); Same("clearing drops the stops",0,depot.stops.Count);
    }

    // Mineral fields are solid on every map, and no base is cut off by them.
    static void Fields()
    {
        for (int arena=0; arena<6; arena++)
        {
            World.SetArena(arena+1);
            var d = new Duel(arena,true); var none = new HashSet<int>(); var solid = new HashSet<int>();
            foreach (var m in World.Minerals) { int k = (int)m.x+256*(int)m.z; solid.Add(k); solid.Add(k-1); }
            HashSet<int> Reach(HashSet<int> shut, bool wide)
            {
                int start = wide ? global::Route.VertexCell(d.spawn) : Route.Cell(d.spawn);
                var seen = new HashSet<int>{start}; var next = new Queue<int>(seen);
                while (next.Count > 0)
                {
                    int a = next.Dequeue();
                    foreach (int step in new[]{1,-1,256,-256})
                    {
                        int b = a+step; if (b < 0 || b > 65535 || seen.Contains(b)) continue;
                        if (wide ? !global::Route.WideStep(a,b,shut) : shut.Contains(b) || !World.CanStep(a&255,a>>8,b&255,b>>8)) continue;
                        seen.Add(b); next.Enqueue(b);
                    }
                }
                return seen;
            }
            var before = Reach(none,false); var after = Reach(solid,false); int lost = 0;
            foreach (int c in before) if (!after.Contains(c) && !solid.Contains(c)) lost++;
            var before2 = Reach(none,true); var after2 = Reach(solid,true); int lost2 = 0;
            foreach (int c in before2) if (!after2.Contains(c) && global::Route.WideOpen(c,solid)) lost2++;
            UnityEngine.Debug.Log($"FIELDS arena {arena+1}: foot cells cut off {lost} of {before.Count}, wide {lost2} of {before2.Count}");
            Check("solid minerals cut nothing off on foot, arena "+(arena+1),lost < before.Count/100,lost);
            Check("nor for the Zealot, arena "+(arena+1),lost2 < before2.Count/100,lost2);
            int idle = 0, fields = 0;
            foreach (var m in World.Minerals)
            {
                int k = (int)m.x+256*(int)m.z; if (!World.Inside((int)m.x,(int)m.z)) continue;
                fields++; bool place = false;
                foreach (int s in new[]{1,-2,256,255,-256,-257}) place |= after.Contains(k+s);
                if (!place) idle++;
                if (d.FieldAt(k) != k || d.FieldAt(k-1) != k) Check("a click on a field names it",false,k);
            }
            Check("every field has a place to dig, arena "+(arena+1),fields > 0 && idle <= fields/20,idle+" of "+fields);
            foreach (int k in solid) if (World.Walkable(k&255,k>>8) && global::Route.Find(d.spawn,k,solid).Count > 0)
            {
                var way = global::Route.Find(d.spawn,k,solid); int last = 0; foreach (int c in way) last = c;
                Check("nobody walks into minerals",!solid.Contains(last&65535)); break;
            }
        }
        World.SetArena(1);
    }

    static float Length(Vector2 from, Stack<int> way) { float n = 0; foreach (int c in way) { var p = Route.At(c&65535); n += Vector2.Distance(from,p); from = p; } return n; }

    // Units leave a building on the side that faces their goal and take the shortest way.
    static void ShortWays()
    {
        var d = Fresh(1e9,1e8); Camp(d);
        var depot = Build(d,4); int cell = Route.Cell(depot.p); int tried = 0, bad = 0; float worst = 0;
        for (int a=0; a<32; a++)
        {
            int c = Route.Cell(depot.p+new Vector2(Mathf.Cos(a*Mathf.PI/16),Mathf.Sin(a*Mathf.PI/16))*9);
            if (!d.CanPlan(c) || d.FieldAt(c) >= 0) continue;
            d.Order(false,184,cell); d.Order(false,185,c);
            var way = d.RallyPath(depot,out var from);
            // No other door may be clearly better.
            float mine = Length(from,way), best = 1e9f;
            for (int y=-3; y<=2; y++) for (int x=-3; x<=2; x++)
            {
                if (x > -3 && x < 2 && y > -3 && y < 2 || (x == -3 || x == 2) && (y == -3 || y == 2)) continue;
                int door = cell+x+256*y; if (!d.CanPlan(door)) continue;
                best = Mathf.Min(best,Length(Route.At(door),global::Route.Find(Route.At(door),c,d.Blocked)));
            }
            tried++; worst = Mathf.Max(worst,mine-best); if (mine > best+.75f) bad++;
        }
        Check("rally ways tested",tried >= 6,tried); Check("always the best door",bad == 0,bad+" worst "+worst);
        d.Order(false,184,cell); d.Order(false,185,cell);
        // Across whole maps: no way is longer than the plain grid way, and it costs little time.
        var random = new System.Random(5); var watch = new System.Diagnostics.Stopwatch(); int ways = 0;
        for (int i=0; i<60; i++)
        {
            int c = Route.Cell(new Vector2(random.Next(8,80),random.Next(160,248))); if (!World.Walkable(c&255,c>>8) || d.Blocked.Contains(c)) continue;
            watch.Start(); var way = global::Route.Find(d.runner.p,c,d.Blocked); watch.Stop(); ways++;
            var p = d.runner.p; bool clear = true;
            foreach (int s in way) { clear &= global::Route.Clear(p,Route.At(s&65535),false,d.Blocked); p = Route.At(s&65535); }
            if (!clear) Check("every leg is clear",false,c);
        }
        UnityEngine.Debug.Log($"WAYS {ways} in {watch.ElapsedMilliseconds} ms");
        Check("ways are quick",watch.ElapsedMilliseconds < 25*ways,watch.ElapsedMilliseconds);
    }

    // Every field holds the amount of the source map, loses what is dug, and is left once it is empty.
    static void FieldAmounts()
    {
        var d = Fresh(1e9,1e8); Camp(d);
        var depot = Build(d,4); int cell = Route.Cell(depot.p);
        d.Order(false,82,cell); Wait(d,8); var w = d.workers[0];
        for (int i=0; i<400 && !d.Digging(w); i++) d.Step();
        int rock = d.RockOf(w); Check("a miner digs a field",d.Digging(w) && rock >= 0,rock);
        double ore = d.ore, left = d.Left(rock); Wait(d,20);
        Check("the field loses what comes in",left-d.Left(rock) > 0 && System.Math.Abs(left-d.Left(rock)-(d.ore-ore)) < 1e-6,left-d.Left(rock)+" "+(d.ore-ore));
        Same("one miner at work there",1,d.Crew(rock,out float rate)); Check("with an income",rate > 0,rate);
        d.SetLeft(rock,.75*Duel.Yields[0]*Duel.LoadTime); ore = d.ore; Wait(d,Duel.LoadTime+.1f);
        Same("an empty field",0,(int)System.Math.Ceiling(d.Left(rock))); Check("pays only what was left",d.ore-ore <= Duel.Yields[0]*Duel.LoadTime*1.5,d.ore-ore);
        Wait(d,25); Check("the miner moves on",d.RockOf(w) != rock && d.Digging(w),d.RockOf(w));
        d.Order(false,182,w.id); d.Order(false,183,rock); Wait(d,15); Check("and does not come back",d.RockOf(w) != rock,d.RockOf(w));
    }
    // A site under the Probe or under own miners is valid. They step aside, then it is built.
    static void StepAside()
    {
        foreach (int plan in new[]{1,4})
        {
            var d = Fresh(1e9,1e8); Camp(d);
            var depot = Build(d,4); d.Order(false,82,Route.Cell(depot.p)); Wait(d,6);
            int spot = Free(d,plan); Check("a free site",spot >= 0,spot);
            var middle = Duel.Center(spot,Duel.Width(plan)); d.runner.p = Route.At(Route.Cell(middle));
            var w = d.workers[0]; d.Order(false,182,w.id); d.Order(false,183,Route.Cell(middle)); w.p = Route.At(Route.Cell(middle)); w.path.Clear();
            Check("allowed in the preview",d.ClearSite(plan,spot,true)); Check("not built over anyone",!d.ClearSite(plan,spot));
            int before = d.buildings.Count; d.Order(false,Duel.PlanBase+plan,spot); Wait(d,5);
            Check("built after they left, plan "+plan,d.buildings.Count == before+1,d.buildings.Count+" "+d.refusal+" need "+d.Requirement(plan)+" action "+d.runner.action+" scan "+d.runner.scan+" path "+d.runner.path.Count+" at "+d.runner.p+" miner "+w.p+" site "+middle+" foot "+d.Footprint(plan,spot)+" clear "+d.ClearSite(plan,spot));
            Check("nobody inside",!d.Blocked.Contains(Route.Cell(d.runner.p)) && !d.Blocked.Contains(Route.Cell(w.p)));
        }
    }
    // Widths at narrow places as in the source map, counted in cells that take a wall. Cliff walls are one cell thick there.
    static void Chokes()
    {
        foreach (var (arena,x,z,dx,dz,width) in new[]{(1,37,181,0,1,3),(1,57,211,0,1,4),(1,67,207,1,0,4),(2,111,169,0,1,4),(3,181,203,0,1,4),(3,187,185,1,0,4)})
        {
            World.SetArena(arena); int from = 0, n = 1;
            while (!World.Walkable(x+dx*from,z+dz*from)) from++;
            while (World.CanStep(x+dx*(from-1),z+dz*(from-1),x+dx*from,z+dz*from)) from--;
            while (World.CanStep(x+dx*(from+n-1),z+dz*(from+n-1),x+dx*(from+n),z+dz*(from+n))) n++;
            Same("choke at "+x+","+z+" in arena "+arena,width,n);
        }
        // Lanes measured in the running original on the joined map, and the statue beside the shop.
        World.SetArena(6);
        foreach (var (x,z,open) in new[]{(120,212,false),(116,212,true),(116,213,false),(116,214,false),(118,210,false),(117,209,false),(119,211,false),(120,210,true),(118,208,true),(116,210,true)})
            Check("cell "+x+","+z+" as in the original",World.Walkable(x,z) == open);
        World.SetArena(4);
        foreach (var row in World.Barriers) for (int z=row.y; z<=row.z; z++) if (World.Walkable(row.x,z)) Check("rock line is closed",false,z);
        Check("open between its parts",World.Walkable(157,28) && World.Walkable(156,66));
        World.SetArena(1);
    }
    // Miners let out of a moving vehicle walk to its rally point. Nobody digs on board.
    static void DropRally()
    {
        var d = Fresh(1e9,1e8); Camp(d);
        var depot = Build(d,4); int cell = Route.Cell(depot.p);
        var truck = d.forces.Find(u => u.kind == Duel.Transport);
        if (truck == null) { d.Order(false,155,cell); Wait(d,20); truck = d.forces.Find(u => u.kind == Duel.Transport); }
        for (int i=0; i<4; i++) { d.Order(false,82,cell); Wait(d,2.2f); }
        foreach (var w in d.workers) w.p = truck.p;
        d.Order(false,178,truck.id); Same("four aboard",4,d.SeatsUsed(truck));
        // Parked right at the minerals, still nothing is dug.
        double ore = d.ore; Wait(d,12); Same("nobody mines on board",ore,d.ore);
        foreach (var w in d.workers) Check("no digging passenger",!d.Digging(w) && d.OreRate(w) == 0);
        int goal = -1;
        for (int a=0; a<96 && goal < 0; a++)
        {
            int c = Route.Cell(truck.p+new Vector2(Mathf.Cos(a*Mathf.PI/16),Mathf.Sin(a*Mathf.PI/16))*(7-a/32));
            if (d.CanPlan(c) && d.FieldAt(c) < 0 && global::Route.Clear(truck.p,Route.At(c),false,d.Blocked)) goal = c;
        }
        Check("a place to rally to",goal >= 0,goal);
        d.Order(false,188,truck.id); d.Order(false,185,goal); Same("vehicle rally stored",goal,truck.rally);
        d.Order(false,166,0); d.Order(false,167,truck.id); d.Order(false,168,Route.Cell(depot.p+new Vector2(0,-8))); Wait(d,.2f);
        bool rolling = truck.path.Count > 0; var first = d.workers[0]; float before = Vector2.Distance(truck.p,Route.At(goal));
        d.Order(false,187,first.id);
        Check("let out while driving",rolling && truck.path.Count > 0 && first.carrier == null,truck.path.Count);
        Check("on the side of the rally point",Vector2.Distance(first.p,Route.At(goal)) < before,Vector2.Distance(first.p,Route.At(goal))-before);
        d.Order(false,179,truck.id); Same("all out",0,d.SeatsUsed(truck));
        Wait(d,9); foreach (var w in d.workers) Check("passenger reached the rally point",Vector2.Distance(w.p,Route.At(goal)) < 3.5f,Vector2.Distance(w.p,Route.At(goal)));
        d.Order(false,188,truck.id); d.Order(false,185,Route.Cell(truck.p)); Same("vehicle clears it",-1,truck.rally);
        d.Order(false,188,first.id); d.Order(false,185,goal); Same("only vehicles take one",-1,first.rally);
        // Five Automated Miners at most, those in training included.
        for (int i=0; i<5; i++) d.Order(false,153,cell); Same("five in the queue",5,depot.queue.Count);
        Wait(d,30); int crews = d.forces.FindAll(u => u.kind == Duel.Constructor).Count; Same("five Automated Miners",5,crews);
        d.Order(false,153,cell); Check("not a sixth",d.refusal.Contains("Limited to 5") && depot.queue.Count == 0,d.refusal);
    }

    static void AutoMiners()
    {
        var d = Fresh(1e6,1000);
        Camp(d);
        int depot = Route.Cell(Build(d,4).p);
        int site = Free(d,22);
        d.Order(false,Duel.PlanBase+22,site);
        Check("no mine without an Automated Miner",d.refusal.Contains("Automated Miner"),d.refusal);
        d.Order(false,153,depot); d.Order(false,153,depot); Wait(d,10.5f);
        Same("two Automated Miners",2,d.forces.Count);
        var chosen = d.forces[1];
        d.Order(false,166,0); d.Order(false,167,chosen.id);
        d.Order(false,Duel.PlanBase+22,site);
        Check("the selected one builds",Duel.Construction(chosen.action) && !Duel.Construction(d.forces[0].action));
        d.Order(false,Duel.PlanBase+22+Duel.Queued,site);
        Check("a queued mine needs a free one",d.refusal.Contains("busy"),d.refusal);
        Wait(d,15);
        Check("mine built, builder used up",d.buildings.ContainsKey(site) && d.forces.Count == 1);
    }

    static void Mining()
    {
        var d = Fresh(1e6,1000);
        Camp(d);
        int depot = Route.Cell(Build(d,4).p);
        d.Order(false,153,depot); Wait(d,5.2f);
        Same("constructor ready",1,d.forces.Count);
        int site = Free(d,23);
        Put(d,23,site);
        Wait(d,8);
        Check("mine started or built",d.buildings.ContainsKey(site),d.refusal);
        Same("constructor consumed",0,d.forces.Count); Same("mine paid",1000-1-256,d.ore);
        Wait(d,5); d.rules.minerals = 0; Wait(d,10); Same("mine 4 pays 8 gas per second",80,d.rules.minerals,.5);
    }

    static void Hires()
    {
        var d = Fresh(1e9,1e8);
        Camp(d);
        int center = Route.Cell(Build(d,7).p);
        d.Order(false,93,center); d.Order(false,157,center); Wait(d,2.5f);
        Same("two mercenaries",2,d.forces.Count);
        d.Order(false,159,center); Check("speed II needs speed I",d.refusal.Contains("Speed I"),d.refusal);
        d.Order(false,158,center); Wait(d,10.1f); Check("speed researched",d.tech[0]);
        Same("faster",4.15,d.SpeedOf(d.forces[0]),.01);
        var u = d.forces[0];
        d.Order(false,166,0); d.Order(false,167,u.id); Same("squad",1,d.squad.Count);
        var goal = d.runner.p+new Vector2(3,0);
        d.Order(false,168,Route.Cell(goal)); Wait(d,4);
        Check("squad moved",Vector2.Distance(u.p,goal) < 1.5f,Vector2.Distance(u.p,goal));
        Until(d,41);
        double life = d.hunter.hp;
        d.hunter.p = u.p+new Vector2(4,0); d.Step(); Wait(d,1);
        Check("mercenaries shoot the hunter",d.winner == 1 || d.hunter.hp < life,d.hunter.hp);
    }

    static void Riding()
    {
        var d = Fresh(1e6);
        Camp(d);
        int depot = Route.Cell(Build(d,4).p);
        d.Order(false,155,depot); d.Order(false,155,depot); Wait(d,6.2f);
        Same("one truck only",1,d.forces.Count);
        var truck = d.forces[0];
        d.runner.p = truck.p; d.Order(false,175,truck.id);
        Check("aboard",d.ride == truck); Same("safe inside",0,d.HurtField(d.runner,100));
        d.Order(false,166,0); d.Order(false,167,truck.id);
        d.Order(false,168,Route.Cell(truck.p+new Vector2(-3,0))); Wait(d,2);
        Check("carried along",d.runner.p == truck.p);
        d.HurtField(truck,1e6f); Check("thrown out alive",d.ride == null && d.runner.hp > 0 && d.winner == 0);
    }

    static void Convoy()
    {
        var d=new Duel(0,true);
        var truck=d.forces[0];
        Check("starting truck",truck.level==2&&truck.kind==Duel.Transport&&d.rules.minerals==30&&d.ore==0);
        Same("generator one",32,d.GasRate(1));
        Same("vehicle seats",16,Duel.Capacity(3));
        bool inRange=true;
        for(int y=-14;y<=14;y++)for(int x=-14;x<=14;x++){
            int landing=d.BlinkLanding(truck,truck.p+new Vector2(x,y));
            if(landing>=0&&Vector2.Distance(truck.p,d.Waypoint(truck,landing))>8.001f)inRange=false;
        }
        Check("snapped Blink never exceeds range",inRange);
        Same("cannot blink in place",-1,d.BlinkLanding(truck,truck.p));
        for (int k=0; k<8; k++)
        {
            // A pointer far outside the ring jumps as far that way as the ground allows.
            var way = new Vector2(Mathf.Cos(k*Mathf.PI/4),Mathf.Sin(k*Mathf.PI/4));
            int far = d.BlinkLanding(truck,truck.p+way*60),edge = d.BlinkLanding(truck,truck.p+way*Duel.BlinkRange);
            Check("Blink ignores how far the pointer is "+k,edge < 0 == far < 0 && (far < 0 || Vector2.Distance(d.Waypoint(truck,edge),d.Waypoint(truck,far)) < 1.5f),edge+" "+far);
            if (far >= 0) Check("Blink goes the right way "+k,Vector2.Dot(d.Waypoint(truck,far)-truck.p,way) > 1,d.Waypoint(truck,far)-truck.p);
        }
        var car=new Duel.Unit(d.runner.p,Duel.Transport,100){level=1};
        d.forces.Add(car);
        Check("closest vehicle wins",d.NearestVehicle(d.runner.p)==car);
        d.forces.Remove(car);
        d.Order(false,175,truck.id);
        Check("start within boarding distance",d.ride==truck);
        d.Order(false,176,0);
        Camp(d);d.rules.minerals=100000;
        var depot=Build(d,4);int cell=Route.Cell(depot.p);
        for(int i=0;i<5;i++){d.Order(false,82,cell);Wait(d,2.2f);}
        truck.p=d.runner.p;
        foreach(var w in d.workers)w.p=truck.p;
        d.Order(false,175,truck.id);d.Order(false,178,truck.id);
        Same("five guards plus Probe",6,d.SeatsUsed(truck));
        var first=d.workers[0];
        Same("passenger safe",0,d.HurtField(first,100));
        d.Order(false,166,0);d.Order(false,167,truck.id);
        int jump=-1;
        for(int a=0;a<16&&jump<0;a++){
            var to=truck.p+new Vector2(Mathf.Cos(a*Mathf.PI/8),Mathf.Sin(a*Mathf.PI/8))*5;
            if(d.BlinkLanding(truck,to)>=0)jump=Route.Cell(to);
        }
        d.Order(false,173,jump);d.Step();
        Check("loaded blink",truck.skill>0&&first.p==truck.p&&truck.p==d.runner.p);
        int before=d.SeatsUsed(truck);
        d.Order(false,187,first.id);
        Check("one passenger steps out",first.carrier==null&&d.SeatsUsed(truck)==before-1&&d.ride==truck&&Vector2.Distance(first.p,truck.p)<4,first.p-truck.p);
        d.Order(false,187,first.id);
        Check("only a passenger can step out",d.SeatsUsed(truck)==before-1);
        first.p=truck.p;d.Order(false,181,first.id);
        Check("and gets in again",first.carrier==truck);
        d.Order(false,179,truck.id);
        Check("scout drop",first.held&&first.carrier==null&&d.ride==truck);
        d.Order(false,182,first.id);d.Order(false,183,Route.Cell(truck.p));
        Wait(d,1);Check("miner can scout",first.held&&Vector2.Distance(first.p,truck.p)<1);
        d.Order(false,180,first.id);Check("resume",d.Mining(first));
        d.Order(false,178,truck.id);
        Until(d,40);
        d.hunter.p=truck.p;d.hunter.reload=0;
        d.HurtField(truck,1e6f);
        d.Step();
        Check("wreck screening",d.ride==null&&first.hp<10&&d.runner.hp==10);
        Check("truck replaceable",d.TrainNeed(155)=="");
        d.HurtField(d.runner,100);
        Check("Probe death ends game with miners",d.workers.Count>0&&d.winner==2);
    }

    static void Mending()
    {
        var d = Fresh(1000);
        Camp(d);
        var wall = Build(d,1);
        d.HurtField(wall,15); double gas = d.rules.minerals;
        d.Order(false,6,Route.Cell(wall.p)); Wait(d,8);
        Same("repaired",25,wall.hp); Same("for free",gas,d.rules.minerals);
        d.autoRepair = true; d.HurtField(wall,15); Wait(d,8); Same("autocast repairs",25,wall.hp);
        int away = Route.Cell(d.runner.p); d.Order(false,1,away); Wait(d,2); d.HurtField(wall,15); Wait(d,8); Same("autocast repairs after a move",25,wall.hp);
        // What was lined up behind a repair waits until it is done.
        d.autoRepair = false; d.HurtField(wall,15); d.Order(false,6,Route.Cell(wall.p)); d.Order(false,1+Duel.Queued,away);
        Same("a move waits behind the repair",1,d.runner.pending.Count);
        Wait(d,8); Same("the repair is finished first",25,wall.hp); Same("then the move goes",0,d.runner.pending.Count);
        // The same repair ordered again without Shift is a new order: nothing waits behind it any more.
        d.HurtField(wall,15); d.Order(false,6,Route.Cell(wall.p)); d.Order(false,1+Duel.Queued,away); d.Order(false,6,Route.Cell(wall.p));
        Same("a plain repair order clears the queue",0,d.runner.pending.Count); Check("and counts as asked for",d.Bidden);
        Wait(d,8); Same("the repeated repair is finished",25,wall.hp);
    }

    // A scan reaches every spot of the arena, also walls, rock and cliffs. Outside the arena there is nothing to see.
    static void Scans()
    {
        var d = Fresh();Wait(d,Rules.HeadStart+1);
        Check("Zealot is out",d.active);
        int wall = -1, rock = -1, outside = -1;
        for (int z=1; z<255; z++) for (int x=1; x<255; x++)
        {
            int c = x+256*z;
            if (!World.Inside(x,z)) outside = c;
            else if (World.IsRock(x,z)) rock = c;
            else if (World.IsWall(x,z)) wall = c;
        }
        foreach (var (name,cell,good) in new[]{("wall",wall,true),("rock",rock,true),("outside",outside,false)})
        {
            if (cell < 0) { Check("scan target found: "+name,name == "rock"); continue; }
            d.scanCD = 0;d.scanTime = 0;d.Order(true,70,cell);d.Step();
            Check("scan on "+name,d.scanTime > 0 == good,d.scanTime);
            if (good) Check("scan on "+name+" shows the place",d.Seen(Route.At(cell),true));
        }
    }
    // The speed arrows: one more speed for five seconds, given again only after stepping off.
    static void Arrows()
    {
        foreach (int arena in new[]{3,5})
        {
            World.SetArena(arena+1);
            var d = new Duel(arena);Wait(d,Rules.HeadStart+1);
            int plates = 0;
            foreach (var area in Duel.Arrows(arena))
            {
                plates++;
                Vector2 on = default;for (float r=0; r<4 && on == default; r+=.5f) for (int a=0; a<8; a++) { var p = area.center+r*new Vector2(Mathf.Cos(a*.785f),Mathf.Sin(a*.785f)); if (World.Walkable((int)p.x,(int)p.y) && area.Contains(p)) { on = p; break; } }
                Check("arena "+(arena+1)+" arrow "+plates+" can be walked on",on != default,area);
                if (on == default) continue;
                d.dash = 0;d.hunter.path.Clear();d.hunter.p = d.home+new Vector2(0,4);d.Step();
                float slow = d.HuntSpeed;
                d.hunter.p = on;d.Step();
                Same("arrow speed",slow+1,d.HuntSpeed);Same("arrow time",Duel.DashTime,d.dash);
                d.hunter.path.Clear();d.hunter.p = d.home+new Vector2(0,4);Wait(d,Duel.DashTime+.2f);
                Same("arrow runs out",slow,d.HuntSpeed);
            }
            Check("arena "+(arena+1)+" has arrows",plates == (arena == 5 ? 4 : 9),plates);
        }
        World.SetArena(1);
    }
    static void Cloak()
    {
        var d = Fresh(1000);
        Camp(d);
        Until(d,61); Check("no field before a structure",!d.ninja);
        d.runner.p += Vector2.zero;
        Build(d,1); Check("cloak field on",d.ninja); Same("ten percent faster",1.1,d.GasMultiplier,.001);
        d.hunter.p = d.home; Check("runner hidden",!d.Visible(d.runner,true));
        // A cloak still shimmers in plain sight, can not be struck, and fails a step beyond the reach of the blades.
        var wallOf = default(Duel.Unit); foreach (var b in d.buildings.Values) wallOf = b;
        var side = Vector2.zero;
        foreach (var way in new[]{Vector2.up,Vector2.down,Vector2.left,Vector2.right})
        {
            bool open = true; for (float s=.6f; s<=4; s+=.2f) open &= World.Walkable((int)(d.runner.p.x+way.x*s),(int)(d.runner.p.y+way.y*s));
            if (open) { side = way; break; }
        }
        Check("room beside the runner",side != Vector2.zero);
        d.hunter.p = d.runner.p+side*4; Check("shimmer in sight",d.Glimpsed(d.runner)&&!d.Visible(d.runner,true));
        d.hunter.p = d.runner.p+side*2.7f; Check("still a shimmer",d.Glimpsed(d.runner)&&!d.Visible(d.runner,true));
        d.hunter.p = d.runner.p+side*2.4f; Check("plain when close",!d.Glimpsed(d.runner)&&d.Visible(d.runner,true));
        d.hunter.p = wallOf.p+new Vector2(0,Duel.Width(wallOf.plan)*.5f+2.4f); Check("building plain when close",d.HunterDetects(wallOf));
        d.hunter.p = d.runner.p+side*(d.rules.Sight+2); Check("no shimmer out of sight",!d.Glimpsed(d.runner));
        Build(d,2); d.Step(); Check("a turret ends it",!d.ninja);
        d = Fresh(1000); Camp(d); d.Order(false,148,0); Until(d,61); Build(d,1); Check("toggle keeps it off",!d.ninja);
    }

    static void Sacrificed()
    {
        var d = Fresh(1e8,1e7);
        Camp(d);
        var gen = Build(d,0); var wall = Build(d,1);
        Raise(d,gen,6); d.Order(false,151,Route.Cell(gen.p)); Check("needs a power wall",!d.sacrificed);
        Raise(d,wall,17); d.Order(false,151,Route.Cell(gen.p));
        Check("sacrificed",d.sacrificed && wall.sacred && wall.hp == 500000 && wall.shield == 500000 && d.Count(0) == 0);
        Same("sacred wall takes 30%",3000,d.HurtField(wall,10000),.1);
        Check("no generator again",Build(d,0) == null);
        d.Order(false,150,Route.Cell(wall.p)); Check("cannot be salvaged",wall.hp > 0);
    }

    static void Turrets()
    {
        var d = Fresh(1000);
        Camp(d);
        var gun = Build(d,2);
        Until(d,40.5f);
        d.hunter.p = gun.p+new Vector2(3,0); d.hunter.held = false;
        d.Order(true,18,0);
        float life = d.hunter.hp; Wait(d,3);
        Check("turret 1 deals about 1 per second",life-d.hunter.hp >= 1 && life-d.hunter.hp <= 4,life-d.hunter.hp);
        d.Order(false,162,Route.Cell(gun.p)); d.hunter.hp = 100; float before = d.hurt;
        Wait(d,2); Same("held turret is silent",before,d.hurt);
    }

    static void Doom()
    {
        var d = Fresh(0,60000512);
        Camp(d);
        int cell = Route.Cell(Build(d,5).p);
        d.Order(false,91,cell); Same("paid",0,d.ore);
        Wait(d,1.8f); Same("two second delay",0,d.winner); Wait(d,.4f); Same("hunter dead",1,d.winner);
    }

    static void Gold()
    {
        World.SetArena(4);
        var d = new Duel(3);
        int spot = -1;
        foreach (var m in World.Minerals)
        {
            if (m.z > 155 || !d.RichField(m)) continue;
            for (int y=-5; y<=5 && spot < 0; y++) for (int x=-5; x<=5 && spot < 0; x++)
            {
                int c = Route.Cell(new Vector2(m.x+x,m.z+y));
                if (d.GoldLocked(Route.At(c)) && World.Buildable(c&255,c>>8) && Vector2.Distance(Route.At(c),d.home) > 5) spot = c;
            }
        }
        Check("large arena has rich ground",spot >= 0);
        if (spot >= 0)
        {
            Check("gold ground locked early",!d.CanPlan(spot));
            while (d.time < 300.1f) { d.runner.hp = 10; d.Step(); }
            Check("gold ground open after five minutes",d.CanPlan(spot),d.time);
        }
        World.SetArena(1);
    }

    // Every order with odd cells must be refused quietly.
    static void Guards()
    {
        var d = Fresh(1e6,1e6);
        var random = new System.Random(3);
        for (int i=0; i<20000 && d.winner == 0; i++)
        {
            int op = random.Next(1024);
            if (op == 8) continue;
            int near = Route.Cell(d.runner.p+new Vector2(random.Next(-5,6),random.Next(-5,6)));
            int cell = random.Next(4) == 0 ? random.Next(-10,65600) : random.Next(3) == 0 ? random.Next(60) : near;
            d.Order(random.Next(2) == 0,op,cell);
            if (i%10 == 0) d.Step();
        }
        Check("money never negative",d.rules.minerals >= 0 && d.ore >= -.001 && d.rules.credits >= 0,d.rules.minerals+" "+d.ore);
    }

    static ulong Hash(Duel d)
    {
        ulong h = 14695981039346656037;
        void Mix(double v) { h = (h^(ulong)BitConverter.DoubleToInt64Bits(v))*1099511628211; }
        void Body(Duel.Unit u)
        {
            Mix(u.id); Mix(u.p.x); Mix(u.p.y); Mix(u.hp); Mix(u.shield); Mix(u.level); Mix(u.kind); Mix(u.action);
            Mix(u.goal); Mix(u.reload); Mix(u.build); Mix(u.upgrade); Mix(u.train); Mix(u.path.Count); Mix(u.queue.Count);
        }
        Mix(d.time); Mix(d.winner); Mix(d.rules.minerals); Mix(d.ore); Mix(d.rules.credits); Mix(d.rules.gas);
        Mix(d.eventCount); Mix(d.points); Mix(d.BuyRate); Mix(d.SellRate);
        Body(d.runner); Body(d.hunter);
        foreach (var u in d.workers) Body(u);
        foreach (var u in d.forces) Body(u);
        foreach (var pair in d.buildings) { Mix(pair.Key); Body(pair.Value); }
        return h;
    }

    // Two peers fed the same orders, stepped side by side as in a LAN match.
    static void Determinism()
    {
        float total = 0;
        int most = 0;
        var kinds = new HashSet<int>();
        for (int seed=1; seed<=10; seed++)
        {
            var a = Fresh(1e9,2e8); var b = Fresh(1e9,2e8);
            a.autoRepair = b.autoRepair = true;
            var random = new System.Random(seed);
            int[] ops = { 1,1,2,3,4,5,5,6,15,16,17,18,64,66,70,71,76,77,79,80,82,85,87,89,92,93,153,154,155,157,158,160,
                163,148,150,166,167,167,168,169,173,175,176,256,257,259,260,261,263,264,265,267,273,274,278,279,281,513,527 };
            int[] red = { 1,15,20,15,10,11,12,13,17,70,72,203,384,390,527,513 };
            bool same = true;
            for (int step=0; step<20*300 && a.winner == 0 && same; step++)
            {
                if (step%7 == 0)
                {
                    int op = ops[random.Next(ops.Length)];
                    int cell = Route.Cell(a.runner.p+new Vector2(random.Next(-5,6),random.Next(-5,6)));
                    int pick = random.Next(1000);
                    if (op == 167 || op == 175) cell = a.forces.Count == 0 ? 0 : a.forces[pick%a.forces.Count].id;
                    else if (op == 5 || op == 6 || op >= 76 && op <= 93 || op >= 153 && op <= 163)
                    {
                        // Usually a building that can take the order.
                        int n = 0;
                        foreach (var pair in a.buildings)
                            if (op < 76 || pair.Value.kind == (op <= 80 ? 3 : Duel.Producer(op))) { cell = pair.Key; if (n++ == pick%8) break; }
                    }
                    a.Order(false,op,cell); b.Order(false,op,cell);
                }
                if (step%23 == 0)
                {
                    int op = red[random.Next(red.Length)];
                    int cell = Route.Cell(a.runner.p+new Vector2(random.Next(-30,31),random.Next(-30,31)));
                    a.Order(true,op,cell); b.Order(true,op,cell);
                }
                // Keep the runner in play so the match runs long enough.
                if (step%20 == 0) a.runner.hp = b.runner.hp = 10;
                a.Step(); b.Step();
                if (step%10 == 0) same = Hash(a) == Hash(b);
                foreach (var u in a.forces) kinds.Add(u.kind);
                most = Mathf.Max(most,a.buildings.Count);
            }
            Check("seed "+seed+" identical at "+a.time.ToString("0")+"s",same && Hash(a) == Hash(b));
            total += a.time;
        }
        log.AppendLine("determinism: "+total.ToString("0")+"s simulated per peer, up to "+most+" buildings, unit kinds "+string.Join(" ",kinds));
        Check("several minutes simulated",total >= 300,total);
    }

    // ---- practice bots ----

    static Duel BotMatch(int arena, int probe, int hunter, int seed, out Bot runner, out Bot chaser)
    {
        World.SetArena(arena+1);
        runner = new Bot { level=probe, seed=seed };
        chaser = new Bot { level=hunter, seed=seed+500 };
        return new Duel(arena,true);
    }

    static void BotEscape()
    {
        for (int arena=0; arena<6; arena++)
        {
            var d = BotMatch(arena,2,2,7,out var runner,out var chaser);
            Vector2 start = d.runner.p;
            bool drove = false;
            for (int step=0; step<20*75 && d.winner == 0; step++)
            {
                if (step%6 == 0) { runner.Think(d,false); chaser.Think(d,true); }
                d.Step();
                drove |= d.ride != null && Vector2.Distance(d.runner.p,start) > 5;
            }
            Check("bot drives off in arena "+arena,drove);
            Check("bot gets out in arena "+arena,runner.uses[176] > 0,runner.uses[176]);
            Check("bot orders a base in arena "+arena,runner.uses[256] > 0,runner.uses[256]);
        }
    }

    // Changing what a side cannot see must not change its orders.
    static void BotFair()
    {
        for (int side=0; side<2; side++)
        {
            bool red = side == 1;
            var a = BotMatch(0,2,2,21,out var runner,out var chaser);
            var b = BotMatch(0,2,2,21,out var runner2,out var chaser2);
            Bot.Study(a);
            bool same = true;
            int hidden = 0;
            for (int step=0; step<20*300 && a.winner == 0 && same; step++)
            {
                if (step%6 == 0)
                {
                    runner.Think(a,false); chaser.Think(a,true);
                    if (red) runner2.Think(b,false);
                    var undo = red ? HideRunner(b) : HideHunter(b);
                    if (undo != null) hidden++;
                    if (red) chaser2.Think(b,true); else runner2.Think(b,false);
                    undo?.Invoke();
                    if (!red) chaser2.Think(b,true);
                    for (int i=0; i<runner.uses.Length; i++) same &= runner.uses[i] == runner2.uses[i] && chaser.uses[i] == chaser2.uses[i];
                }
                a.Step(); b.Step();
                if (step%10 == 0) same &= Hash(a) == Hash(b);
            }
            Check((red ? "hunter" : "runner")+" bot ignores what it cannot see, until "+a.time.ToString("0")+"s",same,runner.note+" / "+chaser.note+" vs "+runner2.note+" / "+chaser2.note);
            Check("most of the match was hidden",hidden > 100,hidden);
        }
    }
    static Action HideHunter(Duel d)
    {
        var h = d.hunter;
        if (d.Visible(h,false)) return null;
        Vector2 p = h.p;
        float hp = h.hp;
        h.p = d.home; h.hp = hp*.5f+1;
        void Undo() { h.p = p; h.hp = hp; }
        if (!d.Visible(h,false)) return Undo;
        Undo();
        return null;
    }
    static Action HideRunner(Duel d)
    {
        // A shimmer in plain sight counts as seen: a player notices it too.
        bool Sees(Duel.Unit u) => d.Visible(u,true) || d.Glimpsed(u);
        double gas = d.rules.minerals, ore = d.ore;
        Vector2 p = d.runner.p;
        bool move = d.ride == null && !Sees(d.runner);
        if (move) { d.runner.p = d.home; if (Sees(d.runner)) { d.runner.p = p; move = false; } }
        var moved = new List<(Duel.Unit,Vector2)>();
        foreach (var list in new[] { d.workers, d.forces })
            foreach (var u in list)
            {
                if (u.carrier != null || Sees(u)) continue;
                Vector2 was = u.p;
                u.p = d.home;
                if (Sees(u)) u.p = was; else moved.Add((u,was));
            }
        d.rules.minerals = gas*9+77; d.ore = ore*9+77;
        return () => { d.rules.minerals = gas; d.ore = ore; d.runner.p = p; foreach (var m in moved) m.Item1.p = m.Item2; };
    }

    // The match list over the real network cards, and over loopback alone.
    static void OpenMatches()
    {
        foreach (bool local in new[] { true, false })
        {
            string way = local ? "on this computer" : "on the network";
            using var ask = new Beacon(false,local);
            Beacon.Match Look(Beacon host, int terms, float seconds, bool wanted)
            {
                var watch = System.Diagnostics.Stopwatch.StartNew();
                while (watch.Elapsed.TotalSeconds < seconds)
                {
                    host?.Tick(terms); ask.Tick(); System.Threading.Thread.Sleep(5);
                    if (ask.matches.Count > 0 == wanted && (!wanted || ask.matches[0].terms == terms)) break;
                }
                return ask.matches.Count > 0 ? ask.matches[0] : null;
            }
            var open = new Beacon(true,local);
            var found = Look(open,1234,4,true);
            Check("open match found "+way,found != null && found.terms == 1234,ask.matches.Count);
            Check("new settings arrive "+way,Look(open,77,3,true)?.terms == 77);
            // Garbage from the network must not get in.
            using (var stray = new System.Net.Sockets.UdpClient())
                foreach (int size in new[] { 0,3,12,40,900 }) stray.Send(new byte[size],size,new System.Net.IPEndPoint(System.Net.IPAddress.Loopback,42771));
            Look(open,77,.2f,false);
            Same("one row per host "+way,1,ask.matches.Count);
            UnityEngine.Debug.Log("FOUND "+way+": loopback "+(found?.address.StartsWith("127.") ?? false));
            open.Dispose();
            Check("closed match disappears "+way,Look(null,0,5,false) == null);
        }
    }

    // Whole matches on every map: nobody may stand inside a wall, hang on a corner or run into a fault.
    static void BotMaps()
    {
        // NF_DEEP plays many more and longer matches.
        int rounds = int.TryParse(Environment.GetEnvironmentVariable("NF_DEEP"),out int deep) ? deep : 1;
        int longest = int.TryParse(Environment.GetEnvironmentVariable("NF_LONG"),out int seconds) ? seconds : 1500;
        string one = Environment.GetEnvironmentVariable("NF_MATCH") ?? "";     // "arena.round" plays only that one
        for (int round=0; round<rounds; round++) for (int arena=0; arena<6; arena++)
        {
            if (one != "" && one.IndexOf((arena+1)+"."+round+";") < 0) continue;
            var watch = System.Diagnostics.Stopwatch.StartNew();
            var d = BotMatch(arena,round == 0 ? 2 : round%3,round == 0 ? 2 : round/3%3,7+arena+round*31,out var runner,out var chaser);
            var still = new Dictionary<Duel.Unit,(Vector2 at,float since)>();
            string inside = null, stuck = null, fault = null; int built = 0, guns = 0; double slowP = 0, slowZ = 0; int slows = 0; string slowNote = ""; float firstGun = 0, harm = 0, life = 0, armed = 0;
            try
            {
                for (int step=0; step<20*(rounds > 1 ? longest : 360) && d.winner == 0; step++)
                {
                    if (step%6 == 0)
                    {
                        long t0 = System.Diagnostics.Stopwatch.GetTimestamp(); runner.Think(d,false);
                        long t1 = System.Diagnostics.Stopwatch.GetTimestamp(); chaser.Think(d,true);
                        long t2 = System.Diagnostics.Stopwatch.GetTimestamp();
                        double one1 = (t1-t0)*1000.0/System.Diagnostics.Stopwatch.Frequency, two = (t2-t1)*1000.0/System.Diagnostics.Stopwatch.Frequency;
                        if (one1 > slowP) { slowP = one1; slowNote = runner.note+"@"+(int)d.time; }
                        slowZ = Math.Max(slowZ,two); if (one1 > 8 || two > 8) slows++;
                    }
                    d.Step();
                    built = Math.Max(built,d.buildings.Count);
                    if (d.hunter.hp < life) harm += life-d.hunter.hp;
                    life = d.hunter.hp;
                    if (step%10 != 0) continue;
                    int fire = d.Count(2);
                    guns = Math.Max(guns,fire);
                    if (fire > 0) { armed += .5f; if (firstGun == 0) firstGun = d.time; }
                    var all = new List<Duel.Unit>(d.forces); all.AddRange(d.workers);
                    if (d.ride == null) all.Add(d.runner);
                    if (d.active) all.Add(d.hunter);
                    foreach (var u in all)
                    {
                        if (u.carrier != null || u.hp <= 0) continue;
                        if (!World.Walkable((int)u.p.x,(int)u.p.y)) inside ??= $"kind {u.kind} at {u.p} t={d.time:0}";
                        bool busy = u.kind == Duel.Merc && Vector2.Distance(u.p,d.hunter.p) < 14 || u.foe != null && u.foe.hp > 0 && Vector2.Distance(u.p,u.foe.p) < 4;     // striking, not stuck
                        if (busy || u.path.Count == 0 || !still.TryGetValue(u,out var was) || Vector2.Distance(was.at,u.p) > .05f) still[u] = (u.p,d.time);
                        else if (d.time-was.since > 8) stuck ??= $"kind {u.kind} action {u.action} at {u.p} t={d.time:0} goal {Route.At(u.goal)} path {u.path.Count} next {d.Waypoint(u,u.path.Peek())} foe {(u.foe == null ? "none" : u.foe.kind+" hp "+u.foe.hp+" at "+u.foe.p+" lvl "+u.foe.level)} prison {d.prison} reload {u.reload:0.0}";
                    }
                }
            }
            catch (Exception e) { fault = e.ToString(); }
            UnityEngine.Debug.Log($"MAPS arena {arena+1} round {round}: winner {d.winner} after {d.time:0}s, most buildings {built}, ore {d.ore:0} gas {d.rules.minerals:0}, zealot damage {d.rules.Damage:0} life {d.rules.MaxHP:0} worth {d.rules.Wealth:0}, workers {d.workers.Count}, forts {runner.forts} moves {runner.moves} wrecks {runner.wrecks} guns {guns} first {firstGun:0} armed {armed:0} harm {harm:0} end '{runner.note}' chaser '{chaser.note}' doom {d.doom:0} jail {d.prison:0} library {d.Count(5)} tries {runner.uses[Duel.PlanBase+5]} sold {runner.uses[150]} think probe {slowP:0.0} ({slowNote}) zealot {slowZ:0.0} slow {slows}, {watch.ElapsedMilliseconds} ms");
            Check("arena "+(arena+1)+" match runs without a fault",fault == null,fault);
            Check("arena "+(arena+1)+" nobody inside a wall",inside == null,inside);
            Check("arena "+(arena+1)+" nobody stuck",stuck == null,stuck);
            Check("arena "+(arena+1)+" Probe gets a base up",built >= 2,built);
        }
    }
    static void BotDuel()
    {
        double spent = 0;
        int calls = 0;
        for (int seed=1; seed<4; seed++)
        {
            var d = BotMatch(0,seed-1,seed-1,seed,out var runner,out var chaser);
            var clock = new System.Diagnostics.Stopwatch();
            for (int step=0; step<20*420 && d.winner == 0; step++)
            {
                if (step%6 == 0) { clock.Start(); runner.Think(d,false); chaser.Think(d,true); clock.Stop(); calls += 2; }
                d.Step();
            }
            spent += clock.Elapsed.TotalMilliseconds;
        }
        Check("bots think in under a millisecond",spent/calls < 1,spent/calls);
    }
}
