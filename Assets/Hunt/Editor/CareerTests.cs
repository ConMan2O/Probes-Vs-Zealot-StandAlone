using System;
using System.IO;
using UnityEngine;

// Checks for levels, ranks, rewards, the saved career and the network card.
public static partial class SimTests
{
    static void Levels()
    {
        Same("level at the start", 1, Ladder.Level(0));
        Same("level never below one", 1, Ladder.Level(-50));
        bool fits = true; int before = 1;
        for (long xp = 0; xp < 90000; xp += 37)
        {
            int level = Ladder.Level(xp, out int into);
            fits &= level >= before && into >= 0 && into < Ladder.Cost(level) && Ladder.Start(level) + into == xp;
            before = level;
        }
        Check("levels rise without gaps", fits);
        for (int level = 1; level < 60; level++)
        {
            if (Ladder.Level(Ladder.Start(level)) != level) Check("level " + level + " begins at its own mark", false, Ladder.Level(Ladder.Start(level)));
            if (level > 1 && Ladder.Level(Ladder.Start(level) - 1) != level - 1) Check("level " + level + " not a point early", false);
        }
        Check("levels are endless", Ladder.Level(Ladder.Start(5000)) == 5000 && Ladder.Level(long.MaxValue, out int top) == Ladder.TopLevel && top < Ladder.Cost(99));
        // A normal match brings a new player about one level, a veteran a quarter of one.
        var m = new Ladder.Match { foe = Ladder.Foe.Normal, won = true, seconds = 600, deeds = 80 };
        int gain = Ladder.Experience(m);
        Check("a match is about one early level", gain >= Ladder.Cost(1) && gain < Ladder.Start(4), gain);
        Check("a match is part of a late level", gain * 3 < Ladder.Cost(40), gain);
        // Short games are never worth it: experience per minute must not fall with length up to ten minutes.
        m.seconds = 59; Same("under a minute gives nothing", 0, Ladder.Experience(m));
        m.deeds = 0; m.seconds = 61; Check("a one minute win gives little", Ladder.Experience(m) < 45, Ladder.Experience(m));
        float rate = 0; bool grows = true;
        for (int s = 60; s <= 300; s += 30) { m.seconds = s; float now = Ladder.Experience(m) * 60f / s; grows &= now >= rate - 1.5f; rate = now; }
        Check("rushing does not pay", grows, rate);
        m.seconds = 600; int normal = Ladder.Experience(m);
        m.foe = Ladder.Foe.Person; Check("a person is worth more", Ladder.Experience(m) > normal);
        m.won = false; int lost = Ladder.Experience(m); m.left = true; Check("leaving halves and more", Ladder.Experience(m) * 2 <= lost, Ladder.Experience(m));
        m.seconds = 1e6f; m.deeds = int.MaxValue; m.left = false; m.won = true; Check("no endless match", Ladder.Experience(m) < 1100, Ladder.Experience(m));
    }

    static void Ranks()
    {
        string all = ""; for (int i = 0; i < 15; i++) all += Ladder.Name(Ladder.Rank(i * 100)) + " ";
        Check("ranks in order", all == "D- D D+ C- C C+ B- B B+ A- A A+ S S1 S2 ", all);
        Check("S goes on", Ladder.Name(Ladder.Rank(2200)) == "S10" && Ladder.Name(Ladder.Rank(11200)) == "S100" && Ladder.Name(Ladder.Rank(101200)) == "S1000");
        Check("grades and marks", Ladder.Grade(0) == 0 && Ladder.Grade(3) == 1 && Ladder.Grade(11) == 3 && Ladder.Grade(12) == 4 && Ladder.Grade(500) == 4 && Ladder.Mark(3) == -1 && Ladder.Mark(4) == 0 && Ladder.Mark(5) == 1 && Ladder.Mark(12) == 0 && Ladder.Mark(14) == 0);
        var m = new Ladder.Match { foe = Ladder.Foe.Person, won = true, seconds = 400, streak = 1 };
        Same("win against a person", 25, Ladder.Points(m, 500));
        m.streak = 4; Same("third win in a row and later pays more", 31, Ladder.Points(m, 500));
        m.streak = 900; Same("streak bonus has a limit", 40, Ladder.Points(m, 500));
        m.won = false; Same("loss against a person", -20, Ladder.Points(m, 500));
        Same("S falls slowly", -10, Ladder.Points(m, 1500));
        Same("loss in D is small", -5, Ladder.Points(m, 150));
        Same("a D rank stays", -3, Ladder.Points(m, 203)); Same("bottom", 0, Ladder.Points(m, 0));
        bool bot = true;
        foreach (var foe in new[] { Ladder.Foe.Easy, Ladder.Foe.Normal, Ladder.Foe.Hard })
        {
            m.foe = foe; m.won = true; m.streak = 9; int win = Ladder.Points(m, 350); m.won = false; bot &= win > 0 && win < 40 && Ladder.Points(m, 350) < 0;
        }
        Check("computer matches count, but less", bot);
        m.won = true; m.foe = Ladder.Foe.Easy;
        Check("easy leads to C+ and no further", Ladder.Points(m, 595) == 4 && Ladder.Points(m, 600) == 0 && Ladder.Points(m, 1500) == 0);
        m.foe = Ladder.Foe.Normal; Check("normal leads to A+", Ladder.Points(m, 1199) == 0 && Ladder.Points(m, 1190) == 9);
        m.foe = Ladder.Foe.Hard; Check("hard has no roof", Ladder.Points(m, 99000) >= 20);
        m.seconds = 30; Check("a short match moves nothing", Ladder.Points(m, 500) == 0);
    }

    static void Careers()
    {
        var p = new Profile(); var m = new Ladder.Match { foe = Ladder.Foe.Person, seconds = 700, deeds = 60, won = true };
        long xp = 0; bool rises = true;
        for (int i = 0; i < 120; i++) { var g = p.Book(m, i % 2 == 1); rises &= g.counted && p.experience > xp && g.from == xp && g.to == p.experience; xp = p.experience; }
        Check("every match adds experience", rises);
        Check("sides are kept apart", p.wins[0] == 60 && p.wins[1] == 60 && p.Played == 120 && p.bestStreak == 120);
        Check("120 wins reach S", p.Rank >= Ladder.StepS, Ladder.Name(p.Rank));
        int peak = p.peak, owned = p.owned.Count; m.won = false; for (int i = 0; i < 400; i++) p.Book(m, true);
        Check("losing lowers the rank only", p.points < peak && p.peak == peak && p.experience > xp && p.streak == 0);
        Check("rewards stay", p.owned.Count >= owned && p.Has("h.Sovereign"));
        // Each reward exactly once, and nothing before its time.
        var q = new Profile(); int got = 0; var ids = new System.Collections.Generic.HashSet<string>(); bool honest = true;
        foreach (var r in Reward.All) if (!ids.Add(r.id)) Check("reward " + r.id + " exists once", false);
        for (int i = 0; i < 3000; i++) { q.experience += 311; q.points = q.peak = q.peak + 9; int n = q.owned.Count; q.Collect(); got += q.owned.Count - n; foreach (var r in Reward.All) if (q.Has(r.id) != (r.level > 0 ? q.Level >= r.level : q.Rank >= r.rank)) honest = false; }
        Check("rewards arrive on time", honest && got == ids.Count, got);
        int gifts = 0; for (int level = 2; level <= 30; level++) foreach (var r in Reward.All) if (r.level == level) { gifts++; break; }
        Check("most early levels give something", gifts >= 26, gifts);
        var s = new Profile { experience = 500 }; m.seconds = 20; var none = s.Book(m, false);
        Check("short match leaves no trace", !none.counted && s.experience == 500 && s.Played == 0);
        Check("network room for rewards", Reward.Of(Reward.Kind.Runner).Count < 256 && Reward.Of(Reward.Kind.Hunter).Count < 256 && Reward.Of(Reward.Kind.Title).Count < 32 && Reward.Of(Reward.Kind.Frame).Count < 16 && Reward.Of(Reward.Kind.Banner).Count < 16 && Reward.Of(Reward.Kind.Glow).Count < 16);
    }

    static void CareerFile()
    {
        string home = Path.Combine(Path.GetTempPath(), "nightfall-career-" + Guid.NewGuid().ToString("N")), file = Path.Combine(home, "career.json");
        try
        {
            Profile.Folder = home;
            Check("new career", Profile.Mine.Level == 1 && Profile.Mine.points == 0);
            Profile.Change(p => { p.experience = 1000; p.points = p.peak = 340; p.wins[1] = 3; p.Collect(); p.hunterSkin = "h.Ash"; return 0; });
            Profile.Change(p => { p.experience = 2000; return 0; });
            Check("saved and read", Profile.Load().experience == 2000 && Profile.Mine.wins[1] == 3 && Profile.Mine.hunterSkin == "h.Ash");
            Check("no loose ends", !File.Exists(file + ".new"));
            foreach (string junk in new[] { "", "{", "not json at all", "{\"experience\":7}", File.ReadAllText(file).Substring(0, 60) })
            {
                File.WriteAllText(file, junk); var p = Profile.Load();
                Check("a damaged file falls back to the copy", p.experience == 1000 && p.points == 340, p.experience + " after '" + junk + "'");
            }
            Profile.Mine.Save(); Check("and is whole again", Profile.Load().experience == 1000 && File.Exists(file));
            Check("the damaged one is kept aside", File.Exists(Path.Combine(home, "career.damaged.json")));
            File.WriteAllText(file, "{\"version\":1,\"experience\":-5,\"points\":-9,\"wins\":[1],\"hunterSkin\":\"h.Sovereign\",\"runnerSkin\":\"nonsense\"}");
            var odd = Profile.Load(); Check("odd values are repaired", odd.experience == 0 && odd.points == 0 && odd.wins.Length == 2 && odd.losses.Length == 2 && odd.hunterSkin == "" && odd.runnerSkin == "");
            File.Delete(file); File.Delete(Path.Combine(home, "career.backup.json")); Check("nothing left starts anew", Profile.Load().Level == 1);
        }
        finally { Profile.Folder = null; try { Directory.Delete(home, true); } catch (Exception) { } }
    }

    static void Cards()
    {
        var a = new Card { level = 137, points = 4321, runner = "r.Beetle_Nightwing", hunter = "h.Oni_Ghost", title = "t.Endless", frame = "f.night", banner = "b.crown", glow = "g.Daybreak" }; var b = new Card();
        bool ok = true; for (int i = 0; i < Card.Words; i++) ok &= b.Take(i, a.Word(i));
        Check("card survives the wire", ok && a.Equals(b));
        Check("card refuses the wrong order", !new Card().Take(0, a.Word(1)) && !new Card().Take(1, Link.Life) && !new Card().Take(0, 0));
        var wild = new Card(); wild.Take(0, a.Word(0) & ~0x3fffff); wild.Take(2, a.Word(2) | 0x3fffff); wild.Take(3, a.Word(3) | 0x3fffff);
        Check("wild values become plain ones", wild.level == 1 && wild.runner == "" && wild.hunter == "" && wild.frame == "" && Skins.Model(true, wild.hunter) == "Hunter");
        Check("a missing skin falls back", Skins.Model(true, "h.Nothing") == "Hunter" && Skins.Model(false, null) == "Runner" && Skins.Model(true, "h.Nothing", "g.Jade") == "Hunter~Jade" && Skins.Model(true, null, "t.Legend") == "Hunter" && Skins.Model(false, null, "g.Jade") == "Runner" && Skins.Body("Hunter_Frost~Jade") == "Hunter_Frost" && Skins.Plain("Hunter_Frost") == "Hunter" && Skins.Plain("Runner_Rust") == "Runner" && Skins.Plain("Wall2") == "Wall2");
        Check("a chroma stands on its body", Skins.Suit("Hunter_Harrow_Bone~Jade") == "Hunter_Harrow" && Skins.Suit("Hunter_Frost") == "Hunter" && Skins.Suit("Hunter_Oni") == "Hunter_Oni" && Skins.Suit("Wall2") == "Wall2" && Skins.Suit("Runner_Orb_Pearl") == "Runner_Orb" && Skins.Suit("Runner_Rust") == "Runner" && Skins.Suit("Runner") == "Runner" && Reward.SuitOf("r.Strider_Brass") == "r.Strider" && Reward.SuitOf("r.Rust") == "" && Reward.SuitOf("h.Anvil_Titan") == "h.Anvil" && Reward.SuitOf("h.Frost") == "" && Reward.SuitOf("") == "");
        bool dyed = true; string bare = ""; foreach (var r in Reward.All) if (r.Suit != "" && r.Chroma && Skins.Paint(r.Model) == null) { dyed = false; bare += r.id + " "; }
        Check("every chroma has colours and a zone map", dyed, bare);
        var dice = new System.Random(3); bool near = true; var me = new Profile { experience = 9000, points = 700 };
        for (int i = 0; i < 300; i++) { var c = Card.Rival(me, dice); near &= Math.Abs(c.level - me.Level) <= 3 && Math.Abs(c.points - 700) <= 150; }
        Check("computer opponents are near", near);
    }
}
