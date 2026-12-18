using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using System.IO;

public static class RicoProbe {
    public static void Run(){
        V9.Verify();
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        var go=new GameObject("Casino");
        var cam=go.AddComponent<Camera>();
        go.AddComponent<AudioListener>();
        var slot=go.AddComponent<RicoSlot>();
        EditorSceneManager.SaveScene(scene,"Assets/Rico.unity");
        slot.Setup(cam);
        var rt=new RenderTexture(390,844,24);
        cam.targetTexture=rt;
        cam.aspect=390f/844;
        void Capture(string name,float t){
            slot.Frame(t);
            cam.Render();
            RenderTexture.active=rt;
            var frame=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
            frame.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
            frame.Apply();
            File.WriteAllBytes("/output/"+name+".jpg",frame.EncodeToJPG(78));
            Debug.Log("RICO_SHOT "+name);
        }
        Capture("idle",1);
        slot.Spin(new[]{0,10,6,2,2,2,6,8,10},2);
        Capture("rolling",2.37f);
        Capture("stars",4.7f);
        if(!slot.Rolling)throw new System.Exception("early settle");
        slot.Frame(5.7f);
        Capture("win",6.05f);
        if(slot.Credits!=505000||slot.Rolling)throw new System.Exception("invalid win");
        slot.Tap(345,673,6.3f);
        slot.Spin(new[]{0,2,6,8,10,0,2,6,8},7);
        Capture("loss",10);
        if(slot.Credits!=502500||slot.Rolling)throw new System.Exception("invalid loss");
        var danger=new[]{10,2,12,6,12,10,12,0,6};
        if(RicoSlot.PairCue(danger)!=RicoSlot.Cue.Danger ||
           RicoSlot.PairCue(new[]{11,11,11,0,2,6,8,10,0})!=RicoSlot.Cue.None)
            throw new System.Exception("wrong anticipation");
        slot.Spin(danger,11);Capture("danger",13.8f);
        cam.targetTexture=null;
        RenderTexture.active=null;
        EditorSceneManager.OpenScene("Assets/Rico.unity",OpenSceneMode.Single);
        if(System.Environment.GetEnvironmentVariable("RICO_WEB")!="1")return;
        PlayerSettings.productName="King Rico Lab";
        PlayerSettings.defaultWebScreenWidth=390;
        PlayerSettings.defaultWebScreenHeight=844;
        PlayerSettings.WebGL.compressionFormat=WebGLCompressionFormat.Disabled;
        var report=BuildPipeline.BuildPlayer(new[]{"Assets/Rico.unity"},"/output/Web",BuildTarget.WebGL,BuildOptions.None);
        Debug.Log("RICO_BUILD "+report.summary.result);
        if(report.summary.result!=BuildResult.Succeeded)throw new System.Exception("build failed");
    }
}
