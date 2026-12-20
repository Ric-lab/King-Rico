using System.Collections.Generic;
using System.IO;
using KingRico.Factory;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.TextCore.LowLevel;
using static KingRico.Factory.FactoryPalette;

// Builds the playable factory: the Blender diorama (Assets/Models/Factory.fbx) lit by KR/Toy, coins resting
// in the machines, the camera and the game object, all saved as assets and a scene, then a WebGL build.
// Run: -executeMethod FactoryBuild.Run   -> Assets/Scenes/Factory.unity and /output/Web (KR_NOBUILD=1 skips the build)
public static class FactoryBuild {
    const string Dir="Assets/Factory";
    const string ScenePath="Assets/Scenes/Factory.unity";
    static readonly string Out=Directory.Exists("/output")?"/output":".";

    public static void Run(){
        try{
            LookTest.Pipeline();
            Settings();
            Directory.CreateDirectory(Dir);Directory.CreateDirectory("Assets/Scenes");
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var game=Build();
            EditorSceneManager.SaveScene(scene,ScenePath);
            AssetDatabase.SaveAssets();
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(ScenePath,true)};
            Debug.Log("KR_SCENE saved "+ScenePath);
            if(System.Environment.GetEnvironmentVariable("KR_NOBUILD")=="1"){EditorApplication.Exit(0);return;}
            var report=BuildPipeline.BuildPlayer(new[]{ScenePath},Path.Combine(Out,"Web"),BuildTarget.WebGL,BuildOptions.None);
            Debug.Log("KR_BUILD "+report.summary.result+" size="+report.summary.totalSize+" errors="+report.summary.totalErrors);
            EditorApplication.Exit(report.summary.result==UnityEditor.Build.Reporting.BuildResult.Succeeded?0:1);
        }catch(System.Exception e){Debug.LogError("KR_FAIL "+e);EditorApplication.Exit(1);}
    }

    static void Settings(){
        // The toy shader carries its own occlusion: screen-space AO would double it.
        var data=AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Settings/Renderer.asset");
        foreach(var f in data.rendererFeatures)if(f is ScreenSpaceAmbientOcclusion)f.SetActive(false);
        EditorUtility.SetDirty(data);
        // Phones: a 2048 shadow map is plenty for one directional light.
        var urp=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/URP.asset");
        var so=new SerializedObject(urp);
        so.FindProperty("m_MainLightShadowmapResolution").intValue=2048;
        so.FindProperty("m_AdditionalLightShadowsSupported").boolValue=false;
        so.ApplyModifiedPropertiesWithoutUndo();
        PlayerSettings.companyName="King Rico";PlayerSettings.productName="Fábrica de Moedas";
        // A small download for phones, as in the slot (lab/Assets/Editor/RicoBuilder.cs): gzip files the
        // loader decompresses itself (GitHub Pages sends no Content-Encoding), stripped code, IL2CPP for size.
        PlayerSettings.WebGL.compressionFormat=WebGLCompressionFormat.Gzip;
        PlayerSettings.WebGL.decompressionFallback=true;
        PlayerSettings.stripEngineCode=true;
        PlayerSettings.SetManagedStrippingLevel(UnityEditor.Build.NamedBuildTarget.WebGL,ManagedStrippingLevel.High);
        PlayerSettings.SetIl2CppCodeGeneration(UnityEditor.Build.NamedBuildTarget.WebGL,UnityEditor.Build.Il2CppCodeGeneration.OptimizeSize);
        PlayerSettings.SplashScreen.show=false;PlayerSettings.SplashScreen.showUnityLogo=false;
        PlayerSettings.WebGL.dataCaching=true;
        PlayerSettings.WebGL.exceptionSupport=WebGLExceptionSupport.ExplicitlyThrownExceptionsOnly;
        PlayerSettings.runInBackground=false;
        AssetDatabase.SaveAssets();
    }

    // ---------- Assets ----------
    static T Save<T>(T obj,string path) where T:Object{
        var old=AssetDatabase.LoadAssetAtPath<Object>(path);
        if(old!=null)AssetDatabase.DeleteAsset(path);
        AssetDatabase.CreateAsset(obj,path);return obj;
    }
    static readonly Dictionary<string,Material> mats=new();
    static Material Mat(string name){
        if(mats.TryGetValue(name,out var m))return m;
        m=Make(name,Shader.Find("KR/Toy"));
        return mats[name]=Save(m,$"{Dir}/{name}.mat");
    }
    static TMP_FontAsset Font(out Material hud,out Material label,out Material pop){
        var ttf=AssetDatabase.LoadAssetAtPath<Font>("Assets/Fonts/Baloo2-ExtraBold.ttf");
        var fa=TMP_FontAsset.CreateFontAsset(ttf,90,10,GlyphRenderMode.SDFAA,2048,2048,AtlasPopulationMode.Dynamic,false);
        fa.name="Baloo2 SDF";
        string chars="";for(char c=' ';c<='~';c++)chars+=c;chars+="ÁÂÃÀÉÊÍÓÔÕÚÇáâãàéêíóôõúç…";
        if(!fa.TryAddCharacters(chars,out var missing))Debug.LogWarning("KR_FONT missing "+missing);
        fa.atlasPopulationMode=AtlasPopulationMode.Static;
        Save(fa,$"{Dir}/Baloo2 SDF.asset");
        var atlas=fa.atlasTextures[0];atlas.name="Baloo2 Atlas";AssetDatabase.AddObjectToAsset(atlas,fa);
        fa.material.name="Baloo2 Material";AssetDatabase.AddObjectToAsset(fa.material,fa);
        EditorUtility.SetDirty(fa);
        Material Variant(string name,Color outline,float width,bool underlay){
            var m=new Material(fa.material){name=name};
            m.SetColor("_OutlineColor",outline);m.SetFloat("_OutlineWidth",width);
            if(underlay){m.EnableKeyword("UNDERLAY_ON");m.SetColor("_UnderlayColor",new Color(.1f,.6f,.15f,.8f));m.SetFloat("_UnderlaySoftness",.6f);m.SetFloat("_UnderlayDilate",.4f);}
            return Save(m,$"{Dir}/{name}.mat");
        }
        hud=Variant("Text HUD",new Color(.1f,0,.2f,.6f),.12f,false);
        label=Variant("Text Label",Hex("0e5a1a"),.18f,false);
        pop=Variant("Text Pop",Hex("0a5a16"),.28f,true);
        return fa;
    }

    // ---------- Scene ----------
    static FactoryGame Build(){
        var font=Font(out var textHud,out var textLabel,out var textPop);
        var world=new GameObject("World").transform;
        var factoryModel=FactoryLook.Import("Assets/Models/Factory.fbx",true);
        var coinModel=FactoryLook.Import("Assets/Models/Coin.fbx",false);
        var factory=(GameObject)PrefabUtility.InstantiatePrefab(factoryModel);factory.transform.SetParent(world,false);
        PrefabUtility.UnpackPrefabInstance(factory,PrefabUnpackMode.OutermostRoot,InteractionMode.AutomatedAction);
        var marks=new Dictionary<string,Transform>();
        foreach(var t in factory.GetComponentsInChildren<Transform>())if(t.GetComponent<MeshFilter>()==null&&t!=factory.transform)marks[t.name]=t;
        Vector3 M(string n)=>marks.TryGetValue(n,out var t)?t.position:Vector3.zero;
        var colliders=new List<Collider>();
        foreach(var r in factory.GetComponentsInChildren<MeshRenderer>()){
            var ms=r.sharedMaterials;for(int i=0;i<ms.Length;i++)ms[i]=Mat(Clean(ms[i]?ms[i].name:"?"));r.sharedMaterials=ms;
            r.shadowCastingMode=ShadowCastingMode.On;r.receiveShadows=true;
            // Belt parts move, so they stay out of static batching.
            GameObjectUtility.SetStaticEditorFlags(r.gameObject,r.name.StartsWith("BeltB")||r.name.StartsWith("Cannon")?0:StaticEditorFlags.BatchingStatic);
            var mc=r.gameObject.AddComponent<MeshCollider>();mc.sharedMesh=r.GetComponent<MeshFilter>().sharedMesh;colliders.Add(mc);
        }
        Lights(world,M("KeyFrom")-M("KeyOrigin"));
        Decor(world,coinModel,M);
        foreach(var c in colliders)Object.DestroyImmediate(c);
        Reflections();
        Post(world);
        var cam=MakeCamera(M("CamTarget"),M("CamFrom"));

        var es=new GameObject("EventSystem");es.AddComponent<EventSystem>();es.AddComponent<StandaloneInputModule>();
        var game=new GameObject("Game").AddComponent<FactoryGame>();
        game.factory=factory.transform;game.cam=cam;game.coinModel=coinModel;
        game.toy=Shader.Find("KR/Toy");game.glow=Shader.Find("KR/Glow");
        game.font=font;game.textHud=textHud;game.textLabel=textLabel;game.textPop=textPop;
        return game;
    }

    static void Lights(Transform world,Vector3 from){
        var key=new GameObject("Key").AddComponent<Light>();key.transform.SetParent(world);
        key.type=LightType.Directional;key.color=Hex("ffeed8");key.intensity=1.25f;key.shadows=LightShadows.Soft;key.shadowStrength=.8f;key.shadowBias=.02f;key.shadowNormalBias=.25f;
        key.transform.rotation=Quaternion.LookRotation(-from.normalized);
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=Hex("cdb8ff");RenderSettings.ambientEquatorColor=Hex("9a82d8");RenderSettings.ambientGroundColor=Hex("5a3a8a");
        RenderSettings.fog=false;RenderSettings.skybox=null;
    }

    // Coins already resting in the machines when the game opens, settled once here with physics and then
    // frozen as plain meshes: the running game has no physics.
    static void Decor(Transform world,GameObject coinModel,System.Func<string,Vector3> M){
        var coinMat=Mat("KR_Coin");var starMat=Mat("KR_CoinStar");
        var holder=new GameObject("Resting Coins").transform;holder.SetParent(world,false);
        var bodies=new List<Rigidbody>();
        void Drop(Vector3 c,Vector2 spread,int count,int seed){
            var r=new System.Random(seed);
            for(int i=0;i<count;i++){
                var go=(GameObject)PrefabUtility.InstantiatePrefab(coinModel);go.transform.SetParent(holder,true);
                PrefabUtility.UnpackPrefabInstance(go,PrefabUnpackMode.Completely,InteractionMode.AutomatedAction);
                go.transform.position=c+new Vector3(((float)r.NextDouble()-.5f)*spread.x,i*.07f,((float)r.NextDouble()-.5f)*spread.y);
                go.transform.rotation=Quaternion.Euler((float)r.NextDouble()*50-25,(float)r.NextDouble()*360,(float)r.NextDouble()*50-25);
                go.transform.localScale=Vector3.one*.72f;
                foreach(var mr in go.GetComponentsInChildren<MeshRenderer>()){
                    var ms=mr.sharedMaterials;for(int k=0;k<ms.Length;k++)ms[k]=Clean(ms[k]?ms[k].name:"").Contains("Star")?starMat:coinMat;mr.sharedMaterials=ms;
                }
                var mf=go.GetComponentInChildren<MeshFilter>();
                var mc=mf.gameObject.AddComponent<MeshCollider>();mc.sharedMesh=mf.sharedMesh;mc.convex=true;
                var rb=go.AddComponent<Rigidbody>();rb.mass=.01f;rb.linearDamping=.05f;rb.angularDamping=.3f;bodies.Add(rb);
            }
        }
        // Tray A keeps its pile at the back, out of the running coins' way; C is full; the cart starts with a heap.
        Drop(M("Drop_A")+new Vector3(.35f,0,.35f),new Vector2(.8f,.8f),12,1);
        Drop(M("Drop_C"),new Vector2(1.2f,1.2f),18,3);
        Drop(M("Drop_Cart"),new Vector2(.8f,.5f),36,5);
        Physics.simulationMode=SimulationMode.Script;
        for(int i=0;i<480;i++)Physics.Simulate(1/120f);
        Physics.simulationMode=SimulationMode.FixedUpdate;
        int lost=0;
        foreach(var b in bodies){
            if(b.position.y<.35f){lost++;Object.DestroyImmediate(b.gameObject);continue;}
            var go=b.gameObject;Object.DestroyImmediate(b);
            foreach(var c in go.GetComponentsInChildren<Collider>())Object.DestroyImmediate(c);
            GameObjectUtility.SetStaticEditorFlags(go,StaticEditorFlags.BatchingStatic);
        }
        Debug.Log("KR_DECOR coins="+(bodies.Count-lost)+" fell="+lost);
    }

    static void Reflections(){
        var cube=Save(Environment(),$"{Dir}/Environment.asset");
        RenderSettings.defaultReflectionMode=DefaultReflectionMode.Custom;RenderSettings.customReflectionTexture=cube;
    }
    static void Post(Transform world){
        var profile=Save(ScriptableObject.CreateInstance<VolumeProfile>(),$"{Dir}/Post.asset");
        T Add<T>() where T:VolumeComponent{var c=profile.Add<T>(true);c.name=typeof(T).Name;AssetDatabase.AddObjectToAsset(c,profile);return c;}
        var bloom=Add<Bloom>();bloom.threshold.Override(1.05f);bloom.intensity.Override(.55f);bloom.scatter.Override(.65f);
        var tone=Add<Tonemapping>();tone.mode.Override(TonemappingMode.Neutral);
        var grade=Add<ColorAdjustments>();grade.contrast.Override(8);grade.saturation.Override(10);grade.postExposure.Override(.1f);
        var vig=Add<Vignette>();vig.intensity.Override(.2f);vig.color.Override(Hex("12002a"));
        EditorUtility.SetDirty(profile);
        var go=new GameObject("Post");go.transform.SetParent(world);var v=go.AddComponent<Volume>();v.isGlobal=true;v.sharedProfile=profile;
    }
    static Camera MakeCamera(Vector3 target,Vector3 from){
        var go=new GameObject("Camera");go.tag="MainCamera";var cam=go.AddComponent<Camera>();
        var dir=(from-target).normalized;
        cam.fieldOfView=24;cam.transform.position=target+dir*36;cam.transform.LookAt(target,Vector3.up);
        cam.nearClipPlane=1;cam.farClipPlane=200;cam.allowHDR=true;cam.allowMSAA=true;
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Hex("3a1070");
        go.AddComponent<AudioListener>();
        var d=cam.GetUniversalAdditionalCameraData();d.renderPostProcessing=true;d.antialiasing=AntialiasingMode.SubpixelMorphologicalAntiAliasing;d.antialiasingQuality=AntialiasingQuality.High;d.renderShadows=true;
        return cam;
    }
}
