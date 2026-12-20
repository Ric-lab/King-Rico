using System.Collections.Generic;
using System.IO;
using KingRico.Procedural;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.TextCore.LowLevel;
using UnityEngine.UI;

// Coin factory look proof. The diorama and the coin are modeled in Blender (game/Art/factory.py) with baked
// occlusion in the vertex colors; Unity lights them with the KR/Toy shader and settles real coins with physics.
// Run: -executeMethod FactoryLook.Run -> /output/factory.png
public static class FactoryLook {
    const int W=1080,H=2340;
    static readonly string Out=Directory.Exists("/output")?"/output":".";
    static Transform world;
    static TMP_FontAsset font;
    static Camera cam;
    static Canvas hud;
    static readonly Dictionary<string,Transform> marks=new();

    public static void Run(){
        try{
            LookTest.Pipeline();
            Renderer(false);
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var ttf=AssetDatabase.LoadAssetAtPath<Font>("Assets/Fonts/Baloo2-ExtraBold.ttf");
            font=TMP_FontAsset.CreateFontAsset(ttf,90,10,GlyphRenderMode.SDFAA,1024,1024,AtlasPopulationMode.Dynamic,true);
            Build();
            Render(Path.Combine(Out,"factory.png"));
            Debug.Log("KR_FACTORY done");
        }catch(System.Exception e){Debug.LogError("KR_FAIL "+e);EditorApplication.Exit(1);}
    }
    // The toy look carries its own occlusion; screen-space AO would double it.
    static void Renderer(bool ssao){
        var data=AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Settings/Renderer.asset");
        foreach(var f in data.rendererFeatures)if(f is ScreenSpaceAmbientOcclusion)f.SetActive(ssao);
    }

    // ---------- Palette: the single source of color for this scene ----------
    static Color Hex(string h,float k=1){ColorUtility.TryParseHtmlString("#"+h,out var c);return new Color(c.r*k,c.g*k,c.b*k,c.a);}
    struct Look{public string c,shade;public float spec,gloss,reflect,rim,grad;public Color emit;public bool vc;}
    static Look L(string c,string shade="9e8cdb",float spec=.2f,float gloss=40,float reflect=0,float rim=.25f,float grad=.35f,Color emit=default,bool vc=true)
        =>new Look{c=c,shade=shade,spec=spec,gloss=gloss,reflect=reflect,rim=rim,grad=grad,emit=emit,vc=vc};
    static readonly Dictionary<string,Look> palette=new(){
        ["KR_Floor"]=L("3f1e80","6a5aa8",.15f,30,0,.1f,0),
        ["KR_FloorAlt"]=L("4a2492","6a5aa8",.15f,30,0,.1f,0),
        ["KR_Grout"]=L("1f0d40","6a5aa8",0,8,0,0,0),
        ["KR_Wall"]=L("7330d8","8a7ad0",.1f,20,0,.15f,.45f),
        ["KR_WallAlt"]=L("5d23b8","8a7ad0",.1f,20,0,.15f,.45f),
        ["KR_Gold"]=L("ffc23a","c77a2a",1.1f,60,.55f,.4f,0),
        ["KR_Block"]=L("fbf5ee","a592e2",.15f,24,0,.3f,.4f),
        ["KR_BlockTop"]=L("ffffff","b9abea",.25f,40,0,.3f,0),
        ["KR_Plinth"]=L("8240ea","8a7ad0",.3f,40,0,.25f,0),
        ["KR_Blue"]=L("2f7bff","8da0f0",.4f,50,.1f,.3f,0),
        ["KR_BlueLight"]=L("74bbff","8da0f0",.6f,60,.1f,.3f,0),
        ["KR_BlueDark"]=L("1d56dc","8da0f0",.5f,50,.1f,.35f,0),
        ["KR_Dark"]=L("2d2448","8a7ad0",.4f,40,.1f,.2f,0),
        ["KR_Green"]=L("2fbf45","8fb0c8",.3f,40,0,.3f,0),
        ["KR_GreenLight"]=L("86e872","8fb0c8",.4f,50,0,.3f,0),
        ["KR_Metal"]=L("d9dde9","9aa0c8",1.4f,90,.8f,.4f,0),
        ["KR_Red"]=L("f0344f","b07ab8",.5f,50,.1f,.35f,0),
        ["KR_RedDark"]=L("b81d3b","b07ab8",.5f,50,.1f,.35f,0),
        ["KR_White"]=L("fff7ef","b9abea",.6f,60,.1f,.3f,0),
        ["KR_Cart"]=L("2fc24a","8fb0c8",.5f,50,.1f,.35f,.3f),
        ["KR_CartDark"]=L("17852c","8fb0c8",.4f,40,.1f,.3f,0),
        ["KR_Glow"]=L("6cff7a","ffffff",0,8,0,0,0,Hex("4dff66",2.6f)),
        ["KR_Slot"]=L("ebe2f6","b9abea",.1f,20,0,.2f,0),
        ["KR_SlotMark"]=L("c8b5ea","b9abea",.1f,20,0,.2f,0),
        ["KR_Coin"]=L("ffa21c","d0581a",1.3f,70,.65f,.5f,0,Hex("5a1d00",.5f),false),
        ["KR_CoinStar"]=L("ffd45a","d0681a",1.4f,80,.7f,.5f,0,Hex("6a3000",.5f),false),
    };
    static readonly Dictionary<string,Material> mats=new();
    static Material Mat(string name){
        if(mats.TryGetValue(name,out var m))return m;
        if(!palette.TryGetValue(name,out var l)){Debug.LogWarning("KR_NOMAT "+name);l=L("ff00ff");}
        m=new Material(Shader.Find("KR/Toy")){name=name};
        var c=Hex(l.c);
        m.SetColor("_BaseColor",c);m.SetColor("_ShadeColor",Hex(l.shade));
        m.SetFloat("_Spec",l.spec);m.SetFloat("_Gloss",l.gloss);m.SetFloat("_Reflect",l.reflect);
        m.SetColor("_RimColor",new Color(1,.9f,.8f,l.rim));m.SetFloat("_GradAmount",l.grad);
        m.SetColor("_EmissionColor",l.emit);m.SetFloat("_UseVC",l.vc?1:0);
        mats[name]=m;return m;
    }
    static Material Glow(Color c,int shape,float soft=2){
        var m=new Material(Shader.Find("KR/Glow"));m.SetColor("_Color",c);m.SetFloat("_Shape",shape);m.SetFloat("_Softness",soft);return m;
    }

    // ---------- Scene ----------
    static GameObject coinModel;
    static void Build(){
        world=new GameObject("World").transform;
        var factory=Import("Assets/Models/Factory.fbx",true);
        var go=(GameObject)PrefabUtility.InstantiatePrefab(factory);go.transform.SetParent(world,false);
        foreach(var t in go.GetComponentsInChildren<Transform>())if(t.GetComponent<MeshFilter>()==null&&t!=go.transform)marks[t.name]=t;
        int n=0;
        foreach(var r in go.GetComponentsInChildren<MeshRenderer>()){
            var ms=r.sharedMaterials;for(int i=0;i<ms.Length;i++)ms[i]=Mat(Clean(ms[i]?ms[i].name:"?"));r.sharedMaterials=ms;
            r.shadowCastingMode=ShadowCastingMode.On;r.receiveShadows=true;
            var mc=r.gameObject.AddComponent<MeshCollider>();mc.sharedMesh=r.GetComponent<MeshFilter>().sharedMesh;n++;
        }
        Debug.Log("KR_FACTORY renderers="+n+" marks="+string.Join(",",marks.Keys));
        coinModel=Import("Assets/Models/Coin.fbx",false);
        Lights();
        Coins();
        Settle();
        Flight();
        Labels();
        Hud();
        Post();
        Reflections();
    }
    static string Clean(string n){int i=n.IndexOf('.');return i>0?n.Substring(0,i):n;}
    static GameObject Import(string path,bool readable){
        var imp=(ModelImporter)AssetImporter.GetAtPath(path);
        bool dirty=false;
        void Set<T>(System.Func<T> get,System.Action<T> set,T v){if(!EqualityComparer<T>.Default.Equals(get(),v)){set(v);dirty=true;}}
        Set(()=>imp.isReadable,v=>imp.isReadable=v,true);
        Set(()=>imp.importCameras,v=>imp.importCameras=v,false);
        Set(()=>imp.importLights,v=>imp.importLights=v,false);
        Set(()=>imp.animationType,v=>imp.animationType=v,ModelImporterAnimationType.None);
        Set(()=>imp.importAnimation,v=>imp.importAnimation=v,false);
        Set(()=>imp.importNormals,v=>imp.importNormals=v,ModelImporterNormals.Import);
        Set(()=>imp.preserveHierarchy,v=>imp.preserveHierarchy=v,true);
        Set(()=>imp.materialImportMode,v=>imp.materialImportMode=v,ModelImporterMaterialImportMode.ImportStandard);
        Set(()=>imp.materialLocation,v=>imp.materialLocation=v,ModelImporterMaterialLocation.InPrefab);
        if(dirty)imp.SaveAndReimport();
        return AssetDatabase.LoadAssetAtPath<GameObject>(path);
    }
    static Vector3 M(string name)=>marks.TryGetValue(name,out var t)?t.position:Vector3.zero;

    static void Lights(){
        var key=new GameObject("Key").AddComponent<Light>();key.transform.SetParent(world);
        key.type=LightType.Directional;key.color=Hex("ffeed8");key.intensity=1.25f;key.shadows=LightShadows.Soft;key.shadowStrength=.8f;key.shadowBias=.02f;key.shadowNormalBias=.25f;
        var dir=(M("KeyFrom")-M("KeyOrigin")).normalized;key.transform.rotation=Quaternion.LookRotation(-dir);
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=Hex("cdb8ff");RenderSettings.ambientEquatorColor=Hex("9a82d8");RenderSettings.ambientGroundColor=Hex("5a3a8a");
        RenderSettings.fog=false;RenderSettings.skybox=null;
    }

    // ---------- Coins ----------
    static readonly List<Rigidbody> coins=new();
    static Mesh coinMesh;
    static GameObject Coin(Vector3 pos,Quaternion rot,bool physics){
        var go=(GameObject)PrefabUtility.InstantiatePrefab(coinModel);go.transform.SetParent(world,true);
        PrefabUtility.UnpackPrefabInstance(go,PrefabUnpackMode.Completely,InteractionMode.AutomatedAction);
        go.transform.SetPositionAndRotation(pos,rot);go.transform.localScale=Vector3.one*.82f;
        foreach(var r in go.GetComponentsInChildren<MeshRenderer>()){
            var ms=r.sharedMaterials;for(int i=0;i<ms.Length;i++)ms[i]=Mat(Clean(ms[i]?ms[i].name:"?"));r.sharedMaterials=ms;
            coinMesh??=r.GetComponent<MeshFilter>().sharedMesh;
        }
        if(physics){
            var mf=go.GetComponentInChildren<MeshFilter>();
            var mc=mf.gameObject.AddComponent<MeshCollider>();mc.sharedMesh=mf.sharedMesh;mc.convex=true;
            var rb=go.AddComponent<Rigidbody>();rb.mass=.01f;rb.linearDamping=.05f;rb.angularDamping=.3f;coins.Add(rb);
        }
        return go;
    }
    static void Drop(Vector3 c,Vector2 spread,int count,int seed){
        var r=new System.Random(seed);
        for(int i=0;i<count;i++){
            var p=c+new Vector3(((float)r.NextDouble()-.5f)*spread.x,i*.07f,((float)r.NextDouble()-.5f)*spread.y);
            Coin(p,Quaternion.Euler((float)r.NextDouble()*50-25,(float)r.NextDouble()*360,(float)r.NextDouble()*50-25),true);
        }
    }
    static void Coins(){
        Drop(M("Drop_A"),new Vector2(1.4f,1.3f),22,1);
        Drop(M("Drop_B"),new Vector2(1.2f,1.6f),14,2);
        Drop(M("Drop_C"),new Vector2(1.2f,1.2f),16,3);
        Drop(M("Drop_D"),new Vector2(1.4f,1.2f),7,4);
        Drop(M("Drop_Cart"),new Vector2(.8f,.5f),40,5);
    }
    static void Settle(){
        Physics.simulationMode=SimulationMode.Script;
        for(int i=0;i<480;i++)Physics.Simulate(1/120f);
        Physics.simulationMode=SimulationMode.FixedUpdate;
        int lost=0;foreach(var c in coins)if(c.position.y<.35f){lost++;Object.DestroyImmediate(c.gameObject);}
        Debug.Log("KR_COINS settled="+coins.Count+" fell="+lost);
    }

    // Coins caught mid-flight along the route, each with a light streak behind it.
    static void Flight(){
        var trail=Glow(Hex("ffb020",1.5f),1,2f);var spark=Glow(Hex("ffe9a0",3f),2,4f);
        void Arc(Vector3 a,Vector3 b,float lift,int n,int seed){
            var r=new System.Random(seed);
            for(int i=1;i<=n;i++){
                float t=i/(n+1f);
                Vector3 P(float u)=>Vector3.Lerp(a,b,u)+Vector3.up*(4*u*(1-u))*lift;
                var p=P(t);var vel=(P(t+.02f)-P(t-.02f)).normalized;
                var go=Coin(p,Quaternion.LookRotation(vel)*Quaternion.Euler((float)r.NextDouble()*60,90,(float)r.NextDouble()*360),false);
                Streak(p,vel,.8f,.2f,trail);
                if(r.NextDouble()<.4)Quad("Spark",p+Random(r)*.3f,.22f,spark);
            }
        }
        var A=M("Drop_A");var B=M("Drop_B");var D=M("Drop_D");var cart=M("Drop_Cart");var muzzle=M("Muzzle");
        Arc(muzzle,A+Vector3.down*.4f,0,2,10);
        var edgeA=A+(B-A).normalized*1.3f;edgeA.y=A.y-.4f;
        Arc(edgeA,B+Vector3.down*.3f,.4f,3,11);
        var edgeB=B+(D-B).normalized*1.4f;edgeB.y=B.y-.4f;
        Arc(edgeB,D+Vector3.up*.2f,.4f,3,12);
        var edgeD=D+(cart-D).normalized*1.2f;edgeD.y=D.y-.5f;
        Arc(edgeD,cart+Vector3.up*.3f,.3f,2,13);
        // Sparkles over the full cart.
        var r2=new System.Random(7);
        for(int i=0;i<6;i++)Quad("Spark",cart+Vector3.up*(.4f+(float)r2.NextDouble()*.9f)+new Vector3(((float)r2.NextDouble()-.5f)*1.8f,0,((float)r2.NextDouble()-.5f)*1.2f),.16f+(float)r2.NextDouble()*.16f,spark);
        Quad("CartGlow",cart+Vector3.up*.1f,2.2f,Glow(Hex("3cff5a",.35f),0,3f));
    }
    static Vector3 Random(System.Random r)=>new((float)r.NextDouble()-.5f,(float)r.NextDouble()-.5f,(float)r.NextDouble()-.5f);
    static readonly List<(Transform t,Vector3 dir)> facing=new();
    static void Quad(string name,Vector3 at,float size,Material m){
        var go=GameObject.CreatePrimitive(PrimitiveType.Quad);go.name=name;Object.DestroyImmediate(go.GetComponent<Collider>());
        go.transform.SetParent(world,true);go.transform.position=at;go.transform.localScale=Vector3.one*size;
        go.GetComponent<MeshRenderer>().sharedMaterial=m;go.GetComponent<MeshRenderer>().shadowCastingMode=ShadowCastingMode.Off;
        facing.Add((go.transform,Vector3.zero));
    }
    static void Streak(Vector3 head,Vector3 vel,float length,float width,Material m){
        var go=GameObject.CreatePrimitive(PrimitiveType.Quad);go.name="Streak";Object.DestroyImmediate(go.GetComponent<Collider>());
        go.transform.SetParent(world,true);go.transform.position=head-vel*length/2;go.transform.localScale=new Vector3(length,width,1);
        go.GetComponent<MeshRenderer>().sharedMaterial=m;go.GetComponent<MeshRenderer>().shadowCastingMode=ShadowCastingMode.Off;
        facing.Add((go.transform,vel));
    }
    static void FaceCamera(){
        foreach(var (t,dir) in facing){
            var view=(cam.transform.position-t.position).normalized;
            if(dir==Vector3.zero){t.rotation=Quaternion.LookRotation(-view,cam.transform.up);continue;}
            // Quad x runs along the motion, quad face toward the camera.
            var right=dir;var normal=Vector3.Cross(right,Vector3.Cross(view,right)).normalized;
            if(normal.sqrMagnitude<1e-4f)normal=view;
            t.rotation=Quaternion.LookRotation(-normal,Vector3.Cross(-normal,right));
        }
    }

    // ---------- Labels ----------
    static TextMeshPro Text3D(string name,string s,Vector3 pos,Color c,float size){
        var go=new GameObject(name);go.transform.SetParent(world,false);go.transform.position=pos;
        var t=go.AddComponent<TextMeshPro>();t.font=font;t.text=s;t.color=c;t.alignment=TextAlignmentOptions.Center;
        t.textWrappingMode=TextWrappingModes.NoWrap;t.fontSize=size*10;t.rectTransform.sizeDelta=new Vector2(4,1);
        var m=new Material(font.material);m.SetColor("_OutlineColor",new Color(0,0,0,.35f));m.SetFloat("_OutlineWidth",.12f);t.fontSharedMaterial=m;
        return t;
    }
    static Mesh Pill(Vector2 size,float depth,float bevel){
        var p=new List<Vector2>();foreach(var q in ShapeKit.RoundedRect(size,size.y/2-.001f,12))p.Add(q);
        return ShapeKit.Extrude(p,depth,bevel,"Pill");
    }
    static readonly List<Transform> billboards=new();
    static Material pillMat,pillEdge;
    static void Label(Vector3 at,string value){
        pillMat??=MakeFlat("Pill",Hex("3fd250"),Hex("0d4a14",.25f));pillEdge??=MakeFlat("Pill Edge",Hex("1c8a2e"),Color.black);
        var g=new GameObject("Label").transform;g.SetParent(world,false);g.position=at;billboards.Add(g);
        Child("Pill",Pill(new Vector2(1.15f,.46f),.07f,.025f),pillMat,g,Vector3.zero);
        Child("Pill Edge",Pill(new Vector2(1.22f,.53f),.04f,.015f),pillEdge,g,new Vector3(0,-.03f,.05f));
        var t=Text3D("Value",value,Vector3.zero,Color.white,.34f);t.transform.SetParent(g,false);t.transform.localPosition=new Vector3(0,.01f,-.12f);t.transform.localRotation=Quaternion.identity;
        t.fontSharedMaterial.SetColor("_OutlineColor",Hex("0e5a1a"));t.fontSharedMaterial.SetFloat("_OutlineWidth",.18f);
    }
    static Material MakeFlat(string name,Color c,Color emit){
        var m=new Material(Shader.Find("KR/Toy")){name=name};m.SetColor("_BaseColor",c);m.SetColor("_ShadeColor",new Color(.85f,.85f,.9f));
        m.SetFloat("_Wrap",1);m.SetFloat("_UseVC",0);m.SetFloat("_Spec",.5f);m.SetColor("_EmissionColor",emit);m.SetColor("_RimColor",new Color(1,1,1,.2f));return m;
    }
    static void Child(string name,Mesh mesh,Material m,Transform parent,Vector3 pos){
        var go=new GameObject(name);go.transform.SetParent(parent,false);go.transform.localPosition=pos;
        go.AddComponent<MeshFilter>().sharedMesh=mesh;var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=m;r.shadowCastingMode=ShadowCastingMode.Off;
    }
    static void Pop(Vector3 at,string s){
        var t=Text3D("Pop",s,at,Hex("7dff6a"),.48f);billboards.Add(t.transform);
        var m=t.fontSharedMaterial;m.SetColor("_OutlineColor",Hex("0a5a16"));m.SetFloat("_OutlineWidth",.28f);
        m.EnableKeyword("UNDERLAY_ON");m.SetColor("_UnderlayColor",new Color(.1f,.6f,.15f,.8f));m.SetFloat("_UnderlaySoftness",.6f);m.SetFloat("_UnderlayDilate",.4f);
    }
    static void Labels(){
        Label(M("Label_A"),"$ 30");Label(M("Label_B"),"$ 20");Label(M("Label_C"),"$ 12");Label(M("Label_D"),"$ 8");Label(M("Label_E"),"$ 80");
        var c=M("Drop_Cart");var fwd=(M("CamTarget")-M("CamFrom")).normalized;var right=Vector3.Cross(Vector3.up,fwd).normalized;
        Pop(c+right*-.35f+Vector3.up*1.2f,"$1");Pop(c+right*.85f+Vector3.up*1.6f,"$1");Pop(c+right*.2f+Vector3.up*2.3f,"$1");
    }

    // ---------- HUD ----------
    static Sprite Rounded(int size,int radius){
        var t=new Texture2D(size,size,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
        for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            float dx=Mathf.Max(0,Mathf.Max(radius-x-.5f,x+.5f-(size-radius))),dy=Mathf.Max(0,Mathf.Max(radius-y-.5f,y+.5f-(size-radius)));
            float d=Mathf.Sqrt(dx*dx+dy*dy)-radius;t.SetPixel(x,y,new Color(1,1,1,Mathf.Clamp01(.5f-d)));
        }
        t.Apply();return Sprite.Create(t,new Rect(0,0,size,size),new Vector2(.5f,.5f),100,0,SpriteMeshType.FullRect,new Vector4(radius,radius,radius,radius));
    }
    static void Hud(){
        var canvasGo=new GameObject("HUD");var canvas=canvasGo.AddComponent<Canvas>();canvas.renderMode=RenderMode.ScreenSpaceCamera;canvas.planeDistance=2;hud=canvas;
        var scaler=canvasGo.AddComponent<CanvasScaler>();scaler.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;scaler.referenceResolution=new Vector2(W,H);scaler.matchWidthOrHeight=0;
        var pill=Rounded(128,60);
        RectTransform Panel(string name,Vector2 anchor,Vector2 pos,Vector2 size,Color c,Transform parent=null){
            var go=new GameObject(name,typeof(RectTransform));go.transform.SetParent(parent??canvasGo.transform,false);
            var rt=(RectTransform)go.transform;rt.anchorMin=rt.anchorMax=anchor;rt.pivot=new Vector2(.5f,.5f);rt.anchoredPosition=pos;rt.sizeDelta=size;
            var img=go.AddComponent<Image>();img.sprite=pill;img.type=Image.Type.Sliced;img.color=c;return rt;
        }
        RectTransform Shadowed(string name,Vector2 anchor,Vector2 pos,Vector2 size,Color c,Color under,Transform parent=null){
            Panel(name+" Under",anchor,pos+new Vector2(0,-7),size,under,parent);return Panel(name,anchor,pos,size,c,parent);
        }
        TextMeshProUGUI Text(string s,RectTransform parent,float size,Color c,Vector2 offset=default){
            var go=new GameObject("Text",typeof(RectTransform));go.transform.SetParent(parent,false);
            var rt=(RectTransform)go.transform;rt.anchorMin=Vector2.zero;rt.anchorMax=Vector2.one;rt.offsetMin=rt.offsetMax=Vector2.zero;rt.anchoredPosition=offset;
            var t=go.AddComponent<TextMeshProUGUI>();t.font=font;t.text=s;t.fontSize=size;t.color=c;t.alignment=TextAlignmentOptions.Center;t.textWrappingMode=TextWrappingModes.NoWrap;
            var m=new Material(font.material);m.SetColor("_OutlineColor",new Color(.1f,0,.2f,.6f));m.SetFloat("_OutlineWidth",.12f);t.fontSharedMaterial=m;
            return t;
        }
        // Stage and progress.
        var stage=Shadowed("Stage",new Vector2(.5f,1),new Vector2(0,-92),new Vector2(230,58),Hex("8a3cf0"),Hex("4a148c"));Text("Fase 3",stage,38,Color.white);
        var bar=Shadowed("Progress",new Vector2(.5f,1),new Vector2(0,-158),new Vector2(440,52),Hex("2a0f4a"),Hex("12052a"));
        var fill=Panel("Fill",new Vector2(0,.5f),new Vector2(6+150,0),new Vector2(300,40),Hex("ffc21a"),bar);fill.pivot=new Vector2(.5f,.5f);
        Text("350 / 800",bar,32,Color.white);
        // Wallet.
        var money=Shadowed("Money",new Vector2(1,1),new Vector2(-165,-92),new Vector2(270,70),Hex("1c0a33",.92f),Hex("0b0418"));Text("1.250",money,42,Hex("ffd34d"),new Vector2(22,0));
        var gems=Shadowed("Gems",new Vector2(1,1),new Vector2(-165,-178),new Vector2(270,70),Hex("1c0a33",.92f),Hex("0b0418"));Text("50",gems,42,Hex("8fe3ff"),new Vector2(22,0));
        var ci=Panel("Coin Icon",new Vector2(0,.5f),new Vector2(36,0),new Vector2(62,62),Hex("ff9e1a"),money);var cs=Panel("Coin Face",new Vector2(.5f,.5f),Vector2.zero,new Vector2(44,44),Hex("ffd04a"),ci);Text("$",cs,32,Hex("b35a00"),new Vector2(0,2));
        var gi=Panel("Gem Icon",new Vector2(0,.5f),new Vector2(36,0),new Vector2(44,44),Hex("44d2ff"),gems);gi.localRotation=Quaternion.Euler(0,0,45);var gim=gi.GetComponent<Image>();gim.sprite=Rounded(128,24);gim.type=Image.Type.Simple;
        foreach(var p in new[]{money,gems}){var plus=Panel("Plus",new Vector2(1,.5f),new Vector2(-30,0),new Vector2(44,44),Hex("3fd250"),p);Text("+",plus,40,Color.white,new Vector2(0,3));}
        var menu=Shadowed("Menu",new Vector2(0,1),new Vector2(84,-96),new Vector2(92,92),Hex("3a8bff"),Hex("1d4fb8"));Text("≡",menu,60,Color.white);
        // Bottom: rate panel, drop button, upgrades.
        var drop=Shadowed("Drop",new Vector2(.5f,0),new Vector2(0,180),new Vector2(400,160),Hex("8a3cf0"),Hex("4a148c"));
        Text("SOLTAR",drop,62,Color.white,new Vector2(0,20));Text("1,4 moeda/s",drop,32,Hex("ffe08a"),new Vector2(0,-40));
        var up1=Shadowed("Valor",new Vector2(0,0),new Vector2(140,180),new Vector2(210,140),Hex("2f8cff"),Hex("1a4fb0"));Text("VALOR",up1,38,Color.white,new Vector2(0,24));
        var p1=Panel("Price",new Vector2(.5f,.5f),new Vector2(0,-28),new Vector2(130,44),Hex("3fd250"),up1);Text("$ 50",p1,30,Color.white);
        var up2=Shadowed("Rapido",new Vector2(1,0),new Vector2(-140,180),new Vector2(210,140),Hex("2f8cff"),Hex("1a4fb0"));Text("RÁPIDO",up2,38,Color.white,new Vector2(0,24));
        var p2=Panel("Price",new Vector2(.5f,.5f),new Vector2(0,-28),new Vector2(130,44),Hex("3fd250"),up2);Text("$ 75",p2,30,Color.white);
    }

    // ---------- Post, reflections, capture ----------
    static void Post(){
        var profile=ScriptableObject.CreateInstance<VolumeProfile>();
        var bloom=profile.Add<Bloom>(true);bloom.threshold.Override(1.05f);bloom.intensity.Override(.55f);bloom.scatter.Override(.65f);
        var tone=profile.Add<Tonemapping>(true);tone.mode.Override(TonemappingMode.Neutral);
        var grade=profile.Add<ColorAdjustments>(true);grade.contrast.Override(8);grade.saturation.Override(10);grade.postExposure.Override(.1f);
        var vig=profile.Add<Vignette>(true);vig.intensity.Override(.2f);vig.color.Override(Hex("12002a"));
        var go=new GameObject("Post");var v=go.AddComponent<Volume>();v.isGlobal=true;v.sharedProfile=profile;
    }
    static void Reflections(){
        // Studio environment for metals and coins: bright top, warm horizon, violet floor.
        const int size=64;var cube=new Cubemap(size,TextureFormat.RGBAHalf,true);
        foreach(CubemapFace f in System.Enum.GetValues(typeof(CubemapFace))){
            if(f==CubemapFace.Unknown)continue;
            var px=new Color[size*size];
            for(int y=0;y<size;y++)for(int x=0;x<size;x++){
                float v=1-y/(size-1f);
                px[y*size+x]=f==CubemapFace.PositiveY?Hex("fff6ec",2.2f):f==CubemapFace.NegativeY?Hex("3a1470",.5f):Color.Lerp(Hex("4a1a8a",.7f),Hex("ffe6c8",1.6f),Mathf.SmoothStep(0,1,v));
            }
            cube.SetPixels(px,f);
        }
        cube.Apply(true);
        RenderSettings.defaultReflectionMode=DefaultReflectionMode.Custom;RenderSettings.customReflectionTexture=cube;
        DynamicGI.UpdateEnvironment();
    }
    static void Render(string path){
        var go=new GameObject("Camera");cam=go.AddComponent<Camera>();
        float fov=float.TryParse(System.Environment.GetEnvironmentVariable("KR_FOV"),out var f)?f:24;
        float dist=float.TryParse(System.Environment.GetEnvironmentVariable("KR_DIST"),out var d0)?d0:36;
        var target=M("CamTarget");var dir=(M("CamFrom")-target).normalized;
        cam.fieldOfView=fov;cam.transform.position=target+dir*dist;cam.transform.LookAt(target,Vector3.up);
        cam.nearClipPlane=1;cam.farClipPlane=200;cam.allowHDR=true;cam.allowMSAA=true;
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Hex("3a1070");
        var d=cam.GetUniversalAdditionalCameraData();d.renderPostProcessing=true;d.antialiasing=AntialiasingMode.SubpixelMorphologicalAntiAliasing;d.antialiasingQuality=AntialiasingQuality.High;d.renderShadows=true;
        hud.worldCamera=cam;
        foreach(var b in billboards)b.rotation=Quaternion.LookRotation(b.position-cam.transform.position,cam.transform.up);
        FaceCamera();
        var rt=new RenderTexture(new RenderTextureDescriptor(W,H,RenderTextureFormat.ARGB32,24){sRGB=true,msaaSamples=4});rt.Create();
        cam.targetTexture=rt;cam.aspect=W/(float)H;
        Canvas.ForceUpdateCanvases();
        for(int i=0;i<3;i++)cam.Render();
        RenderTexture.active=rt;var tex=new Texture2D(W,H,TextureFormat.RGB24,false,false);tex.ReadPixels(new Rect(0,0,W,H),0,0);tex.Apply();RenderTexture.active=null;
        File.WriteAllBytes(path,tex.EncodeToPNG());
    }
}
