using System.Collections.Generic;
using UnityEngine;

// The walls round the bases: what is blocked can be seen, what is open can be used, and every way in is as wide as in the source map.
public static partial class SimTests
{
    static void Walls()
    {
        var source = Resources.Load<TextAsset>("Build4Deck").bytes; const int area = 65536; var none = new HashSet<int>();
        for (int arena=1; arena<=6; arena++)
        {
            World.SetArena(arena); var box = World.Bounds;
            var ore = new HashSet<int>(); foreach (var m in World.Minerals) { int c = (int)m.x+256*(int)m.z; ore.Add(c); ore.Add(c-1); }
            if (arena != 5) foreach (var row in World.Barriers) for (int z=row.y; z<=row.z; z++) ore.Add(row.x+256*z);
            var statue = new HashSet<int>(); if (World.HasStatue) for (int i=0; i<9; i++) statue.Add(World.Statue.x+i%3+256*(World.Statue.y+i/3));
            int hidden = 0, bare = 0, edge = 0, unbuilt = 0, before = 0, after = 0, gone = 0; string where = "";
            for (int z=box.yMin; z<box.yMax; z++) for (int x=box.xMin; x<box.xMax; x++)
            {
                int c = x+256*z; bool open = World.Walkable(x,z), wall = World.IsWall(x,z), rock = World.IsRock(x,z), built = World.Buildable(x,z);
                if (built) after++;
                if (arena != 5) { bool was = source[c] != 0 && source[c+area] == 0 && source[c+2*area] == 0 && !ore.Contains(c); if (was) before++; if (was && !built) { gone++; where += $" gone {x},{z}"; } }
                if (World.Level(x,z) > 0 && !open && !wall && !rock && !ore.Contains(c) && !statue.Contains(c)) { hidden++; where += $" hidden {x},{z}"; }
                if (open && (wall || rock)) { hidden++; where += $" open wall {x},{z}"; }
                if (open && !built && !ore.Contains(c)) { unbuilt++; where += $" unbuilt {x},{z}"; }
                if (!open || World.Slope(x,z) != Vector2Int.zero || World.Level(x,z) < 128) continue;
                for (int j=0; j<4; j++)
                {
                    var n = new Vector2Int(x,z)+World.Dir(j);
                    if (World.IsRock(n.x,n.y)) { bare++; where += $" bare {x},{z}"; }
                    if (World.Inside(n.x,n.y) && World.Level(n.x,n.y) < World.Level(x,z) && World.CanStep(x,z,n.x,n.y) && World.Slope(n.x,n.y) == Vector2Int.zero) { edge++; where += $" edge {x},{z}"; }
                }
            }
            if (where.Length > 300) where = where.Substring(0,300);
            Check("every blocked cell is seen in arena "+arena,hidden == 0,hidden+where);
            Check("a wall stands between floor and rock in arena "+arena,bare == 0,bare+where);
            Check("no deck can be left over its edge in arena "+arena,edge == 0,edge+where);
            Check("all floor takes buildings in arena "+arena,unbuilt == 0,unbuilt+where);
            Check("no building ground is lost in arena "+arena,gone == 0,gone+where);

            // Ways on foot and for the Zealot.
            var d = new Duel(arena-1);
            HashSet<int> Reach(bool wide)
            {
                int start = wide ? global::Route.VertexCell(d.home) : global::Route.Cell(d.runner.p);
                if (wide && !global::Route.WideOpen(start,none)) start = global::Route.VertexCell(d.spawn);
                var seen = new HashSet<int>{start}; var next = new Queue<int>(seen);
                while (next.Count > 0) { int a = next.Dequeue(); foreach (int step in new[]{1,-1,256,-256}) { int b = a+step; if (b < 0 || b >= area || seen.Contains(b)) continue; if (wide ? !global::Route.WideStep(a,b,none) : !World.CanStep(a&255,a>>8,b&255,b>>8)) continue; seen.Add(b); next.Enqueue(b); } }
                return seen;
            }
            var foot = Reach(false); var paws = Reach(true); int lost = 0, safe = 0; where = "";
            for (int z=box.yMin; z<box.yMax; z++) for (int x=box.xMin; x<box.xMax; x++)
            {
                if (!World.Buildable(x,z) || ore.Contains(x+256*z)) continue;
                if (!foot.Contains(x+256*z)) { lost++; where += $" {x},{z}"; continue; }
                // The Zealot stands on grid points. One within a cell and a half can strike whoever is here.
                bool near = false; for (int v=-1; v<3; v++) for (int u=-1; u<3; u++) if (paws.Contains(x+u+256*(z+v)) && Mathf.Abs(World.Height(x+u,z+v)-World.Height(x+.5f,z+.5f)) < 1) near = true;
                if (!near) { safe++; where += $" safe {x},{z}"; }
            }
            if (where.Length > 400) where = where.Substring(0,400);
            Debug.Log($"WALLS arena {arena}: buildable {before} > {after}, on foot {foot.Count}, wide {paws.Count}, cut off {lost}, out of the Zealot's reach {safe}{where}");
            Check("the Zealot reaches all building ground in arena "+arena,safe == 0,safe+where);

            // A ramp closed by walls on it, or right behind its upper end, stays closed: the opened floor makes no way round.
            if (arena != 5)
            {
                int ramps = 0, leaks = 0; where = "";
                for (int z=box.yMin+1; z<box.yMax-1; z++) for (int x=box.xMin+1; x<box.xMax-1; x++)
                {
                    var s = World.Slope(x,z); if (s == Vector2Int.zero) continue; var side = new Vector2Int(Mathf.Abs(s.y),Mathf.Abs(s.x));
                    if (World.Slope(x-side.x,z-side.y) == s || World.Slope(x+s.x,z+s.y) != Vector2Int.zero) continue;
                    int wide = 1; while (World.Slope(x+side.x*wide,z+side.y*wide) == s) wide++; ramps++;
                    for (int row=-1; row<=1; row++)
                    {
                        var shut = new HashSet<int>(); for (int k=0; k<wide; k++) for (int r=0; r<2; r++) { var c = new Vector2Int(x,z)+side*k+s*(row+r); shut.Add(c.x+256*c.y); }
                        bool Leak(System.Func<int,bool> open)
                        {
                            var low = new Vector2Int(x,z)-s*2; int a0 = low.x+256*low.y; if (shut.Contains(a0)) return false;
                            var seen = new HashSet<int>{a0}; var next = new Queue<int>(seen);
                            while (next.Count > 0)
                            {
                                int a = next.Dequeue();
                                foreach (int step in new[]{1,-1,256,-256,257,255,-255,-257})
                                {
                                    int b = a+step; int bx = b&255, bz = b>>8; if (seen.Contains(b) || shut.Contains(b) || Mathf.Abs(bx-x) > 7 || Mathf.Abs(bz-z) > 7) continue;
                                    if (!open(b) || !World.CanStep(a&255,a>>8,bx,bz) || shut.Contains((a&255)|(b&~255)) || shut.Contains((b&255)|(a&~255))) continue;
                                    if (!open((a&255)|(b&~255)) || !open((b&255)|(a&~255))) continue;
                                    if (World.Slope(bx,bz) == Vector2Int.zero && World.Level(bx,bz) == World.Level(x+s.x,z+s.y)) return true;
                                    seen.Add(b); next.Enqueue(b);
                                }
                            }
                            return false;
                        }
                        if (Leak(c => true) && !Leak(c => source[c+area] == 0)) { leaks++; where += $" {x},{z} row {row}"; }
                    }
                }
                Check("closed ramps stay closed in arena "+arena,ramps > 0 && leaks == 0,leaks+" of "+ramps+where);
            }
        }
        // The same map every time, whatever was played before.
        long Print() { long h = 17; for (int z=0; z<256; z++) for (int x=0; x<256; x++) h = h*31+(World.Walkable(x,z) ? 1 : 0)+(World.IsWall(x,z) ? 2 : 0)+(World.IsRock(x,z) ? 4 : 0)+World.Level(x,z)*8; return h; }
        var prints = new long[7]; for (int arena=1; arena<=6; arena++) { World.SetArena(arena); prints[arena] = Print(); }
        for (int arena=6; arena>0; arena--) { World.SetArena(arena); Check("the same walls again in arena "+arena,Print() == prints[arena]); }
        World.SetArena(1);
    }
}
