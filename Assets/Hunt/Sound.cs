using System.Collections.Generic;
using UnityEngine;

/// <summary>Mixer, voice pool, loops and adaptive score. Presentation only. See SoundTick for what plays when.</summary>
public static class Sound {
    // ---------------------------------------------------------------- settings
    static readonly float[] bus=new float[4];
    static readonly string[] keys={"Nightfall.Audio.Master","Nightfall.Audio.Music","Nightfall.Audio.Effects","Nightfall.Audio.Interface"};
    static readonly float[] defaults={1f,.6f,.85f,.75f};
    static bool muted,read;
    static float Get(int i){
        if(!read){
            read=true;muted=PlayerPrefs.GetInt("Nightfall.Audio.Muted",0)==1;
            for(int k=0;k<4;k++)bus[k]=Mathf.Clamp01(PlayerPrefs.GetFloat(keys[k],defaults[k]));
        }
        return bus[i];
    }
    static void Set(int i,float value){
        value=Mathf.Clamp01(value);
        if(Get(i)==value)return;
        bus[i]=value;PlayerPrefs.SetFloat(keys[i],value);
    }
    public static float Master{get=>Get(0);set=>Set(0,value);}
    public static float Music{get=>Get(1);set=>Set(1,value);}
    public static float Effects{get=>Get(2);set=>Set(2,value);}
    public static float Interface{get=>Get(3);set=>Set(3,value);}
    public static bool Muted{get{Get(0);return muted;}set{Get(0);if(muted==value)return;muted=value;PlayerPrefs.SetInt("Nightfall.Audio.Muted",value?1:0);}}
    // Squared taper: a slider at half sounds about half as loud.
    public static bool MuteMusic,MuteAll;     // debug menu, never saved
    static float Gain(int i)=>Muted||MuteAll||MuteMusic&&i==1?0:Get(0)*Get(0)*(i==0?1:Get(i)*Get(i));

    // ---------------------------------------------------------------- interface and voices
    /// <summary>During a match only what the player must hear makes a sound. The menus keep theirs.</summary>
    public static bool Quiet;
    public static void Hover()=>Tone("ui_hover",.04f);
    public static void Click()=>Tone("ui_click",.03f,true);
    public static void Error()=>Tone("ui_error",.35f,true);
    public static void Open()=>Tone("ui_open",.08f);
    public static void Close()=>Tone("ui_close",.08f);
    public static void Toggle()=>Tone("ui_toggle",.05f);
    public static void Mode()=>Tone("ui_mode",.08f);
    public static void Ping()=>Tone("ui_ping",.3f,true);
    public static void Learn()=>Tone("ui_learn",.5f);
    public static void Select(bool hunter)=>Voice(hunter?"select_hunter":"select_probe",.35f);
    public static void Ack(bool hunter,bool attack=false)=>Voice((hunter?"ack_hunter":"ack_probe")+(attack?"_attack":""),.55f);
    public static void Play(string id,float volume=1)=>Start(id,volume,0,0,9,0,Bus.Main,.05f,0);
    public static void At(string id,Vector2 cell,float volume=1)=>World(id,cell,volume,5,.05f);
    static void Tone(string id,float gap,bool always=false){if(always||!Quiet)Start(id,Quiet?.4f:1,0,0,8,.015f,Bus.Panel,gap,0);}
    static float voiceUntil;
    static void Voice(string id,float gap){
        if(Quiet)return;
        if(Time.unscaledTime<voiceUntil)return;
        voiceUntil=Time.unscaledTime+gap;
        Start(id,.8f,0,0,8,.03f,Bus.Panel,gap,0);
    }

    // ---------------------------------------------------------------- listener, set every frame from the RTS camera
    public static Vector2 Focus;
    public static float Heading,Zoom=10;
    static void Place(Vector2 p,out float volume,out float pan,out float cutoff){
        Vector2 d=p-Focus;
        float far=d.magnitude,near=5+Zoom*.6f,reach=22+Zoom*1.2f;
        float t=Mathf.Clamp01((far-near)/(reach-near));
        volume=(1-t)*(1-t);
        float yaw=Heading*Mathf.Deg2Rad;
        pan=Mathf.Clamp((d.x*Mathf.Cos(yaw)-d.y*Mathf.Sin(yaw))/(near+10),-.8f,.8f);
        cutoff=Mathf.Lerp(22000,1800,Mathf.Sqrt(t));
    }
    public static bool Audible(Vector2 p)=>Vector2.Distance(p,Focus)<22+Zoom*1.2f;
    /// <summary>Positional one-shot. Higher priority may steal the voice of a lower one.</summary>
    public static void World(string id,Vector2 p,float volume=1,int priority=5,float gap=.05f,float delay=0,float pitch=.045f){
        if(!host&&!Boot())return;
        Place(p,out float v,out float pan,out float cutoff);
        if(v*volume<.012f)return;
        Start(id,v*volume,pan,cutoff,priority,pitch,Bus.Main,gap,delay);
    }

    // ---------------------------------------------------------------- voices
    class Slot{public AudioSource source;public AudioLowPassFilter filter;public int priority;public float level,until;public string id;}
    enum Bus{Main=2,Panel=3}
    const int Voices=18,Same=4;
    static readonly Slot[] slots=new Slot[Voices];
    static readonly Dictionary<string,List<AudioClip>> bank=new();
    static readonly Dictionary<string,float> last=new();
    static readonly Dictionary<string,int> previous=new();
    static GameObject host;
    static readonly System.Random dice=new();       // never the simulation's or Unity's generator
    static float Roll(float range)=>1+range*(2*(float)dice.NextDouble()-1);
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void Fresh(){
        host=null;bank.Clear();last.Clear();previous.Clear();loops.Clear();read=false;voiceUntil=0;
        for(int i=0;i<Voices;i++)slots[i]=null;
        for(int i=0;i<mix.Length;i++)mix[i]=0;
        scene=bedArena=-1;bedSide=0;duck=duckLevel=1;duckUntil=nextSync=dread=dreadGoal=0;Focus=default;Heading=0;Zoom=10;
    }
    static AudioSource Source(string name,int priority){
        var go=new GameObject(name);
        go.transform.SetParent(host.transform,false);
        var s=go.AddComponent<AudioSource>();
        s.playOnAwake=false;s.spatialBlend=0;s.dopplerLevel=0;s.priority=priority;
        #if NIGHTFALL_PAIR_TESTS
        s.mute=true;
        #elif UNITY_EDITOR
        // Session-only switch for automated playtests. Does not touch player preferences.
        s.mute=UnityEditor.SessionState.GetBool("Nightfall.MutePlaytests",false);
#endif
        s.bypassReverbZones=true;s.ignoreListenerPause=true;
        return s;
    }
    static bool Boot(){
        if(!Application.isPlaying)return false;
        if(host)return true;
        host=new GameObject("Sound");
        if(!Object.FindAnyObjectByType<AudioListener>())host.AddComponent<AudioListener>();
        Object.DontDestroyOnLoad(host);
        foreach(var clip in Resources.LoadAll<AudioClip>("Audio")){
            string name=clip.name;int cut=name.LastIndexOf('_');
            if(cut>0&&cut==name.Length-2&&char.IsDigit(name[cut+1])&&!name.EndsWith("_loop"))name=name.Substring(0,cut);
            if(!bank.TryGetValue(name,out var list))bank[name]=list=new();
            list.Add(clip);
        }
        foreach(var list in bank.Values)list.Sort((a,b)=>string.CompareOrdinal(a.name,b.name));
        for(int i=0;i<Voices;i++){
            var s=Source("Voice "+i,128);
            slots[i]=new Slot{source=s,filter=s.gameObject.AddComponent<AudioLowPassFilter>()};
            slots[i].filter.enabled=false;
        }
        for(int i=0;i<stems.Length;i++)stems[i]=Stem(names[i]);
        for(int i=0;i<2;i++){beds[i]=Source("Bed "+i,20);beds[i].loop=true;beds[i].volume=0;}
        return true;
    }
    public static bool Has(string id)=>(host||Boot())&&bank.ContainsKey(id);
    static AudioClip Pick(string id){
        if(!bank.TryGetValue(id,out var list))return null;
        int n=list.Count,k=n==1?0:dice.Next(n);
        if(n>1&&previous.TryGetValue(id,out int old)&&old==k)k=(k+1)%n;
        previous[id]=k;return list[k];
    }
    static void Start(string id,float volume,float pan,float cutoff,int priority,float pitch,Bus output,float gap,float delay){
        if(!host&&!Boot())return;
        float now=Time.unscaledTime;
        if(last.TryGetValue(id,out float before)&&now-before<gap&&now>=before)return;
        float gain=volume*Gain((int)output);
        if(gain<.004f)return;
        Slot free=null,weak=null,oldest=null;int same=0;
        foreach(var s in slots){
            bool busy=s.until>now;
            if(!busy){free??=s;continue;}
            if(s.id==id){same++;if(oldest==null||s.until<oldest.until)oldest=s;}
            if(weak==null||s.priority<weak.priority||s.priority==weak.priority&&s.level<weak.level)weak=s;
        }
        Slot slot=same>=Same?oldest:free??weak;
        if(slot==null||slot==weak&&free==null&&same<Same&&(weak.priority>priority||weak.priority==priority&&weak.level>gain))return;
        var clip=Pick(id);
        if(!clip)return;
        last[id]=now;
        var a=slot.source;
        a.Stop();a.clip=clip;a.volume=Mathf.Clamp01(gain);a.panStereo=pan;a.pitch=Roll(pitch);
        a.priority=Mathf.Clamp(120-priority*9,10,200);
        slot.filter.enabled=cutoff>0&&cutoff<20000;
        if(slot.filter.enabled)slot.filter.cutoffFrequency=cutoff;
        if(delay>0)a.PlayDelayed(delay);else a.Play();
        slot.id=id;slot.priority=priority;slot.level=gain;slot.until=now+delay+clip.length/a.pitch;
    }
    public static void Silence(){
        foreach(var s in slots)if(s!=null&&s.source){s.source.Stop();s.until=0;}
        foreach(var l in loops.Values)l.want=0;
    }

    // ---------------------------------------------------------------- loops
    class Loop{public AudioSource source;public AudioLowPassFilter filter;public float want,level,pan,cutoff,pitch=1;}
    static readonly Dictionary<string,Loop> loops=new();
    /// <summary>Call every frame for each emitter; the loudest emitter of a kind drives its single voice.</summary>
    public static void Hum(string id,Vector2 p,float volume=1,float pitch=1){
        if(!host)return;
        Place(p,out float v,out float pan,out float cutoff);
        v*=volume;
        if(v<.01f)return;
        if(!loops.TryGetValue(id,out var l)){
            if(!bank.TryGetValue(id,out var list))return;
            var s=Source(id,60);s.clip=list[0];s.loop=true;s.volume=0;
            loops[id]=l=new Loop{source=s,filter=s.gameObject.AddComponent<AudioLowPassFilter>(),pan=pan,cutoff=cutoff};
        }
        if(v<=l.want)return;
        l.want=v;l.pan=pan;l.cutoff=cutoff;l.pitch=pitch;
    }

    // ---------------------------------------------------------------- music: title theme, then five synchronous stems
    static readonly string[] names={"mus_title","mus_calm","mus_pulse","mus_tension","mus_combat","mus_late"};
    static readonly AudioSource[] stems=new AudioSource[6];
    static readonly float[] mix=new float[6];
    // Each scene has a floor and a ceiling; dread (0..1) slides between them, so the score creeps up instead of switching.
    //                                       calm  pulse tension combat late
    static readonly float[][] scenes={
        new[]{ 0f,.45f,  0f,  0f,  0f,  0f },    // 0 opening: little more than the arena itself
        new[]{ 0f,.50f,  0f,  0f,  0f,  0f },    // 1 building
        new[]{ 0f,.75f,.45f,.30f,  0f,  0f },    // 2 hunted
        new[]{ 0f,.50f,.55f,.45f,.70f,  0f },    // 3 fighting
        new[]{ 0f,.40f,.60f,.60f,.85f,.75f },    // 4 last stand
        new[]{ 1f,  0f,  0f,  0f,  0f,  0f },    // 5 title
        new[]{ 0f,  0f,  0f,  0f,  0f,  0f }     // 6 silence
    };
    static readonly float[][] dreaded={
        new[]{ 0f,.45f,  0f,  0f,  0f,  0f },
        new[]{ 0f,  1f,.75f,.50f,  0f,  0f },
        new[]{ 0f,.80f,.85f,.85f,  0f,  0f },
        new[]{ 0f,.45f,.70f,.75f,  1f,  0f },
        new[]{ 0f,.35f,.65f,.70f,  1f,  1f },
        new[]{ 1f,  0f,  0f,  0f,  0f,  0f },
        new[]{ 0f,  0f,  0f,  0f,  0f,  0f }
    };
    // Share of a layer gained each second: half a minute to settle in, ten seconds to close in, five to break out.
    static readonly float[] swell={.03f,.035f,.10f,.20f,.16f,.20f,.5f};
    // The score is mastered low; this lifts it about 4 dB, still well below the old one.
    const float Lift=1.6f;
    static float dread,dreadGoal;
    /// <summary>How oppressive the score should become, 0..1. Followed slowly: about 16 s up, 50 s down.</summary>
    public static void Dread(float value)=>dreadGoal=Mathf.Clamp01(value);
    static readonly AudioSource[] beds=new AudioSource[2];
    static int scene=-1,bedArena=-1,bedSide;
    static float duck=1,duckUntil,duckLevel=1,nextSync;
    static AudioSource Stem(string id){
        var s=Source(id,0);
        s.loop=true;s.volume=0;
        if(bank.TryGetValue(id,out var list))s.clip=list[0];
        return s;
    }
    public static int Scene=>scene;
    public static void Restart(bool title){
        if(!host&&!Boot())return;
        dread=dreadGoal=0;
        double at=AudioSettings.dspTime+.25;
        for(int i=title?0:1;i<(title?1:stems.Length);i++){
            if(!stems[i].clip)continue;
            stems[i].Stop();stems[i].timeSamples=0;mix[i]=0;stems[i].volume=0;stems[i].PlayScheduled(at);
        }
        nextSync=Time.unscaledTime+2;
    }
    public static void SetScene(int index)=>scene=index;
    public static void Duck(float level,float seconds){duckLevel=level;duckUntil=Time.unscaledTime+seconds;}
    /// <summary>Once per frame, after all Hum calls.</summary>
    public static void Tick(int arena,bool paused){
        if(!host&&!Boot())return;
        float dt=Mathf.Min(.1f,Time.unscaledDeltaTime),now=Time.unscaledTime;
        float music=Gain(1),effects=Gain(2);
        duck=Mathf.MoveTowards(duck,now<duckUntil?duckLevel:paused?.5f:1,dt*(now<duckUntil?3:paused?.45f:.18f));
        dread=Mathf.MoveTowards(dread,dreadGoal,dt*(dreadGoal>dread?.06f:.02f));
        for(int i=0;i<stems.Length;i++){
            float goal=scene<0?0:Mathf.Lerp(scenes[scene][i],dreaded[scene][i],dread);
            // Layers leave more slowly than danger brings them in, so a lull between two strikes does not empty the score.
            mix[i]=Mathf.MoveTowards(mix[i],goal,dt*(goal>mix[i]?swell[Mathf.Max(0,scene)]:scene>=5||i==0?.4f:.07f));
            if(!stems[i].clip)continue;
            stems[i].volume=Mathf.Sin(mix[i]*Mathf.PI*.5f)*Mathf.Min(1,music*Lift)*duck;
            // The score not in use stops decoding once it has faded; match stems stay in step with each other.
            if(mix[i]<=0&&scene>=0&&(i==0?scene<5:scene==5)&&stems[i].isPlaying)stems[i].Stop();
        }
        if(scene<5&&now>nextSync&&stems[1].isPlaying){
            nextSync=now+4;
            // Streams share one clock; correct only a real slip such as a device change.
            for(int i=2;i<stems.Length;i++){
                if(!stems[i].clip)continue;
                int slip=Mathf.Abs(stems[i].timeSamples-stems[1].timeSamples);
                if(!stems[i].isPlaying||slip>4800&&slip<stems[1].clip.samples-4800&&mix[i]<.02f){
                    if(!stems[i].isPlaying)stems[i].Play();
                    stems[i].timeSamples=stems[1].timeSamples;
                }
            }
        }
        if(arena!=bedArena&&bank.TryGetValue("amb",out var list)){
            bedArena=arena;bedSide^=1;
            beds[bedSide].clip=list[Mathf.Clamp(arena,0,list.Count-1)];beds[bedSide].Play();
        }
        for(int i=0;i<2;i++){
            beds[i].volume=Mathf.MoveTowards(beds[i].volume,i==bedSide?effects*1.0f*Mathf.Lerp(.6f,1,duck):0,dt*.6f);
            if(i!=bedSide&&beds[i].volume==0&&beds[i].isPlaying)beds[i].Stop();
        }
        foreach(var l in loops.Values){
            l.level=Mathf.MoveTowards(l.level,paused?0:l.want*effects,dt*(l.want*effects>l.level?3.5f:2.2f));
            l.source.volume=l.level;
            l.source.panStereo=Mathf.Lerp(l.source.panStereo,l.pan,1-Mathf.Exp(-dt*9));
            l.source.pitch=Mathf.Lerp(l.source.pitch,l.pitch,1-Mathf.Exp(-dt*7));
            l.filter.cutoffFrequency=Mathf.Lerp(l.filter.cutoffFrequency,l.cutoff,1-Mathf.Exp(-dt*9));
            if(l.level>0&&!l.source.isPlaying){l.source.timeSamples=dice.Next(l.source.clip.samples);l.source.Play();}
            else if(l.level<=0&&l.source.isPlaying)l.source.Stop();
            l.want=0;
        }
    }
}

public partial class Hunt {
    Duel heard;
    int soundCursor,soundWinner,lastCount;
    bool soundPlaying,soundHidden,soundStealth,sawHunter,soundPrison;
    float heat,threat,nextHeart,nextAlarm;
    readonly Dictionary<Duel.Unit,float> shieldHeard=new();
    /// <summary>The only entry point: hud calls it once per frame after Display().</summary>
    public void SoundTick(){
        if(d==null||!Application.isPlaying)return;
        if(heard!=d||soundPlaying!=playing){
            bool matchStarted=playing&&(heard!=d||!soundPlaying),first=heard==null,left=soundPlaying&&!playing;
            heard=d;soundPlaying=playing;
            soundCursor=d.eventCount;soundWinner=0;lastCount=0;heat=threat=0;nextHeart=nextAlarm=0;
            soundHidden=soundStealth=sawHunter=soundPrison=false;shieldHeard.Clear();doomHeard=sawRunner=false;
            if(matchStarted){soundCursor=0;Sound.Silence();Sound.Restart(false);Sound.SetScene(0);Sound.Play("start",.8f);}
            else if(!playing&&(first||left)){Sound.Silence();Sound.Restart(true);Sound.SetScene(5);}
        }
        Sound.Quiet=playing;
        Sound.Focus=playing?cameraCenter:d.home;
        Sound.Heading=playing?heading:0;
        Sound.Zoom=Mathf.Clamp(zoom,4,20);
        if(playing){
            HearEvents();
            if(d.winner==0){Emitters();Condition();}
            else if(soundWinner==0){
                soundWinner=d.winner;
                Sound.SetScene(6);
                Sound.Play((d.winner==2)==red?"victory":"defeat");
            }
        }
        Sound.Tick(arena,menuOpen);
    }
    bool Mine(Duel.Unit u)=>u!=null&&(u==d.hunter)==red;
    // Own things are always heard; anything else only where the player could see it.
    bool Hears(Duel.Unit u,Vector2 p){
        if(Mine(u))return true;
        if(u==null||u.hp<=0)return u==d.hunter?sawHunter:d.Seen(p,red);
        return d.Visible(u,red);
    }
    static string TurretSound(int tier)=>tier>=14?"turret_final":tier>=11?"turret_4":tier>=9?"turret_3":tier>=5?"turret_2":"turret_1";
    void HearEvents(){
        // After a hitch or a reconnect, skip the backlog rather than play it all at once.
        if(d.eventCount-soundCursor>400)soundCursor=d.eventCount-400;
        while(d.Next(ref soundCursor,out var e)){
            if(d.time-e.time>1.5f)continue;
            Hear(e);
        }
        sawHunter=d.Visible(d.hunter,red);
    }
    void Hear(Duel.Event e){
        var u=e.unit;
        switch(e.type){
            case Fx.Built:if(Hears(u,e.p))Sound.World("build_place",e.p,.6f,6,.12f);break;
            case Fx.Spawned:
                if(!Hears(u,e.p))break;
                if(u==null||u.kind>=0)Sound.World("build_done",e.p,.6f,6,.2f);break;
            case Fx.Hired:if(u!=null&&u.kind!=-3&&Hears(u,e.p))Sound.World("trained",e.p,.5f,5,.3f);break;
            case Fx.UpgradeDone:if(Hears(u,e.p))Sound.World("upgrade_done",e.p,.6f,7,.2f);break;
            case Fx.UpgradeCancelled:if(Hears(u,e.p))Sound.World("build_cancel",e.p,1,6,.08f);break;
            case Fx.Salvaged:if(Hears(u,e.p))Sound.World("salvage_done",e.p,1,6,.07f);break;
            case Fx.Repaired:if(Hears(u,e.p))Sound.World("repair",e.p,.4f,3,.8f);break;
            case Fx.Shot:
                if(u==d.hunter){
                    if(Hears(u,e.p)){Sound.World("swing",e.p,1,8,.06f);heat+=.10f;}
                }else if(u!=null&&Hears(u,e.p)){
                    bool merc=u.kind==-4;
                    float gap=u.level>=13&&!merc?.055f:.04f;
                    Sound.World(merc?u.level<=1?"merc_1":u.level==2?"merc_2":"merc_3":TurretSound(u.level),e.p,1,merc?4:5,gap);
                    heat+=.03f;
                }
                break;
            case Fx.Hit:HearHit(e);break;
            case Fx.Destroyed:
                if(!Hears(u,e.p))break;
                bool grand=u!=null&&(u.kind>=3||u.level>=6);
                Sound.World(grand?"destroy_big":"destroy_small",e.p,1,9,.05f,.045f);
                heat+=.2f;break;
            case Fx.Killed:
                if(!Hears(u,e.p))break;
                if(e.id==-2&&doomHeard)Sound.Play("doom");
                else if(e.id==-1||e.id==-2)Sound.World(e.id==-1?"runner_death":"hunter_death",e.p,1,10,.5f);
                else Sound.World("unit_death",e.p,1,8,.06f);
                break;
            case Fx.Income:
                break;
            case Fx.DropSpawned:if(!red||d.Seen(e.p,red))Sound.World("pallet_drop",e.p,1,6,.1f,.15f);break;
            case Fx.PickedUp:if(Hears(u,e.p))Sound.World("pallet_pickup",e.p,1,7,.1f);break;
            case Fx.Purchased:if(red)Sound.Play("purchase",.9f);break;
            case Fx.Trade:
                if(e.red!=red)break;
                if(red)Sound.Play(e.id==-2?"purchase":"sell",.85f);
                else Sound.World(e.value>=0?"market_buy":"market_sell",e.p,1,6,.05f);
                break;
            case Fx.Raid:HearRaid(e);break;
            case Fx.Denied:if(e.red==red)Sound.Error();break;
            case Fx.Teleport:HearTeleport(e);break;
            case Fx.Ability:HearAbility(e);break;
            case Fx.Warning:HearWarning(e);break;
        }
    }
    void HearHit(Duel.Event e){
        var u=e.unit;
        if(u==null||!Hears(u,e.p))return;
        if(u==d.hunter){
            Sound.World("hit_hunter",e.p,red?.9f:.8f,4,.06f);heat+=.02f;return;
        }
        if(u==d.runner){Sound.World("runner_hurt",e.p,1,9,.2f,.04f);heat+=.4f;return;}
        heat+=.06f;
        if(u.kind<0){Sound.World("hit_light",e.p,1,6,.06f,.04f);return;}
        shieldHeard.TryGetValue(u,out float before);
        shieldHeard[u]=u.shield;
        bool warded=d.ward>0&&d.warded==u;
        if(before>0&&u.shield<=0)Sound.World("shield_break",e.p,1,9,.2f,.04f);
        else Sound.World(u.shield>0||warded?"hit_shield":"hit_metal",e.p,1,7,.05f,.04f);
    }
    void HearRaid(Duel.Event e){
        if(red)return;
        heat+=.15f;
        bool away=Vector2.Distance(e.p,cameraCenter)>13;
        if(Time.unscaledTime<nextAlarm)return;
        nextAlarm=Time.unscaledTime+(away?9:22);
        Sound.Play("alarm",away?1:.7f);
        Sound.Duck(.6f,1.2f);
    }
    void HearTeleport(Duel.Event e){
        bool mine=Mine(e.unit);
        string id=e.unit==d.hunter?"recall":e.unit!=null&&e.unit.kind<-1||e.id==133||e.id==136?"blink":"teleport";
        // Arrival is what matters to its owner; an enemy may see either end.
        if(e.unit==d.hunter&&!mine){
            if(sawHunter)Sound.World(id,e.p,1,8,.1f);
            else if(d.Visible(e.unit,red))Sound.World(id,e.to,1,8,.1f);
            return;
        }
        if(mine||d.Visible(e.unit,red))Sound.World(id,e.to,1,8,.05f);
        else if(d.Seen(e.p,red))Sound.World(id,e.p,1,8,.05f);
    }
    void HearAbility(Duel.Event e){
        if(e.red){
            string own=e.id switch{70=>"scan",204=>"scan",72=>"cloak_hunter",203=>"shadow",0=>"pad",_=>null};
            if(own==null)return;
            if(red){
                if(own=="scan"){Sound.World(own,e.to,1,8);if(!Sound.Audible(e.to))Sound.Play(own,.5f);}
                else Sound.World(own,e.p,1,8);
            }else if(own!="scan"&&sawHunter)Sound.World(own,e.p,1,8);   // a scan is never announced to its target
            return;
        }
        string id=e.id switch{128=>"prison",129=>"chrono",130=>"cloak",132=>"teleport_channel",134=>"field",135=>"psi_shield",
            151=>"sacrifice",_=>null};
        if(id==null)return;
        Vector2 at=e.id==132?e.p:e.to;
        bool heardBy=!red||e.other==d.hunter||(e.id==130?sawRunner:e.id==132?d.Visible(e.unit,true):d.Seen(at,true));
        if(heardBy)Sound.World(id,at,1,8);
        if(e.id==128)heat+=.3f;
    }
    void HearWarning(Duel.Event e){
        switch((Duel.Alert)e.id){
            case Duel.Alert.Released:Sound.Play("release");Sound.Duck(.25f,3.2f);break;
            case Duel.Alert.GoldOpen:Sound.Play("notice");break;
            case Duel.Alert.Surge:if(red)Sound.Play("alert",.8f);break;
            case Duel.Alert.Doom:Sound.Play("doom_charge");Sound.Duck(.1f,6);doomHeard=true;break;
            case Duel.Alert.CloakOn:if(!red)Sound.Play("ninja_on",.8f);break;
            case Duel.Alert.CloakOff:if(!red)Sound.Play("ninja_off",.8f);break;
            case Duel.Alert.ScoreTable:if(!red)Sound.Play("alert",.8f);break;
            case Duel.Alert.Stacks:if(!red)Sound.Play("notice",.6f);break;
            case Duel.Alert.SalvageAll:if(!red)Sound.Play("salvage_start");break;
            case Duel.Alert.SupplyBlocked:if(!red)Sound.Error();break;
        }
    }
    bool sawRunner,doomHeard;
    // Continuous sources. Buildings belong to the runner; the hunter only hears those in sight.
    void Emitters(){
        sawRunner=d.Visible(d.runner,red);
        if(d.stealth>0&&red)Sound.Hum("steal_loop",d.hunter.p,.8f);
        else if(d.cloak>0&&!red)Sound.Hum("steal_loop",d.runner.p,.7f,1.3f);
        if(d.fieldTime>0&&(!red||d.Seen(d.fieldAt,true)))Sound.Hum("field_loop",d.fieldAt,.9f);
        if(d.runner.action==6&&d.mending!=null&&d.Visible(d.mending,red))Sound.Hum("repair_loop",d.mending.p,.7f);
        foreach(var b in d.buildings.Values){
            if(!Sound.Audible(b.p))continue;
            string loop=b.build>0||b.upgrade>0?"build_loop":null;
            if(loop==null||red&&!d.Visible(b,true))continue;
            Sound.Hum(loop,b.p,.3f,b.boost>0?1.25f:1);
        }
        foreach(var u in d.forces)if(u.kind==-5&&Sound.Audible(u.p)&&(!red||d.Visible(u,true)))Sound.Hum("transport_loop",u.p,u.path.Count>0?.35f:0,1);
        if(red&&soundStealth&&d.stealth<=0)Sound.World("uncloak_hunter",d.hunter.p,.9f,7);
        soundStealth=d.stealth>0;
        if(!red&&soundHidden&&d.cloak<=0&&d.runner.hp>0)Sound.World("uncloak",d.runner.p,.9f,7);
        soundHidden=d.cloak>0;
    }
    // Countdown, heartbeat and the intensity of the score, from what this player knows.
    void Condition(){
        float dt=Mathf.Min(.1f,Time.unscaledDeltaTime);
        int left=Mathf.CeilToInt(Rules.HeadStart-d.time);
        if(!d.active&&left!=lastCount){
            if(left<=3&&left>0&&lastCount>0)Sound.Play("count_tick",.5f);
            lastCount=left;
        }
        float life=me.hp/MaxHealth(me);
        if(life<.3f&&me.hp>0&&d.active&&Time.unscaledTime>nextHeart&&!menuOpen){
            nextHeart=Time.unscaledTime+Mathf.Lerp(.68f,1.15f,life/.3f);
            Sound.Play("heart",Mathf.Lerp(1,.6f,life/.3f));
        }
        heat=Mathf.Clamp(heat*Mathf.Exp(-dt/9),0,1.6f);
        float want=0;
        if(d.active){
            Duel.Unit foe=red?d.runner:d.hunter;
            if(d.Visible(foe,red))want=Mathf.Clamp01(1.25f-Vector2.Distance(foe.p,me.p)/18);
            if(life<.45f)want=Mathf.Max(want,.6f);
        }
        threat=Mathf.MoveTowards(threat,want,dt*(want>threat?1.5f:.09f));
        // Time alone brings the score most of the way up over ten minutes; the enemy closing in does the rest.
        float age=d.active?Mathf.SmoothStep(0,1,(d.time-Rules.HeadStart)/600):left<=10?.25f:0;
        Sound.Dread(d.active?.7f*age+.6f*threat+.15f*Mathf.Clamp01(heat):age);
        int scene=Sound.Scene;
        float score=Mathf.Max(heat,.55f*threat);
        // Different thresholds up and down keep the layers from flickering.
        bool fight=scene>=3?score>.28f:score>.55f;
        bool tense=scene>=2?score>.10f:score>.22f;
        bool late=d.time>900;
        int next=!d.active?d.time<14?0:1:fight?late||life<.25f?4:3:tense||late?2:1;
        if(d.doom>0)next=6;
        if(next!=scene)Sound.SetScene(next);
    }
}
