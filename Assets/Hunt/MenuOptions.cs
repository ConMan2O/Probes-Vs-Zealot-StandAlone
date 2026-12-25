using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;

// Settings: loading, applying, the five option tabs and the hotkey editor.
public partial class Hunt {
    int quality=2,limit;
    bool vsync=true;
    /// <summary>The Blink key jumps to the pointer at once instead of asking for a place.</summary>
    static bool quickBlink;
    static float fullShadow=-1;
    static readonly int[] limits={-1,60,90,120,144,165,240};
    void LoadSettings(){
        uiScale=PlayerPrefs.GetFloat("Nightfall.UiScale",1);panSpeed=PlayerPrefs.GetFloat("Nightfall.Pan",1);
        guide=PlayerPrefs.GetInt("Nightfall.Guide",1)==1;edgePan=PlayerPrefs.GetInt("Nightfall.Edge",1)==1;rideCam=PlayerPrefs.GetInt("Nightfall.RideCam",1)==1;alwaysBars=PlayerPrefs.GetInt("Nightfall.Bars",0)==1;
        quickBlink=PlayerPrefs.GetInt("Nightfall.QuickBlink",0)==1;
        quality=PlayerPrefs.GetInt("Nightfall.Quality",2);level=PlayerPrefs.GetInt("Nightfall.Level",1);
        vsync=PlayerPrefs.GetInt("Nightfall.Vsync",1)==1;limit=Mathf.Clamp(PlayerPrefs.GetInt("Nightfall.Limit",0),0,limits.Length-1);
        speed=PlayerPrefs.GetInt("Nightfall.Speed",0);pickHunter=PlayerPrefs.GetInt("Nightfall.Side",0)==1;
        arena=Mathf.Clamp(PlayerPrefs.GetInt("Nightfall.Arena",0),0,arenas.Length-1);ip=PlayerPrefs.GetString("Nightfall.Address","127.0.0.1");
        ApplyQuality();ApplyPacing();
    }
    void ApplyQuality(){
        // The pipeline asset is shared project data in the editor, so only the player changes it.
        if(Application.isEditor||UniversalRenderPipeline.asset is not {} pipe)return;
        if(fullShadow<0)fullShadow=pipe.shadowDistance;
        pipe.renderScale=quality==0?.7f:quality==1?.85f:1;
        pipe.msaaSampleCount=quality==0?1:quality==1?2:4;
        pipe.mainLightShadowmapResolution=quality==0?2048:4096;
        shadowLayers=0;FitShadows();
        QualitySettings.meshLodThreshold=quality==0?8:quality==1?5:3;
        QualitySettings.globalTextureMipmapLimit=quality==0?1:0;
        foreach(var part in pipe.rendererDataList[0].rendererFeatures)if(part is ScreenSpaceAmbientOcclusion)part.SetActive(quality>0);
    }
    static readonly float[] shadowEnds={23.4f,35.9f,53};
    int shadowLayers;
    /// <summary>From high up the nearest shadow layers would cover only empty air, so they are left out. The others keep their place and sharpness.</summary>
    void FitShadows(){
        if(Application.isEditor||fullShadow<0)return;
        int skip=0;
        if(playing&&distance>8){
            // Depth at which the lowest row of the picture meets the tops of the tallest things.
            var down=cam.transform.rotation*new Vector3(0,-Mathf.Tan(cam.fieldOfView*.5f*Mathf.Deg2Rad),1);
            float near=down.y<-.1f?(cam.transform.position.y-14)/-down.y:0;
            // A little slack in one direction, so that a camera at the border does not flip back and forth.
            while(skip<2&&near+(4-skip>=shadowLayers?0:1.5f)>shadowEnds[skip])skip++;
        }
        int layers=Mathf.Min(4-skip,quality==0?1:quality==1?2:4);
        if(layers==shadowLayers)return;
        shadowLayers=layers;var pipe=UniversalRenderPipeline.asset;pipe.shadowCascadeCount=layers;
        float a=shadowEnds[0]/78,b=shadowEnds[1]/78,c=shadowEnds[2]/78;
        if(layers==4)pipe.cascade4Split=new Vector3(a,b,c);else if(layers==3)pipe.cascade3Split=new Vector2(b,c);else pipe.cascade2Split=c;
    }
    void ApplyPacing(){
        QualitySettings.vSyncCount=vsync?1:0;
        if(!Application.isEditor)Application.targetFrameRate=vsync?-1:limits[limit];
    }
    /// <summary>Casts Blink at the pointer when the option is on. False leaves the normal way: arm, then click.</summary>
    bool QuickCast(int op){
        bool blink=op==173||op==71&&!red&&d.secondary is 5 or 8;
        var m=Mouse.current;
        // A click on the command tile has no place on the map, so it still asks for one.
        if(!quickBlink||!blink||m==null||!OverWorld(m.position.ReadValue()))return false;
        mode=op;var to=Trimmed(new Vector3(hoverAt.x,0,hoverAt.y));GroundOrder(Route.Cell(new Vector2(to.x,to.z)));mode=0;dirty=true;return true;
    }

    // ---- picture size, with a way back
    static readonly FullScreenMode[] modes={FullScreenMode.Windowed,FullScreenMode.FullScreenWindow,FullScreenMode.ExclusiveFullScreen};
    static readonly string[] modeNames={"Window","Borderless","Full screen"};
    static int ModeNow=>Screen.fullScreenMode==FullScreenMode.Windowed?0:Screen.fullScreenMode==FullScreenMode.ExclusiveFullScreen?2:1;
    static List<Vector2Int> Sizes(){
        var all=new List<Vector2Int>();
        foreach(var r in Screen.resolutions){var v=new Vector2Int(r.width,r.height);if(r.width>=1024&&!all.Contains(v))all.Add(v);}
        var now=new Vector2Int(Screen.width,Screen.height);if(!all.Contains(now))all.Add(now);
        all.Sort((a,b)=>a.x!=b.x?a.x-b.x:a.y-b.y);return all;
    }
    VisualElement askBox;Txt askText;float askUntil;(int w,int h,FullScreenMode mode) askBack;
    void Picture(int w,int h,FullScreenMode mode){
        if(askBox==null)askBack=(Screen.width,Screen.height,Screen.fullScreenMode);
        Screen.SetResolution(w,h,mode);
        askUntil=Time.unscaledTime+12;
        if(askBox!=null)return;
        askBox=new Pick(Ink.gold){body=.96f,line=.8f}.Pin(root,float.NaN,28,float.NaN,float.NaN,620,76);askBox.style.left=Length.Percent(50);askBox.style.marginLeft=-310;askBox.Enter(0,0,-20);
        askText=Ink.Say(askBox,"",24,0,300,17,Color.white,TextAnchor.MiddleLeft,76);
        new Btn("Keep",()=>EndAsk(true),true,null,16).At(askBox,330,14,130,48);new Btn("Go back",()=>EndAsk(false),false,null,16).At(askBox,470,14,130,48);
    }
    void EndAsk(bool keep){
        if(askBox==null)return;
        askBox.Leave(0,-20);askBox=null;
        if(!keep)Screen.SetResolution(askBack.w,askBack.h,askBack.mode);
        foreach(var r in refresh)r();
    }
    void TickPictureAsk(){
        if(askBox==null)return;
        int left=Mathf.CeilToInt(askUntil-Time.unscaledTime);
        if(left<=0)EndAsk(false);else askText.Set("Keep this picture?   "+left);
    }

    // ---- the page
    static readonly string[] optionTabs={"Gameplay","Controls","Video","Audio","Interface"};
    static int optionTab;
    /// <summary>Bring the open rows up to date after a reset.</summary>
    readonly List<Action> refresh=new();
    void Options(Action back){
        const float w=1120;
        var box=Sheet("Settings","Options",w,800);
        var host=new VisualElement().Ghost().At(box,0,158,w,566);VisualElement body=null;int shown=0;
        Btn reset=null;
        void Open(int n){
            int way=n>=shown?1:-1;shown=optionTab=n;StopListening();refresh.Clear();capRows.Clear();
            body?.Leave(-22*way);body=new VisualElement().Ghost().Fill(host);
            wave=.03f;turn=way;
            if(n==1)Controls(body,w);else Rows(body,w,n);
            turn=1;
        }
        var tabs=Rise(new Tabs(optionTabs,200,Open).At(box,0,96,w,44));tabs.Open(optionTab);
        BackButton(box,back);
        reset=Rise(new Btn("Reset this tab",()=>{ResetTab(shown);foreach(var r in refresh)r();},false,"Panels/m_undo").Pin(box,float.NaN,float.NaN,0,0,250,54));
        RegisterTabs(box,tabs,w);
        int start=optionTab;shown=start;Open(start);
    }
    void Rows(VisualElement to,float w,int tab){
        const float wide=740,high=54;float y=0;
        // The explanation of the row under the pointer stands beside the list.
        var side=new VisualElement().Ghost().At(to,wide+44,0,w-wide-44,300);
        new Grad(true,(0,Ink.teal.Fade(.7f)),(1,Ink.teal.Fade(0))).At(side,0,4,1.5f,200);
        var aboutHead=Ink.Say(side,"",22,0,w-wide-70,19,Color.white,TextAnchor.MiddleLeft,30);aboutHead.style.unityFontDefinition=Kit.Head;
        var about=Ink.Tell(side,"",22,36,w-wide-74,240,17,Ink.text);
        void Row(string name,string text,VisualElement control,Action sync){
            if(y==0){aboutHead.Set(name,Ink.gold);about.Set(text);}
            var row=Rise(new VisualElement().At(to,0,y,wide,high-4),.02f);y+=high;
            var glow=new Grad(false,(0,Ink.teal.Fade(0)),(.6f,Ink.teal.Fade(0)),(1,Ink.teal.Fade(0))).Fill(row);
            var bed=new VisualElement().Ghost().Pin(row,0,float.NaN,0,0,float.NaN,1);bed.style.backgroundColor=new Color(.5f,.7f,.8f,.12f);
            var label=Ink.Say(row,name,14,0,300,18,Ink.text,TextAnchor.MiddleLeft,high-4);
            control.At(row,330,6,wide-336,high-16);
            float heat=0;
            void Point(bool on){
                float from=heat,to2=on?1:0;Motion.Play(row,1,.15f,p=>{heat=Mathf.Lerp(from,to2,p);glow.Set(0,Ink.teal.Fade(.16f*heat)).Set(1,Ink.teal.Fade(.05f*heat));label.Tone(Color.Lerp(Ink.text,Color.white,heat));label.style.translate=new Translate(6*heat,0);});
                if(on){aboutHead.Set(name);about.Set(text);about.Tone(Ink.text);}
            }
            row.RegisterCallback<PointerEnterEvent>(_=>Point(true));row.RegisterCallback<PointerLeaveEvent>(_=>Point(false));
            if(sync!=null)refresh.Add(sync);
        }
        void Switch(string name,string text,Func<bool> get,Action<bool> set){var f=new Flip(get,set);Row(name,text,f,()=>f.Sync());}
        void Choice(string name,string text,string[] all,Func<int> get,Action<int> set){var s=new Segs(all,get,set,Ink.teal);Row(name,text,s,()=>s.Sync());}
        void Level(string name,string text,Func<float> get,Action<float> set,Func<float,string> format=null){var r=new Rail(get(),set,format);Row(name,text,r,()=>r.Put(get()));}
        void Save(string key,int v)=>PlayerPrefs.SetInt("Nightfall."+key,v);
        switch(tab){
            case 0:
                Switch("Quick cast Blink","The Blink key jumps towards the pointer at once. Off: the key shows the range and a click chooses the place.",()=>quickBlink,v=>{quickBlink=v;Save("QuickBlink",v?1:0);});
                Switch("Guidance","Short steps at the top of the screen that lead through a match.",()=>guide,v=>{guide=v;coachShut=false;Save("Guide",v?1:0);});
                Switch("Camera rides along","The camera follows the vehicle while the "+ProbeName+" is aboard. Moving the camera lets go.",()=>rideCam,v=>{rideCam=v;if(!v&&chasing){chasing=false;SetLock(false);}Save("RideCam",v?1:0);});
                Switch("Edge scrolling","The camera moves when the pointer touches the edge of the screen.",()=>edgePan,v=>{edgePan=v;Save("Edge",v?1:0);});
                Level("Camera speed","How fast arrow keys and the screen edge move the camera.",()=>(panSpeed-.4f)/1.6f,v=>{panSpeed=.4f+v*1.6f;PlayerPrefs.SetFloat("Nightfall.Pan",panSpeed);},v=>Mathf.RoundToInt(40+v*160)+"%");
                Level("Camera shake","How strongly explosions and heavy hits move the picture.",()=>ShakeSetting,v=>ShakeSetting=v);break;
            case 2:
                Choice("Window mode","Borderless switches quickly to other programs. Full screen can lower the delay.",modeNames,()=>ModeNow,i=>{
                    var big=UnityEngine.Display.main;
                    if(i==0)Picture(Mathf.Min(1600,big.systemWidth),Mathf.Min(900,big.systemHeight),modes[0]);else Picture(big.systemWidth,big.systemHeight,modes[i]);});
                var sizes=Sizes();
                var size=new Stepper(()=>(Screen.width+" x "+Screen.height,Color.white),step=>{
                    var now=new Vector2Int(Screen.width,Screen.height);int at=0;for(int i=0;i<sizes.Count;i++)if(sizes[i].x<now.x||sizes[i].x==now.x&&sizes[i].y<=now.y)at=i;
                    var next=sizes[(at+step+sizes.Count)%sizes.Count];Picture(next.x,next.y,Screen.fullScreenMode);});
                Row("Resolution","Size of the picture. A new size returns to the old one unless you keep it.",size,()=>size.Sync(0));
                // The new size arrives a frame or two after it was asked for.
                size.schedule.Execute(()=>size.Sync(0)).Every(250);
                Switch("Vertical sync","Shows only whole pictures, in step with the display. Off can lower the delay but may tear.",()=>vsync,v=>{vsync=v;Save("Vsync",v?1:0);ApplyPacing();foreach(var r in refresh)r();});
                var cap=new Stepper(()=>vsync?("Set by vertical sync",Ink.dim):(limits[limit]<0?"Unlimited":limits[limit]+" per second",Color.white),step=>{limit=(limit+step+limits.Length)%limits.Length;Save("Limit",limit);ApplyPacing();});
                Row("Frame limit","Most pictures per second. A limit keeps the computer cooler. Needs vertical sync off.",cap,()=>cap.Sync(0));
                Choice("Graphics","Low and Medium draw fewer pixels, simpler shadows and lighter models for more speed.",new[]{"Low","Medium","High"},()=>quality,i=>{quality=i;Save("Quality",i);ApplyQuality();});break;
            case 3:
                Level("Master volume","Everything you hear.",()=>Sound.Master,v=>Sound.Master=v);
                Level("Music","The score.",()=>Sound.Music,v=>Sound.Music=v);
                Level("Effects","Weapons, movement and structures.",()=>Sound.Effects,v=>Sound.Effects=v);
                Level("Interface sounds","Buttons, alerts and answers to orders.",()=>Sound.Interface,v=>Sound.Interface=v);
                Switch("Sound","Turns all sound off without losing the levels.",()=>!Sound.Muted,v=>Sound.Muted=!v);break;
            case 4:
                float[] factors={.8f,.9f,1,1.1f};
                Choice("Interface size","Size of all panels and text.",new[]{"80%","90%","100%","110%"},()=>Mathf.Clamp(Mathf.RoundToInt((uiScale-.8f)*10),0,3),i=>{uiScale=factors[i];PlayerPrefs.SetFloat("Nightfall.UiScale",uiScale);});
                Choice("Life bars","When needed: bars appear on damage and selection. "+Keys.Name("bars")+" always shows all of them.",new[]{"When needed","Always"},()=>alwaysBars?1:0,i=>{alwaysBars=i==1;Save("Bars",i);});
                Choice("Your unit's size","Large makes your own unit easier to find. It changes nothing in the rules.",new[]{"Normal","Large"},()=>large?1:0,i=>{large=i==1;Save("Large",i);ApplyFinish();});
                var look=new Stepper(()=>{ColorUtility.TryParseHtmlString("#"+colors[finish],out var c);return (styles[finish],Color.Lerp(c,Color.white,.3f));},step=>{finish=(finish+step+styles.Length)%styles.Length;Save("Finish",finish);ApplyFinish();});
                Row("Your unit's finish","Colour and material of your own unit.",look,()=>look.Sync(0));break;
        }
    }
    void ResetTab(int tab){
        void Clear(params string[] keys){foreach(var k in keys)PlayerPrefs.DeleteKey("Nightfall."+k);}
        switch(tab){
            case 0:Clear("QuickBlink","Guide","RideCam","Edge","Pan");ShakeSetting=.7f;quickBlink=false;guide=rideCam=edgePan=true;coachShut=false;panSpeed=1;break;
            case 1:Keys.Preset(0);KeysChanged(null,"All keys are back to the default");break;
            case 2:Clear("Vsync","Limit","Quality");vsync=true;limit=0;quality=2;ApplyQuality();ApplyPacing();break;
            case 3:Sound.Master=1;Sound.Music=.6f;Sound.Effects=.85f;Sound.Interface=.75f;Sound.Muted=false;break;
            case 4:Clear("UiScale","Bars","Large","Finish");uiScale=1;alwaysBars=large=false;finish=0;ApplyFinish();break;
        }
    }

    // ---- hotkeys
    Keys.Act listening;float listenFrom;
    Txt keyNote;
    /// <summary>Every key shown on the open page and how to repaint it.</summary>
    readonly List<(Keys.Act act,Action<Color?> paint)> capRows=new();
    static readonly string[][] cardFaces={
        new[]{"learn_control","learn_mobility","repair","autorepair","","move","stop","hold","patrol","board","build","advanced","","salvage",""},
        new[]{"scan","recall","stealth","shadow","scan2","attack","stop","hold","patrol","move","","","","","shop"}};
    void Controls(VisualElement to,float w){
        const float tile=82,gap=7;float cardWide=5*tile+4*gap;
        // The command card, drawn the way it stands in the corner during a match.
        Head(to,"Command card",0,0);
        int face=playing&&red?1:0;var icons=new VisualElement[15];
        void Dress(){for(int i=0;i<15;i++){string icon=cardFaces[face][i];icons[i].style.backgroundImage=icon==""?null:Kit.Tex("Icons/"+icon);}}
        Rise(new Segs(new[]{ProbeName,HunterName},()=>face,i=>{face=i;Dress();},Ink.teal,14).At(to,cardWide-196,-8,196,32));
        for(int i=0;i<15;i++){
            var act=Keys.Get(Keys.Card[i]);
            var slot=new Pick(Ink.teal,()=>Listen(act)){body=.8f,line=.35f}.At(to,i%5*(tile+gap),34+i/5*(tile+gap),tile,tile);
            icons[i]=new VisualElement().Ghost().Pin(slot,17,5,17,29);icons[i].style.opacity=.85f;slot.Insert(2,icons[i]);
            var cap=new Cap("",14).Pin(slot,float.NaN,float.NaN,float.NaN,4,40,32);cap.style.left=(tile-40)/2;
            void Paint(Color? tone){
                bool wait=listening==act;string name=Keys.Name(act.id);
                cap.Set(wait?"?":name==""?"none":name,wait?Ink.gold:name==""?Ink.red:tone??(act.Changed?Ink.gold:Ink.white));cap.style.width=Mathf.Max(40,18+name.Length*8.5f);cap.style.left=(tile-Mathf.Max(40,18+name.Length*8.5f))/2;
                cap.Glow(wait?Ink.gold.Fade(.6f):tone.HasValue?tone.Value.Fade(.5f):Color.clear);slot.On(wait);
            }
            Paint(null);capRows.Add((act,Paint));Rise(slot,.008f);
        }
        Dress();
        Head(to,"Layout",0,320);
        Txt about=null;string Note(){int m=Keys.Match();return m<0?"Your own layout. Pick one of the two to start over.":Keys.PresetNotes[m];}
        var presets=new Segs(Keys.Presets,()=>Keys.Match(),i=>{Keys.Preset(i);KeysChanged(null,Keys.Presets[i]+" is active");},Ink.teal,15);
        Rise(presets.At(to,0,346,cardWide,44));
        about=Rise(Ink.Tell(to,Note(),0,400,cardWide,44,15,Ink.dim));
        refresh.Add(()=>{presets.Sync();about.Set(Note());});
        Rise(Ink.Tell(to,"Click a key, then press the new one. Esc cancels. Gold keys differ from the default. Digits select groups and Esc always goes back.",0,452,cardWide,64,15,Ink.dim));
        keyNote=Ink.Say(to,"",0,528,w,17,Ink.gold,TextAnchor.MiddleLeft,30);

        // Everything else, in four lists.
        float left=cardWide+64,wide=w-left;
        string[] groups={"Units","Camera","Interface","Shop"};
        var list=new VisualElement().Ghost().At(to,left,50,wide,476);VisualElement rows=null;int fixedRows=capRows.Count,was=0;
        void Open(int n){
            StopListening();capRows.RemoveRange(fixedRows,capRows.Count-fixedRows);
            int way=n>=was?1:-1;was=n;keyTab=n;rows?.Leave(-18*way);rows=new VisualElement().Ghost().Fill(list);float y=0,wait=.03f;
            foreach(var act in Keys.All){
                if(act.group!=groups[n]||!DebugAllowed&&act.id is "debug" or "teleport")continue;
                var line=new VisualElement().At(rows,0,y,wide,38);y+=39.5f;line.Enter(wait,20*way);wait+=.012f;
                var glow=new Grad(false,(0,Ink.teal.Fade(0)),(1,Ink.teal.Fade(0))).Fill(line);
                var bed=new VisualElement().Ghost().Pin(line,0,float.NaN,0,0,float.NaN,1);bed.style.backgroundColor=new Color(.5f,.7f,.8f,.12f);
                Ink.Say(line,act.name,12,0,320,17,Ink.text,TextAnchor.MiddleLeft,38);
                var undo=new Pick(Ink.gold,()=>{var moved=Keys.Reset(act.id);KeysChanged(moved,act.name+" is back to "+Keys.Name(act.id));}){body=0,line=0}.Pin(line,float.NaN,3,170,3,34);
                new VisualElement().Ghost().Image("Panels/m_undo",Ink.gold).Pin(undo,7,6,7,6);
                var hit=new VisualElement().Pin(line,float.NaN,0,0,0,166);var cap=new Cap("",15).Pin(hit,float.NaN,1,4,1);
                hit.RegisterCallback<PointerEnterEvent>(_=>HudCue.Hover());
                line.RegisterCallback<PointerEnterEvent>(_=>{glow.Set(0,Ink.teal.Fade(.05f));glow.Set(1,Ink.teal.Fade(.16f));});
                line.RegisterCallback<PointerLeaveEvent>(_=>{glow.Set(0,Ink.teal.Fade(0));glow.Set(1,Ink.teal.Fade(0));});
                hit.RegisterCallback<PointerUpEvent>(e=>{if(e.button==0){HudCue.Click();Listen(act);e.StopPropagation();}});
                void Paint(Color? tone){
                    bool waiting=listening==act;string name=waiting?"Press a key":Keys.Name(act.id);if(name=="")name="none";
                    cap.Set(name,waiting?Ink.gold:Keys.Name(act.id)==""?Ink.red:tone??(act.Changed?Ink.gold:Ink.white));cap.style.width=Mathf.Max(52,24+name.Length*9.4f);
                    cap.Glow(waiting?Ink.gold.Fade(.6f):tone.HasValue?tone.Value.Fade(.5f):Color.clear);undo.Show(act.Changed);
                }
                Paint(null);capRows.Add((act,Paint));
            }
        }
        var tabs=Rise(new Tabs(groups,wide/4,Open,15).At(to,left,-6,wide,42));tabs.Open(keyTab);was=keyTab;Open(keyTab);
    }
    static int keyTab;
    void Listen(Keys.Act act){
        if(listening==act)return;
        listening=act;Keys.Quiet=true;listenFrom=Time.unscaledTime;Sound.Mode();
        keyNote.Set(act.name+": press a key"+(act.hold||act.where!=Keys.Where.Match?"":", alone or with Ctrl, Shift or Alt")+". Esc cancels.",Ink.gold);keyNote.Enter(0,10,0,.16f);
        foreach(var r in capRows)r.paint(null);
    }
    void StopListening(){
        if(listening==null)return;
        listening=null;Keys.Quiet=false;keyNote?.Set("");
        foreach(var r in capRows)r.paint(null);
    }
    void TickListen(){
        if(listening==null)return;
        var k=Keyboard.current;var m=Mouse.current;
        if(m!=null&&m.leftButton.wasPressedThisFrame&&Time.unscaledTime-listenFrom>.15f){StopListening();return;}
        if(k==null||!Application.isFocused)return;
        foreach(KeyControl key in k.allKeys){
            if(key==null||!key.wasPressedThisFrame||key.keyCode is Key.None or Key.Escape or Key.IMESelected)continue;
            bool part=key.keyCode is Key.LeftShift or Key.RightShift or Key.LeftCtrl or Key.RightCtrl or Key.LeftAlt or Key.RightAlt;
            // On their own these only start a combination, unless the action is one you hold.
            if(part&&!(listening.hold&&key.keyCode is Key.LeftAlt or Key.RightAlt))continue;
            var mod=part?0:(k.shiftKey.isPressed?Keys.Mod.Shift:0)|(k.ctrlKey.isPressed?Keys.Mod.Ctrl:0)|(k.altKey.isPressed?Keys.Mod.Alt:0);
            TakeKey(key.keyCode,mod);return;
        }
    }
    void TakeKey(Key key,Keys.Mod mod){
        var act=listening;string no=Keys.Refuse(act,key,mod);
        if(no!=""){keyNote.Set(no,Ink.red);keyNote.Enter(0,10,0,.16f);Sound.Error();return;}
        listening=null;Keys.Quiet=false;
        var moved=Keys.Bind(act.id,key,mod);
        string note=act.name+" is now "+Keys.Name(act.id);
        foreach(var b in moved)note+=".  "+b.name+(b.key==Key.None?" has no key now":" took "+Keys.Name(b.id));
        moved.Add(act);KeysChanged(moved,note);
    }
    void KeysChanged(List<Keys.Act> moved,string note){
        Keys.Save();dirty=true;Sound.Toggle();
        foreach(var r in refresh)r();
        foreach(var (act,paint) in capRows){
            bool lit=moved!=null&&moved.Contains(act);paint(lit?Ink.gold:null);
            if(lit){var p=paint;var a=act;keyNote.schedule.Execute(()=>{if(listening!=a)p(null);}).StartingIn(900);}
        }
        keyNote?.Set(note,Ink.gold);keyNote?.Enter(0,10,0,.16f);
        Relabel();
    }
    /// <summary>Names that are printed once when the match interface is built.</summary>
    void Relabel(){
        if(!playing||heroButton==null)return;
        heroButton.Set("",Keys.Name("hero"));lockButton.Set("",Keys.Name("follow"));idleButton.Set("",Keys.Name("idle"));
    }
}
