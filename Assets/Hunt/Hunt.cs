using UnityEngine;
using UnityEngine.InputSystem;
using System.Collections.Generic;

// Match flow: start, network, simulation clock and end.
public partial class Hunt:MonoBehaviour {
    Duel d;
    Camera cam;
    Link link;
    static readonly string[] arenas={"Camping Trip","Temple Ruins","Close Quarters","Triplefield","Aetherfall","Sable Reach"};
    bool hostRed,offered,accepted;
    // Handshake: arena in bits 0-2, host side in bit 3, speed mode in bits 4-5. The guest echoes it to agree.
    // In a match 0 is one simulation step, positive numbers are orders and these two are notes.
    // Keep the six match-option bits clear when incrementing the version.
    const int Protocol=0x4e460800|(21<<6),Again=1<<30,Check=1<<29,CheckEvery=200;
    bool red,playing,follow,menuOpen;
    /// <summary>Every match is on the Sable Reach. The five small arenas stay for the tests.</summary>
    int arena=5;
    int mode,hover;
    string ip="127.0.0.1",notice="";
    float elapsed,zoom=FarView;
    /// <summary>The whole view is the default: this game is played on information.</summary>
    const float FarView=22;
    Vector2 focus;
    Duel.Unit me=>red?d.hunter:d.runner;
    static Vector3 Pos(Vector2 p)=>new(p.x,Duel.H(p)+Parapets.Lift(p),p.y);
    void Start(){
        // Synchronize presentation with the display in the desktop player.
        QualitySettings.vSyncCount=1;
        finish=Mathf.Clamp(PlayerPrefs.GetInt("Nightfall.Finish",0),0,styles.Length-1);
        large=PlayerPrefs.GetInt("Nightfall.Large",0)==1;
        Application.runInBackground=true;
        Application.targetFrameRate=Application.isEditor?90:-1;
        cam=Camera.main;
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=new Color(.009f,.015f,.035f);
        RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.48f,.55f,.7f);
        var sun=FindAnyObjectByType<Light>();
        if(sun){sun.transform.rotation=Quaternion.Euler(48,-35,0);sun.intensity=2;sun.color=new Color(.83f,.91f,1);}
        InitHud();
        World.Build();
        InitView();
        ResetField();
        BuildScreens();
    }
    void ResetField(){
        World.SetArena(arena+1);
        d=new Duel(arena,true);
        page=Page.Main;pingTime=-99;endAt=0;steps=0;desynced=false;guestClock=default;interrupted=false;link?.Greet();
        wantRematch=peerRematch=swapSides=false;
        focus=me.p;
        menuOpen=follow=hudHidden=false;mode=0;elapsed=0;
        ResetSelection();
        ResetFeed();
        ResetTrail();
        ResetView();
    }
    void Begin(bool hunter){
        if(!Application.isPlaying||!cam)return;
        CareerLeave();
        red=hunter;playing=true;notice="";zoom=FarView;
        ResetField();CareerBegin();
#if NIGHTFALL_PAIR_TESTS
        PrepareRamp();
#endif
        BuildScreens();StartIntro();
        if(link!=null)Dawn();
        // The clock's owner sets the speed before the first step, so both peers agree.
        if(link==null||!link.guest)Apply(149*65536+speed,false);
    }
    /// <summary>The page to open after leaving, the home page as a rule.</summary>
    Form returnTo=Form.Home;
    void Exit(string message="",Form page=Form.Home){
        if(message=="")CareerLeave();counted=true;
        returnTo=page;link?.Dispose();link=null;bot=null;playing=false;red=false;rival=null;greeted=0;
        incoming.Clear();bufferedSteps=0;peerGone=false;
        notice=message;offered=accepted=false;
        ResetField();
        BuildScreens();
        if(message!="")Sound.Error();
    }
    void OnDestroy(){
        link?.Dispose();beacon?.Dispose();
        CloseHud();
        if(fog)Destroy(fog);
    }
    void Connect(bool join){
        try{
            notice="";offered=accepted=peerGone=false;rival=null;greeted=0;link=new Link();
            if(!link.Connect(join?ip:null))Exit("Enter four numbers with dots, for example 192.168.0.12",Form.Join);
        }catch(System.Exception ex){Exit(Reason(ex),join?Form.Join:Form.Multi);}
    }
    string Reason(System.Exception ex)=>ex is not System.Net.Sockets.SocketException s?ex.Message:s.SocketErrorCode switch{
        System.Net.Sockets.SocketError.ConnectionRefused=>"No open match at "+ip+". Ask the host to open one first.",
        System.Net.Sockets.SocketError.TimedOut or System.Net.Sockets.SocketError.HostUnreachable or System.Net.Sockets.SocketError.NetworkUnreachable
            or System.Net.Sockets.SocketError.AddressNotAvailable=>"Nobody answers at "+ip+". Check the address and the host's firewall.",
        System.Net.Sockets.SocketError.AddressAlreadyInUse=>"A match is already open on this computer.",
        _=>s.Message};
    string waitNote="";
    /// <summary>How many words of the other player's card have arrived. The card always precedes the answer to the invitation.</summary>
    int greeted;
    void Introduce(){var me=Card.Of(Profile.Mine);for(int i=0;i<Card.Words;i++)link.Send(me.Word(i));}
    /// <summary>Takes in a word of the other player's card. False when the peer speaks another language.</summary>
    bool Meet(int word){
        var c=rival??default;
        if(greeted>=Card.Words||!c.Take(greeted,word))return false;
        rival=c;greeted++;return true;
    }
    Beacon beacon;bool beaconFailed;
    /// <summary>Answers while this computer waits for an opponent, asks while the Join page is open, and is silent otherwise.</summary>
    void TickBeacon(){
        bool waits=link!=null&&!link.guest&&!playing&&!offered,asks=link==null&&!playing&&form==Form.Join;
        if(beacon!=null&&(!waits&&!asks||beacon.Hosting!=waits)){beacon.Dispose();beacon=null;}
        if(!waits&&!asks){beaconFailed=false;return;}
        // Without it the match can still be joined by its address.
        if(beacon==null&&!beaconFailed)try{beacon=new Beacon(waits);}catch(System.Net.Sockets.SocketException ex){beaconFailed=true;Debug.LogWarning("Match list: "+ex.Message);}
        beacon?.Tick(waits?Terms:0);
    }
    /// <summary>The visitor went away again. The host keeps waiting with the same settings.</summary>
    void Reopen(string why){
        link.Dispose();waitNote=why;Connect(false);Sound.Close();
    }
    readonly Queue<int> orders=new();
    void Issue(int op,int c=0){orders.Enqueue(op*65536+c);}
    void Apply(int n,bool guest){
        if(link!=null&&!link.guest)link.Send(n+(guest?Duel.HunterBit:0));
        d.Order(guest,n>>16,n&65535);
    }
    int Terms=>Protocol|arena|(hostRed?8:0)|speed<<4;
    // The guest presents the host's ordered stream at simulation cadence.
    // Never advance a tick speculatively or move commands across a checkpoint.
    readonly Queue<int> incoming=new();
    int bufferedSteps;
    bool peerGone;
    GuestClock guestClock;

    // Pace only confirmed ticks. A late TCP segment can hold a whole run of
    // updates. Remember recent gaps in real seconds, independent of game speed.
    public struct GuestClock {
        float gap,reserve;
        bool started;

        public float Advance(float delta,float speed,int queued,float progress,bool received){
            float dt=Mathf.Min(delta,.25f);
            float tick=Duel.dt/speed;
            gap+=dt;
            reserve=Mathf.Max(0,reserve-dt*.02f);
            if(received){
                // Discount normal tick spacing and polling granularity. The
                // initial handshake and a slow render frame are not jitter.
                if(started&&gap>tick+dt+.015f)
                    reserve=Mathf.Max(reserve,Mathf.Min(.18f,gap-tick));
                gap=0;
                started=true;
            }

            float frame=dt*speed;
            float spare=queued-(progress+frame)/Duel.dt;
            float rate;
            if(reserve>tick){
                // Refill gently, then ease through the last few confirmed
                // positions if another batch is late. Never invent a position.
                float target=reserve/tick;
                rate=1f+Mathf.Clamp(spare-target,-3f,6f)*.025f;
                if(!received&&spare<1.5f)
                    rate*=Mathf.Max(.25f,1f-.34f*(1.5f-spare));
            }else{
                rate=1f+Mathf.Clamp(spare-2f,0f,6f)*.03f;
            }
            // A long backlog (e.g. a suspended window) still needs to drain.
            return frame*(rate+Mathf.Clamp01((spare-18f)/30f)*.82f);
        }
    }

    void BufferGuest(){
        int before=bufferedSteps;
        // Ticks that arrived before the host left are still played.
        try{
            while(!peerGone&&incoming.Count<256&&link.Read(out int message)){
                incoming.Enqueue(message);
                if(message==0)bufferedSteps++;
                if((message&Again)!=0)break;
            }
        }catch(PeerGone){peerGone=true;}
        elapsed+=guestClock.Advance(Time.unscaledDeltaTime,d.TimeScale,bufferedSteps,elapsed,bufferedSteps>before);
    }
    bool NextMessage(out int n){
        if(!link.guest)return link.Read(out n);
#if NIGHTFALL_PAIR_TESTS
        if(legacyPlayback){
            if(!link.Read(out n))return false;
            if(n==0)elapsed=0;
            return true;
        }
#endif
        if(!incoming.TryPeek(out n))return false;
        if(n==0){
            if(elapsed<Duel.dt)return false;
            elapsed-=Duel.dt;
            bufferedSteps--;
        }
        incoming.Dequeue();
        return true;
    }
    /// <summary>When the last frame ran, and when this computer last came back from a long freeze or sleep.</summary>
    float turned,away=-99;
    void Network(){
        float now=Time.realtimeSinceStartup;
        if(now-turned>15)away=now;
        turned=now;
        if(link==null||!link.Ready())return;
        if(!playing){
            if(!offered){
                if(link.guest){
                    if(!link.Read(out int offer)){if(link.Silence>20)throw new System.TimeoutException();return;}
                    if((offer&~63)!=Protocol||(offer&7)>=arenas.Length||(offer>>4&3)>2){Exit("The host runs a different version",Form.Join);return;}
                    arena=offer&7;hostRed=(offer&8)!=0;speed=offer>>4&3;ResetField();
                }else link.Send(Terms);
                Introduce();offered=true;link.Greet();
            }
            // Either side may take its time over the invitation, but not vanish.
            link.Pulse();
            if(link.Silence>20)throw new System.TimeoutException();
            if(link.guest){
                // The host may cancel while the invitation is displayed.
                // Only signs of life can arrive until we accept the offer.
                for(int k=0;k<64&&link.Read(out int early);k++)if(early!=Link.Life&&!Meet(early)){Exit("The host runs a different version",Form.Join);return;}
                if(!accepted||greeted<Card.Words)return;
                link.Send(Terms);
                Begin(!hostRed);
            }else{
                int reply;
                int heard=0;do if(heard++>64||!link.Read(out reply))return;while(reply==Link.Life||Meet(reply));
                if(reply!=Terms||greeted<Card.Words){Reopen("Someone with a different version tried to join");return;}
                Begin(hostRed);
            }
        }
#if NIGHTFALL_PAIR_TESTS
        if(link.guest&&legacyPlayback)elapsed=Mathf.Min(Duel.dt,elapsed+Time.unscaledDeltaTime*d.TimeScale);
        else
#endif
        if(link.guest)BufferGuest();
        for(int i=0;i<100&&link!=null&&NextMessage(out int n);i++){
            if((n&Again)!=0){
                if((n&8)!=0)throw new System.TimeoutException();
                if((n&1)!=0){peerRematch=true;swapSides|=(n&4)!=0;}
                if(link.guest){if((n&2)!=0&&wantRematch){if((n&4)!=0)hostRed=!hostRed;Begin(!hostRed);return;}}
                else if(wantRematch&&peerRematch){StartAgain();return;}
            }else if((n&Check)!=0){
                // Host sends a checkpoint. A single mismatch response warns both players.
                // The host may be several ticks ahead, so never compare the reply to its current state.
                if(!desynced&&(!link.guest||(n&~Check)!=Digest())){
                    desynced=true;
                    if(link.guest)link.Send(Check);
                    Banner("The two games drifted apart","Finish or leave this match, then start a new one",fire,8);
                }
            }else if(!link.guest){
                if(n>=65536&&n<Duel.HunterBit&&d.winner==0)Apply(n,!hostRed);
            }else if(n==0)Simulate();
            else if(n>=65536)d.Order((n&Duel.HunterBit)!=0,(n>>16)&1023,n&65535);
        }
        if(peerGone&&incoming.Count==0)throw new PeerGone();
        WatchPeer();
    }
    bool interrupted;
    /// <summary>Says when the other side falls silent, and ends the match when it does not come back.</summary>
    void WatchPeer(){
        if(link==null||!playing)return;
        // The host's ticks are its sign of life. After the result both sides need one.
        if(link.guest||d.winner!=0)link.Pulse();
        float quiet=link.Silence;
        if(quiet>20)throw new System.TimeoutException();
        if(d.winner!=0){interrupted=false;return;}
        if(quiet<3){
            if(interrupted){interrupted=false;Banner("Connection restored","The match goes on",mint,2);}
            return;
        }
        if(interrupted)return;
        interrupted=true;Banner("Connection interrupted","Waiting for the other player",fire,6);
    }
    void StartAgain(){
        link.Send(Again|2|(swapSides?4:0));
        if(swapSides)hostRed=!hostRed;
        Begin(hostRed);
    }
    int steps;bool desynced;
    /// <summary>Fingerprint of the match state, compared between the two peers.</summary>
    int Digest(){
        unchecked{
            int h=17;
            void Mix(int v)=>h=(h^v)*16777619;
            void Add(float v)=>Mix(System.BitConverter.SingleToInt32Bits(v));
            void Wide(long v){Mix((int)v);Mix((int)(v>>32));}
            void Money(double v)=>Wide(System.BitConverter.DoubleToInt64Bits(v));
            void Unit(Duel.Unit u){
                Mix(u.id);Mix(u.kind);Mix(u.level);Mix(u.plan);Mix(u.granted);
                Add(u.p.x);Add(u.p.y);Add(u.hp);Add(u.shield);Add(u.reload);Add(u.skill);
                Add(u.upgrade);Add(u.build);Add(u.train);Add(u.boost);Add(u.screenUntil);Add(u.crowd);
                Mix(u.action);Mix(u.goal);Mix(u.target);Mix(u.foe?.id??0);
                Mix(u.held?1:0);Mix(u.leap?1:0);Mix(u.carrier?.id??0);
                Mix(u.rally);Mix(u.stops.Count);foreach(int stop in u.stops)Mix(stop);Mix(u.path.Count);foreach(int cell in u.path)Mix(cell);
                Mix(u.pending.Count);foreach(var order in u.pending){Mix(order.op);Mix(order.cell);}
                Mix(u.queue.Count);foreach(int op in u.queue)Mix(op);
            }
            Mix(steps);Mix(d.winner);Mix(d.fallen);Add(d.TimeScale);
            Money(d.rules.minerals);Money(d.ore);Money(d.rules.credits);Wide(d.rules.gas);
            foreach(int item in d.rules.bag)Mix(item);
            Mix(d.primary);Mix(d.secondary);Mix(d.charges);Add(d.primaryCD);Add(d.secondaryCD);
            Add(d.scanTime);Add(d.scanCD);Add(d.scan2Time);Add(d.scan2CD);
            Add(d.cloak);Add(d.prison);Add(d.stealth);Add(d.channel);Add(d.ward);Add(d.dash);Mix(d.shadows);Mix(d.Bidden?1:0);Mix(d.ride?.id??0);
            Mix(d.BuyRate);Mix(d.SellRate);Add(d.marketCD);Add(d.salvage);Add(d.doom);
            Add(d.immune);Add(d.returnCD);Add(d.stealthCD);Add(d.shadowCD);Add(d.shadowWait);Add(d.fieldTime);
            Mix((d.steady?1:0)|(d.ninja?2:0)|(d.ninjaOn?4:0)|(d.sacrificed?8:0)|(d.autoPrison?16:0)|(d.autoBoost?32:0)|(d.autoRepair?64:0));
            Unit(d.runner);Unit(d.hunter);
            Mix(d.buildings.Count);foreach(var pair in d.buildings){Mix(pair.Key);Unit(pair.Value);}
            Mix(d.workers.Count);foreach(var w in d.workers){Unit(w);Add(d.Dug(w));}
            Mix(d.forces.Count);foreach(var u in d.forces)Unit(u);
            foreach(var tech in d.tech)Mix(tech?1:0);
            foreach(var drop in d.drops){Add(drop.p.x);Add(drop.p.y);Add(drop.until);Mix(drop.value);}
            return h&(Check-1);
        }
    }
    void Simulate(){
        if(bot!=null&&link==null&&!DebugHold&&++botTick%6==0)bot.Think(d,!red);
        Snapshot();DebugStep();d.Step();steps++;
#if NIGHTFALL_PAIR_TESTS
        Audit();
#endif
    }
    // Offline match against the computer, which plays the other side.
    Bot bot;int botTick;
    void Practice(bool hunter){
        Begin(hunter);bot=new Bot();typeof(Bot).GetField("level")?.SetValue(bot,level);botTick=0;
        if(hunter)SkipHeadStart();
        beganAt=d.time;
    }
    /// <summary>The computer uses its head start before the first picture, so the hunter plays at once and still has to search.</summary>
    void SkipHeadStart(){
        while(!d.active&&d.winner==0&&d.time<Rules.HeadStart-Duel.dt*3){if(++botTick%6==0)bot.Think(d,false);d.Step();steps++;}
        elapsed=0;focus=me.p;ResetFeed();ResetTrail();ResetView();Snapshot();
    }
    Vector2 RenderPoint(Duel.Unit u)=>Smooth(u);
    void Escape(){
        if(!playing)TitleEscape();
        else if(d.winner!=0){if(endBox!=null)Exit();}
        else if(menuOpen)TogglePause();
        else if(mode!=0){mode=0;dirty=true;Sound.Close();}
        else if(page!=Page.Main)Back();
        else TogglePause();
    }
    void Update(){
        if(d==null)return;
        var k=Keyboard.current;
        if(k!=null){
            if(k.escapeKey.wasPressedThisFrame)Escape();
            else if(playing&&Keys.Down("pause"))TogglePause();
            if(playing&&Keys.Down("hide"))hudHidden=!hudHidden;
        }
        DebugUpdate(k);
        try{
            Network();TickBeacon();
            if(link!=null&&link.guest&&bufferedSteps==0)elapsed=Mathf.Min(elapsed,Duel.dt);
            if(playing&&d.winner==0){
                if(!menuOpen)Steer();
                while(orders.TryDequeue(out int n)){
                    if(link!=null&&link.guest)link.Send(n);
                    else Apply(n,red);
                }
                if((link==null||!link.guest)&&!(menuOpen&&link==null)){
                    elapsed+=Mathf.Min(Time.unscaledDeltaTime,.25f)*d.TimeScale*DebugRate;
                    while(elapsed>=Duel.dt){
                        if(d.winner!=0)break;
                        elapsed-=Duel.dt;Simulate();
                        if(link==null)continue;
                        link.Send(0);
                        if(steps%CheckEvery==0)link.Send(Check|Digest());
                    }
                }
            }else if(playing)orders.Clear();
        }catch(PeerGone){Lost(playing?"Your opponent left":link!=null&&link.guest?"The host closed the match":"Your opponent did not accept",true);}
        catch(System.TimeoutException){Lost(playing?"The connection was lost. The match has no result.":"The other computer stopped answering");}
        catch(System.Net.Sockets.SocketException ex){Lost(Reason(ex));}
        CareerTick();
    }
    /// <summary>Player input. A fault in here must not cost a running match its connection.</summary>
    void Steer(){
        DebugSee(true);AsVehicle();
        try{Controls();}
        catch(System.Exception ex)when(link!=null){Debug.LogException(ex);}
        AsVehicle();DebugSee(false);
    }
    /// <summary>Who leaves a running match loses it. Losing the peer after the result keeps the result on screen.</summary>
    void Lost(string why,bool left=false){
        if(!playing){
            if(link==null||link.guest)Exit(why,Form.Join);
            else if(offered)Reopen(why);
            else Exit(why,Form.Multi);
            return;
        }
        // After a long freeze the other side did not leave, it gave up waiting. A cut line was silent before it broke.
        if(left&&d.winner==0&&(Time.realtimeSinceStartup-away<30||link!=null&&link.Silence>3)){left=false;why="The connection was lost. The match has no result.";}
        if(d.winner==0){
            // The other side may only be slow. It hears that there is no result, so it does not count itself the winner.
            if(!left){link?.Send(Again|8);Exit(why);return;}
            d.Order(!red,8,0);orders.Clear();
            Banner("Your opponent left","The match is yours",mint,4);
        }
        link?.Dispose();link=null;incoming.Clear();bufferedSteps=0;peerGone=false;
        if(endBox!=null)Left();
    }
    /// <summary>A match against the computer waits while you are in another window. An online match cannot.</summary>
    void OnApplicationFocus(bool focused){
#if !NIGHTFALL_PAIR_TESTS && !UNITY_EDITOR
        AwayPause(focused);
#endif
    }
    void AwayPause(bool focused){if(!focused&&playing&&bot!=null&&link==null&&d.winner==0&&!menuOpen)TogglePause();}
    void LateUpdate(){
        if(d==null)return;
        HoldPointer();
        DebugSee(true);
        Display();FitShadows();
        SoundTick();
        Interface();
        DebugSee(false);
        // A click lands one frame before the drawing, so this check is made with the final layout.
        checkedFrame=-1;
    }
}
