using UnityEditor;
using UnityEngine;

/// <summary>Import rules for the title screen's own art in Resources/Menu.</summary>
public sealed class MenuImport : AssetPostprocessor
{
    bool Ours => assetPath.StartsWith("Assets/Hunt/Resources/Menu/Menu");
    public override uint GetVersion() => 1;
    void OnPreprocessModel()
    {
        if (!Ours) return;
        var m = (ModelImporter)assetImporter;
        m.animationType = ModelImporterAnimationType.None;
        m.importAnimation = m.importCameras = m.importLights = m.importBlendShapes = m.isReadable = false;
        m.importNormals = ModelImporterNormals.Import;
        m.importTangents = ModelImporterTangents.None;
        m.materialImportMode = ModelImporterMaterialImportMode.None;
        m.meshCompression = ModelImporterMeshCompression.Off;
        m.indexFormat = ModelImporterIndexFormat.Auto;
    }
    void OnPreprocessTexture()
    {
        if (!Ours) return;
        // Three light masks and cloud cover: data, not colour.
        var t = (TextureImporter)assetImporter;
        t.sRGBTexture = false; t.mipmapEnabled = false; t.npotScale = TextureImporterNPOTScale.None;
        t.alphaSource = TextureImporterAlphaSource.FromInput; t.alphaIsTransparency = false;
        t.wrapMode = TextureWrapMode.Clamp; t.filterMode = FilterMode.Bilinear;
        t.maxTextureSize = 4096; t.textureCompression = TextureImporterCompression.CompressedHQ;
    }
}
