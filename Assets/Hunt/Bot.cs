using System.Collections.Generic;
using UnityEngine;

// Practice opponents issue the same orders as a player and only use what their
// side can see. The terrain itself is public. The runner lives in BotProbe.cs,
// the hunter in BotHunt.cs.
public sealed partial class Bot
{
    /// <summary>0 easy, 1 normal, 2 hard: how often it thinks, how early it reacts, how well it spends.</summary>
    public int level = 1;
#if NIGHTFALL_PAIR_TESTS
    public System.Action<int,int> send;
#endif
    /// <summary>Fixes the bot's random choices when not zero.</summary>
    public int seed;
    /// <summary>What the bot is doing, for debugging.</summary>
    public string note = "";
    /// <summary>Orders given so far, by op.</summary>
    public readonly int[] uses = new int[1024];
    System.Random random;
    Duel match;
    Survey map;
    int turn;

    public void Think(Duel d, bool red)
    {
        if (d.winner != 0) return;
        if (match != d)
        {
            match = d;
            random = seed != 0 ? new System.Random(seed) : new System.Random();
            map = Survey.Of(d);
            turn = 0;
            System.Array.Clear(uses,0,uses.Length);
            if (red) BeginHunt(); else BeginRun(d);
        }
        map.Work();
        // Weaker bots react and decide less often.
        turn++;
        if (level < 2 && turn%(level == 0 ? 5 : 2) != 0) return;
        if (red) Hunt(d); else Run(d);
    }

    public string Map => map == null ? "" : "camps "+map.camps.Count+" forts "+map.forts.Count+" done "+map.Done;
    void Say(bool red, int op, int cell)
    {
        uses[op&1023]++;
#if NIGHTFALL_PAIR_TESTS
        if(send!=null){send(op,cell);return;}
#endif
        match.Order(red,op,cell);
    }

    /// <summary>Finishes the terrain study at once instead of a little per thought.</summary>
    public static void Study(Duel d) { var s = Survey.Of(d); while (!s.Done) s.Work(); }

    static float Far(int a, Vector2 p) => Vector2.Distance(Route.At(a),p);

    /// <summary>Ground for a base: room for the large buildings, and minerals close to the depot.</summary>
    sealed class Camp { public int center, banks; public float walk; }

    /// <summary>Ground that a few two-by-two walls close to the hunter. Runners still slip through one-cell gaps.</summary>
    sealed class Fort
    {
        public int center, room, banks;
        public float walk, span;
        public readonly List<int> walls = new();
        public readonly HashSet<int> inside = new();
    }

    // What the terrain offers. Forts are searched a little per thought and kept for later matches.
    sealed class Survey
    {
        static readonly Dictionary<int,Survey> known = new();
        public static Survey Of(Duel d)
        {
            int key = Route.Cell(d.home);
            if (!known.TryGetValue(key,out var survey)) known[key] = survey = new Survey(d);
            return survey;
        }

        // Small pockets first, then plateaus with a sparser and wider search.
        const int Near = 17, Wide = 39, Most = (2*Wide+1)*(2*Wide+1), Nodes = 2*Most, MaxCut = 18, MaxWalls = 6;
        static int R, W;
        readonly Vector2 home;
        /// <summary>Steps from the shop, -1 where nobody can walk.</summary>
        public readonly float[] walk = new float[65536];
        /// <summary>Cells a miner can cut from.</summary>
        public readonly byte[] bank = new byte[65536];
        public readonly List<Camp> camps = new();
        public readonly List<Fort> forts = new();
        /// <summary>Evenly spread reachable points for scouting and mines.</summary>
        public readonly List<int> points = new();
        public float farthest;
        readonly List<int> samples = new();
        readonly List<int> sparse = new();
        int next;
        public bool Done => next >= samples.Count+sparse.Count;

        Survey(Duel d)
        {
            home = d.home;
            System.Array.Fill(walk,-1);
            int start = Route.Cell(d.spawn);
            var queue = new Queue<int>();
            queue.Enqueue(start);
            walk[start] = 0;
            foreach (var m in World.Minerals)
                for (int y=-1; y<=1; y++) for (int x=-2; x<=2; x++)
                {
                    int cx = (int)m.x+x, cy = (int)m.z+y;
                    if ((uint)cx > 255 || (uint)cy > 255 || !World.Walkable(cx,cy)) continue;
                    var p = new Vector2(cx+.5f,cy+.5f);
                    if (Mathf.Abs(m.x-p.x) <= 1.51f && Mathf.Abs(m.z-p.y) <= 1.01f && Mathf.Abs(World.Height(m.x,m.z)-Duel.H(p)) < .25f) bank[cx+256*cy] = 1;
                }
            int[] steps = { 1,-1,256,-256 };
            while (queue.Count > 0)
            {
                int a = queue.Dequeue();
                foreach (int step in steps)
                {
                    int b = a+step;
                    if ((uint)b > 65535 || walk[b] >= 0 || !World.CanStep(a&255,a>>8,b&255,b>>8)) continue;
                    walk[b] = walk[a]+1;
                    farthest = walk[b];
                    queue.Enqueue(b);
                }
                int cx = a&255, cy = a>>8;
                if (cx%6 == 3 && cy%6 == 3) points.Add(a);
                if (cx%4 != 1 || cy%4 != 1 || !World.Buildable(cx,cy) || Far(a,home) < 14) continue;
                samples.Add(a);
                if (cx%12 == 1 && cy%12 == 1) sparse.Add(a);
                Settle(a);
            }
        }

        void Settle(int center)
        {
            int cx = center&255, cy = center>>8, room = 0, banks = 0;
            if (cx < 9 || cy < 9 || cx > 246 || cy > 246) return;
            float height = Duel.H(Route.At(center));
            for (int y=-8; y<=8; y++) for (int x=-8; x<=8; x++)
            {
                int c = center+x+256*y;
                if (Mathf.Abs(Duel.H(Route.At(c))-height) > .1f) continue;
                if (Mathf.Abs(x) <= 6 && Mathf.Abs(y) <= 6 && World.Buildable(cx+x,cy+y)) room++;
                banks += bank[c];
            }
            if (room >= 95 && banks >= 6 && Fits(center,null)) camps.Add(new Camp { center=center,banks=banks });
        }

        // Can the generator, a market, a depot and a library stand here with lanes between them?
        bool Fits(int center, HashSet<int> inside)
        {
            int placed = 0;
            shut.Clear();
            for (int y=-8; y<=5; y++) for (int x=-8; x<=5; x++)
            {
                if (x > -6 && x < 2 && y > -6 && y < 2) continue;
                bool free = true;
                for (int v=0; v<4 && free; v++) for (int u=0; u<4 && free; u++)
                {
                    int c = center+x+u+256*(y+v);
                    free = World.Buildable(c&255,c>>8) && (inside == null || inside.Contains(c)) && bank[c] == 0 && Mathf.Abs(Duel.H(Route.At(c))-Duel.H(Route.At(center))) < .01f && !shut.Contains(c);
                }
                if (!free || ++placed == 4) { if (placed == 4) return true; continue; }
                for (int v=-1; v<5; v++) for (int u=-1; u<5; u++) shut.Add(center+x+u+256*(y+v));
            }
            return false;
        }

        public void Work()
        {
            if (Done) return;
            var clock = System.Diagnostics.Stopwatch.StartNew();
            // Samples come sorted by walking distance: stride through them for an even spread.
            while (!Done && clock.ElapsedMilliseconds < 2)
            {
                bool wide = next >= samples.Count;
                R = wide ? Wide : Near; W = 2*R+1;
                Examine(wide ? sparse[next-samples.Count] : samples[(int)((long)next*797%samples.Count)],wide);
                next++;
            }
        }

        static readonly int[] head = new int[Nodes], to = new int[14*Most], cap = new int[14*Most], link = new int[14*Most];
        static readonly int[] from = new int[Nodes], line = new int[Nodes];
        static readonly bool[] open = new bool[Most], pad = new bool[Most], cut = new bool[Most];
        static readonly HashSet<int> none = new(), shut = new();
        static int edges;
        static void Edge(int a, int b, int c)
        {
            to[edges] = b; cap[edges] = c; link[edges] = head[a]; head[a] = edges++;
            to[edges] = a; cap[edges] = 0; link[edges] = head[b]; head[b] = edges++;
        }

        bool Pad(int k)
        {
            float height = Duel.H(Route.At(k));
            for (int y=-1; y<=0; y++) for (int x=-1; x<=0; x++)
            {
                int c = k+x+256*y;
                if (!World.Buildable(c&255,c>>8) || Mathf.Abs(Duel.H(Route.At(c))-height) > .01f || Far(c,home) <= 4) return false;
            }
            return true;
        }

        // Smallest set of hunter waypoints to block around a centre, then walls that cover it.
        // A wall on key cell k blocks the nine waypoints around k.
        void Examine(int center, bool wide)
        {
            int cx = center&255, cy = center>>8;
            if (cx < 9 || cy < 9 || cx > 246 || cy > 246 || !Route.WideOpen(center,none)) return;
            Vector2 middle = Route.At(center);
            foreach (var f in forts) if (f.inside.Contains(center) && (Route.At(f.center)-middle).sqrMagnitude < 40) return;
            int room = 0;
            for (int y=-5; y<=5; y++) for (int x=-5; x<=5; x++) if (World.Buildable(cx+x,cy+y)) room++;
            if (room < 80) return;
            for (int i=0; i<W*W; i++)
            {
                int wx = cx+i%W-R, wy = cy+i/W-R, c = wx+256*wy;
                bool real = wx > 0 && wy > 0 && wx < 256 && wy < 256;
                open[i] = real && Route.WideOpen(c,none);
                pad[i] = open[i] && Pad(c);
                cut[i] = false;
            }
            System.Array.Fill(head,-1,0,2*W*W);
            edges = 0;
            for (int y=0; y<W; y++) for (int x=0; x<W; x++)
            {
                int k = x+W*y;
                if (!open[k]) continue;
                bool core = (x-R)*(x-R)+(y-R)*(y-R) <= 40, wall = false;
                if (!core) for (int v=-1; v<=1; v++) for (int u=-1; u<=1; u++)
                    if (x+u >= 0 && y+v >= 0 && x+u < W && y+v < W && pad[k+u+W*v]) wall = true;
                Edge(2*k,2*k+1,wall ? 1 : 99);
                // Diagonal steps also need both corners, so four neighbours are enough.
                if (x+1 < W && open[k+1]) { Edge(2*k+1,2*(k+1),99); Edge(2*(k+1)+1,2*k,99); }
                if (y+1 < W && open[k+W]) { Edge(2*k+1,2*(k+W),99); Edge(2*(k+W)+1,2*k,99); }
            }
            int source = 2*(R+W*R), flow = 0;
            while (true)
            {
                System.Array.Fill(from,-1,0,2*W*W);
                int n = 0, end = -1;
                line[n++] = source;
                from[source] = -2;
                for (int i=0; i<n && end<0; i++)
                    for (int e=head[line[i]]; e>=0; e=link[e])
                    {
                        int b = to[e];
                        if (cap[e] <= 0 || from[b] != -1) continue;
                        from[b] = e;
                        int x = b/2%W, y = b/2/W;
                        if ((b&1) == 1 && (x == 0 || y == 0 || x == W-1 || y == W-1)) { end = b; break; }
                        line[n++] = b;
                    }
                if (end < 0) break;
                if (++flow > MaxCut) return;
                for (int b=end; b!=source; b=to[from[b]^1]) { cap[from[b]]--; cap[from[b]^1]++; }
            }
            if (flow == 0) return;
            int left = 0;
            for (int k=0; k<W*W; k++) if (from[2*k] != -1 && from[2*k+1] == -1) { cut[k] = true; left++; }
            var fort = new Fort { center=center, walk=walk[center] };
            shut.Clear();
            while (left > 0)
            {
                int pick = -1, most = 0;
                for (int k=0; k<W*W; k++)
                {
                    if (!pad[k]) continue;
                    int covers = 0, x = k%W, y = k/W;
                    if ((x-R)*(x-R)+(y-R)*(y-R) <= 30) continue;
                    for (int v=-1; v<=1; v++) for (int u=-1; u<=1; u++)
                        if (x+u >= 0 && y+v >= 0 && x+u < W && y+v < W && cut[k+u+W*v]) covers++;
                    if (covers <= most) continue;
                    int c = cx+x-R+256*(cy+y-R);
                    if (shut.Contains(c) || shut.Contains(c-1) || shut.Contains(c-256) || shut.Contains(c-257)) continue;
                    most = covers; pick = k;
                }
                if (pick < 0 || fort.walls.Count == MaxWalls) return;
                int key = cx+pick%W-R+256*(cy+pick/W-R);
                fort.walls.Add(key);
                shut.Add(key); shut.Add(key-1); shut.Add(key-256); shut.Add(key-257);
                for (int v=-1; v<=1; v++) for (int u=-1; u<=1; u++)
                {
                    int x = pick%W+u, y = pick/W+v;
                    if (x < 0 || y < 0 || x >= W || y >= W || !cut[x+W*y]) continue;
                    cut[x+W*y] = false; left--;
                }
            }
            // Prove it: walk the pocket as the hunter would.
            int count = 0;
            System.Array.Fill(from,-1,0,2*W*W);
            line[count++] = R+W*R; from[R+W*R] = 0;
            for (int i=0; i<count; i++)
            {
                int k = line[i], x = k%W, y = k/W;
                if (x == 0 || y == 0 || x == W-1 || y == W-1) return;
                int c = cx+x-R+256*(cy+y-R);
                for (int s=0; s<4; s++)
                {
                    int m = k+(s == 0 ? 1 : s == 1 ? -1 : s == 2 ? W : -W), b = c+(s == 0 ? 1 : s == 1 ? -1 : s == 2 ? 256 : -256);
                    if (from[m] != -1 || !Route.WideOpen(b,shut)) continue;
                    from[m] = 0; line[count++] = m;
                }
                fort.inside.Add(c); fort.inside.Add(c-1); fort.inside.Add(c-256); fort.inside.Add(c-257);
            }
            foreach (int c in fort.inside) { if (World.Buildable(c&255,c>>8)) fort.room++; fort.banks += bank[c]; }
            if (fort.room < 150 || fort.room > 1300 || !Fits(center,fort.inside) || fort.inside.Contains(Route.Cell(home))) return;
            foreach (int a in fort.walls) foreach (int b in fort.walls) fort.span = Mathf.Max(fort.span,Far(a,Route.At(b)));
            forts.Add(fort);
        }
    }
}
