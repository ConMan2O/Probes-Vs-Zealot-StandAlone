using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>Import settings for the interface art, and the panel asset that keeps the UI shaders in player builds.</summary>
public sealed class HudImport : AssetPostprocessor
{
    const string Root = "Assets/Hunt/Resources/";
    void OnPreprocessTexture()
    {
        bool panel = assetPath.StartsWith(Root + "Panels/");
        if (!panel && !assetPath.StartsWith(Root + "Icons/") && !assetPath.StartsWith(Root + "Glyphs/") && !assetPath.StartsWith(Root + "Portraits/") && !assetPath.StartsWith(Root + "Career/") && !assetPath.StartsWith(Root + "Backdrops/")) return;
        var t = (TextureImporter)assetImporter;
        t.textureType = TextureImporterType.Default;
        t.sRGBTexture = true;
        t.alphaIsTransparency = true;
        t.npotScale = TextureImporterNPOTScale.None;
        t.wrapMode = TextureWrapMode.Clamp;
        t.filterMode = panel ? FilterMode.Bilinear : FilterMode.Trilinear;
        t.mipmapEnabled = !panel;
        t.maxTextureSize = 2048;
        t.textureCompression = panel ? TextureImporterCompression.Uncompressed : TextureImporterCompression.CompressedHQ;
    }

    [MenuItem("Nightfall/Create interface panel asset")]
    public static void CreatePanel()
    {
        AssetDatabase.Refresh();
        const string path = Root + "HudPanel.asset";
        var theme = AssetDatabase.LoadAssetAtPath<ThemeStyleSheet>(Root + "HudTheme.tss");
        var panel = AssetDatabase.LoadAssetAtPath<PanelSettings>(path);
        if (!panel)
        {
            panel = ScriptableObject.CreateInstance<PanelSettings>();
            AssetDatabase.CreateAsset(panel, path);
        }
        panel.themeStyleSheet = theme;
        panel.scaleMode = PanelScaleMode.ConstantPixelSize;
        panel.sortingOrder = 10;
        EditorUtility.SetDirty(panel);
        AssetDatabase.SaveAssets();
    }
}
