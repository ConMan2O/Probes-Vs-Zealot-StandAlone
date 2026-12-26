using UnityEngine;

public enum Clip { Idle, Move, Work, Ride, Stalk, Attack, Hit, Cast, Build, Spawn, Death, Attack2, Show, None }

/// <summary>
/// Plays a model's clips by weight without per-frame allocations and fills in with procedural
/// motion when a clip is missing. Driven by explicit Tick calls from the view.
/// </summary>
public sealed class ModelRig : MonoBehaviour
{
    const int Loops = 5;
    static readonly string[] Names = { "Idle", "Move", "Work", "Ride", "Stalk", "Attack", "Hit", "Cast", "Build", "Spawn", "Death", "Attack2", "Show" };
    public string model;
    public Transform body;
    public Renderer[] parts;
    public float height = 1;
    /// <summary>Burning air around a blade. Gone while the model wears a cloak, a hologram or a glimmer.</summary>
    public Renderer heat;
    public Clip Base { get; private set; } = Clip.Idle;
    public Clip Shot { get; private set; } = Clip.None;
    public Clip State => Shot != Clip.None ? Shot : Base;
    public bool HasYaw => yaw;

    Animation player;
    readonly AnimationState[] states = new AnimationState[Names.Length];
    readonly float[] weights = new float[Names.Length];
    Transform yaw, muzzle, core, chest, car1, car2, hold;
    Quaternion car1Rest, car2Rest, car1Last, car2Last;
    readonly System.Collections.Generic.List<Transform> seats = new(), wheels = new();
    readonly System.Collections.Generic.List<(Quaternion rest, float radius)> hubs = new();
    float rolled, tow1, tow2, warp;
    Quaternion yawRest = Quaternion.identity;
    Vector3 bodyScale;
    float shotTime, shotLength, shotSpeed, baseSpeed = 1, yawAngle, pulse, jolt;
    bool animated;
    Material[][] materials;
    Material special;
    int damage;
    Color finish = Color.white;
    // Set by the view each frame: hover offset and lean in body space.
    public Vector3 offset;
    public Quaternion lean = Quaternion.identity;
    public float size = 1;
    /// <summary>How full the "Cargo" bone is drawn, 0..1.</summary>
    public float cargo;

    public void Setup(string file, Transform pivot, GameObject instance)
    {
        model = file; body = pivot; bodyScale = pivot.localScale;
        parts = instance.GetComponentsInChildren<Renderer>(true);
        materials = new Material[parts.Length][];
        var bounds = new Bounds(); bool any = false;
        for (int i = 0; i < parts.Length; i++)
        {
            materials[i] = parts[i].sharedMaterials;
            // Imported skin bounds cover every pose, the mesh's own cover just the model at rest.
            var rest = parts[i].bounds;
            if (parts[i] is SkinnedMeshRenderer mesh && mesh.sharedMesh) rest = World(mesh.sharedMesh.bounds, mesh.transform);
            if (any) bounds.Encapsulate(rest); else { bounds = rest; any = true; }
            if (parts[i] is SkinnedMeshRenderer skin)
            {
                // Room for assembly and collapse poses, so culling never freezes them early.
                var local = skin.localBounds; local.Expand(local.size * .6f); skin.localBounds = local;
                skin.skinnedMotionVectors = false;
            }
        }
        if (any) height = Mathf.Max(.2f, bounds.max.y - transform.position.y);
        foreach (var bone in instance.GetComponentsInChildren<Transform>(true))
        {
            switch (bone.name)
            {
                case "Yaw": yaw = bone; break;
                case "Muzzle": muzzle = bone; break;
                case "Core": core = bone; break;
                case "Chest": chest = bone; break;
                case "Cargo": hold = bone; break;
                case "Car1": car1 = bone; break;
                case "Car2": car2 = bone; break;
                default:
                    // Blender leaf bones arrive with an _end twin.
                    if (bone.name.EndsWith("_end")) break;
                    if (bone.name.StartsWith("Seat")) seats.Add(bone);
                    else if (bone.name.StartsWith("Wheel") && file.StartsWith("Transport"))
                    {
                        wheels.Add(bone);
                        hubs.Add((Quaternion.Inverse(body.rotation) * bone.rotation, Mathf.Max(.06f, bone.position.y - transform.position.y)));
                    }
                    break;
            }
        }
        seats.Sort((a, b) => SeatIndex(a).CompareTo(SeatIndex(b)));
        if (car1) car1Rest = car1.localRotation;
        if (car2) car2Rest = car2.localRotation;
        tow1 = tow2 = body.eulerAngles.y;
        if (yaw) yawRest = Quaternion.Inverse(body.rotation) * yaw.rotation;
        yawAngle = body.eulerAngles.y;
        player = instance.GetComponentInChildren<Animation>();
        if (!player) return;
        player.playAutomatically = false;
        player.cullingType = AnimationCullingType.BasedOnRenderers;
        for (int i = 0; i < Names.Length; i++)
        {
            var state = player[Names[i]];
            if (state == null) continue;
            states[i] = state;
            state.layer = i < Loops ? 0 : 1;
            state.wrapMode = i < Loops ? WrapMode.Loop : WrapMode.ClampForever;
            state.weight = 0; state.enabled = false;
            animated = true;
        }
        player.enabled = animated;
        // Neighbouring buildings should not pulse in lockstep.
        for (int i = 0; i < Loops; i++) if (states[i] != null) states[i].normalizedTime = Mathf.Repeat(transform.position.x * .37f + transform.position.z * .61f, 1);
    }

    public bool Has(Clip clip) => clip != Clip.None && states[(int)clip] != null;
    public void Loop(Clip clip, float speed = 1) { Base = clip; baseSpeed = speed; }

    /// <summary>Plays a one-shot over the current loop. A clip is sped up to fit in limit seconds.</summary>
    public void Fire(Clip clip, float speed = 1, float limit = 0)
    {
        if (Shot == Clip.Death && clip != Clip.Death) return;
        bool real = Has(clip);
        float length = real ? states[(int)clip].length : clip switch { Clip.Spawn => .65f, Clip.Death => .85f, Clip.Attack or Clip.Attack2 => .24f, Clip.Hit => .22f, _ => .4f };
        if (limit > 0 && length / speed > limit) speed = length / limit;
        Shot = clip; shotTime = 0; shotLength = length; shotSpeed = speed;
        if (real) { var s = states[(int)clip]; s.time = 0; s.enabled = true; if (clip == Clip.Spawn) { weights[(int)clip] = 1; s.weight = 1; } }
        if (clip == Clip.Spawn && !real) body.localScale = Vector3.one * .01f;
    }
    /// <summary>Holds a one-shot at a fraction of its length; Release lets it finish.</summary>
    public void Scrub(Clip clip, float t)
    {
        if (Shot != clip) Fire(clip);
        shotSpeed = 0; shotTime = Mathf.Clamp(t, 0, .97f) * shotLength;
        if (Has(clip)) states[(int)clip].time = shotTime;
    }
    public void Release() { shotSpeed = 1; }
    /// <summary>Unfolds the model out of a thin column of light: arrival of a blink.</summary>
    public void Warp() => warp = 1;
    /// <summary>Advances the wheels by a distance over the ground.</summary>
    public void Roll(float metres) => rolled += metres;
    /// <summary>World yaw of each trailing wagon.</summary>
    public void Tow(float first, float second) { tow1 = first; tow2 = second; }
    static Bounds World(Bounds local, Transform at)
    {
        var result = new Bounds(at.TransformPoint(local.center), Vector3.zero);
        for (int i = 0; i < 8; i++)
            result.Encapsulate(at.TransformPoint(local.center + Vector3.Scale(local.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i >> 2) * 2 - 1))));
        return result;
    }
    static int SeatIndex(Transform seat) => int.TryParse(seat.name.Substring(4).Trim('_', '.'), out int n) ? n : 99;
    public int Seats => seats.Count;
    public Vector3 Seat(int index, out Quaternion facing)
    {
        var seat = seats[index];
        // Seats on a wagon turn with it. Bone axes differ per rig, so facing comes from the body.
        float turn = car2 && seat.IsChildOf(car2) ? tow2 : car1 && seat.IsChildOf(car1) ? tow1 : body.eulerAngles.y;
        facing = Quaternion.AngleAxis(turn - body.eulerAngles.y, Vector3.up) * body.rotation;
        // Side benches face the aisle; the car's seats and anything on the centre line face forward.
        if (model != "TransportCar")
        {
            var wagon = car2 && seat.IsChildOf(car2) ? car2 : car1 && seat.IsChildOf(car1) ? car1 : body;
            float side = Vector3.Dot(seat.position - wagon.position, facing * Vector3.right);
            if (Mathf.Abs(side) > .12f) facing *= Quaternion.Euler(0, side > 0 ? -90 : 90, 0);
        }
        return seat.position;
    }
    public void Revive() { Shot = Clip.None; offset = Vector3.zero; }
    public void Pulse(float amount) => pulse = Mathf.Max(pulse, amount);
    public void Jolt(float amount) => jolt = Mathf.Max(jolt, amount);
    public bool Finished => Shot == Clip.None || shotTime >= shotLength;
    /// <summary>World yaw in degrees for the turret bone.</summary>
    public void Aim(float degrees) => yawAngle = degrees;

    public void Tick(float dt)
    {
        shotTime += dt * shotSpeed;
        float left = Shot == Clip.None ? 0 : shotSpeed <= 0 ? 9 : (shotLength - shotTime) / Mathf.Max(.01f, shotSpeed);
        if (Shot != Clip.None && left <= 0 && Shot != Clip.Death) Shot = Clip.None;
        if (animated) Blend(dt, left);
        Vector3 at = offset; var rot = lean; var scale = Vector3.one;
        if (Shot != Clip.None && !Has(Shot)) Improvise(Shot, Mathf.Clamp01(shotTime / shotLength), ref at, ref rot, ref scale);
        if (pulse > .001f) { scale *= 1 + pulse; pulse *= Mathf.Exp(-dt * 9); }
        if (warp > .001f)
        {
            float k = warp * warp;
            scale = Vector3.Scale(scale, new Vector3(1 - .85f * k, 1 + 1.1f * k, 1 - .85f * k));
            warp = Mathf.Max(0, warp - dt / .26f);
        }
        if (jolt > .001f)
        {
            float t = Time.time * 47;
            at += new Vector3(Mathf.Sin(t), 0, Mathf.Cos(t * 1.31f)) * jolt;
            jolt *= Mathf.Exp(-dt * 11);
        }
        body.localPosition = at; body.localRotation = rot;
        body.localScale = Vector3.Scale(bodyScale, scale) * size;
    }
    void Blend(float dt, float left)
    {
        // Missing loops degrade to Idle, and missing Idle holds the bind pose.
        int loop = Has(Base) ? (int)Base : (int)Clip.Idle;
        for (int i = 0; i < Names.Length; i++)
        {
            var s = states[i];
            if (s == null) continue;
            float target, rate;
            if (i < Loops) { target = i == loop ? 1 : 0; rate = 6.5f; }
            else if (i == (int)Shot)
            {
                bool leaving = Shot != Clip.Death && left < .13f;
                target = leaving ? 0 : 1; rate = leaving ? 7.7f : 18;
            }
            else { target = 0; rate = 9; }
            float w = weights[i] = Mathf.MoveTowards(weights[i], target, rate * dt);
            bool on = w > 0;
            if (s.enabled != on) s.enabled = on;
            if (!on) continue;
            s.weight = w;
            s.speed = i < Loops ? baseSpeed : i == (int)Shot ? shotSpeed : 1;
        }
    }
    static void Improvise(Clip clip, float t, ref Vector3 at, ref Quaternion rot, ref Vector3 scale)
    {
        switch (clip)
        {
            case Clip.Spawn:
                float e = 1 - Mathf.Pow(1 - t, 3), over = Mathf.Sin(t * Mathf.PI) * .14f;
                scale = new Vector3(e + over, Mathf.Max(.02f, e - over * .4f), e + over);
                break;
            case Clip.Death:
                at.y -= .75f * t * t;
                rot *= Quaternion.Euler(24 * t * t, 0, 15 * t);
                scale = new Vector3(1 + .1f * t, 1 - .55f * t, 1 + .1f * t);
                break;
            case Clip.Attack: at.z -= .13f * Mathf.Sin(Mathf.Sqrt(t) * Mathf.PI); break;
            case Clip.Hit: rot *= Quaternion.Euler(-5 * Mathf.Sin(t * Mathf.PI), 0, 0); break;
            case Clip.Cast: case Clip.Build: at.y += .12f * Mathf.Sin(t * Mathf.PI); break;
        }
    }
    // Runs after the Animation component has written its pose for this frame.
    public void Pose()
    {
        if (yaw) yaw.rotation = Quaternion.AngleAxis(yawAngle - body.eulerAngles.y, Vector3.up) * body.rotation * yawRest;
        if (hold) hold.localScale = Vector3.one * Mathf.Max(.001f, cargo);
        float ahead = body.eulerAngles.y;
        if (car1) Bend(car1, tow1 - ahead, ref car1Rest, ref car1Last);
        if (car2) Bend(car2, tow2 - (car1 && car2.IsChildOf(car1) ? tow1 : ahead), ref car2Rest, ref car2Last);
        for (int i = 0; i < wheels.Count; i++)
        {
            // Spin about the vehicle's own axle direction, on top of the wagon's turn.
            var wheel = wheels[i];
            float turn = car2 && wheel.IsChildOf(car2) ? tow2 : car1 && wheel.IsChildOf(car1) ? tow1 : body.eulerAngles.y;
            var frame = Quaternion.AngleAxis(turn - body.eulerAngles.y, Vector3.up) * body.rotation;
            wheel.rotation = frame * Quaternion.AngleAxis(rolled / hubs[i].radius * Mathf.Rad2Deg % 360, Vector3.right) * hubs[i].rest;
        }
    }
    // Turns a wagon on top of whatever its clip wrote. If no clip wrote this frame, starts again from the last clip pose.
    static void Bend(Transform car, float degrees, ref Quaternion pose, ref Quaternion last)
    {
        if (car.localRotation != last) pose = car.localRotation;
        car.localRotation = pose;
        car.rotation = Quaternion.AngleAxis(degrees, Vector3.up) * car.rotation;
        last = car.localRotation;
    }
    public Vector3 Bone(string bone)
    {
        var t = bone == "Muzzle" ? muzzle : bone == "Core" ? core : chest;
        if (!t && bone != "Muzzle") t = core ? core : chest;
        if (t) return t.position;
        return body.position + Vector3.up * height * (bone == "Muzzle" ? .8f : .55f) + (bone == "Muzzle" ? body.forward * .3f : Vector3.zero);
    }

    /// <summary>Replaces every slot with one material (cloak, hologram). Null restores the model.</summary>
    public void Override(Material mat, bool shadows = true)
    {
        if (special == mat) return;
        special = mat; Apply(shadows);
        if (block != null && mat == null) foreach (var part in parts) part.SetPropertyBlock(null);
    }
    static readonly int faint = Shader.PropertyToID("_Faint");
    MaterialPropertyBlock block;
    /// <summary>How clearly a glimmer shows, 0..1.</summary>
    public void Faint(float amount)
    {
        block ??= new MaterialPropertyBlock();block.SetFloat(faint, amount);
        foreach (var part in parts) part.SetPropertyBlock(block);
    }
    public void Look(int wear, Color tint)
    {
        if (wear == damage && tint == finish) return;
        damage = wear; finish = tint;
        if (!special || special == HuntArt.Field) Apply(true);
    }
    void OnDestroy() { if (heat) Destroy(heat.sharedMaterial); }
    void Apply(bool shadows)
    {
        if (heat) heat.enabled = !special;
        for (int i = 0; i < parts.Length; i++)
        {
            var set = (Material[])materials[i].Clone();
            for (int k = 0; k < set.Length; k++)
                set[k] = special && special != HuntArt.Cloak && special != HuntArt.Field ? special : special == HuntArt.Field && special ? HuntArt.Veil(HuntArt.Wear(finish == Color.white ? set[k] : HuntArt.Tint(set[k], finish), damage), true) : special ? HuntArt.Veil(set[k]) : HuntArt.Wear(finish == Color.white ? set[k] : HuntArt.Tint(set[k], finish), damage);
            parts[i].sharedMaterials = set;
            parts[i].shadowCastingMode = special && !shadows ? UnityEngine.Rendering.ShadowCastingMode.Off : UnityEngine.Rendering.ShadowCastingMode.On;
        }
    }
}
