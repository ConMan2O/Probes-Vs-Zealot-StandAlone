using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

// From the title into a match: the camera dives through the gate, the picture goes dark, and the match opens out of the night.
public partial class Hunt {
    /// <summary>The departure runs. The menu takes no more input.</summary>
    bool leaving;
    VisualElement coverBox;
    static readonly Color dawn=new(.004f,.011f,.016f);
    /// <summary>Practice only. A key or click after a moment cuts the flight short.</summary>
    void Launch(bool hunter){
        if(leaving)return;
        leaving=true;Sound.Play("menu_go");
        leaf?.Leave(-60,0,.3f);leaf=null;plateBox?.Leave(24);plateBox=null;navs.Clear();startButton=null;
        Motion.Play(brand,0,.3f,p=>brand.style.opacity=1-p);
        Shade(0,0,0,0,0);
        StartCoroutine(Launching(hunter));
    }
    IEnumerator Launching(bool hunter){
        bool white=false;float t=0;StageLaunch(()=>white=true);
        while(!white&&t<3){
            t+=Mathf.Min(.05f,Time.unscaledDeltaTime);
            if(t>.5f&&Pressed())break;
            yield return null;
        }
        var cover=White(0);float from=white?1:0;
        while(from<1){from=Mathf.Min(1,from+Mathf.Min(.05f,Time.unscaledDeltaTime)/.16f);cover.style.opacity=from;yield return null;}
        cover.style.opacity=1;
        // One full frame of darkness hides the time the match needs to load.
        yield return null;yield return null;
        StageShow(false);Practice(hunter);leaving=false;Dawn();
    }
    static bool Pressed()=>Application.isFocused&&(Keyboard.current?.anyKey.wasPressedThisFrame==true||Mouse.current?.leftButton.wasPressedThisFrame==true);
    VisualElement White(float share){
        coverBox?.RemoveFromHierarchy();
        coverBox=new VisualElement().Fill(root);coverBox.style.backgroundColor=dawn;coverBox.style.opacity=share;
        return coverBox;
    }
    /// <summary>The dark lifts off the first pictures of a match. Only an overlay: a network match already runs below and is not held up.</summary>
    void Dawn(){
        var old=White(1);Unblock(old);
        Motion.Play(old,0,.55f,p=>old.style.opacity=(1-p)*(1-p),.05f,()=>{old.RemoveFromHierarchy();if(coverBox==old)coverBox=null;});
    }
}
