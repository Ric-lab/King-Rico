using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using System.IO;

public static class RicoProbe {
    public static void Run(){
        V9.Verify();
        // Fixed seed: sky visitors, cameo timing and coin spray repeat on every run.
        Random.InitState(20261218);
        var stale=RicoBuilder.Stale();
        if(stale!=null)throw new System.Exception("Data/RicoArt.asset is out of date ("+stale+"): run RicoBuilder.All");
        // The committed scene is tested as shipped; the pooled renderers made here are discarded below.
        EditorSceneManager.OpenScene(RicoBuilder.ScenePath,OpenSceneMode.Single);
        var game=Object.FindAnyObjectByType<RicoGame>();
        var cam=game.GetComponent<Camera>();
        game.Setup(cam);
        var rt=new RenderTexture(390,844,24);
        cam.targetTexture=rt;
        cam.aspect=390f/844;
        void Capture(string name,float t){
            game.Frame(t);
            cam.Render();
            RenderTexture.active=rt;
            var frame=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
            frame.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
            frame.Apply();
            File.WriteAllBytes("/output/"+name+".jpg",frame.EncodeToJPG(78));
            Debug.Log("RICO_SHOT "+name);
        }
        Capture("idle",1);
        game.Spin(new[]{0,10,6,2,2,2,6,8,10},2);
        Capture("rolling",2.37f);
        game.Frame(4.5f);
        Capture("win",4.85f);
        Capture("win2",5.15f);
        if(game.Credits!=505000||game.Rolling)throw new System.Exception("invalid win");
        game.Tap(345,673,5.2f);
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
        if(report.summary.result!=BuildResult.Succeeded)throw new System.Exception("build failed");
    }
}
