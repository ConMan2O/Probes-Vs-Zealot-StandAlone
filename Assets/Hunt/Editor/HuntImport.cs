using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

/// <summary>Import rules for Art/Resources: legacy clips by plain name, texture formats, and URP Lit materials.</summary>
public sealed class HuntImport : AssetPostprocessor
{
    const string Root = "Assets/Hunt/Art/Resources/";
    public override uint GetVersion() => 14;
    bool Ours => assetPath.StartsWith(Root);

    void OnPreprocessModel()
    {
        if (!Ours) return;
        var m = (ModelImporter)assetImporter;
        m.animationType = ModelImporterAnimationType.Legacy;
        m.importCameras = m.importLights = m.importVisibility = m.importBlendShapes = false;
        m.isReadable = false;
        // Lighter versions of every model, chosen by its size on screen. Shadows use them too.
        m.generateMeshLods = true;
        m.importNormals = ModelImporterNormals.Import;
        m.importTangents = ModelImporterTangents.CalculateMikk;
        m.materialLocation = ModelImporterMaterialLocation.InPrefab;
        m.animationCompression = ModelImporterAnimationCompression.KeyframeReduction;
        m.animationRotationError = .25f;
        m.animationPositionError = m.animationScaleError = .2f;
    }
    void OnPreprocessAnimation()
    {
        if (!Ours) return;
        var m = (ModelImporter)assetImporter;
        var clips = new List<ModelImporterClipAnimation>();
        var seen = new HashSet<string>();
        foreach (var clip in m.defaultClipAnimations)
        {
            // "Armature|Idle", "Armature|Idle|BaseLayer" and "Idle.001" all become "Idle".
            string name = clip.takeName;
            foreach (string part in clip.takeName.Split('|')) if (System.Enum.TryParse<Clip>(part.Split('.')[0], out _)) name = part.Split('.')[0];
            if (!seen.Add(name)) continue;
            clip.name = name;
            bool loop = name == "Idle" || name == "Move" || name == "Work" || name == "Ride" || name == "Stalk";
            clip.loop = clip.loopTime = loop;
            // Unity adds one frame after the last one. Ending a loop a frame early lands exactly on the cycle.
            if (loop) clip.lastFrame -= 1;
            clip.wrapMode = loop ? WrapMode.Loop : WrapMode.ClampForever;
            clips.Add(clip);
        }
        if (clips.Count > 0) m.clipAnimations = clips.ToArray();
    }
    void OnPreprocessTexture()
    {
        if (!Ours || !assetPath.Contains("/Tex/")) return;
        var t = (TextureImporter)assetImporter;
        string file = Path.GetFileNameWithoutExtension(assetPath);
        bool normal = file.EndsWith("_Normal"), mask = file.EndsWith("_Mask"), zones = file.EndsWith("_Zones"), glow = file.EndsWith("_Emission");
        // The two main units fill the title screen and the portrait. Small things that stand in rows stay light.
        bool hero = file.StartsWith("Hunter_") || file.StartsWith("Runner_");
        bool small = file.StartsWith("Wall") || file.StartsWith("Mine_") || file.StartsWith("Mine2_") || file.StartsWith("Crystal") || file.StartsWith("Pallet") || file.StartsWith("Crate") || file.StartsWith("Rock")
            || file.StartsWith("Pipe") || file.StartsWith("Vent") || file.StartsWith("Lamp") || file.StartsWith("Antenna") || file.StartsWith("Container") || file.StartsWith("Beacon");
        t.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
        t.sRGBTexture = !normal && !mask && !zones;
        t.alphaSource = mask || zones ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None;
        t.alphaIsTransparency = false;
        t.mipmapEnabled = true;
        t.anisoLevel = 4;
        t.filterMode = FilterMode.Trilinear;
        t.wrapMode = TextureWrapMode.Repeat; // mirrored halves sit one UV tile over
        t.maxTextureSize = (hero ? 4096 : small ? 1024 : 2048) / (glow || mask && !file.StartsWith("Hunter_") ? 2 : 1);
        t.textureCompression = TextureImporterCompression.CompressedHQ;
    }

    static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] moved, string[] from)
    {
        var names = new HashSet<string>();
        foreach (string path in imported)
        {
            if (!path.StartsWith(Root + "Tex/")) continue;
            string file = Path.GetFileNameWithoutExtension(path);
            int cut = file.LastIndexOf('_');
            if (cut > 0) names.Add(file.Substring(0, cut));
        }
        if (names.Count > 0) EditorApplication.delayCall += () => { foreach (string name in names) Build(name); AssetDatabase.SaveAssets(); };
    }
    static void Build(string name)
    {
        Texture2D Of(string who, string kind) => AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "Tex/" + who + "_" + kind + ".png");
        // Suits that share the body of their hero share its relief as well.
        Texture2D Map(string kind) { var own = Of(name, kind); return own ? own : Of(Skins.Plain(name), kind); }
        var map = Map("BaseColor");
        if (!map) return;
        var mat = Asset(name + "_Lit");
        HuntArt.Dress(mat, map, Map("Normal"), Map("Mask"), Map("Emission"));
        EditorUtility.SetDirty(mat);
    }
    static Material Asset(string name)
    {
        Directory.CreateDirectory(Root + "Mat");
        string path = Root + "Mat/" + name + ".mat";
        var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (mat) return mat;
        mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));
        AssetDatabase.CreateAsset(mat, path);
        return mat;
    }
    [MenuItem("Nightfall/Rebuild model materials")]
    public static void Rebuild()
    {
        // Flat fallbacks double as the templates that keep these shader variants in builds.
        Asset("Flat");
        var glow = Asset("FlatGlow");
        glow.EnableKeyword("_EMISSION");
        glow.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeDirectEmission;
        glow.SetColor("_EmissionColor", Color.white);
        EditorUtility.SetDirty(glow);
        if (Directory.Exists(Root + "Tex"))
            foreach (string file in Directory.GetFiles(Root + "Tex", "*_BaseColor.png"))
            {
                string name = Path.GetFileNameWithoutExtension(file);
                Build(name.Substring(0, name.Length - 10));
            }
        AssetDatabase.SaveAssets();
    }
}
