using UnityEngine;
using UnityEngine.UI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using System.IO;

// Batch check of the committed scene: v9 economy, then seven frames rendered through the canvas
// at 390 x 844 (idle, rolling, win, win2, loss, cameo, tucker), then the WebGL player if RICO_WEB=1.
public static class RicoProbe {
    public static void Run(){
        V9.Verify();
        // Fixed seed: sky visitors, cameo timing and coin spray repeat on every run.
        Random.InitState(20261218);
        // The committed scene is tested as shipped and reopened unchanged at the end.
        EditorSceneManager.OpenScene(RicoBuilder.ScenePath,OpenSceneMode.Single);
        var game=Object.FindAnyObjectByType<RicoGame>();
        if(!game||!game.Wired)throw new System.Exception("Main.unity: Slot missing or not wired");
        var cam=Camera.main;
        var rt=new RenderTexture(390,844,24);
        cam.targetTexture=rt;
        // No player loop runs here: at the reference size the scaler factor is 1.
        var scaler=Object.FindAnyObjectByType<CanvasScaler>();
        scaler.uiScaleMode=CanvasScaler.ScaleMode.ConstantPixelSize;scaler.scaleFactor=1;
        Canvas.ForceUpdateCanvases();
        game.Setup();
        void Capture(string name,float t){
            game.Frame(t);
            Canvas.ForceUpdateCanvases();
            cam.Render();
            RenderTexture.active=rt;
            var frame=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
            frame.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
            frame.Apply();
            File.WriteAllBytes("/output/"+name+".jpg",frame.EncodeToJPG(78));
            Debug.Log("RICO_SHOT "+name+" view="+((RectTransform)game.transform.parent).rect.size);
        }
        Capture("idle",1);
        game.Spin(new[]{0,10,6,2,2,2,6,8,10},2);
        Capture("rolling",2.37f);
        game.Frame(4.5f);
        Capture("win",4.85f);
        Capture("win2",5.15f);
        if(game.Credits!=505000||game.Rolling)throw new System.Exception("invalid win");
        game.KeyDown(RicoKey.Plus,5.2f);
        game.KeyUp(5.25f);
        game.Spin(new[]{0,2,6,8,10,0,2,6,8},6);
        Capture("loss",9);
        if(game.Credits!=502500||game.Rolling)throw new System.Exception("invalid loss");
        // Forest cameos: run the clock until Tony is out, then until Tucker is perched.
        float clock=9;
        while(!(game.Cameo=="tony"&&game.CameoAge>1.6f)&&clock<80){clock+=.05f;game.Frame(clock);}
        Capture("cameo",clock+.05f);
        while(!(game.Cameo=="tucker"&&game.CameoAge>2.4f)&&clock<260){clock+=.05f;game.Frame(clock);}
        Capture("tucker",clock+.05f);
        if(game.Cameo!="tucker")throw new System.Exception("no cameo");
        cam.targetTexture=null;
        RenderTexture.active=null;
        EditorSceneManager.OpenScene(RicoBuilder.ScenePath,OpenSceneMode.Single);
        if(System.Environment.GetEnvironmentVariable("RICO_WEB")!="1")return;
        // Player settings (name, 390x844, no compression) live in ProjectSettings.asset.
        var report=BuildPipeline.BuildPlayer(new[]{RicoBuilder.ScenePath},"/output/Web",BuildTarget.WebGL,BuildOptions.None);
        Debug.Log("RICO_BUILD "+report.summary.result);
        // The loader recognizes compressed files by their content (decompression fallback), not by the
        // .unityweb suffix: drop it so lab/index.html and the Pages pipeline keep the file names.
        foreach(var f in Directory.GetFiles("/output/Web/Build","*.unityweb"))File.Move(f,f.Substring(0,f.Length-".unityweb".Length));
        foreach(var f in Directory.GetFiles("/output/Web/Build"))Debug.Log("RICO_SIZE file "+Path.GetFileName(f)+" "+new FileInfo(f).Length);
        var assets=new System.Collections.Generic.List<PackedAssetInfo>();
        foreach(var p in report.packedAssets)assets.AddRange(p.contents);
        assets.Sort((a,b)=>b.packedSize.CompareTo(a.packedSize));
        for(int i=0;i<Mathf.Min(15,assets.Count);i++)Debug.Log("RICO_SIZE asset "+assets[i].sourceAssetPath+" "+assets[i].packedSize);
        if(report.summary.result!=BuildResult.Succeeded)throw new System.Exception("build failed");
    }
}
