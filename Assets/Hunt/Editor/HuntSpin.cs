using UnityEditor;
using UnityEngine;

/// <summary>
/// Rings, cores and drills turn by one step of their own symmetry per loop. The last frame of the take is the first one again,
/// so they whipped back for one frame at the end of every round. Here the last frames carry on turning instead.
/// </summary>
public sealed class HuntSpin : AssetPostprocessor
{
    public override uint GetVersion() => 2;
    static readonly string[] axes = { "x", "y", "z", "w" };
    void OnPostprocessAnimation(GameObject root, AnimationClip clip)
    {
        if (!assetPath.StartsWith("Assets/Hunt/Art/Resources/") || clip.wrapMode != WrapMode.Loop) return;
        float step = 1 / 30f; int count = Mathf.RoundToInt(clip.length / step);
        if (count < 14) return;
        foreach (var binding in AnimationUtility.GetCurveBindings(clip))
        {
            if (binding.propertyName != "m_LocalRotation.x") continue;
            var curves = new AnimationCurve[4]; bool whole = true;
            for (int i = 0; i < 4; i++) { var one = binding; one.propertyName = "m_LocalRotation." + axes[i]; curves[i] = AnimationUtility.GetEditorCurve(clip, one); whole &= curves[i] != null; }
            if (!whole) continue;
            Quaternion At(int frame) { float t = frame * step; return new Quaternion(curves[0].Evaluate(t), curves[1].Evaluate(t), curves[2].Evaluate(t), curves[3].Evaluate(t)).normalized; }
            // A steady turn that suddenly runs back: the last frame moves far more than any before it.
            float back = Quaternion.Angle(At(count - 1), At(count)), usual = 0;
            for (int i = 1; i < count - 3; i++) usual = Mathf.Max(usual, Quaternion.Angle(At(i - 1), At(i)));
            if (back < 25 || back < usual * 3 || usual < .05f) continue;
            int from = count - 7; var start = At(from); var turn = Quaternion.Inverse(At(from - 5)) * start;
            turn.ToAngleAxis(out float degrees, out var axis);
            if (degrees > 180) degrees -= 360;
            // The single spiral of a drill has no such step. It rests until there is work.
            bool rest = binding.path.EndsWith("Drill"); if (rest) { from = -1; degrees = 0; }
            var keys = new Keyframe[4][];
            for (int k = 0; k < 4; k++) keys[k] = new Keyframe[count + 1];
            var last = Quaternion.identity;
            for (int f = 0; f <= count; f++)
            {
                var q = rest ? At(0) : f <= from ? At(f) : start * Quaternion.AngleAxis(degrees / 5 * (f - from), axis);
                if (f > 0 && Quaternion.Dot(last, q) < 0) q = new Quaternion(-q.x, -q.y, -q.z, -q.w);
                last = q;
                for (int k = 0; k < 4; k++) keys[k][f] = new Keyframe(f * step, q[k]);
            }
            for (int k = 0; k < 4; k++)
            {
                var curve = new AnimationCurve(keys[k]);
                for (int f = 0; f <= count; f++) { AnimationUtility.SetKeyLeftTangentMode(curve, f, AnimationUtility.TangentMode.Linear); AnimationUtility.SetKeyRightTangentMode(curve, f, AnimationUtility.TangentMode.Linear); }
                clip.SetCurve(binding.path, typeof(Transform), "localRotation." + axes[k], curve);
            }
            Debug.Log($"SPIN {System.IO.Path.GetFileNameWithoutExtension(assetPath)} {clip.name} {binding.path} ran back {back:0} degrees, now {(rest ? "rests" : $"turns on by {degrees / 5:0.00} a frame")}");
        }
    }
}
