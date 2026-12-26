#if NIGHTFALL_PAIR_TESTS
using UnityEngine;using System.Collections;using System.Collections.Generic;using System.Linq;
// Test copy only: looks for bones that jerk, in every clip of every model and while the menu changes from one pose to another.
public partial class Hunt{
 static readonly string[] motionModels={"Hunter","Hunter_Harrow","Hunter_Anvil","Hunter_Oni","Runner","Runner_Strider","Runner_Orb","Runner_Beetle","Constructor","Miner","MinerElite","MercLight","MercHeavy","MercMech","TransportCar","TransportTruck","TransportTrain","Generator","Generator2","Generator3","Turret","Turret2","Turret3","Turret4","Market","Depot","Library","Detector","MercCenter","Repository","Mine","Mine2"};
 /// <summary>Samples every clip at 120 Hz. A jerk is a bone whose turn between two samples is far above its turn just before and after, or a loop that does not close.</summary>
 static void MotionClips(){
  foreach(var name in motionModels){
   var asset=Resources.Load<GameObject>(name);if(!asset){Debug.Log("MOTION missing "+name);continue;}
   var go=Instantiate(asset);var player=go.GetComponentInChildren<Animation>();if(!player){Destroy(go);continue;}
   var bones=go.GetComponentsInChildren<Transform>(true);int n=bones.Length;
   var all=new List<AnimationState>();foreach(AnimationState one in player)all.Add(one);
   foreach(var state in all){
    foreach(var other in all){other.enabled=false;other.weight=0;}
    state.enabled=true;state.weight=1;bool loop=System.Array.IndexOf(new[]{"Idle","Move","Work","Ride","Stalk"},state.name)>=0;state.wrapMode=loop?WrapMode.Loop:WrapMode.ClampForever;
    int count=Mathf.Max(2,Mathf.CeilToInt(state.length*120));var turn=new Quaternion[count+1][];var spot=new Vector3[count+1][];
    for(int i=0;i<=count;i++){state.time=loop?state.length*(i%count)/count:Mathf.Min(state.length*.9999f,state.length*i/count);player.Sample();turn[i]=bones.Select(b=>b.localRotation).ToArray();spot[i]=bones.Select(b=>b.position).ToArray();}
    var found=new List<(float,string)>();
    for(int b=0;b<n;b++){
     float top=0,at=0,fast=0,sum=0,far=0;
     for(int i=1;i<count;i++){
      float s=Quaternion.Angle(turn[i-1][b],turn[i][b])*120;sum+=s;fast=Mathf.Max(fast,s);
      var a=(spot[i+1][b]-2*spot[i][b]+spot[i-1][b]).magnitude*14400;if(a>top){top=a;at=i/120f;}
      far=Mathf.Max(far,(spot[i][b]-spot[0][b]).magnitude);
     }
     float seam=0;if(loop)seam=(spot[1][b]-2*spot[0][b]+spot[count-1][b]).magnitude*14400;
     found.Add((top,$"{bones[b].name} acc={top:0} at={at:0.00} seam={seam:0} deg/s={fast:0} mean={sum/count:0} far={far:0.00}"));
    }
    if(loop)for(int b=0;b<n;b++){int w=1;float top=0,mean=0;for(int i=1;i<=count;i++){float s=Quaternion.Angle(turn[i-1][b],turn[i][b]);mean+=s/count;if(s>top){top=s;w=i;}}
     if(top>12&&top>6*mean)Debug.Log($"SNAP {name} {state.name} {bones[b].name} size={bones[b].lossyScale.y:0.00} steps "+string.Join(" ",Enumerable.Range(w-6,14).Where(i=>i>=1&&i<=count).Select(i=>i+":"+Quaternion.Angle(turn[i-1][b],turn[i][b]).ToString("0.0")))+" of "+count);}
    Debug.Log($"MOTION {name} {state.name} {state.length:0.00}s | "+string.Join(" | ",found.OrderByDescending(x=>x.Item1).Take(4).Select(x=>x.Item2)));
   }
   Destroy(go);
  }
 }
 /// <summary>Follows a rig in the running menu and prints the wildest bones of a stretch of time.</summary>
 IEnumerator MotionWatch(string label,ModelRig rig,float length,string picture){
  var bones=rig.GetComponentsInChildren<Transform>(true);var last=bones.Select(b=>b.localRotation).ToArray();var worst=new float[bones.Length];var when=new float[bones.Length];var path=new float[bones.Length];float shot=0;int k=0;
  for(float t=0;t<length;){
   yield return null;float dt=Mathf.Max(.0005f,Time.unscaledDeltaTime);t+=dt;
   for(int i=0;i<bones.Length;i++){if(!bones[i])yield break;float a=Quaternion.Angle(last[i],bones[i].localRotation);last[i]=bones[i].localRotation;path[i]+=a;if(a/dt>worst[i]){worst[i]=a/dt;when[i]=t;}}
   if(picture!=null&&t>=shot&&k<24){ScreenCapture.CaptureScreenshot(System.Environment.GetEnvironmentVariable("NF_CAREER")+"/m_"+picture+k.ToString("00")+".png");k++;shot+=.12f;}
  }
  Debug.Log($"WATCH {label} | "+string.Join(" | ",Enumerable.Range(0,bones.Length).OrderByDescending(i=>worst[i]).Take(6).Select(i=>$"{bones[i].name} {worst[i]:0}deg/s at {when[i]:0.00} path {path[i]:0}")));
 }
 IEnumerator MotionMenu(){
  int rate=Application.targetFrameRate;QualitySettings.vSyncCount=0;Application.targetFrameRate=60;
  foreach(string suit in new[]{"Oni","","Harrow","Anvil"}){
   Fake(5000000,12000,suit==""?"":"h."+suit);Show(Form.Home);StageDress();yield return new WaitForSecondsRealtime(1.5f);
   pickHunter=true;Show(Form.Practice);yield return new WaitForSecondsRealtime(5);
   StageSide(false);yield return MotionWatch(suit+" to Probe",zealotRig,2.8f,suit+"_p");
   yield return MotionWatch(suit+" waits",zealotRig,8,null);
   StageSide(true);yield return MotionWatch(suit+" to Zealot",zealotRig,2.8f,null);
   for(int i=0;i<6;i++){StageSide(i%2==0?false:true);yield return MotionWatch(suit+" quick "+i,zealotRig,.35f,null);}
   yield return new WaitForSecondsRealtime(1);
   // The title and the Hangar change the hero with a leap. How far does anybody jump in one frame?
   Show(Form.Home);StageDress();yield return new WaitForSecondsRealtime(2.5f);
   if(stagePair)Debug.Log("PLACE still side by side");
   foreach(float hold in new[]{.1f,.3f,.45f,.7f,1.1f,1.5f,2.4f})for(int i=0;i<2;i++){
    StageSide(!stageHunter);
    var rigs=new[]{zealotRig,probeRig,truckRig};var was=rigs.Select(x=>x.transform.position).ToArray();var far=new float[3];var gone=phaseNow;float flick=0;
    for(float t=0;t<hold;){yield return null;t+=Time.unscaledDeltaTime;for(int j=0;j<3;j++){var p=rigs[j].transform.position;if(p.y-stageOrigin.y<20&&was[j].y-stageOrigin.y<20&&(j>0||phaseNow<.9f))far[j]=Mathf.Max(far[j],(p-was[j]).magnitude/Mathf.Max(.004f,Time.unscaledDeltaTime));was[j]=p;}flick=Mathf.Max(flick,Mathf.Abs(phaseNow-gone)/Mathf.Max(.004f,Time.unscaledDeltaTime));gone=phaseNow;}
    Debug.Log($"PLACE {suit} hold {hold} to {(stageHunter?"Zealot":"Probe")} m/s zealot {far[0]:0.0} probe {far[1]:0.0} truck {far[2]:0.0} fade/s {flick:0.0}");
   }
  }
  Application.targetFrameRate=rate;
 }
 sealed class Wobble{public Vector3 at,step;public float yaw,turn,tilt;public int frames,back,flip,hop,nod;public float worstBack,worstFlip,worstHop,worstNod;public string where="";}
 /// <summary>Two computers play a real match. Every drawn unit is followed frame by frame: steps back and forth, turns back and forth, hops.</summary>
 IEnumerator MotionMatch(bool hunter,string wear,float seconds){
  QualitySettings.vSyncCount=0;Application.targetFrameRate=60;Fake(5000000,12000,wear.Split('+'));level=2;speed=1;arena=5;Practice(hunter);
  var pilot=new Bot{level=2,seed=hunter?5:4,send=Issue};var trails=new Dictionary<UnitView,Wobble>();var sum=new Dictionary<string,Wobble>();int think=0;float slow=0;
  float skip=hunter?0:Rules.HeadStart+40;
  for(int k=0;d.time<skip&&d.winner==0&&k<20000;k++){if(++think%6==0)pilot.Think(d,hunter);Simulate();if(k%400==0)yield return null;}
  for(float t=0;t<seconds&&playing&&d.winner==0;t+=Time.unscaledDeltaTime){
   if(++think%6==0)pilot.Think(d,hunter);yield return null;float dt=Mathf.Max(.004f,Time.unscaledDeltaTime);slow=Mathf.Max(slow,dt);
   if(dt>.03f){trails.Clear();continue;}
   focus=(hunter?d.hunter:d.ride??d.runner).p;
   foreach(var v in views.Values){
    if(!v.mover||!v.root||!v.root.activeInHierarchy||v.unit.hp<=0){trails.Remove(v);continue;}
    var p=v.at.position;float yaw=v.at.eulerAngles.y;var step=default(Vector3);float turn=0,tilt=v.rig.body.localEulerAngles.x;
    if(!trails.TryGetValue(v,out var o)){trails[v]=o=new Wobble{at=p,yaw=yaw,tilt=tilt};continue;}
    step=(p-o.at)/dt;turn=Mathf.DeltaAngle(o.yaw,yaw)/dt;string key=v.model;if(!sum.TryGetValue(key,out var a))sum[key]=a=new Wobble();a.frames++;
    var flat=new Vector3(step.x,0,step.z);var before=new Vector3(o.step.x,0,o.step.z);
    if(Vector3.Dot(flat,before)<0&&Mathf.Min(flat.magnitude,before.magnitude)>.6f){a.back++;a.worstBack=Mathf.Max(a.worstBack,Mathf.Min(flat.magnitude,before.magnitude));}
    if(turn*o.turn<0&&Mathf.Min(Mathf.Abs(turn),Mathf.Abs(o.turn))>60){a.flip++;a.worstFlip=Mathf.Max(a.worstFlip,Mathf.Min(Mathf.Abs(turn),Mathf.Abs(o.turn)));}
    if((p-o.at).magnitude>.5f){a.hop++;if((p-o.at).magnitude>a.worstHop){a.worstHop=(p-o.at).magnitude;a.where=v.unit.p+" t="+d.time.ToString("0.0");}}
    float nod=Mathf.Abs(Mathf.DeltaAngle(o.tilt,tilt))/dt;if(nod>150){a.nod++;a.worstNod=Mathf.Max(a.worstNod,nod);}
    o.at=p;o.yaw=yaw;o.step=step;o.turn=turn;o.tilt=tilt;
   }
  }
  foreach(var x in sum.OrderBy(x=>x.Key)){var a=x.Value;Debug.Log($"JITTER {(hunter?"Zealot":"Probe")} {x.Key} frames {a.frames} | back {a.back} worst {a.worstBack:0.0} m/s | flips {a.flip} worst {a.worstFlip:0} deg/s | hops {a.hop} worst {a.worstHop:0.00} m {a.where} | nods {a.nod} worst {a.worstNod:0}");}
  Debug.Log("JITTER end t="+d.time.ToString("0")+" winner="+d.winner+" slowest frame "+(slow*1000).ToString("0")+" ms");Exit();yield return null;
 }
}
#endif
