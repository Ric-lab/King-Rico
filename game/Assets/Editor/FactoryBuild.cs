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
            CheckLine();
            LookTest.Pipeline();
            Settings();
            if(AssetDatabase.IsValidFolder(Dir+"/Meshes"))AssetDatabase.DeleteAsset(Dir+"/Meshes");
            Directory.CreateDirectory(Dir);Directory.CreateDirectory(Dir+"/Meshes");Directory.CreateDirectory("Assets/Scenes");AssetDatabase.Refresh();
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var game=Build();
            EditorSceneManager.SaveScene(scene,ScenePath);
            AssetDatabase.SaveAssets();
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(ScenePath,true)};
            Debug.Log("KR_SCENE saved "+ScenePath);
            if(System.Environment.GetEnvironmentVariable("KR_SHOT")=="1"){for(int k=1;k<=4;k++)Shot(game,k);}
            if(System.Environment.GetEnvironmentVariable("KR_NOBUILD")=="1"){EditorApplication.Exit(0);return;}
            var report=BuildPipeline.BuildPlayer(new[]{ScenePath},Path.Combine(Out,"Web"),BuildTarget.WebGL,BuildOptions.None);
            Debug.Log("KR_BUILD "+report.summary.result+" size="+report.summary.totalSize+" errors="+report.summary.totalErrors);
            EditorApplication.Exit(report.summary.result==UnityEditor.Build.Reporting.BuildResult.Succeeded?0:1);
        }catch(System.Exception e){Debug.LogError("KR_FAIL "+e);EditorApplication.Exit(1);}
    }

    // Exercise the actual save format, including reloads mid-claw and mid-press.
    static void CheckLine(){
        foreach(int taps in new[]{1,7,8,17,32,40,99}){
            var sim=new LineSim();
            for(int i=0;i<taps;i++)if(!sim.Tap())throw new System.Exception("Tap refused");
            if(!sim.crushing)throw new System.Exception("First tap delayed");
            for(int i=0;i<200&&!sim.Idle;i++){
                sim.Advance(LineSim.Cycle);
                if(i%5==2){
                    string json=JsonUtility.ToJson(sim.Save());
                    sim=new LineSim();
                    sim.Load(JsonUtility.FromJson<LineSim.Saved>(json));
                }
            }
            int total=0;
            foreach(var count in sim.stock)total+=count;
            if(!sim.Idle||sim.tray!=taps%2||sim.rack!=taps/2%4||total!=taps/8)
                throw new System.Exception("Line lost goods at "+taps);
            if(taps>=32&&(!sim.Build()||sim.Build()||!sim.built))
                throw new System.Exception("Wheel recipe failed");
            if(taps<32&&sim.CanBuild)throw new System.Exception("Early wheel");
        }
        var line=new LineSim();
        for(int i=0;i<20;i++)line.Manual();
        if(line.shop.pending!=4||line.shop.tokens!=0)throw new System.Exception("Token cadence");
        line.shop.Collect();
        if(!line.shop.Buy(0)||!line.shop.Buy(1)||line.shop.Buy(2))throw new System.Exception("Upgrade price");
        if(!line.Blast()||line.Blast())throw new System.Exception("Blast cooldown");
        var resumed=new LineSim();
        resumed.Load(JsonUtility.FromJson<LineSim.Saved>(JsonUtility.ToJson(line.Save())));
        if(resumed.shop.cooldown<=0||resumed.shop.speed!=1||resumed.shop.motor!=1)throw new System.Exception("Workshop save");
        for(int i=0;i<8;i++)resumed.Manual();
        for(int i=0;i<60;i++)resumed.Advance(LineSim.Cycle);
        if(!resumed.Build()||resumed.shop.speed!=0||resumed.shop.motor!=1||resumed.shop.stage!=2)throw new System.Exception("Workshop reset");
        resumed.Auto(1.8f);
        if(!resumed.crushing||resumed.shop.clicks!=3)throw new System.Exception("Auto feed");
        Debug.Log("KR_LINE save and production checks passed");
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
        if(name=="KR_Sky"){
            m=new Material(Shader.Find("KR/Sky")){name=name};
            m.SetColor("_Bottom",Hex("bfe6ff"));m.SetColor("_Top",Hex("2f8bff"));m.SetFloat("_Y0",2);m.SetFloat("_Y1",12);
            return mats[name]=Save(m,$"{Dir}/{name}.mat");
        }
        m=Make(name,Shader.Find("KR/Toy"));
        return mats[name]=Save(m,$"{Dir}/{name}.mat");
    }
    static TMP_FontAsset Font(out Material hud,out Material label,out Material pop,out Material plain){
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
        plain=Variant("Text Plain",Color.clear,0,false);
        return fa;
    }

    // LineGame.Spawn binds the embedded material names through FactoryPalette.
    static void CheckSilverOre(GameObject ore){
        var renderers=ore.GetComponentsInChildren<MeshRenderer>(true);
        if(renderers.Length!=1)throw new System.Exception("RawOre needs a single mesh");
        var names=new HashSet<string>();
        foreach(var m in renderers[0].sharedMaterials){
            if(!m||!Looks.ContainsKey(Clean(m.name)))throw new System.Exception("RawOre material missing from palette");
            names.Add(Clean(m.name));
        }
        if(!names.SetEquals(new[]{"KR_Basalt","KR_SilverOre"}))throw new System.Exception("RawOre needs basalt and silver");
        var mesh=renderers[0].GetComponent<MeshFilter>().sharedMesh;
        if(mesh.subMeshCount!=2||mesh.triangles.Length>4500)throw new System.Exception("RawOre mesh budget exceeded");
        var toy=Shader.Find("KR/Toy");
        if(!toy||toy.FindPropertyIndex("_SilverFilm")<0||ShaderUtil.ShaderHasError(toy))
            throw new System.Exception("KR/Toy silver film unavailable");
        Debug.Log("KR_SILVER RawOre materials OK, triangles="+mesh.triangles.Length/3);
    }

    // ---------- Scene ----------
    static FactoryGame Build(){
        var font=Font(out var textHud,out var textLabel,out var textPop,out var textPlain);
        var world=new GameObject("World").transform;
        var factoryModel=FactoryLook.Import("Assets/Models/Factory.fbx",true);
        var coinModel=FactoryLook.Import("Assets/Models/Coin.fbx",false);
        var goods=new List<GameObject>();
        foreach(var n in new[]{"RawOre","CleanOre","Bar","Piece0","Piece1","Piece2","Piece3"})goods.Add(FactoryLook.Import($"Assets/Models/{n}.fbx",false));
        CheckSilverOre(goods[0]);
        var factory=(GameObject)PrefabUtility.InstantiatePrefab(factoryModel);factory.transform.SetParent(world,false);
        PrefabUtility.UnpackPrefabInstance(factory,PrefabUnpackMode.OutermostRoot,InteractionMode.AutomatedAction);
        Regroup(factory.transform);
        var marks=new Dictionary<string,Transform>();
        foreach(var t in factory.GetComponentsInChildren<Transform>())if(t.GetComponent<MeshFilter>()==null&&t!=factory.transform)marks[Clean(t.name)]=t;
        Vector3 M(string n)=>marks.TryGetValue(n,out var t)?t.position:Vector3.zero;
        var colliders=new List<Collider>();
        foreach(var r in factory.GetComponentsInChildren<MeshRenderer>()){
            var ms=r.sharedMaterials;for(int i=0;i<ms.Length;i++)ms[i]=Mat(Clean(ms[i]?ms[i].name:"?"));r.sharedMaterials=ms;
            bool sky=Clean(r.name)=="Sky";
            r.shadowCastingMode=sky?ShadowCastingMode.Off:ShadowCastingMode.On;r.receiveShadows=!sky;
            var mc=r.gameObject.AddComponent<MeshCollider>();mc.sharedMesh=r.GetComponent<MeshFilter>().sharedMesh;colliders.Add(mc);
        }
        Lights(world,M("KeyFrom")-M("KeyOrigin"));
        // Coins already resting in each stage's chest, settled with physics once and then frozen.
        foreach(Transform st in factory.transform){
            if(!st.name.StartsWith("Stage"))continue;
            string k=st.name.Substring(5);
            Transform chest=null;foreach(Transform m in st)if(Clean(m.name).EndsWith("_chest"))chest=m;
            if(chest!=null)Decor(chest,coinModel,M($"S{k}_Drop_Chest"),int.Parse(k));
        }
        foreach(var c in colliders)Object.DestroyImmediate(c);
        // Draw calls: the park is static; every stage module is merged per material (except its moving parts),
        // because modules sink and rise when the stage changes.
        foreach(Transform t in factory.transform){
            if(t.name.StartsWith("Stage")||t.name=="Line"){foreach(Transform m in t)Merge(m);}
            else foreach(var r in t.GetComponentsInChildren<MeshRenderer>())GameObjectUtility.SetStaticEditorFlags(r.gameObject,StaticEditorFlags.BatchingStatic);
        }
        Reflections();
        Post(world);
        Transform cam1=null;foreach(var t in factory.GetComponentsInChildren<Transform>())if(Clean(t.name)=="S1_Cam")cam1=t;
        var cam=MakeCamera(cam1?cam1.position:Vector3.zero,(M("CamDirB")-M("CamDirA")).normalized);

        var es=new GameObject("EventSystem");es.AddComponent<EventSystem>();es.AddComponent<StandaloneInputModule>();
        var game=new GameObject("Game").AddComponent<FactoryGame>();
        game.oreConveyor=FactoryLook.Import("Assets/Models/OreConveyor.fbx",false);
        game.royalCannon=FactoryLook.Import("Assets/Models/RoyalCannon.fbx",false);
        game.cannonOres=new GameObject[5];
        game.cannonOres[0]=goods[0];
        for(int i=1;i<5;i++)game.cannonOres[i]=FactoryLook.Import($"Assets/Models/RawOre{i+1:00}.fbx",false);
        game.cleanSilver=new[]{goods[1],FactoryLook.Import("Assets/Models/CleanOre02.fbx",false),
            FactoryLook.Import("Assets/Models/CleanOre03.fbx",false)};
        game.factory=factory.transform;game.cam=cam;game.coinModel=coinModel;game.goods=goods.ToArray();
        game.toy=Shader.Find("KR/Toy");game.glow=Shader.Find("KR/Glow");
        game.font=font;game.textHud=textHud;game.textLabel=textLabel;game.textPop=textPop;game.textPlain=textPlain;
        return game;
    }

    // The FBX is flat (nested transforms break with baked axes). Rebuild the tree from the names:
    // "S1_M2_belt__BeltCleat" goes under the group "S1_M2_belt" and becomes "BeltCleat"; every "S1_..." goes under "Stage1".
    static void Regroup(Transform factory){
        var all=new List<Transform>();foreach(Transform t in factory)all.Add(t);
        var groups=new Dictionary<string,Transform>();foreach(var t in all)if(!Clean(t.name).Contains("__"))groups[Clean(t.name)]=t;
        foreach(var t in all){
            var n=Clean(t.name);int i=n.IndexOf("__");if(i<0)continue;
            if(groups.TryGetValue(n.Substring(0,i),out var g)){t.SetParent(g,true);t.name=n.Substring(i+2);}
        }
        foreach(var t in all){
            if(t.parent!=factory)continue;
            var n=Clean(t.name);
            if(n.Length>2&&n[0]=='S'&&char.IsDigit(n[1])&&n[2]=='_'&&groups.TryGetValue("Stage"+n[1],out var st))t.SetParent(st,true);
            else if(n.StartsWith("L_")&&groups.TryGetValue("Line",out var ln))t.SetParent(ln,true);
        }
    }

    // Parts that move at run time keep their own renderers; everything else in a module becomes one mesh per material.
    static readonly HashSet<string> Moving=new(){"BeltCleat","BeltRoller","Pusher","PusherStripe","DrumSkin","DrumStar","Cannon","CannonMouth","CannonRing",
        "CrushRoller","ClawCarriage","ClawHead","ClawJawA","ClawJawB","LavaSurface","OvenDoor","OvenPress","PaintNozzle","PaintPlate",
        "WheelRim","Gondola","PlotSocket0","PlotSocket1","PlotSocket2","PlotSocket3"};
    static int merged;
    static void Merge(Transform module){
        var groups=new Dictionary<Material,List<CombineInstance>>();var doomed=new List<GameObject>();
        foreach(var r in module.GetComponentsInChildren<MeshRenderer>()){
            var n=Clean(r.name);if(Moving.Contains(n))continue;
            if(r.GetComponentInParent<PileTag>(true)!=null)continue;
            var mf=r.GetComponent<MeshFilter>();var mesh=mf.sharedMesh;
            for(int i=0;i<mesh.subMeshCount;i++){
                var m=r.sharedMaterials[Mathf.Min(i,r.sharedMaterials.Length-1)];
                if(!groups.TryGetValue(m,out var list))groups[m]=list=new List<CombineInstance>();
                list.Add(new CombineInstance{mesh=mesh,subMeshIndex=i,transform=module.worldToLocalMatrix*r.transform.localToWorldMatrix});
            }
            doomed.Add(r.gameObject);
        }
        foreach(var (m,list) in groups){
            var mesh=new Mesh{name=Clean(module.name)+" "+m.name,indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};
            mesh.CombineMeshes(list.ToArray(),true,true);mesh.RecalculateBounds();
            AssetDatabase.CreateAsset(mesh,$"{Dir}/Meshes/{mesh.name}.asset");
            var go=new GameObject(m.name);go.transform.SetParent(module,false);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=m;
            r.shadowCastingMode=ShadowCastingMode.On;r.receiveShadows=true;merged++;
        }
        foreach(var g in doomed){
            // Keep any child that is not merged (markers, moving parts) by lifting it out first.
            for(int i=g.transform.childCount-1;i>=0;i--)g.transform.GetChild(i).SetParent(module,true);
            Object.DestroyImmediate(g);
        }
    }

    static void Lights(Transform world,Vector3 from){
        var key=new GameObject("Key").AddComponent<Light>();key.transform.SetParent(world);
        key.type=LightType.Directional;key.color=Hex("fff2dc");key.intensity=1.3f;key.shadows=LightShadows.Soft;key.shadowStrength=.8f;key.shadowBias=.02f;key.shadowNormalBias=.25f;
        key.transform.rotation=Quaternion.LookRotation(-from.normalized);
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=Hex("d6ecff");RenderSettings.ambientEquatorColor=Hex("bcdcf0");RenderSettings.ambientGroundColor=Hex("8cc46a");
        RenderSettings.fog=false;RenderSettings.skybox=null;
    }

    // Coins already resting in the machines when the game opens, settled once here with physics and then
    // frozen as plain meshes: the running game has no physics.
    const int PileCoins=96;
    static void Decor(Transform chest,GameObject coinModel,Vector3 at,int seed){
        var coinMat=Mat("KR_Coin");var starMat=Mat("KR_CoinStar");var edgeMat=Mat("KR_CoinEdge");
        // The well of the chest: coins must rest inside it (or on top of the heap), never inside a wall.
        Bounds inner=default,outer=default;float rimTop=float.MinValue;bool haveInner=false,haveOuter=false;
        foreach(var cr in chest.GetComponentsInChildren<MeshRenderer>()){
            var cn=Clean(cr.name);
            if(cn.EndsWith("ChestInner")){inner=cr.bounds;haveInner=true;}
            if(cn.EndsWith("ChestRim"))rimTop=Mathf.Max(rimTop,cr.bounds.max.y);
            if(!haveOuter){outer=cr.bounds;haveOuter=true;}else outer.Encapsulate(cr.bounds);
        }
        var holder=new GameObject("Resting Coins").transform;holder.SetParent(chest,false);
        var bodies=new List<Rigidbody>();
        var r=new System.Random(seed);
        for(int i=0;i<PileCoins;i++){
            var go=(GameObject)PrefabUtility.InstantiatePrefab(coinModel);go.transform.SetParent(holder,true);
            PrefabUtility.UnpackPrefabInstance(go,PrefabUnpackMode.Completely,InteractionMode.AutomatedAction);
            go.transform.position=at+new Vector3(((float)r.NextDouble()-.5f)*.95f,i*.045f,((float)r.NextDouble()-.5f)*.5f);
            go.transform.rotation=Quaternion.Euler((float)r.NextDouble()*50-25,(float)r.NextDouble()*360,(float)r.NextDouble()*50-25);
            foreach(var mr in go.GetComponentsInChildren<MeshRenderer>()){
                var ms=mr.sharedMaterials;for(int k=0;k<ms.Length;k++){var n=Clean(ms[k]?ms[k].name:"");ms[k]=n.Contains("Star")?starMat:n.Contains("Edge")?edgeMat:coinMat;}mr.sharedMaterials=ms;
            }
            var mf=go.GetComponentInChildren<MeshFilter>();
            var mc=mf.gameObject.AddComponent<MeshCollider>();mc.sharedMesh=mf.sharedMesh;mc.convex=true;
            var rb=go.AddComponent<Rigidbody>();rb.mass=.01f;rb.linearDamping=.05f;rb.angularDamping=.3f;bodies.Add(rb);
        }
        Physics.simulationMode=SimulationMode.Script;
        for(int i=0;i<480;i++)Physics.Simulate(1/120f);
        Physics.simulationMode=SimulationMode.FixedUpdate;
        int lost=0,walled=0;var kept=new List<Transform>();
        foreach(var b in bodies){
            var bp=b.position;
            bool insideWell=haveInner&&bp.x>inner.min.x+.06f&&bp.x<inner.max.x-.06f&&bp.z>inner.min.z+.06f&&bp.z<inner.max.z-.06f;
            bool inWall=haveInner&&!insideWell&&bp.y<rimTop+.06f;
            bool outside=haveOuter&&(bp.x<outer.min.x||bp.x>outer.max.x||bp.z<outer.min.z||bp.z>outer.max.z);
            if(bp.y<at.y-1.2f||inWall||outside){if(inWall)walled++;else lost++;Object.DestroyImmediate(b.gameObject);continue;}
            var go=b.gameObject;Object.DestroyImmediate(b);
            foreach(var c in go.GetComponentsInChildren<Collider>())Object.DestroyImmediate(c);
            kept.Add(go.transform);
        }
        // The game reveals the pile in child order as the stage fills: lowest coins first, the heap's top last.
        kept.Sort((a,b)=>a.position.y.CompareTo(b.position.y));
        for(int i=0;i<kept.Count;i++)kept[i].SetSiblingIndex(i);
        // Contact occlusion: the coins in the lower part of the well take the darker coin materials.
        float floor=haveInner?inner.max.y:at.y-1;float deepY=floor+(rimTop-floor)*.42f;
        var deep=new Dictionary<Material,Material>{[coinMat]=Mat("KR_CoinDeep"),[starMat]=Mat("KR_CoinStarDeep"),[edgeMat]=Mat("KR_CoinEdgeDeep")};
        foreach(var k in kept){
            if(k.position.y>deepY)continue;
            foreach(var mr in k.GetComponentsInChildren<MeshRenderer>()){var ms=mr.sharedMaterials;for(int q=0;q<ms.Length;q++)if(deep.TryGetValue(ms[q],out var d))ms[q]=d;mr.sharedMaterials=ms;}
        }
        holder.gameObject.AddComponent<PileTag>();
        Debug.Log("KR_DECOR at="+at+" chest="+chest.position+" bounds="+chest.GetComponentInChildren<Renderer>().bounds);
        Debug.Log("KR_DECOR "+chest.name+" coins="+kept.Count+" fell="+lost+" walled="+walled+" rimTop="+rimTop+" inner="+inner);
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
        var vig=Add<Vignette>();vig.intensity.Override(.18f);vig.color.Override(Hex("10204a"));
        EditorUtility.SetDirty(profile);
        var go=new GameObject("Post");go.transform.SetParent(world);var v=go.AddComponent<Volume>();v.isGlobal=true;v.sharedProfile=profile;
    }
    static Camera MakeCamera(Vector3 target,Vector3 dir){
        var go=new GameObject("Camera");go.tag="MainCamera";var cam=go.AddComponent<Camera>();
        cam.fieldOfView=24;cam.transform.position=target+dir*FactoryGame.CamDistance;cam.transform.LookAt(target,Vector3.up);
        cam.nearClipPlane=1;cam.farClipPlane=200;cam.allowHDR=true;cam.allowMSAA=true;
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Hex("7cc2ff");
        go.AddComponent<AudioListener>();
        var d=cam.GetUniversalAdditionalCameraData();d.renderPostProcessing=true;d.antialiasing=AntialiasingMode.SubpixelMorphologicalAntiAliasing;d.antialiasingQuality=AntialiasingQuality.High;d.renderShadows=true;
        return cam;
    }

    // A still of stage k from the game camera, as the game frames it (stage moved onto the park), for checks.
    static void Shot(FactoryGame game,int k){
        Transform root=null;var saved=new Dictionary<Transform,(Vector3,bool)>();
        // Shot 4 is the piece line (?linha=1).
        string want=k==4?"Line":"Stage"+k,camName=k==4?"L_Cam":$"S{k}_Cam";
        foreach(Transform t in game.factory){if(!t.name.StartsWith("Stage")&&t.name!="Line")continue;saved[t]=(t.localPosition,t.gameObject.activeSelf);t.gameObject.SetActive(t.name==want);if(t.name==want)root=t;}
        root.localPosition=Vector3.zero;
        Transform c=null;foreach(var t in root.GetComponentsInChildren<Transform>())if(Clean(t.name)==camName)c=t;
        var cam=game.cam;var dir=-cam.transform.forward;cam.transform.position=c.position+dir*FactoryGame.CamDistance;
        const int W=540,H=1170;
        var rt=new RenderTexture(new RenderTextureDescriptor(W,H,RenderTextureFormat.ARGB32,24){sRGB=true,msaaSamples=4});rt.Create();
        cam.targetTexture=rt;cam.aspect=W/(float)H;
        for(int i=0;i<3;i++)cam.Render();
        RenderTexture.active=rt;var tex=new Texture2D(W,H,TextureFormat.RGB24,false,false);tex.ReadPixels(new Rect(0,0,W,H),0,0);tex.Apply();RenderTexture.active=null;
        File.WriteAllBytes(Path.Combine(Out,$"shot{k}.png"),tex.EncodeToPNG());
        cam.targetTexture=null;
        foreach(var (t,(p,a)) in saved){t.localPosition=p;t.gameObject.SetActive(a);}
        Debug.Log("KR_SHOT "+k);
    }
}
