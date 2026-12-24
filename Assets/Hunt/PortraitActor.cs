using System.Collections.Generic;
using UnityEngine;

// How a living unit behaves in its portrait. It never copies what the unit does on the field. It stands and breathes, glances about now and then,
// and about every half minute it plays a longer piece: it searches the horizon, checks behind itself, leans in or shakes the stiffness off.
public partial class Hunt {
    bool Acts=>portraitName.StartsWith("Hunter")||portraitName.StartsWith("Runner")||portraitName.StartsWith("Merc")||portraitName.StartsWith("Miner")||portraitName.StartsWith("Constructor");
    // A pose of the act: head turn, nod and tilt, turn and lean of the body, in degrees. The view reaches it after `move` seconds and holds it.
    readonly struct Beat {
        public readonly float turn,nod,tilt,body,lean,move,hold;
        public Beat(float turn,float nod,float tilt,float body,float lean,float move,float hold){this.turn=turn;this.nod=nod;this.tilt=tilt;this.body=body;this.lean=lean;this.move=move;this.hold=hold;}
    }
    static readonly Beat[][] glances={
        new Beat[]{new(-24,2,0,-3,0,.55f,1.5f)},
        new Beat[]{new(22,1,0,3,0,.6f,1.4f)},
        new Beat[]{new(9,-7,3,0,0,.5f,1.1f)},
        new Beat[]{new(-8,9,-2,0,1,.6f,1.2f)}};
    static readonly Beat[][] pieces={
        // Searches: far to the left, slowly across, stops, one quick look back.
        new Beat[]{new(-46,1,-2,-9,0,.9f,1.5f),new(-20,-4,0,-4,0,.8f,.4f),new(40,0,2,8,0,1.9f,1.7f),new(16,3,0,2,0,.35f,.7f)},
        // Heard something: snaps round, freezes, tilts the head, lets it go.
        new Beat[]{new(38,-3,0,7,-2,.24f,1.1f),new(44,-2,9,10,0,.7f,1.7f),new(4,3,0,0,0,1.1f,.4f)},
        // Leans in and looks you over, down and up.
        new Beat[]{new(-12,5,3,-4,6,.9f,.8f),new(-14,15,4,-5,8,.7f,.8f),new(-12,-5,3,-4,5,.9f,1.3f)},
        // Shakes the stiffness out of the neck and shoulders.
        new Beat[]{new(-4,3,16,-3,0,.6f,.35f),new(4,3,-16,3,0,.65f,.35f),new(0,-9,0,0,-4,.5f,.7f),new(0,3,0,0,2,.5f,.3f)}};
    Transform actHead,actBody;Quaternion headRest;
    Beat[] act;int beat,lastAct=-1;float beatTime,nextGlance,nextPiece;
    Beat from,now;

    /// <summary>A new unit steps before the camera.</summary>
    void Cast(){
        actHead=actBody=null;act=null;from=now=default;lastAct=-1;
        nextGlance=Time.unscaledTime+3.5f;nextPiece=Time.unscaledTime+14;
        if(!Acts||!portraitModel)return;
        foreach(var t in portraitModel.GetComponentsInChildren<Transform>(true)){
            if(t.name=="Head"||t.name=="Eye"&&!actHead)actHead=t;
            if(t.name=="Chest")actBody=t;
        }
        if(!actHead)actHead=actBody;
        if(actHead==actBody)actBody=null;
        portraitRig.Loop(Clip.Idle,.8f);portraitRig.Tick(1);portraitRig.Pose();
        // The head is led by the act alone, not by the turns that the idle clip makes on the field.
        if(actHead&&actBody)headRest=Quaternion.Inverse(portraitModel.transform.rotation)*actHead.rotation;
    }
    static float Glide(float t){t=Mathf.Clamp01(t);return t*t*t*(t*(t*6-15)+10);}
    void Perform(float dt){
        if(!Acts||!actHead)return;
        float clock=Time.unscaledTime;
        if(act==null&&clock>nextGlance){
            bool large=clock>nextPiece;var list=large?pieces:glances;
            int pick=Random.Range(0,list.Length);if(pick==lastAct)pick=(pick+1)%list.Length;lastAct=pick;
            act=list[pick];beat=0;beatTime=0;from=now;
            if(large)nextPiece=clock+Random.Range(26f,34f);
        }
        if(act!=null){
            beatTime+=dt;
            bool home=beat>=act.Length;var to=home?default:act[beat];float move=home?.9f:to.move;
            float k=Glide(beatTime/move);
            now=new Beat(Mathf.Lerp(from.turn,to.turn,k),Mathf.Lerp(from.nod,to.nod,k),Mathf.Lerp(from.tilt,to.tilt,k),Mathf.Lerp(from.body,to.body,k),Mathf.Lerp(from.lean,to.lean,k),0,0);
            if(beatTime>=move+(home?0:to.hold)){
                from=now;beatTime=0;beat++;
                if(home){act=null;from=now=default;nextGlance=clock+Random.Range(4.5f,8.5f);}
            }
        }
        // Tiny drift, so nothing ever stands quite still.
        float sway=Mathf.Sin(clock*.53f)*1.3f+Mathf.Sin(clock*1.17f+2)*.6f,bob=Mathf.Sin(clock*.71f+1)*.8f;
        var root=portraitModel.transform;Vector3 up=root.up,right=root.right,ahead=root.forward;
        if(actBody)actBody.rotation=Quaternion.AngleAxis(now.body,up)*Quaternion.AngleAxis(now.lean,right)*actBody.rotation;
        var look=Quaternion.AngleAxis(now.turn+sway,up)*Quaternion.AngleAxis(now.nod+bob,right)*Quaternion.AngleAxis(now.tilt,ahead);
        actHead.rotation=look*(actBody?root.rotation*headRest:actHead.rotation);
    }
}
