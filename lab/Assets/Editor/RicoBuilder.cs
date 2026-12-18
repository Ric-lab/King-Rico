using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Builds the committed assets that wire the game: Data/RicoArt.asset (every texture in Art/ with
// its web rectangle from Art/bake.txt, the font and the materials) and Scenes/Main.unity.
// Run it after Tools/bake-art.sh changes the art, from the menu or in batch mode:
//   Unity -batchmode -quit -projectPath lab -executeMethod RicoBuilder.All
public static class RicoBuilder {
    public const string ArtDir="Assets/Art",ArtPath="Assets/Data/RicoArt.asset",ScenePath="Assets/Scenes/Main.unity";
    const string FontPath="Assets/Fonts/Baloo.ttf",SpriteMat="Assets/Materials/RicoSprite.mat",PlateMat="Assets/Materials/RicoPlate.mat";

    [MenuItem("King Rico/Rebuild art and scene")]
    public static void All(){BuildArt();BuildScene();Debug.Log("RICO_BUILT "+ArtPath+" "+ScenePath);}

    // The pieces Art/ and Art/bake.txt describe, sorted by key: textures and web rectangles.
    static List<RicoArt.Piece> Expected(){
        var spots=new Dictionary<string,Rect>();
        foreach(var line in File.ReadAllLines(ArtDir+"/bake.txt")){
            var f=line.Trim().Split(' ');if(f.Length!=5)continue;
            spots[f[0]]=new Rect(P(f[1]),P(f[2]),P(f[3]),P(f[4]));
        }
        var files=new List<string>(Directory.GetFiles(ArtDir,"*.png"));
        files.Sort(System.StringComparer.Ordinal);
        var pieces=new List<RicoArt.Piece>();
        foreach(var file in files){
            string key=Path.GetFileNameWithoutExtension(file);
            var tex=AssetDatabase.LoadAssetAtPath<Texture2D>(ArtDir+"/"+key+".png");
            if(!tex)throw new System.Exception("Cannot load "+file);
            bool placed=spots.TryGetValue(key,out var r);
            pieces.Add(new RicoArt.Piece{key=key,texture=tex,placed=placed,spot=placed?r:default});
            spots.Remove(key);
        }
        // Rectangles without a texture of their own (sym*: geometry of the s/n/m symbol copies).
        foreach(var kv in spots)pieces.Add(new RicoArt.Piece{key=kv.Key,placed=true,spot=kv.Value});
        pieces.Sort((x,y)=>string.CompareOrdinal(x.key,y.key));
        return pieces;
    }
    static float P(string s)=>float.Parse(s,System.Globalization.CultureInfo.InvariantCulture);

    static Material Mat(string path,string shader){
        var m=AssetDatabase.LoadAssetAtPath<Material>(path);
        var s=Shader.Find(shader);
        if(!s)throw new System.Exception("Missing shader "+shader);
        if(!m){m=new Material(s);AssetDatabase.CreateAsset(m,path);}
        else if(m.shader!=s){m.shader=s;EditorUtility.SetDirty(m);}
        return m;
    }

    public static RicoArt BuildArt(){
        var art=AssetDatabase.LoadAssetAtPath<RicoArt>(ArtPath);
        if(!art){art=ScriptableObject.CreateInstance<RicoArt>();AssetDatabase.CreateAsset(art,ArtPath);}
        art.font=AssetDatabase.LoadAssetAtPath<Font>(FontPath);
        if(!art.font)throw new System.Exception("Missing "+FontPath);
        art.sprite=Mat(SpriteMat,"Rico/Sprite");
        art.plate=Mat(PlateMat,"Rico/Plate");
        art.pieces=Expected().ToArray();
        EditorUtility.SetDirty(art);
        AssetDatabase.SaveAssets();
        return art;
    }

    // Why the committed RicoArt no longer matches Art/, or null when it does.
    public static string Stale(){
        var art=AssetDatabase.LoadAssetAtPath<RicoArt>(ArtPath);
        if(!art)return "missing "+ArtPath;
        if(!art.font||!art.sprite||!art.plate)return "missing font or material";
        var want=Expected();
        if(want.Count!=art.pieces.Length)return want.Count+" textures, asset has "+art.pieces.Length;
        for(int i=0;i<want.Count;i++){
            var a=art.pieces[i];var b=want[i];
            if(a.key!=b.key||a.texture!=b.texture||a.placed!=b.placed||a.spot!=b.spot)return "piece "+b.key;
        }
        return null;
    }

    public static void BuildScene(){
        // Open the new scene first: NewScene unloads assets loaded before it.
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        var art=AssetDatabase.LoadAssetAtPath<RicoArt>(ArtPath);
        if(!art)art=BuildArt();
        // 390 x 844 design pixels, y down from the top-left corner, seen by an orthographic camera.
        var go=new GameObject("Main Camera"){tag="MainCamera"};
        go.transform.position=new Vector3(195,-422,-300);
        var cam=go.AddComponent<Camera>();
        cam.orthographic=true;
        cam.orthographicSize=RicoLayout.Height/2;
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=new Color(.1f,.47f,.88f);
        cam.allowHDR=false;
        cam.allowMSAA=false;
        go.AddComponent<AudioListener>();
        var game=go.AddComponent<RicoGame>();
        var so=new SerializedObject(game);
        so.FindProperty("art").objectReferenceValue=art;
        so.FindProperty("sky").objectReferenceValue=Part<RicoSky>(go,"Sky");
        so.FindProperty("hud").objectReferenceValue=Part<RicoHud>(go,"Hud");
        so.FindProperty("reels").objectReferenceValue=Part<RicoReels>(go,"Reels");
        so.FindProperty("winFx").objectReferenceValue=Part<RicoWinFx>(go,"Win FX");
        so.ApplyModifiedPropertiesWithoutUndo();
        if(!game.Wired)throw new System.Exception("Main.unity: RicoGame references not set");
        EditorSceneManager.SaveScene(scene,ScenePath);
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(ScenePath,true)};
    }
    static T Part<T>(GameObject parent,string name) where T:Component{
        var go=new GameObject(name);go.transform.SetParent(parent.transform,false);
        return go.AddComponent<T>();
    }
}
