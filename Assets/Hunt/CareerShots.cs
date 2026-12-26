#if NIGHTFALL_PAIR_TESTS
using UnityEngine;using UnityEngine.UIElements;using System.Collections;using System.Collections.Generic;
// Test copy only: pictures and checks of level, rank, rewards and skins. NF_CAREER=<folder>, NF_ONLY=words.
public partial class Hunt{
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
 static void RunCareerShots(){if(string.IsNullOrEmpty(System.Environment.GetEnvironmentVariable("NF_CAREER")))return;AudioListener.volume=0;var h=Object.FindAnyObjectByType<Hunt>();h.StartCoroutine(h.CareerShots());}
 static void Fake(long xp,int points,params string[] wear){Profile.Change(p=>{p.experience=xp;p.points=points;p.peak=Mathf.Max(points,p.peak);p.wins=new[]{23,31};p.losses=new[]{17,12};p.streak=3;p.bestStreak=9;p.seconds=61000;p.owned.Clear();p.peak=points;p.Collect();p.runnerSkin=p.hunterSkin=p.frame=p.banner=p.title=p.glow="";foreach(var w in wear){if(w=="")continue;if(w[0]=='h')p.hunterSkin=w;if(w[0]=='r')p.runnerSkin=w;if(w[0]=='f')p.frame=w;if(w[0]=='b')p.banner=w;if(w[0]=='t')p.title=w;if(w[0]=='g')p.glow=w;}return 0;});}
 IEnumerator Cs(string n,float wait){yield return new WaitForSecondsRealtime(wait);ScreenCapture.CaptureScreenshot(System.Environment.GetEnvironmentVariable("NF_CAREER")+"/"+n+".png");yield return null;yield return null;}
 void Ck(string n,bool ok)=>Debug.Log("CAREER "+(ok?"ok   ":"FAIL ")+n);
 IEnumerator CareerShots(){
  void Steps(int count){
   for(int i=0;i<count&&d.winner==0;i++)Simulate();
  }
  global::Pick Labelled(VisualElement panel,string word){
   foreach(var label in panel.Query<Label>().ToList())
    if(string.Equals(label.text,word,System.StringComparison.OrdinalIgnoreCase)
       &&label.GetFirstAncestorOfType<global::Pick>() is global::Pick card)return card;
   return null;
  }
  Application.runInBackground=true;string only=System.Environment.GetEnvironmentVariable("NF_ONLY")??"";bool W1(string s)=>only==""||only.Contains(s);string post=System.Environment.GetEnvironmentVariable("NF_POST")??"";
  yield return new WaitForSecondsRealtime(1);int a0=arena;Ck("test profile folder "+Profile.Folder,Profile.Folder.Contains("tests"));
  Fake(0,0);Opened();
  if(W1("home")){yield return Cs("k_home_new"+post,2.2f);Fake(Ladder.Start(16)+300,770,"f.brass","b.foundry","t.Veteran");Show(Form.Home);yield return Cs("k_home"+post,2.2f);navs[2].Point(true);yield return Cs("k_home2"+post,.5f);}
  if(W1("career")){Fake(120,20);Show(Form.Career);yield return Cs("k_career_new"+post,1.8f);Fake(Ladder.Start(16)+300,770,"f.brass","b.foundry","t.Veteran");Show(Form.Career);yield return Cs("k_career"+post,1.8f);Fake(Ladder.Start(64)+300,2245,"f.night","b.crown","t.Beyond");Show(Form.Career);yield return Cs("k_career_top"+post,1.8f);}
  if(W1("hangar")){Fake(Ladder.Start(16)+300,770,"f.brass","b.foundry","t.Veteran");for(int i=0;i<5;i++){hangarTab=i;Show(Form.Hangar);yield return Cs("k_hangar"+i+post,2.8f);}
   hangarTab=0;Show(Form.Hangar);yield return new WaitForSecondsRealtime(.6f);foreach(var word in new[]{"Frost","Sovereign","HARROW","Bone","Bloodmoon","Grave","Wraith","Gilded","Void","ANVIL","Desert","Arctic","Hazard","Magma","Cobalt","Titan","ONI","Ivory","Midnight","Jade","Shogun","Sakura","Ghost"}){var c=Labelled(root,word) as global::Pick;if(c!=null){c.click();yield return Cs("k_skin_"+word+post,1.6f);}}
   Wear(Reward.Kind.Hunter,"h.Ash");Ck("owned skin is worn",Profile.Mine.hunterSkin=="h.Ash");Wear(Reward.Kind.Hunter,"h.Infinite");Ck("a locked one is not",Profile.Mine.hunterSkin=="h.Ash");}
  if(W1("vs")){Fake(Ladder.Start(16)+300,770,"f.brass","b.foundry","t.Veteran");rival=new Card{level=31,points=1530,hunter="h.Sovereign",runner="r.Nova",frame="f.night",banner="b.crown",title="t.Champion"};Show(Form.Invite);form=Form.Home;yield return Cs("k_vs"+post,.9f);rival=null;}
  IEnumerator Play(bool hunter,bool win,float sec,bool leave=false){
   Practice(hunter);yield return new WaitForSecondsRealtime(.4f);beganAt=d.time-sec*d.TimeScale;tally.built=9;tally.bought=5;tally.upgrades=4;
   if(leave){Exit();yield break;}
   d.Order(win!=hunter,8,0);yield return null;yield return null;}
  if(W1("count")){
   level=1;Fake(1000,350);long x=Profile.Mine.experience;yield return Play(false,true,500);Ck("a win counts once",Profile.Mine.wins[0]==24&&Profile.Mine.points>350&&Profile.Mine.experience>x);
   int p=Profile.Mine.points;yield return new WaitForSecondsRealtime(4.2f);BuildScore();BuildEnd();Exit();Ck("showing it again does not",Profile.Mine.wins[0]==24&&Profile.Mine.points==p);
   yield return Play(true,true,500,true);Ck("leaving is a loss",Profile.Mine.losses[1]==13&&Profile.Mine.points<p);p=Profile.Mine.points;
   yield return Play(true,true,20);Exit();Ck("short does not count",Profile.Mine.wins[1]==31&&Profile.Mine.points==p);
   Practice(false);yield return null;beganAt=-500;DebugPress("Kill the "+HunterName);yield return null;yield return null;Ck("cheats do not count",d.winner!=0&&Profile.Mine.wins[0]==24&&gain!=null&&!gain.counted);Exit();
   yield return Play(false,false,500);Practice(false);Ck("rematch: one loss, new match open",Profile.Mine.losses[0]==18&&!counted);Exit();Ck("leaving the first minute is free",Profile.Mine.losses[0]==18);
   yield return Play(false,true,500);yield return null;string f=System.IO.File.ReadAllText(System.IO.Path.Combine(Profile.Folder,"career.json"));Ck("saved at once",f.Contains("\"wins\""));Exit();
  }
  IEnumerator End(string n,long xp,int points,bool hunter,bool win,float sec,params string[] wear){
   Fake(xp,points,wear);yield return Play(hunter,win,sec);for(float t=0;endBox==null&&t<9;t+=Time.unscaledDeltaTime)yield return null;
   yield return Cs(n+"_a"+post,1.35f);yield return Cs(n+"_b"+post,1.0f);yield return Cs(n+"_c"+post,2.6f);Exit();yield return new WaitForSecondsRealtime(.3f);}
  if(W1("promo")){level=2;foreach(var (n,p) in new[]{("S",1192),("B",595),("Dp",95)}){promoted=null;Fake(Ladder.Start(20)+60,p);yield return Play(true,true,700);for(float t=0;promoted==null&&t<12;t+=Time.unscaledDeltaTime)yield return null;for(int i=0;i<6;i++)yield return Cs("k_promo_"+n+i+post,i==0?.55f:.38f);yield return Cs("k_gift_"+n+post,3.2f);Exit();yield return null;}
   Fake(Ladder.Start(3)-60,20);yield return Play(false,true,700);yield return Cs("k_gift_level"+post,9);Exit();yield return null;}
  if(W1("skins")){Fake(5000000,12000);foreach(var r in Reward.All)if(r.Skin&&r.Ready){hangarTab=r.kind==Reward.Kind.Hunter?0:1;Wear(r.kind,r.id);Show(Form.Hangar);yield return new WaitForSecondsRealtime(.4f);StageSide(hangarTab==0);yield return Cs("k_skin_"+r.id.Replace('.','_')+post,2.3f);Show(Form.Home);yield return null;}Fake(Ladder.Start(4),150);Show(Form.Hangar);yield return Cs("k_skin_lock"+post,2.6f);Show(Form.Home);}
  if(W1("wear")){Fake(5000000,12000);var rs=new List<Reward>(Reward.Of(Reward.Kind.Runner));var hs=new List<Reward>(Reward.Of(Reward.Kind.Hunter));
   for(int i=0;i<8;i++){Wear(Reward.Kind.Runner,rs[i].id);rival=null;Practice(false);bot=null;rival=new Card{level=3,points=60,runner="",hunter=hs[i].id};introAt=-99;Steps(40);
    d.runner.p=d.home+new Vector2(6,2.5f);d.runner.path.Clear();if(d.forces.Count>0)d.forces[0].p=d.home+new Vector2(6,5.5f);d.hunter.p=d.runner.p+new Vector2(3.2f,.4f);yield return null;Debug.Log("CAREER wear "+HeroModel(false)+" "+HeroModel(true));
    for(float t=0;t<.9f;t+=Time.unscaledDeltaTime){zoom=5f;focus=d.runner.p+new Vector2(1.5f,0);yield return null;}
    yield return Cs("w"+i+"_a",.05f);d.cloak=60;for(float t=0;t<.7f;t+=Time.unscaledDeltaTime){zoom=5f;yield return null;}yield return Cs("w"+i+"_b",.02f);
    d.cloak=0;if(d.forces.Count>0)d.ride=d.forces[0];for(float t=0;t<.8f;t+=Time.unscaledDeltaTime){zoom=5f;focus=d.ride!=null?d.ride.p:d.runner.p;yield return null;}yield return Cs("w"+i+"_c",.02f);counted=true;Exit();yield return null;}}
  // The Probe's page: every body and every chroma of it.
  if(W1("chromas")){Fake(5000000,12000);hangarTab=1;Show(Form.Hangar);yield return new WaitForSecondsRealtime(.6f);foreach(var word in new[]{"Rust","Paragon","STRIDER","Jungle","Polar","Cinder","Cobalt","Brass","Phantom","ORB","Pearl","Redshift","Toxic","Solar","Amethyst","Umbra","BEETLE","Scarab","Ruby","Moss","Sapphire","Moth","Nightwing"}){var c=Labelled(root,word);Ck("chroma card "+word,c!=null);if(c!=null){c.click();yield return Cs("k_chroma_"+word+post,1.5f);}}
   Fake(0,0);hangarTab=1;Show(Form.Hangar);yield return Cs("k_chroma_new"+post,2f);}
  // The Probe's other bodies: in the hangar, at rest, on the way, and seated in a vehicle.
  if(W1("probes")){Fake(5000000,12000);foreach(string who in new[]{"Strider","Orb","Beetle"}){
    Wear(Reward.Kind.Runner,"r."+who);hangarTab=1;Show(Form.Hangar);yield return new WaitForSecondsRealtime(.4f);StageSide(false);yield return Cs("k_probe_"+who+post,2.3f);Show(Form.Home);yield return null;
    Practice(false);bot=null;introAt=-99;Steps(40);d.runner.p=d.home+new Vector2(6,2.5f);d.runner.path.Clear();selection.Clear();selection.Add(d.runner);yield return null;Debug.Log("CAREER probe "+HeroModel(false));
    for(float t=0;t<.9f;t+=Time.unscaledDeltaTime){zoom=6f;focus=d.runner.p;yield return null;}
    yield return Cs("k_probe_"+who+"_rest"+post,.05f);
    d.Order(false,1,Route.Cell(d.runner.p+new Vector2(9,-4)));
    for(int i=0;i<4;i++){for(float t=0;t<.22f;t+=Time.unscaledDeltaTime){zoom=6f;focus=d.runner.p;yield return null;}yield return Cs("k_probe_"+who+"_move"+i+post,.01f);}
    if(d.forces.Count>0)d.ride=d.forces[0];for(float t=0;t<.8f;t+=Time.unscaledDeltaTime){zoom=5f;focus=d.ride!=null?d.ride.p:d.runner.p;yield return null;}yield return Cs("k_probe_"+who+"_ride"+post,.02f);counted=true;Exit();yield return null;}}
  if(W1("end")){level=2;
   yield return End("k_end_level",Ladder.Start(3)-60,95,false,true,700);
   yield return End("k_end_loss",Ladder.Start(12)+60,640,true,false,500);
   yield return End("k_end_S",Ladder.Start(30)-60,1192,true,true,900,"f.ember");
   yield return End("k_end_short",500,95,false,true,20);}
  if(W1("skip")){Fake(Ladder.Start(3)-60,95);yield return Play(false,true,700);for(float t=0;endBox==null&&t<9;t+=Time.unscaledDeltaTime)yield return null;yield return new WaitForSecondsRealtime(.8f);foreach(var e in gainEnds)e();gainRuns=false;yield return Cs("k_skip"+post,.5f);Exit();}
  if(W1("glow")){int at=0;foreach(string suit in new[]{"h.Frost","h.Anvil","h.Harrow","h.Oni"}){Fake(5000000,12000,suit);hangarTab=0;Show(Form.Hangar);yield return new WaitForSecondsRealtime(.6f);foreach(var g in Reward.Of(Reward.Kind.Glow)){if(at++%4!=0)continue;Wear(g.kind,g.id);Show(Form.Home);yield return null;Show(Form.Hangar);yield return Cs("k_glow_"+suit.Substring(2)+"_"+g.name+post,2.3f);}}
   Fake(5000000,12000,"h.Frost","g.Violet");Practice(true);yield return new WaitForSecondsRealtime(3);Steps(46*20);distance=9;d.runner.p=d.hunter.p+new Vector2(3,-1);yield return Cs("k_glow_match"+post,1.2f);d.Order(true,16,Route.Cell(d.runner.p));for(int i=0;i<5;i++)yield return Cs("k_glow_cut"+i+post,.16f);Exit();yield return null;}
  if(W1("game")){Fake(Ladder.Start(31),2300,"h.Frost","r.Rust");foreach(bool z in new[]{true,false}){Practice(z);rival=new Card{level=3,points=60,runner="r.Nova",hunter="h.Eclipse"};yield return new WaitForSecondsRealtime(3.5f);if(z)Steps(46*20);d.runner.p=d.hunter.p+new Vector2(3,-1);distance=11;yield return Cs("k_game_"+z+post,1.2f);Debug.Log("CAREER models "+HeroModel(false)+" "+HeroModel(true));Exit();yield return null;}}
  // The Zealot is picked on the play page: every tenth of a second of what he does.
  if(W1("motion")){MotionClips();yield return null;}
  if(W1("swap"))yield return MotionMenu();
  if(W1("lookZ"))yield return Inspect(true,"h.Oni",5,int.Parse(System.Environment.GetEnvironmentVariable("NF_SUIT")??"5"));
  if(W1("lookP"))yield return Inspect(false,"r.Beetle",5,int.Parse(System.Environment.GetEnvironmentVariable("NF_SUIT")??"4"));
  if(W1("jet"))yield return JetShots();
  if(W1("mock"))yield return HudMock();
  if(W1("lookM"))yield return InspectMenu();
  if(W1("jitterZ"))yield return MotionMatch(true,"h.Oni",50);
  if(W1("jitterP"))yield return MotionMatch(false,"r.Strider",50);
  if(W1("pick"))foreach(string suit in (System.Environment.GetEnvironmentVariable("NF_SUIT")??"").Split(',')){Fake(5000000,12000,suit==""?"":"h."+suit);Show(Form.Practice);StageDress();StageSide(false);yield return new WaitForSecondsRealtime(3.5f);StageSide(true);for(int i=0;i<24;i++)yield return Cs("k_pick_"+suit+i.ToString("00")+post,.07f);}
  // Small portraits of the chromas, filmed by the portrait camera on clear glass. They go to Resources/Portraits.
  if(W1("faces")){Fake(5000000,12000);Practice(true);yield return new WaitForSecondsRealtime(.4f);introAt=-99;Steps(100);selection.Clear();selection.Add(d.hunter);yield return null;yield return null;enabled=false;TintLamps();rimRight.color=new Color(1,.86f,.72f);rimLeft.color=new Color(.8f,.88f,1);
   var looks=new System.Collections.Generic.List<string>{"Hunter"};foreach(var r in Reward.Of(Reward.Kind.Hunter))if(r.Ready&&!looks.Contains(r.Model))looks.Add(r.Model);
   foreach(var look in looks){SetPortrait(look,"Idle");for(float t=0;t<.9f;t+=Time.unscaledDeltaTime){DrawPortrait();yield return null;}
    var last=RenderTexture.active;RenderTexture.active=portraitView;var pic=new Texture2D(512,512,TextureFormat.RGBA32,false);pic.ReadPixels(new Rect(0,0,512,512),0,0);pic.Apply();RenderTexture.active=last;System.IO.File.WriteAllBytes(System.Environment.GetEnvironmentVariable("NF_CAREER")+"/"+look+".png",pic.EncodeToPNG());Destroy(pic);}
   enabled=true;counted=true;Exit();yield return null;}
  // What stands on the floor of its portrait.
  if(W1("stand")){Fake(5000000,12000);Practice(false);yield return new WaitForSecondsRealtime(.4f);introAt=-99;Steps(100);bot=null;d.runner.hp=9e6f;d.hunter.p=d.home+new Vector2(60,60);selection.Clear();selection.Add(d.runner);yield return null;yield return null;enabled=false;foreach(var m in new[]{"TransportCar","TransportTruck","TransportTrain","Constructor","Miner","MinerElite","Generator","Generator3","Wall","Wall4","Turret","Turret4","Market","Depot","Library","Detector","MercCenter","Repository","Mine","Crystal","CrystalRich","Runner","Hunter","MercLight"}){
    if(!HuntArt.Exists(m))continue;SetPortrait(m,"Idle");for(float t=0;t<1.1f;t+=Time.unscaledDeltaTime){DrawPortrait();yield return null;}yield return Cs("k_stand_"+m+post,0);}enabled=true;counted=true;Exit();yield return null;}
  // Each Zealot body in a match, close up: standing, walking, both blows, cloak, a cast, the menu landing and the fall.
  if(W1("body")){level=2;foreach(string suit in (System.Environment.GetEnvironmentVariable("NF_SUIT")??"Anvil,Harrow,Oni").Split(',')){
   if(suit!="Crimson"&&Reward.Find("h."+suit)?.Ready!=true){Debug.Log("CAREER body missing "+suit);continue;}
   if(suit=="Crimson")Fake(5000000,12000);else Fake(5000000,12000,"h."+suit);Show(Form.Hangar);yield return new WaitForSecondsRealtime(.3f);Show(Form.Practice);StageSide(true);yield return Cs("k_body_"+suit+"_stage",2.2f);
   Practice(true);yield return new WaitForSecondsRealtime(.4f);introAt=-99;Steps(46*20);bot=null;d.runner.p=d.home+new Vector2(60,60);
   var at=d.home+new Vector2(5,-3);d.hunter.p=at;d.hunter.path.Clear();
   IEnumerator Hold(float sec){for(float t=0;t<sec;t+=Time.unscaledDeltaTime){zoom=4.5f;focus=d.hunter.p;yield return null;}}
   yield return Hold(1.4f);yield return Cs("k_body_"+suit+"_idle",0);
   d.Order(true,1,Route.Cell(at+new Vector2(9,0)));yield return Hold(.8f);for(int i=0;i<3;i++){yield return Hold(.13f);yield return Cs("k_body_"+suit+"_move"+i,0);}
   d.Order(true,17,0);yield return Hold(.5f);d.hunter.path.Clear();
   var prey=d.forces[0];prey.p=d.hunter.p+new Vector2(2,0);prey.path.Clear();prey.hp=9e5f;d.Order(true,16,Route.Cell(prey.p));for(int i=0;i<12;i++){yield return Hold(.16f);yield return Cs("k_body_"+suit+"_hit"+i,0);}
   d.runner.p=d.home+new Vector2(60,60);d.Order(true,17,0);d.cloak=0;yield return Hold(.6f);
   d.hunter.hp=0;d.winner=2;outroAt=CineNow;for(int i=0;i<4;i++)yield return Cs("k_body_"+suit+"_fall"+i,i==0?.5f:.7f);counted=true;Exit();yield return null;}}
  Debug.Log("CAREER done");Application.Quit();
 }
}
#endif
