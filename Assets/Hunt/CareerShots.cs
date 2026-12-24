#if NIGHTFALL_PAIR_TESTS
using UnityEngine;using UnityEngine.UIElements;using System.Collections;using System.Collections.Generic;
// Test copy only: pictures and checks of level, rank, rewards and skins. NF_CAREER=<folder>, NF_ONLY=words.
public partial class Hunt{
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
 static void RunCareerShots(){if(string.IsNullOrEmpty(System.Environment.GetEnvironmentVariable("NF_CAREER")))return;AudioListener.volume=0;var h=Object.FindAnyObjectByType<Hunt>();h.StartCoroutine(h.CareerShots());}
 static void Fake(long xp,int points,params string[] wear){Profile.Change(p=>{p.experience=xp;p.points=points;p.peak=Mathf.Max(points,p.peak);p.wins=new[]{23,31};p.losses=new[]{17,12};p.streak=3;p.bestStreak=9;p.seconds=61000;p.owned.Clear();p.peak=points;p.Collect();p.runnerSkin=p.hunterSkin=p.frame=p.banner=p.title="";foreach(var w in wear){if(w[0]=='h')p.hunterSkin=w;if(w[0]=='r')p.runnerSkin=w;if(w[0]=='f')p.frame=w;if(w[0]=='b')p.banner=w;if(w[0]=='t')p.title=w;}return 0;});}
 IEnumerator Cs(string n,float wait){yield return new WaitForSecondsRealtime(wait);ScreenCapture.CaptureScreenshot(System.Environment.GetEnvironmentVariable("NF_CAREER")+"/"+n+".png");yield return null;yield return null;}
 void Ck(string n,bool ok)=>Debug.Log("CAREER "+(ok?"ok   ":"FAIL ")+n);
 IEnumerator CareerShots(){
  Application.runInBackground=true;string only=System.Environment.GetEnvironmentVariable("NF_ONLY")??"";bool W1(string s)=>only==""||only.Contains(s);string post=System.Environment.GetEnvironmentVariable("NF_POST")??"";
  yield return new WaitForSecondsRealtime(1);int a0=arena;Ck("test profile folder "+Profile.Folder,Profile.Folder.Contains("tests"));
  Fake(0,0);Opened();
  if(W1("home")){yield return Cs("k_home_new"+post,2.2f);Fake(Ladder.Start(16)+300,770,"f.brass","b.foundry","t.Veteran");Show(Form.Home);yield return Cs("k_home"+post,2.2f);navs[2].Point(true);yield return Cs("k_home2"+post,.5f);}
  if(W1("career")){Fake(120,20);Show(Form.Career);yield return Cs("k_career_new"+post,1.8f);Fake(Ladder.Start(16)+300,770,"f.brass","b.foundry","t.Veteran");Show(Form.Career);yield return Cs("k_career"+post,1.8f);Fake(Ladder.Start(64)+300,2245,"f.night","b.crown","t.Beyond");Show(Form.Career);yield return Cs("k_career_top"+post,1.8f);}
  if(W1("hangar")){Fake(Ladder.Start(16)+300,770,"f.brass","b.foundry","t.Veteran");for(int i=0;i<5;i++){hangarTab=i;Show(Form.Hangar);yield return Cs("k_hangar"+i+post,2.8f);}
   hangarTab=0;Show(Form.Hangar);yield return new WaitForSecondsRealtime(.6f);foreach(var word in new[]{"Frost","Sovereign"}){var c=Labelled(root,word) as global::Pick;if(c!=null){c.click();yield return Cs("k_skin_"+word+post,1.6f);}}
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
  if(W1("end")){level=2;
   yield return End("k_end_level",Ladder.Start(3)-60,95,false,true,700);
   yield return End("k_end_loss",Ladder.Start(12)+60,640,true,false,500);
   yield return End("k_end_S",Ladder.Start(30)-60,1192,true,true,900,"f.ember");
   yield return End("k_end_short",500,95,false,true,20);}
  if(W1("skip")){Fake(Ladder.Start(3)-60,95);yield return Play(false,true,700);for(float t=0;endBox==null&&t<9;t+=Time.unscaledDeltaTime)yield return null;yield return new WaitForSecondsRealtime(.8f);foreach(var e in gainEnds)e();gainRuns=false;yield return Cs("k_skip"+post,.5f);Exit();}
  if(W1("game")){Fake(Ladder.Start(31),2300,"h.Frost","r.Rust");foreach(bool z in new[]{true,false}){Practice(z);rival=new Card{level=3,points=60,runner="r.Nova",hunter="h.Eclipse"};yield return Cs("k_game_"+z+post,4.5f);Debug.Log("CAREER models "+HeroModel(false)+" "+HeroModel(true));Exit();yield return null;}}
  PlayerPrefs.SetInt("Nightfall.Arena",a0);Debug.Log("CAREER done");Application.Quit();
 }
}
#endif
