using UnityEditor;
using UnityEngine;

[InitializeOnLoad]
public static class DeckPreview
{
    static GameObject root;
    static DeckPreview()
    {
        AssemblyReloadEvents.beforeAssemblyReload += Close;
        EditorApplication.playModeStateChanged += state => {
            if (state == PlayModeStateChange.ExitingEditMode) Close();
        };
        UnityEditor.SceneManagement.EditorSceneManager.sceneClosing += (s,remove) => {
            if(root && root.scene == s) Close();
        };
    }

    [MenuItem("Nightfall/Toggle world preview")]
    public static void Toggle()
    {
        if(EditorApplication.isPlayingOrWillChangePlaymode)return;
        if(root){Close();return;}
        Shader.SetGlobalTexture("_HuntVision", Texture2D.whiteTexture);
        World.SetArena(0);
        root=World.Build();
        root.name="Build4 | Preview";
        foreach(Vector2 p in Duel.centers)
            HuntArt.Spawn("Shop",new Vector3(p.x,Duel.H(p),p.y)).transform.SetParent(root.transform,true);
        foreach(var t in root.GetComponentsInChildren<Transform>(true))
            t.gameObject.hideFlags=HideFlags.DontSave | HideFlags.NotEditable;
        EditorWindow.GetWindow<SceneView>().LookAt(new Vector3(128,0,128),Quaternion.Euler(82,0,0),148,true,true);
        SceneView.RepaintAll();
    }

    static void Close()
    {
        if(!root)return;
        foreach(var tile in root.GetComponentsInChildren<MeshFilter>())
            if(!AssetDatabase.Contains(tile.sharedMesh))Object.DestroyImmediate(tile.sharedMesh);
        var deck=root.GetComponentInChildren<MeshRenderer>().sharedMaterial;
        if(deck&&!AssetDatabase.Contains(deck))Object.DestroyImmediate(deck);
        Object.DestroyImmediate(root);
    }
}
