using UnityEditor;
using UnityEngine;
using System.IO;
using System.Reflection;

/// <summary>Bakes the pictures the interface needs from our own models and arenas.</summary>
public static class HudIcons
{
    const string Icons="Assets/Hunt/Resources/Icons/";
    static readonly string[] structures={"Generator","Generator2","Generator3","Wall","Wall2","Wall3","Wall4","Turret","Turret2","Turret3","Turret4","Market","Depot","Library","Detector","MercCenter","Repository","Mine","Mine2"};

    [MenuItem("Nightfall/Bake command portraits")]
    public static void Bake()
    {
        Directory.CreateDirectory("Assets/Hunt/Resources/Portraits");
        foreach (string name in new[]{"Hunter","Runner","Wall","Generator","Turret","Shop"})
            Shoot(name,"Assets/Hunt/Resources/Portraits/"+name+".png",256);
        AssetDatabase.Refresh();
    }
    /// <summary>Build menu tiles, one for every tier model.</summary>
    [MenuItem("Nightfall/Bake structure icons")]
    public static void BakeStructures()
    {
        foreach (string name in structures) if (HuntArt.Exists(name)) Shoot(name,Icons+"b_"+name+".png",192);
        AssetDatabase.Refresh();
    }
    /// <summary>Match setup thumbnails, painted exactly like the minimap.</summary>
    [MenuItem("Nightfall/Bake arena thumbnails")]
    public static void BakeArenas()
    {
        const BindingFlags all=BindingFlags.Static|BindingFlags.NonPublic|BindingFlags.Public;
        var sectors=(Rect[])typeof(Hunt).GetField("sectors",all).GetValue(null);
        var paint=typeof(Hunt).GetMethod("Paint",all);
        for (int i=0;i<sectors.Length;i++)
        {
            World.SetArena(i+1);
            var image=(Texture2D)paint.Invoke(null,new object[]{sectors[i],Mathf.Clamp(Mathf.RoundToInt(420/Mathf.Max(sectors[i].width,sectors[i].height)),2,8)});
            File.WriteAllBytes(Icons+"arena"+(i+1)+".png",image.EncodeToPNG());
            Object.DestroyImmediate(image);
        }
        World.SetArena(1);
        AssetDatabase.Refresh();
    }
    static void Shoot(string name,string path,int size)
    {
        var scene=new PreviewRenderUtility();
        // The renderer draws the fog of war over every camera. Declare this stage seen.
        var fog=Shader.GetGlobalTexture("_HuntFog");var haze=Shader.GetGlobalVector("_HHaze");
        Shader.SetGlobalTexture("_HuntFog",Texture2D.whiteTexture);Shader.SetGlobalVector("_HHaze",Vector4.zero);
        try
        {
            var model=HuntArt.Spawn(name,Vector3.zero);
            scene.AddSingleGO(model);
            model.transform.rotation=Quaternion.Euler(0,145,0);
            var bounds=Hunt.Tight(model);
            var cam=scene.camera;
            cam.orthographic=true;cam.nearClipPlane=.1f;cam.farClipPlane=40;
            cam.orthographicSize=bounds.extents.magnitude*1.2f;
            cam.transform.rotation=Quaternion.Euler(30,0,0);
            cam.transform.position=bounds.center-10*cam.transform.forward;
            cam.clearFlags=CameraClearFlags.SolidColor;
            cam.backgroundColor=new Color(.03f,.10f,.125f,1);
            scene.lights[0].intensity=2.4f;
            scene.lights[0].transform.rotation=Quaternion.Euler(42,30,0);
            scene.lights[1].intensity=2;
            scene.lights[1].color=new Color(.24f,.92f,1);
            scene.lights[1].transform.rotation=Quaternion.Euler(12,210,0);
            scene.ambientColor=new Color(.48f,.54f,.63f);
            Texture2D Picture(int side)
            {
                scene.BeginStaticPreview(new Rect(0,0,side,side));
                scene.Render(true);
                return scene.EndStaticPreview();
            }
            // Measure the silhouette first, then frame it: every icon fills its tile alike.
            var probe=Picture(128);var pixels=probe.GetPixels32();var empty=pixels[0];
            int left=128,right=-1,low=128,high=-1;
            for(int i=0;i<pixels.Length;i++)
            {
                var c=pixels[i];
                if(Mathf.Abs(c.r-empty.r)+Mathf.Abs(c.g-empty.g)+Mathf.Abs(c.b-empty.b)<14)continue;
                int x=i%128,y=i/128;left=Mathf.Min(left,x);right=Mathf.Max(right,x);low=Mathf.Min(low,y);high=Mathf.Max(high,y);
            }
            Object.DestroyImmediate(probe);
            if(right>=left)
            {
                float unit=cam.orthographicSize/64;
                float wide=(right-left+1)*unit*.5f,tall=(high-low+1)*unit*.5f;
                cam.transform.position+=cam.transform.right*((left+right+1)*.5f-64)*unit+cam.transform.up*((low+high+1)*.5f-64)*unit;
                // Boxes fill the corners where the hotkey sits, so they get a little more air than towers.
                cam.orthographicSize=Mathf.Max(wide,tall,Mathf.Sqrt(wide*wide+tall*tall)*.82f)/.88f;
            }
            var image=Picture(size);
            File.WriteAllBytes(path,image.EncodeToPNG());
            Object.DestroyImmediate(image);
        }
        finally
        {
            scene.Cleanup();
            if(fog)Shader.SetGlobalTexture("_HuntFog",fog);
            Shader.SetGlobalVector("_HHaze",haze);
        }
    }
}
