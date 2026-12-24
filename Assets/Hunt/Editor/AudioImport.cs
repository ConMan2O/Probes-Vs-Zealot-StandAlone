using UnityEditor;
using UnityEngine;

/// <summary>Import rules for Resources/Audio: streamed Vorbis score and beds, effects ready in memory.</summary>
public sealed class AudioImport : AssetPostprocessor
{
    public override uint GetVersion() => 1;
    void OnPreprocessAudio()
    {
        if (!assetPath.StartsWith("Assets/Hunt/Resources/Audio/")) return;
        var a = (AudioImporter)assetImporter;
        bool stream = assetPath.EndsWith(".ogg"), loop = assetPath.EndsWith("_loop.wav");
        a.forceToMono = false;
        a.loadInBackground = stream;
        var s = a.defaultSampleSettings;
        s.sampleRateSetting = AudioSampleRateSetting.PreserveSampleRate;
        s.loadType = stream ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad;
        s.compressionFormat = loop ? AudioCompressionFormat.PCM : AudioCompressionFormat.Vorbis;
        s.quality = stream ? .8f : .9f;
        s.preloadAudioData = !stream;
        a.defaultSampleSettings = s;
    }
}
