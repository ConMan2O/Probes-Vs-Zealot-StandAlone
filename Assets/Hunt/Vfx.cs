using System;
using System.Runtime.InteropServices;
using Unity.Collections;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>Pooled battlefield effects: sprites, flipbooks, beams, projected markings, lights, chunks and shields.
/// Two dynamic meshes are refilled per frame; nothing is allocated once the pools exist.</summary>
public sealed class Vfx
{
    // Cells of VfxSprites.png.
    public const int Glow=0,Core=1,Star=2,Burst=3,Ring=4,Front=5,Streak=6,Puff=7,Hex=8,Reticle=9,Needle=10,Arc=11,Crackle=12,Glint=13,Scorch=14,Ripple=15;
    // Shapes of HuntDecal.shader.
    public enum Mark{Ring,Select,Line,Cell,Scorch,Scan,Progress,Pad,Disc,Tread,Cross,Reach,Zone,Lamp,Wave,Order,Grid}
    enum Face:byte{Camera,Velocity,Ground,Beam}
    struct Bit
    {
        public Vector3 p,v;public Vector4 c;
        public float s0,s1,rot,spin,age,life,drag,fall,rise,stretch,soft,floor;
        public byte sheet,cell;public Face face;public bool bounce;
    }
    struct Stain{public Vector3 p;public Vector4 c;public Vector2 axis;public float a,b,line,amount,reach,age,life,fade,grow;public Mark kind;}
    struct Lamp{public Light light;public float age,life,power;}
    struct Chunk{public Transform t;public Vector3 v,spin;public float age,life,size;}
    sealed class Bubble{public GameObject go;public Material m;}
    [StructLayout(LayoutKind.Sequential)]struct Vert{public Vector3 p;public Vector4 c,uv;}
    [StructLayout(LayoutKind.Sequential)]struct Spot{public Vector3 p;public Vector4 c,at,ax,sz;}

    const int MaxBits=6000,MaxStains=700,MaxNow=1400;
    readonly Bit[] bits=new Bit[MaxBits];int count;
    readonly Stain[] stains=new Stain[MaxStains];int stained;
    readonly Lamp[] lamps=new Lamp[20];
    readonly Chunk[] chunks=new Chunk[56];int nextChunk;
    readonly Bubble[] bubbles=new Bubble[10];int usedBubbles;
    NativeArray<Vert> verts;NativeArray<Spot> spots;
    readonly Mesh air,floor;readonly GameObject root;
    readonly Material airMaterial,floorMaterial;
    int quads,boxes;
    uint seed=2463534242;
    Vector3 right,up,forward,eye;
    float clock;
    public int Live=>count;
    // Calm battlefield: effects are shorter, smaller and use fewer particles. 1 restores the full show.
    static readonly float Brief=Stage.Calm?.7f:1,Small=Stage.Calm?.75f:1,Few=Stage.Calm?.4f:1,Dimmed=Stage.Calm?.55f:1;
    public static int Some(int n)=>Mathf.Max(1,Mathf.RoundToInt(n*Few));

    public float R(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return (seed&0xffffff)/16777216f;}
    public float S()=>R()*2-1;
    public Vector3 Ball()=>new(S(),S(),S());

    public Vfx(Transform parent)
    {
        root=new GameObject("Effects");root.AddComponent<Reaper>().last=Free;root.transform.SetParent(parent,false);
        verts=new NativeArray<Vert>((MaxBits+MaxNow)*4,Allocator.Persistent);
        spots=new NativeArray<Spot>((MaxStains+MaxNow)*8,Allocator.Persistent);
        airMaterial=new Material(Resources.Load<Shader>("HuntVfx")){name="Effects"};
        floorMaterial=new Material(Resources.Load<Shader>("HuntDecal")){name="Markings"};
        var sprites=Resources.Load<Texture2D>("VfxSprites");
        airMaterial.SetTexture("_Sprites",sprites);floorMaterial.SetTexture("_Sprites",sprites);
        airMaterial.SetTexture("_Beam",Resources.Load<Texture2D>("VfxBeam"));
        airMaterial.SetTexture("_Smoke",Resources.Load<Texture2D>("VfxSmoke"));
        airMaterial.SetTexture("_Fire",Resources.Load<Texture2D>("VfxFire"));
        air=Batch("Air",airMaterial,verts.Length,new[]{0,2,1,2,3,1},4,
            new VertexAttributeDescriptor(VertexAttribute.Position,VertexAttributeFormat.Float32,3),new VertexAttributeDescriptor(VertexAttribute.Color,VertexAttributeFormat.Float32,4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord0,VertexAttributeFormat.Float32,4));
        // Corner bits: 1 x, 2 y, 4 z. Clockwise from outside.
        floor=Batch("Ground",floorMaterial,spots.Length,new[]{0,2,1,1,2,3, 4,5,6,5,7,6, 0,1,4,1,5,4, 2,6,3,3,6,7, 0,4,2,2,4,6, 1,3,5,3,7,5},8,
            new VertexAttributeDescriptor(VertexAttribute.Position,VertexAttributeFormat.Float32,3),new VertexAttributeDescriptor(VertexAttribute.Color,VertexAttributeFormat.Float32,4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord0,VertexAttributeFormat.Float32,4),new VertexAttributeDescriptor(VertexAttribute.TexCoord1,VertexAttributeFormat.Float32,4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord2,VertexAttributeFormat.Float32,4));
        for(int i=0;i<lamps.Length;i++)
        {
            var l=new GameObject("Flash").AddComponent<Light>();l.transform.SetParent(root.transform,false);
            l.type=LightType.Point;l.shadows=LightShadows.None;l.enabled=false;lamps[i].light=l;
        }
        string[] parts={"PostHead","Vent1","Rock1","Rib1","Machine2","Rock3"};
        for(int i=0;i<chunks.Length;i++)
        {
            var go=new GameObject("Chunk");go.transform.SetParent(root.transform,false);
            var mesh=DeckDetails.Module(parts[i%parts.Length]);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;go.AddComponent<MeshRenderer>().sharedMaterial=DeckDetails.Material;
            go.SetActive(false);chunks[i]=new Chunk{t=go.transform,life=0,age=1,size=1/Mathf.Max(.2f,mesh.bounds.size.magnitude)};
        }
        var ball=Resources.GetBuiltinResource<Mesh>("New-Sphere.fbx");var skin=Resources.Load<Shader>("HuntShield");
        for(int i=0;i<bubbles.Length;i++)
        {
            var go=new GameObject("Shield");go.transform.SetParent(root.transform,false);
            var b=new Bubble{go=go,m=new Material(skin)};
            go.AddComponent<MeshFilter>().sharedMesh=ball;var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=b.m;
            r.shadowCastingMode=ShadowCastingMode.Off;go.SetActive(false);bubbles[i]=b;
        }
    }
    Mesh Batch(string name,Material mat,int vertices,int[] pattern,int stride,params VertexAttributeDescriptor[] layout)
    {
        var mesh=new Mesh{name=name,hideFlags=HideFlags.DontSave};mesh.MarkDynamic();
        mesh.SetVertexBufferParams(vertices,layout);
        int n=vertices/stride;var index=new int[n*pattern.Length];
        for(int i=0,k=0;i<n;i++)foreach(int j in pattern)index[k++]=i*stride+j;
        mesh.SetIndexBufferParams(index.Length,IndexFormat.UInt32);
        mesh.SetIndexBufferData(index,0,0,index.Length);
        mesh.bounds=new Bounds(new Vector3(128,0,128),Vector3.one*900);mesh.subMeshCount=1;
        var go=new GameObject(name);go.transform.SetParent(root.transform,false);
        go.AddComponent<MeshFilter>().sharedMesh=mesh;var r=go.AddComponent<MeshRenderer>();
        r.sharedMaterial=mat;r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;return mesh;
    }
    public void Dispose()
    {
        if(root)UnityEngine.Object.Destroy(root);else Free();
    }
    void Free(){if(verts.IsCreated)verts.Dispose();if(spots.IsCreated)spots.Dispose();}
    sealed class Reaper:MonoBehaviour{public Action last;void OnDestroy()=>last?.Invoke();}
    public void Clear()
    {
        count=stained=0;
        for(int i=0;i<lamps.Length;i++){lamps[i].age=lamps[i].life;lamps[i].light.enabled=false;}
        for(int i=0;i<chunks.Length;i++){chunks[i].age=chunks[i].life+1;chunks[i].t.gameObject.SetActive(false);}
    }

    // ---- emitters ----
    static Bit spare;
    ref Bit Add(Vector3 p,Vector3 v,Color c,float s0,float s1,float life)
    {
        // A full pool drops the newcomer rather than something already on screen.
        if(count>=MaxBits)return ref spare;
        ref var b=ref bits[count++];
        b=new Bit{p=p,v=v,c=c,s0=s0,s1=s1,life=life,soft=.25f,floor=-99};
        return ref b;
    }
    /// <summary>Glowing sprite facing the camera.</summary>
    public void Flash(int cell,Vector3 p,Color c,float from,float to,float life,float delay=0,float spin=0)
    {
        ref var b=ref Add(p,default,c,from*Small,to*Small,life*Brief);b.cell=(byte)cell;b.age=-delay;b.rot=R()*6.28f;b.spin=spin;
    }
    /// <summary>Upright glint that does not rotate.</summary>
    public void Glare(int cell,Vector3 p,Color c,float from,float to,float life,Vector3 v=default){ref var b=ref Add(p,v,c,from,to,life);b.cell=(byte)cell;}
    /// <summary>Sprite lying on the ground plane.</summary>
    public void Flat(int cell,Vector3 p,Color c,float from,float to,float life,float angle=0,float delay=0,float spin=0)
    {
        ref var b=ref Add(p,default,c,from,to,life);b.cell=(byte)cell;b.face=Face.Ground;b.rot=angle;b.age=-delay;b.spin=spin;b.soft=0;
    }
    /// <summary>Hot streak with gravity that can bounce off the deck.</summary>
    public void Spark(Vector3 p,Vector3 v,Color c,float size,float life,float fall=9,float drag=1.2f,bool bounce=true,float delay=0)
    {
        ref var b=ref Add(p,v,c,size,size*.35f,life*Brief);b.cell=Streak;b.face=Face.Velocity;b.stretch=.055f;b.fall=fall;b.drag=drag;b.bounce=bounce;b.age=-delay;b.soft=0;
        if(bounce)b.floor=Duel.H(new Vector2(p.x,p.z));
    }
    public void Sparks(Vector3 p,Vector3 way,float spread,int n,Color c,float speed,float size=.09f,float life=.5f,float delay=0)
    {
        n=Some(n);
        for(int i=0;i<n;i++)Spark(p,(way+Ball()*spread)*(speed*(.35f+.8f*R())),c,size*(.6f+.8f*R()),life*(.5f+.8f*R()),9,1.4f,true,delay);
    }
    /// <summary>Slow drifting mote.</summary>
    public void Mote(Vector3 p,Vector3 v,Color c,float size,float life,float drag=0,int cell=Core,float fall=0)
    {
        ref var b=ref Add(p,v,c,size,size*.6f,life);b.cell=(byte)cell;b.rise=.25f;b.drag=drag;b.fall=fall;b.soft=.1f;
    }
    public void Smoke(Vector3 p,Vector3 v,Color c,float from,float to,float life,float delay=0)
    {
        ref var b=ref Add(p,v,c,from*Small,to*Small,life*Brief);b.sheet=2;b.age=-delay;b.drag=1.1f;b.rot=S()*.5f;b.spin=S()*.35f;b.soft=.6f;
    }
    public void Fire(Vector3 p,Vector3 v,Color c,float from,float to,float life,float delay=0)
    {
        ref var b=ref Add(p,v,c,from*Small,to*Small,life*Brief);b.sheet=3;b.age=-delay;b.drag=1.6f;b.rot=S()*.6f;b.spin=S()*.4f;b.soft=.35f;
    }
    /// <summary>Beam that fades over its life. A life of zero shows it for this frame only.</summary>
    public void Beam(Vector3 a,Vector3 b,Color c,float width,float life=0,float delay=0)
    {
        if(life<=0){Quad(a,b,c,width,clock);return;}
        ref var k=ref Add(a,b,c,width,width*.25f,life);k.sheet=1;k.face=Face.Beam;k.age=-delay;k.rot=R()*9;
    }
    /// <summary>Glow for this frame only.</summary>
    public void Glowing(int cell,Vector3 p,Color c,float size,float turn=0)
    {
        if(quads>=MaxNow)return;
        var x=right*Mathf.Cos(turn)+up*Mathf.Sin(turn);var y=up*Mathf.Cos(turn)-right*Mathf.Sin(turn);
        Emit(quads++,p,x*size*.5f,y*size*.5f,c,cell,0,.25f);
    }
    public void Light(Vector3 p,Color c,float power,float range,float life)
    {
        power*=Dimmed;life*=Brief;
        int best=0;float worst=float.MaxValue;
        for(int i=0;i<lamps.Length;i++)
        {
            float left=lamps[i].life-lamps[i].age;
            if(left<=0){best=i;break;}
            left*=lamps[i].power;if(left<worst){worst=left;best=i;}
        }
        ref var l=ref lamps[best];l.age=0;l.life=life;l.power=power;
        l.light.transform.position=p;l.light.color=c;l.light.range=range;l.light.intensity=power;l.light.enabled=true;
    }
    public void Debris(Vector3 p,int n,float speed,float size)
    {
        n=Some(n);
        for(int i=0;i<n;i++)
        {
            ref var c=ref chunks[nextChunk];nextChunk=(nextChunk+1)%chunks.Length;
            c.age=0;c.life=1.6f+R();c.v=new Vector3(S(),1.1f+R(),S())*(speed*(.5f+.6f*R()));c.spin=Ball()*560;
            c.t.position=p+Ball()*.25f;c.t.rotation=Quaternion.Euler(R()*360,R()*360,0);c.t.localScale=Vector3.one*(c.size*size*(.6f+.8f*R()));
            c.t.gameObject.SetActive(true);
        }
    }
    /// <summary>Energy dome for this frame.</summary>
    public void Shield(Vector3 p,Vector3 size,Color c,float power,float hit=0)
    {
        if(usedBubbles>=bubbles.Length)return;
        var b=bubbles[usedBubbles++];if(!b.go.activeSelf)b.go.SetActive(true);
        b.go.transform.position=p;b.go.transform.localScale=size;b.m.SetColor("_Tint",c);b.m.SetFloat("_Power",power);b.m.SetFloat("_Hit",hit);
    }
    /// <summary>Marking for this frame. a/b are half length and half width; amount is shape specific.</summary>
    public void Draw(Mark kind,Vector3 p,Color c,float a,float line=.05f,float amount=0,float b=0,Vector2? axis=null,float reach=.7f)
        =>Box(kind,p,c,axis??Vector2.right,a,b>0?b:a,line,amount,reach);
    /// <summary>Marking that lasts, then fades. grow is the speed of its radius.</summary>
    public void Leave(Mark kind,Vector3 p,Color c,float a,float life,float line=.05f,float amount=0,float b=0,Vector2? axis=null,float reach=.7f,float fade=.5f,float grow=0)
    {
        if(kind==Mark.Scorch&&Stage.Calm){life=Mathf.Min(life,3);fade=Mathf.Min(fade,2);c.a*=.6f;}
        if(stained>=MaxStains){Array.Copy(stains,1,stains,0,MaxStains-1);stained--;}
        stains[stained++]=new Stain{kind=kind,p=p,c=c,a=a,b=b,line=line,amount=amount,axis=axis??Vector2.right,reach=reach,life=life,fade=fade,grow=grow};
    }

    // ---- frame ----
    public void Begin(Camera cam)
    {
        quads=boxes=0;usedBubbles=0;clock=Time.time;
        var t=cam.transform;right=t.right;up=t.up;forward=t.forward;eye=t.position;
    }
    public void End(float dt)
    {
        for(int i=usedBubbles;i<bubbles.Length;i++)if(bubbles[i].go.activeSelf)bubbles[i].go.SetActive(false);
        for(int i=0;i<lamps.Length;i++)
        {
            ref var l=ref lamps[i];if(l.age>=l.life)continue;
            l.age+=dt;float k=1-l.age/l.life;
            if(k<=0)l.light.enabled=false;else l.light.intensity=l.power*k*k;
        }
        for(int i=0;i<chunks.Length;i++)
        {
            ref var c=ref chunks[i];if(c.age>=c.life)continue;
            c.age+=dt;if(c.age>=c.life){c.t.gameObject.SetActive(false);continue;}
            c.v.y-=13*dt;var p=c.t.position+c.v*dt;float ground=Duel.H(new Vector2(p.x,p.z))+.05f;
            if(p.y<ground&&c.v.y<0){p.y=ground;c.v=new Vector3(c.v.x*.45f,-c.v.y*.3f,c.v.z*.45f);c.spin*=.4f;}
            c.t.position=p;c.t.Rotate(c.spin*dt,Space.World);
            if(c.life-c.age<.4f)c.t.localScale*=Mathf.Exp(-dt*7);
        }
        for(int i=0;i<stained;)
        {
            ref var s=ref stains[i];s.age+=dt;
            if(s.age>=s.life){stains[i]=stains[--stained];continue;}
            s.a=Mathf.Max(.01f,s.a+s.grow*dt);var c=s.c;c.w*=Mathf.Clamp01((s.life-s.age)/Mathf.Max(.01f,s.fade));
            Box(s.kind,s.p,c,s.axis,s.a,s.b>0?s.b:s.a,s.line,s.kind==Mark.Scorch?s.amount*Mathf.Exp(-s.age*1.6f):s.amount,s.reach);i++;
        }
        for(int i=0;i<count;)
        {
            ref var b=ref bits[i];b.age+=dt;
            if(b.age>=b.life){bits[i]=bits[--count];continue;}
            i++;
            if(b.age<0||b.face==Face.Beam)continue;
            if(b.drag>0)b.v*=Mathf.Exp(-b.drag*dt);
            b.v.y-=b.fall*dt;b.p+=b.v*dt;b.rot+=b.spin*dt;
            if(b.bounce&&b.p.y<b.floor+.03f&&b.v.y<0){b.p.y=b.floor+.03f;b.v=new Vector3(b.v.x*.6f,-b.v.y*.35f,b.v.z*.6f);}
        }
        // Smoke and fire first, light on top. Frame-only quads are already at the front; they are additive, so order does not matter.
        for(int pass=0;pass<2;pass++)
        for(int i=0;i<count;i++)
        {
            ref var b=ref bits[i];
            if(b.age<0||b.sheet>=2!=(pass==0)||quads*4>=verts.Length)continue;
            float t=b.age/b.life;var c=b.c;
            if(b.sheet<2)
            {
                float fade=1-t;c.w*=b.rise>0?Mathf.Clamp01(t/b.rise)*Mathf.Clamp01((1-t)/.35f):fade*(2-fade);
                if(b.face==Face.Beam){Quad(b.p,b.v,c,Mathf.Lerp(b.s0,b.s1,t),b.rot+clock,b.s0);continue;}
            }
            float grow=1-(1-t)*(1-t),size=Mathf.Lerp(b.s0,b.s1,grow)*.5f;
            Vector3 x,y;
            if(b.face==Face.Velocity)
            {
                float speed=b.v.magnitude;var way=speed>.01f?b.v/speed:up;
                y=Vector3.Cross(way,forward).normalized*size;x=way*(size+speed*b.stretch);
            }
            else if(b.face==Face.Ground){float a=Mathf.Cos(b.rot),s=Mathf.Sin(b.rot);x=new Vector3(a,0,s)*size;y=new Vector3(-s,0,a)*size;}
            else{float a=Mathf.Cos(b.rot),s=Mathf.Sin(b.rot);x=(right*a+up*s)*size;y=(up*a-right*s)*size;}
            Emit(quads++,b.p,x,y,c,b.sheet>=2?Mathf.Min(63,(int)(t*64)):b.cell,b.sheet,b.soft);
        }
        air.SetVertexBufferData(verts,0,0,quads*4,0,Quiet);
        air.SetSubMesh(0,new SubMeshDescriptor(0,quads*6){bounds=air.bounds,vertexCount=quads*4},Quiet);
        floor.SetVertexBufferData(spots,0,0,boxes*8,0,Quiet);
        floor.SetSubMesh(0,new SubMeshDescriptor(0,boxes*36){bounds=floor.bounds,vertexCount=boxes*8},Quiet);
    }
    const MeshUpdateFlags Quiet=MeshUpdateFlags.DontRecalculateBounds|MeshUpdateFlags.DontValidateIndices|MeshUpdateFlags.DontNotifyMeshUsers|MeshUpdateFlags.DontResetBoneBounds;
    void Emit(int q,Vector3 p,Vector3 x,Vector3 y,Vector4 c,int cell,int sheet,float soft)
    {
        // Row 0 of every sheet is at the top.
        int n=sheet>=2?8:4;float step=1f/n,u=(cell%n)*step,v=1-(cell/n+1)*step,e=step*.004f;q*=4;
        verts[q]=new Vert{p=p-x-y,c=c,uv=new(u+e,v+e,sheet,soft)};verts[q+1]=new Vert{p=p+x-y,c=c,uv=new(u+step-e,v+e,sheet,soft)};
        verts[q+2]=new Vert{p=p-x+y,c=c,uv=new(u+e,v+step-e,sheet,soft)};verts[q+3]=new Vert{p=p+x+y,c=c,uv=new(u+step-e,v+step-e,sheet,soft)};
    }
    void Quad(Vector3 a,Vector3 b,Vector4 c,float width,float scroll,float full=0)
    {
        if(quads*4>=verts.Length)return;
        var way=b-a;float length=way.magnitude;if(length<.01f)return;
        var side=Vector3.Cross(way,(a+b)*.5f-eye).normalized*width;
        float w=full>0?full:width,u=-scroll*2.2f,k=u+length/Mathf.Max(.2f,w*9);int q=quads++*4;
        verts[q]=new Vert{p=a-side,c=c,uv=new(u,0,1,.08f)};verts[q+1]=new Vert{p=b-side,c=c,uv=new(k,0,1,.08f)};
        verts[q+2]=new Vert{p=a+side,c=c,uv=new(u,1,1,.08f)};verts[q+3]=new Vert{p=b+side,c=c,uv=new(k,1,1,.08f)};
    }
    void Box(Mark kind,Vector3 p,Vector4 c,Vector2 axis,float a,float b,float line,float amount,float reach)
    {
        if(boxes*8>=spots.Length||c.w<=.002f)return;
        const float m=.55f;var x=new Vector3(axis.x,0,axis.y)*(a+m);var z=new Vector3(-axis.y,0,axis.x)*(b+m);
        var at=new Vector4(p.x,p.y,p.z,(int)kind);var ax=new Vector4(axis.x,axis.y,a,b);var sz=new Vector4(line,amount,reach,clock);int q=boxes++*8;
        for(int i=0;i<8;i++)
            spots[q+i]=new Spot{p=p+((i&1)!=0?x:-x)+((i&4)!=0?z:-z)+Vector3.up*((i&2)!=0?reach:-reach),c=c,at=at,ax=ax,sz=sz};
    }

    // ---- compound effects ----
    public void Shock(Vector3 p,Color c,float radius,float life)
        =>Leave(Mark.Wave,p,new Color(c.r*.7f,c.g*.7f,c.b*.7f,c.a),.2f,life,radius*(Stage.Calm?.045f:.06f),0,0,null,1.2f,life,radius/life);
    /// <summary>Fireball with smoke, sparks, chunks, scorch and light. Size 1 suits a miner, 3 a fortress block.</summary>
    public void Explode(Vector3 p,float size,Color tint,int pieces=6)
    {
        var hot=new Color(4.2f,2.6f,1.2f);
        Flash(Burst,p,new Color(5,3.8f,2.4f),size*1.2f,size*3.2f,.16f);
        Flash(Glow,p,hot*.7f,size*2.6f,size*1.4f,.34f);
        for(int i=0;i<Some(4);i++)Fire(p+Ball()*size*.28f,new Vector3(S(),.8f+R(),S())*size*.55f,new Color(1.5f,1.35f,1.2f),size*.9f,size*(1.7f+.5f*R()),.75f+.35f*R(),i*.05f);
        for(int i=0;i<Some(5);i++)Smoke(p+Ball()*size*.3f+Vector3.up*size*.25f,new Vector3(S()*.7f,.9f+.7f*R(),S()*.7f)*size*.5f,new Color(.24f,.225f,.22f,.36f),size*.9f,size*(1.7f+.7f*R()),1.1f+.6f*R(),.16f+i*.07f);
        Sparks(p,Vector3.up*.7f,1,14+(int)(size*7),new Color(4,1.9f,.6f),4.2f+size*1.5f,.10f,.75f);
        Shock(Ground(p),tint*.6f,size*1.9f,.42f);
        Leave(Mark.Scorch,Ground(p),new Color(2.6f,.7f,.12f,.9f),size*1.25f,26,0,2.2f,0,new Vector2(Mathf.Cos(p.x*9),Mathf.Sin(p.x*9)),.35f,8);
        Debris(p,pieces,2.8f+size*.8f,.34f+.12f*size);
        Light(p+Vector3.up*.8f,new Color(1,.62f,.28f),34*size,5+size*3,.55f);
    }
    public static Vector3 Ground(Vector3 p){p.y=Duel.H(new Vector2(p.x,p.z));return p;}
}
