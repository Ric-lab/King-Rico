using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.IO;
public static class RicoProbe {
 public static void Capture(){
  Debug.Log("RICO_START "+SystemInfo.graphicsDeviceName);
  var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
  var cam=new GameObject("Camera").AddComponent<Camera>();
  cam.orthographic=true;
  cam.orthographicSize=2;
  cam.transform.position=new Vector3(0,0,-5);
  cam.clearFlags=CameraClearFlags.SolidColor;
  cam.backgroundColor=new Color(.09f,.26f,.55f);
  var sprite=new GameObject("King Rico").AddComponent<SpriteRenderer>();
  var rt=new RenderTexture(252,300,24);
  cam.targetTexture=rt;
  foreach(string pose in new[]{"master","cheer"}){
   var tex=new Texture2D(2,2);
   if(!tex.LoadImage(File.ReadAllBytes("/poses/"+pose+".png")))throw new System.Exception("pose");
   sprite.sprite=Sprite.Create(tex,new Rect(0,0,tex.width,tex.height),Vector2.one*.5f,Mathf.Max(tex.height/3.8f,tex.width/3.2f));
   cam.Render();
   RenderTexture.active=rt;
   var frame=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
   frame.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
   frame.Apply();
   File.WriteAllBytes("/frames/"+pose+".jpg",frame.EncodeToJPG(80));
   Debug.Log("RICO_SHOT "+pose);
  }
 }
}
