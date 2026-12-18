using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using System.IO;

public static class RicoProbe {
    public static void Run(){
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
        slot.Spin(new[]{0,1,0,2,2,2,3,4,1},2);
        Capture("rolling",2.37f);
        Capture("win",3.9f);
        if(slot.Credits!=5002||slot.Rolling)throw new System.Exception("invalid win");
        slot.Tap(345,710,5);
        slot.Spin(new[]{0,1,2,3,4,0,1,3,2},6);
        Capture("loss",8);
        if(slot.Credits!=4977||slot.Rolling)throw new System.Exception("invalid loss");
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
