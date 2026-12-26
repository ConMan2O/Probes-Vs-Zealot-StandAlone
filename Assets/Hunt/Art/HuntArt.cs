using System.Collections.Generic;
using UnityEngine;

/// <summary>Loads models, builds their materials and hands out ready-to-animate instances.</summary>
public static class HuntArt
{
    static readonly Dictionary<string, Material> Finishes = new();
    static readonly Dictionary<string, Material> Atlases = new();
    static readonly Dictionary<string, GameObject> Prefabs = new();
    static readonly Dictionary<(Material, int), Material> Worn = new();
    static readonly Dictionary<(Material, Color), Material> Tinted = new();
    static readonly List<(Material mat, Color glow)> Failing = new();
    static readonly Dictionary<string, string> Palette = new()
    {
        {"Carbon","162032"}, {"Titanium","516078"}, {"Nickel","a3b4c2"},
        {"Porcelain","dbebe8"}, {"Ceramic","1d7585"}, {"Plasma","31f8ff"},
        {"Vermilion","bd3222"}, {"Ember","ff481d"}, {"Gold","ffa936"},
        {"Ion","b182ff"}, {"Rubber","080c18"}
    };
    // Stand-ins while a model file is missing: (replacement, relative size).
    static readonly Dictionary<string, (string name, float scale)> Substitute = new()
    {
        {"Generator2",("Generator",1)}, {"Generator3",("Generator2",1)},
        {"Wall2",("Wall",1)}, {"Wall3",("Wall2",1)}, {"Wall4",("Wall3",1)},
        {"Turret2",("Turret",1)}, {"Turret3",("Turret2",1)}, {"Turret4",("Turret3",1)},
        {"Mine",("Generator",1)}, {"Mine2",("Mine",1)}, {"Market",("Crate",1)},
        {"Depot",("Generator",1)}, {"Library",("Beacon",1)}, {"Detector",("Beacon",1)},
        {"MercCenter",("Turret",1)}, {"Repository",("Crate",1)}, {"Tower",("Turret",1)}, {"Pallet",("Crate",1)},
        {"Miner",("Runner",.58f)}, {"MinerElite",("Miner",1)}, {"MercLight",("Runner",.75f)},
        {"MercHeavy",("MercLight",1.1f)}, {"MercMech",("Hunter",.7f)}, {"TransportCar",("ContainerA",.8f)},
        {"TransportTruck",("ContainerA",1)}, {"TransportTrain",("ContainerA",1.3f)}, {"Constructor",("VentA",.8f)}
    };
    public static readonly Quaternion Facing = Quaternion.Euler(0, 180, 0);
    public const float Glow = 1.4f; // higher clips cyan and orange lamps to white
    const float Molten = 3.6f;      // the hunter's blades and eyes burn: they are what one sees first in the dark
    static Material cloak, planned, queued, blocked;

    /// <summary>Model for a building kind and level. Unknown kinds use the plan's own name.</summary>
    public static string ModelFor(int kind, int level, string fallback) => kind switch
    {
        0 => level >= 5 ? "Generator3" : level >= 3 ? "Generator2" : "Generator",
        1 => level >= 16 ? "Wall4" : level >= 11 ? "Wall3" : level >= 6 ? "Wall2" : "Wall",
        2 => level >= 11 ? "Turret4" : level >= 9 ? "Turret3" : level >= 5 ? "Turret2" : "Turret",
        3 => "Market", 4 => "Depot", 5 => "Library", 6 => "Detector", 7 => "MercCenter", 8 => "Repository",
        9 => level >= 9 ? "Mine2" : "Mine",
        _ => fallback
    };

    static GameObject Prefab(string name)
    {
        if (Prefabs.TryGetValue(name, out var prefab) && prefab) return prefab;
        prefab = Resources.Load<GameObject>(name);
        if (prefab) Prefabs[name] = prefab;
        return prefab;
    }
    public static bool Exists(string name) => Prefab(name) || Dressed(name);
    /// <summary>A suit that shares the body of its hero and only brings its own colours.</summary>
    static bool Dressed(string name) => Skins.Plain(name) != name && (Resources.Load<Texture2D>("Tex/" + name + "_BaseColor") || Skins.Paint(name) != null);

    static readonly Dictionary<(Material, string), Material> Burning = new();
    /// <summary>The same suit with its glow in another colour.</summary>
    static Material Burn(Material mat, string glow, Color? natural = null)
    {
        if (glow == null && natural is Color fire) glow = "#" + ColorUtility.ToHtmlStringRGB(fire);
        if (glow == null || !mat) return mat;
        if (Burning.TryGetValue((mat, glow), out var made) && made) return made;
        var tone = Reward.Find("g." + glow)?.Tone ?? natural; var map = mat.HasProperty("_EmissionMap") ? mat.GetTexture("_EmissionMap") : null;
        if (tone == null || !map || SystemInfo.graphicsDeviceType == UnityEngine.Rendering.GraphicsDeviceType.Null) return mat;
        const UnityEngine.Experimental.Rendering.GraphicsFormat format = UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_SRGB;
        var paint = new Material(Resources.Load<Shader>("HuntGlow")); paint.SetVector("_Tone", tone.Value.linear);
        // Kept until the game closes, so not larger than needed: the glow is soft anyway.
        int wide = Mathf.Min(1024, map.width), high = Mathf.Min(1024, map.height);
        var board = new RenderTexture(wide, high, 0, format) { useMipMap = true, autoGenerateMips = false };
        var last = RenderTexture.active; Graphics.Blit(map, board, paint); board.GenerateMips(); RenderTexture.active = last;
        var own = new Texture2D(wide, high, format, UnityEngine.Experimental.Rendering.TextureCreationFlags.MipChain) { name = map.name + " " + glow, wrapMode = map.wrapMode, filterMode = FilterMode.Trilinear, anisoLevel = map.anisoLevel };
        own.Apply(true, true); Graphics.CopyTexture(board, own);
        board.Release(); Object.Destroy(board); Object.Destroy(paint);
        made = new Material(mat) { name = mat.name + " " + glow }; made.SetTexture("_EmissionMap", own);
        return Burning[(mat, glow)] = made;
    }
    static Shader Lit => Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");

    // Baked set: a material asset made by the importer, or one assembled here from its textures.
    static Material Atlas(string name)
    {
        if (Atlases.TryGetValue(name, out var mat) && mat) return mat;
        if (Skins.Paint(name) is { } dye) return Atlases[name] = Paint(name, dye);
        mat = Resources.Load<Material>("Mat/" + name + "_Lit");
        if (!mat)
        {
            var map = Resources.Load<Texture2D>("Tex/" + name + "_BaseColor");
            if (!map) return null;
            mat = new Material(Lit) { name = name + "_Lit" };
            Texture2D Map(string kind) => Resources.Load<Texture2D>("Tex/" + name + kind) ?? Resources.Load<Texture2D>("Tex/" + Skins.Plain(name) + kind);
            Dress(mat, map, Map("_Normal"), Map("_Mask"), Map("_Emission"));
        }
        return Atlases[name] = mat;
    }
    /// <summary>A chroma: the material of the body with its colours painted anew on the graphics card. Relief and polish are shared.</summary>
    static Material Paint(string name, Skins.Dye dye)
    {
        string suit = Skins.Suit(name); var body = Atlas(suit);
        if (!body || SystemInfo.graphicsDeviceType == UnityEngine.Rendering.GraphicsDeviceType.Null) return body;
        ForgetPaint();
        var map = body.GetTexture("_BaseMap");
        const UnityEngine.Experimental.Rendering.GraphicsFormat format = UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_SRGB;
        int wide = Mathf.Min(2048, map.width), high = Mathf.Min(2048, map.height);
        var brush = new Material(Resources.Load<Shader>("HuntDye"));
        brush.SetTexture("_Zones", Kit.Tex("Tex/" + suit + "_Zones")); brush.SetVector("_Mid", Skins.Middle(name));
        var tones = new Vector4[4]; for (int i = 0; i < 4; i++) { var c = dye.tones[i].linear; tones[i] = c * Mathf.Lerp(1, .42f, c.maxColorComponent * 3.2f); } brush.SetVectorArray("_Dye", tones);
        var board = new RenderTexture(wide, high, 0, format) { useMipMap = true, autoGenerateMips = false };
        var last = RenderTexture.active; Graphics.Blit(map, board, brush); board.GenerateMips(); RenderTexture.active = last;
        var own = new Texture2D(wide, high, format, UnityEngine.Experimental.Rendering.TextureCreationFlags.MipChain) { name = name + " paint", wrapMode = map.wrapMode, filterMode = FilterMode.Trilinear, anisoLevel = map.anisoLevel };
        own.Apply(true, true); Graphics.CopyTexture(board, own);
        board.Release(); Object.Destroy(board); Object.Destroy(brush);
        var mat = new Material(body) { name = name + "_Lit" }; mat.SetTexture("_BaseMap", own);
        Painted.Add((name, own)); return mat;
    }
    static readonly List<(string name, Texture2D map)> Painted = new();
    /// <summary>Looking through the hangar paints one chroma after the other. Those nobody wears any more give their memory back.</summary>
    static void ForgetPaint()
    {
        if (Painted.Count < 4) return;
        var used = new HashSet<string>();
        foreach (var rig in Object.FindObjectsByType<ModelRig>(FindObjectsInactive.Include)) used.Add(rig.model);
        for (int i = 0; i < Painted.Count && Painted.Count >= 4; i++)
        {
            var (name, map) = Painted[i]; if (used.Contains(name)) continue;
            Painted.RemoveAt(i--); Atlases.Remove(name);
            foreach (var key in new List<(Material, string)>(Burning.Keys)) if (key.Item1 && key.Item1.GetTexture("_BaseMap") == map) { if (Burning[key]) { Object.Destroy(Burning[key].GetTexture("_EmissionMap")); Object.Destroy(Burning[key]); } Burning.Remove(key); }
            foreach (var worn in new[] { Veiled, Fielded }) foreach (var key in new List<Material>(worn.Keys)) if (!key || key.HasProperty("_BaseMap") && key.GetTexture("_BaseMap") == map) { if (worn[key]) Object.Destroy(worn[key]); worn.Remove(key); }
            Object.Destroy(map);
        }
    }
    public static void Dress(Material mat, Texture map, Texture normal, Texture mask, Texture emission)
    {
        mat.SetTexture("_BaseMap", map);
        mat.SetColor("_BaseColor", Color.white);
        mat.SetTexture("_BumpMap", normal);
        mat.SetTexture("_MetallicGlossMap", mask);
        mat.SetTexture("_OcclusionMap", mask);
        mat.SetTexture("_EmissionMap", emission);
        mat.SetFloat("_Smoothness", mask ? 1 : .45f);
        mat.SetFloat("_Metallic", mask ? 1 : .2f);
        mat.SetFloat("_OcclusionStrength", 1);
        mat.SetColor("_EmissionColor", emission ? Color.white * (mat.name.StartsWith("Hunter") ? Molten : mat.name.StartsWith("Runner") ? 2.3f : Glow) : Color.black);
        Key(mat, "_NORMALMAP", normal);
        Key(mat, "_METALLICSPECGLOSSMAP", mask);
        Key(mat, "_OCCLUSIONMAP", mask);
        Key(mat, "_EMISSION", emission);
        // URP keeps _EMISSION on a saved material only while this flag is set.
        mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeDirectEmission;
        mat.enableInstancing = true;
    }
    static void Key(Material mat, string keyword, bool on)
    {
        if (on) mat.EnableKeyword(keyword); else mat.DisableKeyword(keyword);
    }

    static Material Finish(Material source, string model)
    {
        string key = source ? source.name.Split('.')[0].Replace(" (Instance)", "") : "";
        if (!Palette.TryGetValue(key, out string hex))
        {
            var baked = Atlas(key.EndsWith("_Atlas") ? key.Substring(0, key.Length - 6) : model);
            if (baked) return baked;
            key = "Titanium"; hex = Palette[key];
        }
        if (Finishes.TryGetValue(key, out var mat) && mat) return mat;
        bool glows = key == "Gold" || key == "Ember" || key == "Plasma" || key == "Ion";
        // The template assets keep both shader variants in player builds.
        var template = Resources.Load<Material>(glows ? "Mat/FlatGlow" : "Mat/Flat");
        mat = template ? new Material(template) : new Material(Lit);
        mat.name = key;
        ColorUtility.TryParseHtmlString("#" + hex, out Color color);
        mat.color = color;
        mat.SetFloat("_Metallic", key == "Rubber" ? 0f : .36f);
        mat.SetFloat("_Smoothness", .49f);
        if (glows)
        {
            mat.EnableKeyword("_EMISSION");
            mat.SetColor("_EmissionColor", color * 2.4f);
        }
        return Finishes[key] = mat;
    }

    /// <summary>Shared battle-damage variant: 1 scorched, 2 critical with failing lights.</summary>
    public static Material Wear(Material mat, int damage)
    {
        if (!mat || damage <= 0) return mat;
        if (Worn.TryGetValue((mat, damage), out var worn) && worn) return worn;
        worn = new Material(mat) { name = mat.name + " worn " + damage };
        if (mat.HasProperty("_BaseColor"))
            worn.SetColor("_BaseColor", mat.GetColor("_BaseColor") * (damage == 1 ? new Color(.74f, .71f, .69f, 1) : new Color(.47f, .44f, .43f, 1)));
        if (mat.HasProperty("_Smoothness")) worn.SetFloat("_Smoothness", mat.GetFloat("_Smoothness") * (damage == 1 ? .8f : .55f));
        if (mat.HasProperty("_EmissionColor"))
        {
            var glow = mat.GetColor("_EmissionColor");
            worn.SetColor("_EmissionColor", glow * .72f);
            if (damage == 2) Failing.Add((worn, glow));
        }
        return Worn[(mat, damage)] = worn;
    }
    public static Material Tint(Material mat, Color tint)
    {
        if (!mat || !mat.HasProperty("_BaseColor")) return mat;
        if (Tinted.TryGetValue((mat, tint), out var made) && made) return made;
        made = new Material(mat) { name = mat.name + " finish" };
        var own = mat.GetColor("_BaseColor");
        bool textured = mat.HasProperty("_BaseMap") && mat.GetTexture("_BaseMap");
        if (textured) made.SetColor("_BaseColor", Color.Lerp(Color.white, tint, .72f) * 1.12f);
        else if (own.maxColorComponent > .24f) made.SetColor("_BaseColor", Color.Lerp(own, tint, .78f));
        return Tinted[(mat, tint)] = made;
    }
    /// <summary>Once per frame: drives the shared flicker of critically damaged buildings.</summary>
    public static void Tick(float time)
    {
        float n = Mathf.PerlinNoise(time * 9, .3f);
        float level = n > .62f ? .95f : n < .36f ? .06f : .38f;
        for (int i = Failing.Count - 1; i >= 0; i--)
        {
            if (!Failing[i].mat) { Failing.RemoveAt(i); continue; }
            Failing[i].mat.SetColor("_EmissionColor", Failing[i].glow * level);
        }
    }
    /// <summary>Marks a rig as cloaked. Each part then wears its own texture under the cyan sheen.</summary>
    public static Material Cloak => cloak ? cloak : cloak = new Material(Resources.Load<Shader>("Cloak")) { name = "Cloak" };
    static Material glimmer;
    /// <summary>What the Zealot sees of a cloaked enemy: bent air and a thin sheen on the edges.</summary>
    public static Material Glimmer => glimmer ? glimmer : glimmer = new Material(Resources.Load<Shader>("Glimmer")) { name = "Glimmer" };
    static readonly Dictionary<Material, Material> Veiled = new();
    /// <summary>Under the cloak field a base stays for minutes: it keeps its own colours and only its edges shimmer.</summary>
    public static Material Field => field ? field : field = FieldLook();
    static Material field;
    static readonly Dictionary<Material, Material> Fielded = new();
    static Material FieldLook()
    {
        var mat = new Material(Cloak) { name = "Cloak field" };
        mat.SetFloat("_Keep", 1); mat.SetFloat("_Body", .93f); mat.SetColor("_Rim", new Color(.05f, .46f, .64f, 1)); mat.SetFloat("_Bend", .006f);
        return mat;
    }
    public static Material Veil(Material mat, bool wide = false)
    {
        var look = wide ? Field : Cloak; var worn = wide ? Fielded : Veiled;
        if (!mat) return look;
        if (worn.TryGetValue(mat, out var veil) && veil) return veil;
        veil = new Material(look) { name = mat.name + " cloaked" };
        var map = mat.HasProperty("_BaseMap") ? mat.GetTexture("_BaseMap") : null;
        veil.SetTexture("_BaseMap", map ? map : Texture2D.grayTexture);
        if (wide)
        {
            if (mat.HasProperty("_BaseColor")) veil.SetColor("_BaseColor", mat.GetColor("_BaseColor"));
            var glow = mat.HasProperty("_EmissionMap") && mat.IsKeywordEnabled("_EMISSION") ? mat.GetTexture("_EmissionMap") : null;
            if (glow) { veil.SetTexture("_EmissionMap", glow); veil.SetColor("_EmissionColor", mat.GetColor("_EmissionColor")); }
        }
        return worn[mat] = veil;
    }

    /// <summary>Shows an instance as a placement projection. Cheap to call every frame.</summary>
    public static void Hologram(GameObject model, bool valid, bool waiting = false)
    {
        if (!planned)
        {
            var shader = Resources.Load<Shader>("Hologram");
            planned = new Material(shader) { name = "Hologram valid" };
            blocked = new Material(shader) { name = "Hologram blocked" };
            queued = new Material(shader) { name = "Hologram queued" };
            queued.SetColor("_Tint", new Color(.08f, .62f, 1.15f));
            queued.SetFloat("_Fill", .16f);
            planned.SetColor("_Tint", new Color(.03f, .85f, .16f));
            planned.SetFloat("_Fill", .06f);
            blocked.SetFloat("_Fill", .06f);
            blocked.SetColor("_Tint", new Color(1.15f, .07f, .03f));
        }
        var rig = model.GetComponent<ModelRig>();
        if (rig) rig.Override(waiting ? queued : valid ? planned : blocked, false);
    }

    static Mesh edge;
    /// <summary>The air burns around the katana.</summary>
    static Renderer Heat(GameObject instance, Color tone)
    {
        Transform blade = null; foreach (var t in instance.GetComponentsInChildren<Transform>(true)) if (t.name == "Blade_R") blade = t;
        var shader = Resources.Load<Shader>("HuntBlade"); if (!blade || !shader) return null;
        if (!edge)
        {
            // The line of the cutting edge, from the guard to the tip, in metres of the blade bone.
            const int n = 14; var at = new Vector3[n * 2]; var way = new Vector3[n * 2]; var uv = new Vector2[n * 2]; var tris = new int[(n - 1) * 6];
            for (int i = 0; i < n; i++)
            {
                float k = Mathf.Lerp(-.04f, 1.12f, i / (n - 1f));
                for (int s = 0; s < 2; s++) { at[i * 2 + s] = BladeEdge(k); way[i * 2 + s] = (BladeEdge(k + .05f) - BladeEdge(k - .05f)).normalized; uv[i * 2 + s] = new Vector2(s * 2 - 1, k); }
                if (i < n - 1) { int a = i * 2, b = i * 6; tris[b] = a; tris[b + 1] = a + 1; tris[b + 2] = a + 2; tris[b + 3] = a + 2; tris[b + 4] = a + 1; tris[b + 5] = a + 3; }
            }
            edge = new Mesh { name = "Blade heat", vertices = at, normals = way, uv = uv, triangles = tris }; edge.RecalculateBounds(); var box = edge.bounds; box.Expand(.5f); edge.bounds = box;
        }
        var o = new GameObject("Heat"); o.transform.SetParent(blade, false); var size = blade.lossyScale; o.transform.localScale = new Vector3(1 / size.x, 1 / size.y, 1 / size.z);
        o.AddComponent<MeshFilter>().sharedMesh = edge; var r = o.AddComponent<MeshRenderer>();
        r.sharedMaterial = new Material(shader) { name = "Blade heat" }; r.sharedMaterial.SetColor("_Tone", tone);
        r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off;
        return r;
    }
    // How far the edge lies from the line of the bone, at even steps from the guard to the tip.
    static readonly float[] bow = { 0.029f, 0.037f, 0.040f, 0.037f, 0.029f, 0.016f, -0.003f, -0.044f };
    static Vector3 BladeEdge(float k)
    {
        float x = Mathf.Clamp01(k) * (bow.Length - 1); int i = Mathf.Min((int)x, bow.Length - 2);
        float side = Mathf.LerpUnclamped(bow[i], bow[i + 1], x - i + (k - Mathf.Clamp01(k)) * (bow.Length - 1));
        return new(0, Mathf.LerpUnclamped(.122f, 1.198f, k), side);
    }

    public static GameObject Spawn(string name, Vector3 position)
    {
        float scale = 1;
        string glow = null; int mark = name.IndexOf('~');
        if (mark > 0) { glow = name.Substring(mark + 1); name = name.Substring(0, mark); }
        string file = name;
        string suit = !Prefab(name) && Dressed(name) ? name : null;
        if (suit != null) file = Skins.Suit(name);
        Color? natural = Skins.Paint(name)?.glow;
        while (!Prefab(file))
        {
            if (!Substitute.TryGetValue(file, out var other)) throw new System.InvalidOperationException("Missing model " + name);
            file = other.name; scale *= other.scale;
        }
        // The outer object carries position and facing, "Body" carries lean and bob, and the
        // imported hierarchy below keeps its own axis conversion.
        var root = new GameObject(name);
        root.transform.SetPositionAndRotation(position, Facing);
        var body = new GameObject("Body").transform;
        body.SetParent(root.transform, false);
        body.localScale = Vector3.one * scale;
        var instance = Object.Instantiate(Prefab(file), body, false);
        instance.name = suit ?? file;
        foreach (var renderer in instance.GetComponentsInChildren<Renderer>(true))
        {
            var materials = renderer.sharedMaterials;
            for (int i = 0; i < materials.Length; i++) materials[i] = suit != null ? Burn(Atlas(suit), glow, natural) : Burn(Finish(materials[i], file), glow);
            renderer.sharedMaterials = materials;
        }
        var rig = root.AddComponent<ModelRig>(); rig.Setup(suit ?? file, body, instance);
        if (Skins.Suit(name) == "Hunter_Oni") rig.heat = Heat(instance, Reward.Find("g." + glow)?.Tone ?? Skins.Tone(name) ?? Color.red);
        return root;
    }
}
