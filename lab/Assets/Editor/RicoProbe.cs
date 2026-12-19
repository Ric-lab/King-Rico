using UnityEngine;
using UnityEngine.UI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using System.IO;

// Batch check of the committed scene: v9 economy, then frames rendered through the canvas at
// 390 x 844 (idle, rolling, antic, win, win2, loss, villain, hold, auto, cameo, tucker), with the
// spin feel checked on the way (anticipation, King moods, hold to auto, touch to stop), then the
// WebGL player if RICO_WEB=1.
public static class RicoProbe {
    public static void Run(){
        V9.Verify();
        // Fixed seed: sky visitors, cameo timing and coin spray repeat on every run.
        Random.InitState(20261218);
        RicoGame.SeedLooks(20261218);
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
        // A prize with anticipation: the pair (3,4) holds the third reel (soft suspense) under gold stars.
        game.Spin(new[]{0,10,6,2,2,2,6,8,10},2);
        Capture("rolling",2.37f);
        float settle=(game.LandTime(1)+game.LandTime(2))/2;
        for(float t=2.4f;t<settle;t+=.05f)game.Frame(t);
        Capture("antic",settle);
        if(!game.Antic||game.Villain)throw new System.Exception("no gold anticipation");
        float pay=game.PayTime;
        for(float t=settle;t<pay+.01f;t+=.05f)game.Frame(t);
        game.Frame(pay+.01f);
        if(game.Antic)throw new System.Exception("anticipation after the third reel");
        Capture("win",pay+.43f);
        Capture("win2",pay+.73f);
        if(game.Credits!=505000||game.Rolling||game.KingMood!=RicoKing.Happy)throw new System.Exception("invalid win");
        float clock=pay+2.2f;
        game.Frame(clock);
        if(game.KingMood!=RicoKing.Idle)throw new System.Exception("King not back to idle");
        game.KeyDown(RicoKey.Plus,clock);
        game.KeyUp(clock+.05f);
        clock+=.8f;
        // A loss without anticipation.
        game.Spin(new[]{0,2,6,8,10,0,2,6,8},clock);
        Capture("loss",clock+3);
        if(game.Credits!=502500||game.Rolling||game.KingMood!=RicoKing.Sad)throw new System.Exception("invalid loss");
        clock+=3.5f;
        // Two Tonys on the top line: red crosses on the third reel.
        game.Spin(new[]{12,12,0,2,5,6,8,10,2},clock);
        float hold=(game.LandTime(1)+game.LandTime(2))/2;
        for(float t=clock;t<hold;t+=.05f)game.Frame(t);
        Capture("villain",hold);
        if(!game.Antic||!game.Villain)throw new System.Exception("no villain anticipation");
        clock=game.PayTime+1;
        for(float t=hold;t<clock;t+=.05f)game.Frame(t);
        // Holding SPIN: the outline fills; at 650 ms auto starts and spins on its own.
        game.Frame(clock);
        game.KeyDown(RicoKey.Spin,clock);
        for(float t=clock;t<clock+.4f;t+=.05f)game.Frame(t);
        Capture("hold",clock+.4f);
        for(float t=clock+.4f;t<clock+.75f;t+=.05f)game.Frame(t);
        game.KeyUp(clock+.75f);
        if(!game.Auto)throw new System.Exception("hold did not start auto");
        for(float t=clock+.75f;t<clock+1.6f;t+=.05f)game.Frame(t);
        Capture("auto",clock+1.6f);
        if(!game.Rolling)throw new System.Exception("auto did not spin");
        // A touch stops auto; the running spin ends normally.
        game.KeyDown(RicoKey.Spin,clock+1.7f);
        game.KeyUp(clock+1.75f);
        if(game.Auto)throw new System.Exception("touch did not stop auto");
        clock+=1.75f;
        for(int i=0;i<200&&game.Rolling;i++){clock+=.05f;game.Frame(clock);}
        clock+=3;game.Frame(clock);
        if(game.Rolling||game.Auto)throw new System.Exception("auto kept spinning");
        // Forest cameos: run the clock until Tony is out, then until Tucker is perched.
        while(!(game.Cameo=="tony"&&game.CameoAge>1.6f)&&clock<160){clock+=.05f;game.Frame(clock);}
        Capture("cameo",clock+.05f);
        while(!(game.Cameo=="tucker"&&game.CameoAge>2.4f)&&clock<340){clock+=.05f;game.Frame(clock);}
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
