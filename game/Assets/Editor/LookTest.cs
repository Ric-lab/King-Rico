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

// Visual proof: one portrait frame of the slot machine, built and lit entirely in Unity (URP, PBR, HDR bloom).
// Run: -executeMethod LookTest.Run   Output: /output/look.png (or ./look.png outside the container).
public static class LookTest {
    const int W=1080,H=2340;
    static readonly string Out=Directory.Exists("/output")?"/output":".";
    static Transform root,env;
    static TMP_FontAsset font;

    public static void Run(){
        try{
            Pipeline();
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            Build();
            Render(Path.Combine(Out,"look.png"));
            if(System.Environment.GetEnvironmentVariable("KR_DEBUG")=="1")Debug_();
            Debug.Log("KR_LOOK done");
        }catch(System.Exception e){Debug.LogError("KR_FAIL "+e);EditorApplication.Exit(1);}
    }

    // ---------- Render pipeline ----------
    public static UniversalRenderPipelineAsset urp;
    public static void Pipeline(){
        Directory.CreateDirectory("Assets/Settings");
        PlayerSettings.colorSpace=ColorSpace.Linear;
        var data=AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Settings/Renderer.asset");
        if(data==null){
            data=ScriptableObject.CreateInstance<UniversalRendererData>();
            AssetDatabase.CreateAsset(data,"Assets/Settings/Renderer.asset");
        }
        data.postProcessData=AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
        data.renderingMode=System.Environment.GetEnvironmentVariable("KR_FWD")=="1"?RenderingMode.Forward:RenderingMode.ForwardPlus;
        EditorUtility.SetDirty(data);
        urp=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/URP.asset");
        if(urp==null){
            urp=UniversalRenderPipelineAsset.Create(data);
            AssetDatabase.CreateAsset(urp,"Assets/Settings/URP.asset");
        }
        var so=new SerializedObject(urp);
        void Set(string name,System.Action<SerializedProperty> f){var p=so.FindProperty(name);if(p==null)Debug.LogWarning("KR_NOPROP "+name);else f(p);}
        Set("m_SupportsHDR",p=>p.boolValue=true);
        Set("m_MSAA",p=>p.intValue=4);
        Set("m_RenderScale",p=>p.floatValue=1);
        Set("m_MainLightShadowsSupported",p=>p.boolValue=true);
        Set("m_MainLightShadowmapResolution",p=>p.intValue=4096);
        Set("m_AdditionalLightsRenderingMode",p=>p.intValue=1);
        Set("m_AdditionalLightShadowsSupported",p=>p.boolValue=true);
        Set("m_AdditionalLightsShadowmapResolution",p=>p.intValue=4096);
        Set("m_ShadowDistance",p=>p.floatValue=40);
        Set("m_ShadowCascadeCount",p=>p.intValue=1);
        Set("m_SoftShadowsSupported",p=>p.boolValue=true);
        Set("m_SupportsCameraDepthTexture",p=>p.boolValue=true);
        Set("m_SupportsCameraOpaqueTexture",p=>p.boolValue=true);
        Set("m_ColorGradingMode",p=>p.intValue=1);
        so.ApplyModifiedPropertiesWithoutUndo();
        EditorUtility.SetDirty(urp);
        AssetDatabase.SaveAssets();
        GraphicsSettings.defaultRenderPipeline=urp;
        QualitySettings.renderPipeline=urp;
    }

    // ---------- Materials ----------
    static Shader lit,complex;
    static Material Mat(string name,Color c,float metal,float smooth,Color? emit=null,float coat=0){
        lit??=Shader.Find("Universal Render Pipeline/Lit");
        complex??=Shader.Find("Universal Render Pipeline/Complex Lit");
        var m=new Material(coat>0&&complex!=null?complex:lit){name=name};
        m.SetColor("_BaseColor",c);m.SetFloat("_Metallic",metal);m.SetFloat("_Smoothness",smooth);
        if(coat>0&&complex!=null){m.EnableKeyword("_CLEARCOAT");m.SetFloat("_ClearCoat",1);m.SetFloat("_ClearCoatMask",coat);m.SetFloat("_ClearCoatSmoothness",.96f);}
        if(emit is Color e){m.EnableKeyword("_EMISSION");m.SetColor("_EmissionColor",e);m.globalIlluminationFlags=MaterialGlobalIlluminationFlags.None;}
        return m;
    }
    static Color Hex(string h,float k=1){ColorUtility.TryParseHtmlString("#"+h,out var c);return new Color(c.r*k,c.g*k,c.b*k,c.a);}
    static Material coinGold,gemLight,gemMid,gemDark,letterFace,letterBevel,letterWall,plate,gold,goldDeep,purple,purpleDeep,red,ivory,black,sapphire,ruby,emerald,pearl,bulb,bulbCore,velvet,floor,tent,glass,redButton;

    static void Materials(){
        gold=Mat("Gold",Hex("ffdc8a"),1,.84f);
        goldDeep=Mat("Gold Deep",Hex("e0a84e"),1,.7f);
        coinGold=Mat("Coin Gold",Hex("ffd27a"),.7f,.6f);
        gemLight=Mat("Gem Light",Hex("cfeaff"),.1f,.98f,Hex("4aa8ff",1.6f));
        gemMid=Mat("Gem Mid",Hex("2f74ff"),.1f,.96f,Hex("0c3496",1.0f));
        gemDark=Mat("Gem Dark",Hex("0b1e78"),.1f,.96f,Hex("030c3a",.8f));
        letterFace=Mat("Letter Face",Color.white,.72f,.7f);letterFace.SetTexture("_BaseMap",Ramp());
        letterBevel=Mat("Letter Bevel",Hex("fff0c0"),1,.9f);
        letterWall=Mat("Letter Wall",Hex("c8641e"),1,.62f);
        plate=Mat("Letter Plate",Hex("6a0a24"),0,.7f,null,1);
        purple=Mat("Purple Lacquer",Hex("2c0848"),0,.62f,null,.8f);
        purpleDeep=Mat("Purple Deep",Hex("14051f"),0,.45f);
        red=Mat("Red Lacquer",Hex("8a0b1d"),0,.62f,null,.6f);
        redButton=Mat("Red Button",Hex("d01a2a"),0,.7f,Hex("3a0006"),1);
        ivory=Mat("Ivory",Hex("eadcc0"),0,.32f);
        black=Mat("Window Black",Hex("07030b"),0,.3f);
        sapphire=Mat("Sapphire",Hex("1f5bff"),.2f,.97f,Hex("06205a"));
        ruby=Mat("Ruby",Hex("e0102c"),.2f,.97f,Hex("4a0008"));
        emerald=Mat("Emerald",Hex("10c060"),.2f,.97f,Hex("003a18"));
        pearl=Mat("Pearl",Hex("fff6ea"),.15f,.85f);
        velvet=Mat("Velvet",Hex("7a0a1a"),0,.2f);
        bulb=Mat("Bulb",Hex("ffd890"),0,.9f,Hex("ff9e30",9));
        bulbCore=Mat("Bulb Glow",Hex("fff0d0"),0,.9f,Hex("ffbe5c",20));
        floor=Mat("Stage",Hex("1a0a08"),0,.86f);
        glass=Mat("Display Glass",Hex("0a0410"),0,.95f);
        var stripes=Stripes();
        tent=Mat("Tent",Color.white,0,.18f);tent.SetTexture("_BaseMap",stripes);
    }
    // Vertical gold ramp for the lettering faces: bright top, warm middle, a deep band, a reflected lift at the base.
    static Texture2D Ramp(){
        const int h=256;var t=new Texture2D(4,h,TextureFormat.RGBA32,false,false){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
        var keys=new[]{(0f,Hex("e88a1c")),(.18f,Hex("ffc24a")),(.42f,Hex("ffd77a")),(.5f,Hex("c9761c")),(.62f,Hex("ffcf5c")),(.86f,Hex("fff2c2")),(1f,Hex("fffbe8"))};
        for(int y=0;y<h;y++){
            float v=y/(h-1f);Color c=keys[0].Item2;
            for(int k=0;k+1<keys.Length;k++)if(v>=keys[k].Item1&&v<=keys[k+1].Item1)c=Color.Lerp(keys[k].Item2,keys[k+1].Item2,Mathf.SmoothStep(0,1,(v-keys[k].Item1)/(keys[k+1].Item1-keys[k].Item1)));
            for(int x=0;x<4;x++)t.SetPixel(x,y,c);
        }
        t.Apply();return t;
    }
    static Texture2D Stripes(){
        const int w=2048,h=8;var t=new Texture2D(w,h,TextureFormat.RGBA32,true,false){wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear,anisoLevel=8};
        Color a=Hex("7c0a16"),b=Hex("e9d6b0"),line=Hex("c99a46");
        var px=new Color[w*h];
        for(int x=0;x<w;x++){
            float u=x/(float)w*28;float f=u-Mathf.Floor(u);
            // Soft-edged stripe with a thin gold seam at each edge.
            float s=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.47f,.53f,f))-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.97f,1.0f,f));
            var c=Color.Lerp(a,b,Mathf.Clamp01(s));
            float seam=Mathf.Max(1-Mathf.Abs(f-.5f)/.006f,1-Mathf.Min(f,1-f)/.006f);
            c=Color.Lerp(c,line,Mathf.Clamp01(seam)*.7f);
            for(int y=0;y<h;y++)px[y*w+x]=c;
        }
        t.SetPixels(px);t.Apply(true);return t;
    }

    // ---------- Helpers ----------
    static GameObject Obj(string name,Mesh mesh,Material m,Transform parent,Vector3 pos,Vector3 euler=default,Vector3? scale=null){
        var go=new GameObject(name);go.transform.SetParent(parent,false);
        go.transform.localPosition=pos;go.transform.localEulerAngles=euler;go.transform.localScale=scale??Vector3.one;
        if(mesh!=null){go.AddComponent<MeshFilter>().sharedMesh=mesh;var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=m;}
        return go;
    }
    static Transform Group(string name,Transform parent,Vector3 pos,Vector3 euler=default,float scale=1){
        return Obj(name,null,null,parent,pos,euler,Vector3.one*scale).transform;
    }
    static TextMeshPro Text(string name,string s,Transform parent,Vector3 pos,Vector2 box,Material m,float size){
        var go=new GameObject(name);go.transform.SetParent(parent,false);go.transform.localPosition=pos;
        var t=go.AddComponent<TextMeshPro>();
        t.font=font;t.fontSharedMaterial=m;t.text=s;t.alignment=TextAlignmentOptions.Center;
        t.textWrappingMode=TextWrappingModes.NoWrap;t.fontSize=size;t.rectTransform.sizeDelta=box;
        return t;
    }
    static Material TextMat(Color face,Color outline,float outlineWidth,bool bevel,Color? under=null){
        var m=new Material(font.material){name="Text "+ColorUtility.ToHtmlStringRGB(face)};
        m.SetColor("_FaceColor",face);
        m.SetColor("_OutlineColor",outline);m.SetFloat("_OutlineWidth",outlineWidth);m.SetFloat("_FaceDilate",outlineWidth*.6f);
        if(bevel){
            m.EnableKeyword("BEVEL_ON");m.SetFloat("_Bevel",.75f);m.SetFloat("_BevelWidth",.35f);m.SetFloat("_BevelRoundness",.6f);
            m.SetFloat("_LightAngle",2.2f);m.SetColor("_SpecularColor",new Color(1,.95f,.8f));m.SetFloat("_SpecularPower",2.2f);
            m.SetFloat("_Reflectivity",12);m.SetFloat("_Diffuse",.45f);m.SetFloat("_Ambient",.55f);
        }
        if(under is Color u){m.EnableKeyword("UNDERLAY_ON");m.SetColor("_UnderlayColor",u);m.SetFloat("_UnderlayOffsetX",.25f);m.SetFloat("_UnderlayOffsetY",-.35f);m.SetFloat("_UnderlaySoftness",.25f);m.SetFloat("_UnderlayDilate",.2f);}
        return m;
    }

    // ---------- Scene ----------
    static void Build(){
        var ttf=AssetDatabase.LoadAssetAtPath<Font>("Assets/Fonts/Baloo2-ExtraBold.ttf");
        font=TMP_FontAsset.CreateFontAsset(ttf,96,12,GlyphRenderMode.SDFAA,1024,1024,AtlasPopulationMode.Dynamic,true);
        Materials();
        env=Group("Environment",null,Vector3.zero);
        root=Group("Slot",null,Vector3.zero);
        Tent();
        Lights();
        Cabinet();
        Marquee();
        Reels();
        Deck();
        Crown(root,new Vector3(0,3.98f,.12f),new Vector3(-14,0,0),1.05f);
        Post();
        Reflections();
    }

    static void Tent(){
        // Interior of a striped circus tent: walls, a cone roof and a polished round stage.
        const float R=26;
        var wall=new List<Vector2>{new(R,-6),new(R,13),new(R*.35f,26),new(0,30)};
        Obj("Tent",ShapeKit.Lathe(wall,160,"Tent"),tent,env,new Vector3(0,0,6));
        var stage=new List<Vector2>{new(0,-3.78f),new(12,-3.78f),new(12.2f,-3.9f),new(12.2f,-6)};
        Obj("Stage",ShapeKit.Lathe(stage,128,"Stage"),floor,env,new Vector3(0,0,4));
        // Floor rim of gold lights around the stage edge, far behind the machine.
        var lamp=ShapeKit.Sphere(.09f,16);
        for(int i=0;i<90;i++){
            float a=i*Mathf.PI*2/90;var p=new Vector3(Mathf.Cos(a)*12.25f,-3.82f,4+Mathf.Sin(a)*12.25f);
            Obj("Stage Bulb",lamp,bulb,env,p);
        }
        // Soft boxes behind the camera: unseen in frame, they give the gold and lacquer their highlights.
        var panel=ShapeKit.RoundedBox(new Vector3(1,1,.05f),.02f,2);
        var softbox=Mat("Softbox",Color.white,0,0,Hex("fff1dc",6));
        Obj("Softbox Top",panel,softbox,env,new Vector3(0,9,-14),new Vector3(-30,0,0),new Vector3(10,3,1));
        Obj("Softbox Left",panel,softbox,env,new Vector3(-9,2,-12),new Vector3(0,-50,0),new Vector3(2,9,1));
        Obj("Softbox Back",panel,Mat("Softbox Back",Color.white,0,0,Hex("ffe8cc",1.7f)),env,new Vector3(0,7.2f,-17.5f),Vector3.zero,new Vector3(15,4.2f,1));
        var strip=Mat("Strip",Color.white,0,0,Hex("fff0dc",3.2f));
        Obj("Strip L",panel,strip,env,new Vector3(-6.5f,1.5f,-16.5f),new Vector3(0,-20,0),new Vector3(1.1f,9,1));
        Obj("Strip R",panel,strip,env,new Vector3(6.5f,1.5f,-16.5f),new Vector3(0,20,0),new Vector3(1.1f,9,1));
        Obj("Softbox Right",panel,Mat("Softbox Warm",Color.white,0,0,Hex("ffc0e0",4)),env,new Vector3(9,2,-12),new Vector3(0,50,0),new Vector3(2,9,1));
        // Strings of bulbs: a ring around the tent wall and garlands sagging from the king pole to the wall.
        var tentBulb=ShapeKit.Sphere(.12f,12);
        var warm=Mat("Tent Bulb",Hex("ffe2a0"),0,.9f,Hex("ffbf5a",10));
        for(int i=0;i<140;i++){float a=i*Mathf.PI*2/140;Obj("Wall Bulb",tentBulb,warm,env,new Vector3(Mathf.Cos(a)*(R-.6f),7.5f,6+Mathf.Sin(a)*(R-.6f)));}
        var cable=Mat("Cable",Hex("140808"),0,.3f);
        for(int g=0;g<16;g++){
            float a=(g+.5f)*Mathf.PI*2/16;var from=new Vector3(0,17,6);var to=new Vector3(Mathf.Cos(a)*(R-.8f),9,6+Mathf.Sin(a)*(R-.8f));
            var pts=new List<Vector3>();
            for(int k=0;k<=24;k++){float t=k/24f;var p=Vector3.Lerp(from,to,t);p.y-=Mathf.Sin(t*Mathf.PI)*3.2f;pts.Add(p);if(k%2==0&&k>1)Obj("Garland Bulb",tentBulb,warm,env,p+Vector3.down*.15f);}
        }
        RenderSettings.fog=true;RenderSettings.fogMode=FogMode.Linear;RenderSettings.fogStartDistance=20;RenderSettings.fogEndDistance=50;
        RenderSettings.fogColor=Hex("12051a");
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=Hex("5a3c78",.5f);RenderSettings.ambientEquatorColor=Hex("5a2a3a",.4f);RenderSettings.ambientGroundColor=Hex("1a0c08",.6f);
        RenderSettings.skybox=null;
    }

    static Light AddLight(string name,LightType type,Color c,float intensity,Vector3 pos,Vector3 look,float range=30,float angle=40,bool shadows=false){
        var go=new GameObject(name);go.transform.SetParent(env,false);go.transform.position=pos;go.transform.rotation=Quaternion.LookRotation(look-pos);
        var l=go.AddComponent<Light>();l.type=type;l.color=c;l.intensity=intensity;l.range=range;l.spotAngle=angle;l.innerSpotAngle=angle*.6f;
        l.shadows=shadows?LightShadows.Soft:LightShadows.None;l.shadowStrength=.85f;l.shadowBias=.02f;l.shadowNormalBias=.3f;
        return l;
    }
    static void Lights(){
        AddLight("Key",LightType.Directional,Hex("ffe6c4"),1.5f,new Vector3(-6,9,-12),new Vector3(0,0,0),0,0,true);
        AddLight("Top Spot",LightType.Spot,Hex("fff4e0"),120,new Vector3(1.5f,11,-7),new Vector3(0,.5f,0),40,38,true);
        AddLight("Rim Magenta",LightType.Point,Hex("ff3fa8"),26,new Vector3(-4.2f,3,2.5f),Vector3.zero,9);
        AddLight("Rim Cyan",LightType.Point,Hex("3fc8ff"),22,new Vector3(4.2f,1,2.5f),Vector3.zero,9);
        AddLight("Marquee Fill",LightType.Spot,Hex("ffe2b8"),40,new Vector3(0,1.2f,-5),new Vector3(0,3.1f,0),14,30);
        AddLight("Fill",LightType.Point,Hex("ffd9b0"),9,new Vector3(0,-1.5f,-6),Vector3.zero,14);
        // Pools of light on the tent wall far behind.
        AddLight("Wall Spot L",LightType.Spot,Hex("ffb070"),700,new Vector3(-8,14,0),new Vector3(-9,0,28),60,30);
        AddLight("Wall Spot R",LightType.Spot,Hex("ff70c0"),600,new Vector3(8,14,0),new Vector3(10,0,28),60,30);
        AddLight("Wall Spot C",LightType.Spot,Hex("fff0c0"),500,new Vector3(0,16,2),new Vector3(0,2,31),60,26);
    }

    // ---------- Cabinet ----------
    const float CW=3.5f;           // cabinet width
    const float WinY=.32f,WinH=2.62f,WinW=3.02f; // reel window
    static void Cabinet(){
        var c=Group("Cabinet",root,Vector3.zero);
        // Back body: the deep part the reels sit in.
        Obj("Body",ShapeKit.RoundedBox(new Vector3(CW,6.0f,1.6f),.16f),purple,c,new Vector3(0,-.75f,1.75f));
        Obj("Window Back",ShapeKit.RoundedBox(new Vector3(WinW+.1f,WinH+.1f,.1f),.04f,3),black,c,new Vector3(0,WinY,1.0f));
        // Front frame around the window: top bar, side pillars.
        float top=WinY+WinH/2,bot=WinY-WinH/2,side=(CW-WinW)/2;
        Obj("Frame Top",ShapeKit.RoundedBox(new Vector3(CW,.64f,1.7f),.14f),purple,c,new Vector3(0,top+.3f,.15f));
        Obj("Pillar L",ShapeKit.RoundedBox(new Vector3(side+.02f,WinH+.2f,1.7f),.1f),purple,c,new Vector3(-(WinW/2+side/2),WinY,.15f));
        Obj("Pillar R",ShapeKit.RoundedBox(new Vector3(side+.02f,WinH+.2f,1.7f),.1f),purple,c,new Vector3(WinW/2+side/2,WinY,.15f));
        // Inner walls of the window, dark so the reels read as recessed.
        Obj("Wall L",ShapeKit.RoundedBox(new Vector3(.02f,WinH,1.6f),.005f,1),purpleDeep,c,new Vector3(-WinW/2,WinY,.2f));
        Obj("Wall R",ShapeKit.RoundedBox(new Vector3(.02f,WinH,1.6f),.005f,1),purpleDeep,c,new Vector3(WinW/2,WinY,.2f));
        Obj("Wall T",ShapeKit.RoundedBox(new Vector3(WinW,.02f,1.6f),.005f,1),purpleDeep,c,new Vector3(0,top,.2f));
        Obj("Wall B",ShapeKit.RoundedBox(new Vector3(WinW,.02f,1.6f),.005f,1),purpleDeep,c,new Vector3(0,bot,.2f));
        // Gold trim tubes: around the window and around the whole cabinet front.
        Obj("Window Trim",ShapeKit.Tube(ShapeKit.RoundedRect(new Vector2(WinW+.06f,WinH+.06f),.1f,8),.05f,20,"Window Trim"),gold,c,new Vector3(0,WinY,-.69f));
        Obj("Window Trim Inner",ShapeKit.Tube(ShapeKit.RoundedRect(new Vector2(WinW-.02f,WinH-.02f),.08f,8),.018f,12,"Trim Inner"),goldDeep,c,new Vector3(0,WinY,-.6f));
        Obj("Cabinet Trim",ShapeKit.Tube(ShapeKit.RoundedRect(new Vector2(CW+.02f,6.04f),.18f,10),.045f,20,"Cabinet Trim"),gold,c,new Vector3(0,-.75f,-.71f));
        // Payline arrows on the pillars.
        var arrow=ShapeKit.Extrude(new List<Vector2>{new(-.11f,-.13f),new(.13f,0),new(-.11f,.13f)},.06f,.02f,"Arrow");
        var arrowMat=Mat("Arrow",Hex("ffe08a"),1,.85f,Hex("ffb030",1.8f));
        Obj("Arrow L",arrow,arrowMat,c,new Vector3(-(WinW/2+side/2)+.02f,WinY,-.7f));
        var arrowL=ShapeKit.Extrude(new List<Vector2>{new(.11f,-.13f),new(.11f,.13f),new(-.13f,0)},.06f,.02f,"Arrow Left");
        Obj("Arrow R",arrowL,arrowMat,c,new Vector3(WinW/2+side/2-.02f,WinY,-.7f));
        // Bulbs along both pillars.
        var bulbMesh=ShapeKit.Sphere(.055f,20);var socket=ShapeKit.Lathe(new List<Vector2>{new(0,.02f),new(.07f,.02f),new(.08f,0),new(.07f,-.02f),new(0,-.02f)},24,"Socket",true);
        for(int i=0;i<7;i++){
            float y=WinY-1.05f+i*.35f;if(Mathf.Abs(y-WinY)<.2f)continue;
            foreach(float x in new[]{-(WinW/2+side/2),WinW/2+side/2}){
                Obj("Socket",socket,goldDeep,c,new Vector3(x,y,-.7f),new Vector3(-90,0,0));
                Obj("Bulb",bulbMesh,bulb,c,new Vector3(x,y,-.75f));
            }
        }
    }

    // ---------- Marquee ----------
    static void Marquee(){
        var m=Group("Marquee",root,new Vector3(0,3.02f,0),new Vector3(-9,0,0));
        Obj("Sign",ShapeKit.RoundedBox(new Vector3(CW+.16f,1.56f,1.0f),.22f),red,m,new Vector3(0,0,.3f));
        Obj("Sign Panel",ShapeKit.RoundedBox(new Vector3(CW-.36f,1.08f,.06f),.12f,6),Mat("Sign Panel",Hex("2a0620"),0,.7f,null,1),m,new Vector3(0,0,-.21f));
        Obj("Sign Trim",ShapeKit.Tube(ShapeKit.RoundedRect(new Vector2(CW+.2f,1.6f),.24f,10),.05f,20,"Sign Trim"),gold,m,new Vector3(0,0,-.2f));
        Obj("Panel Trim",ShapeKit.Tube(ShapeKit.RoundedRect(new Vector2(CW-.32f,1.12f),.13f,8),.025f,14,"Panel Trim"),goldDeep,m,new Vector3(0,0,-.25f));
        // Ring of bulbs between the two trims.
        var path=ShapeKit.RoundedRect(new Vector2(CW-.06f,1.36f),.18f,8);
        var pts=Resample(path,.205f);
        var bulbMesh=ShapeKit.Sphere(.05f,20);
        for(int i=0;i<pts.Count;i++){
            bool hot=i%2==0;
            Obj("Bulb",bulbMesh,hot?bulbCore:bulb,m,pts[i]+new Vector3(0,0,-.25f));
        }
        Title(m,"KING RICO",new Vector3(0,.0f,-.26f),2.72f,.58f);
    }
    // Solid gold lettering extruded from the font's own outlines, on a lacquered plate that follows the letters.
    static void Title(Transform parent,string text,Vector3 pos,float maxWidth,float cap){
        var fm=new FontMesh(File.ReadAllBytes("Assets/Fonts/Baloo2-ExtraBold.ttf"));
        var lines=fm.Line(text,cap,.035f,10);
        float minX=float.MaxValue,maxX=float.MinValue;foreach(var c in lines)foreach(var p in c){minX=Mathf.Min(minX,p.x);maxX=Mathf.Max(maxX,p.x);}
        float k=Mathf.Min(1,maxWidth/(maxX-minX));
        foreach(var c in lines)for(int i=0;i<c.Count;i++)c[i]*=k;
        cap*=k;
        var g=Group("Title",parent,pos);
        var mesh=FontMesh.Extrude(lines,.13f,.028f,"Title");
        Debug.Log($"KR_TITLE contours={lines.Count} face={mesh.GetIndexCount(0)} bevel={mesh.GetIndexCount(1)} wall={mesh.GetIndexCount(2)}");
        foreach(var c in lines)Debug.Log($"KR_C n={c.Count} area={FontMesh.Area(c):F4} first={c[0]}");
        var r=Obj("Letters",mesh,letterFace,g,Vector3.zero).GetComponent<MeshRenderer>();
        r.sharedMaterials=new[]{letterFace,letterBevel,letterWall};
        letterFace.SetTextureScale("_BaseMap",new Vector2(1,1/cap));letterFace.SetTextureOffset("_BaseMap",new Vector2(0,.5f));
        // Plate: the outer contours pushed outward, set behind the letters.
        var outer=new List<List<Vector2>>();
        foreach(var c in lines)if(FontMesh.Area(c)<0==false||true){
            bool isHole=false;foreach(var o in lines)if(o!=c&&InsideRing(c[0],o)){isHole=true;break;}
            if(!isHole)outer.Add(c);
        }
        var rim=new List<List<Vector2>>();var back=new List<List<Vector2>>();
        foreach(var c in outer){var cc=new List<Vector2>(c);if(FontMesh.Area(cc)<0)cc.Reverse();rim.Add(FontMesh.Offset(cc,.055f));back.Add(FontMesh.Offset(cc,.085f));}
        var pr=Obj("Plate",FontMesh.Extrude(rim,.06f,.015f,"Title Plate"),plate,g,new Vector3(0,0,.0f)).GetComponent<MeshRenderer>();
        pr.sharedMaterials=new[]{plate,plate,plate};
        var br=Obj("Plate Rim",FontMesh.Extrude(back,.05f,.012f,"Title Rim"),gold,g,new Vector3(0,0,.04f)).GetComponent<MeshRenderer>();
        br.sharedMaterials=new[]{gold,gold,goldDeep};
    }
    static bool InsideRing(Vector2 pt,List<Vector2> ring){
        bool c=false;
        for(int i=0,j=ring.Count-1;i<ring.Count;j=i++){var a=ring[i];var b=ring[j];if((a.y>pt.y)!=(b.y>pt.y)&&pt.x<(b.x-a.x)*(pt.y-a.y)/(b.y-a.y)+a.x)c=!c;}
        return c;
    }
    static List<Vector3> Resample(List<Vector3> path,float step){
        var o=new List<Vector3>();float carry=0;
        for(int i=0;i<path.Count;i++){
            var a=path[i];var b=path[(i+1)%path.Count];float d=Vector3.Distance(a,b);
            float t=carry;while(t<d){o.Add(Vector3.Lerp(a,b,t/d));t+=step;}carry=t-d;
        }
        return o;
    }

    // ---------- Reels ----------
    const float DrumR=1.5f,DrumW=.94f;
    static void Reels(){
        var g=Group("Reels",root,new Vector3(0,WinY,DrumR-.42f));
        var drumProfile=new List<Vector2>();
        drumProfile.Add(new Vector2(0,DrumW/2));
        ShapeKit.Arc(drumProfile,new Vector2(DrumR-.04f,DrumW/2-.04f),.04f,90,0,6);
        ShapeKit.Arc(drumProfile,new Vector2(DrumR-.04f,-DrumW/2+.04f),.04f,0,-90,6);
        drumProfile.Add(new Vector2(0,-DrumW/2));
        var drum=ShapeKit.Lathe(drumProfile,160,"Drum",true);
        var ringProfile=new List<Vector2>();ShapeKit.Arc(ringProfile,new Vector2(DrumR+.004f,0),.022f,90,-270,16);
        var ring=ShapeKit.Lathe(ringProfile,160,"Drum Ring",true);
        string[][] strips={new[]{"coin","crown","gem"},new[]{"gem","crown","coin"},new[]{"coin","crown","gem"}};
        for(int k=0;k<3;k++){
            float x=(k-1)*(DrumW+.06f);
            var reel=Group("Reel "+k,g,new Vector3(x,0,0));
            Obj("Drum",drum,ivory,reel,Vector3.zero,new Vector3(0,0,90));
            Obj("Ring L",ring,gold,reel,new Vector3(-DrumW/2+.012f,0,0),new Vector3(0,0,90));
            Obj("Ring R",ring,gold,reel,new Vector3(DrumW/2-.012f,0,0),new Vector3(0,0,90));
            // Three visible rows: top, payline, bottom (36 degrees apart on the drum).
            for(int r=0;r<3;r++){
                float a=(r-1)*36f;
                var pivot=Group("Row "+r,reel,Vector3.zero,new Vector3(a,0,0));
                var slot=Group("Symbol",pivot,new Vector3(0,0,-DrumR-.02f),new Vector3(-a*.72f,0,0));
                Symbol(strips[k][r],slot,r==1);
            }
        }
        // Glass highlight: a faint sheen over the window.
    }
    static void Symbol(string kind,Transform at,bool payline){
        switch(kind){
            case "coin":Coin(at,new Vector3(0,0,-.18f),new Vector3(-13,-14,0),.68f);break;
            case "gem":Gem(at,new Vector3(0,.1f,-.22f),new Vector3(-22,12,0),.37f);break;
            case "crown":Crown(at,new Vector3(0,-.2f,-.2f),new Vector3(-16,0,0),.64f);break;
        }
    }

    // ---------- Symbols ----------
    static Mesh cabochon,coinBody,coinEmboss,crownBand,crownSpike,crownCap,pearlMesh,gemMesh,jewelMesh;
    static void Coin(Transform parent,Vector3 pos,Vector3 euler,float size){
        if(coinBody==null){
            var p=new List<Vector2>{new(0,.032f),new(.39f,.032f),new(.40f,.04f),new(.415f,.058f),new(.465f,.064f),new(.49f,.058f),new(.5f,.042f),new(.5f,-.042f),new(.49f,-.058f),new(.465f,-.064f),new(.415f,-.058f),new(.40f,-.04f),new(.39f,-.032f),new(0,-.032f)};
            coinBody=ShapeKit.Lathe(p,96,"Coin");
            coinEmboss=ShapeKit.Extrude(CrownOutline(.56f),.03f,.012f,"Coin Emboss");
        }
        var c=Group("Coin",parent,pos,euler,size);
        Obj("Body",coinBody,coinGold,c,Vector3.zero,new Vector3(-90,0,0));
        Obj("Emboss",coinEmboss,gold,c,new Vector3(0,-.01f,-.032f));
        Obj("Emboss Back",coinEmboss,gold,c,new Vector3(0,-.01f,.032f),new Vector3(0,180,0));
    }
    static List<Vector2> CrownOutline(float w){
        float h=w*.5f;
        var p=new List<Vector2>{new(-w*.42f,-h*.55f),new(w*.42f,-h*.55f),new(w*.5f,h*.5f),new(w*.24f,h*.05f),new(0,h*.62f),new(-w*.24f,h*.05f),new(-w*.5f,h*.5f)};
        return p;
    }
    static void Gem(Transform parent,Vector3 pos,Vector3 euler,float size){
        gemMesh??=ShapeKit.Brilliant();
        var g=Group("Gem",parent,pos,euler,size);
        Obj("Brilliant",gemMesh,gemMid,g,Vector3.zero).GetComponent<MeshRenderer>().sharedMaterials=new[]{gemLight,gemMid,gemDark};
    }
    static void Crown(Transform parent,Vector3 pos,Vector3 euler,float size){
        if(crownBand==null){
            var band=new List<Vector2>{new(.36f,.30f),new(.43f,.31f),new(.445f,.28f),new(.43f,.24f),new(.40f,.06f),new(.42f,.02f),new(.42f,-.02f),new(.38f,-.03f),new(.33f,-.02f),new(.36f,.30f)};
            crownBand=ShapeKit.Lathe(band,96,"Crown Band",true);
            var spike=new List<Vector2>{new(0,.34f),new(.1f,0),new(0,0)};
            crownSpike=ShapeKit.Lathe(spike,24,"Crown Spike");
            var cap=new List<Vector2>();ShapeKit.Arc(cap,new Vector2(0,.24f),.36f,90,0,16);
            crownCap=ShapeKit.Lathe(cap,64,"Crown Cap",true);
            pearlMesh=ShapeKit.Sphere(.055f,20);
            jewelMesh=ShapeKit.Brilliant(.6f,.25f,.5f,.06f);
        }
        var c=Group("Crown",parent,pos,euler,size);
        Obj("Cap",crownCap,velvet,c,Vector3.zero,default,new Vector3(1,.75f,1));
        Obj("Band",crownBand,gold,c,Vector3.zero);
        cabochon??=ShapeKit.Sphere(.5f,24);
        for(int i=0;i<12;i++){
            // Tall spikes with pearls alternate with short ones; the front one is tallest.
            float a=i*30f;var dir=Quaternion.Euler(0,a,0);bool tall=i%2==0;
            var p=dir*new Vector3(0,0,-.405f);
            float hgt=tall?(i==0?1.15f:1f):.55f;
            var s=Obj("Spike",crownSpike,gold,c,p+new Vector3(0,.29f,0),Vector3.zero,new Vector3(tall?1.15f:.8f,hgt,.4f));
            s.transform.localRotation=dir*Quaternion.Euler(-10,0,0);
            if(tall)Obj("Pearl",pearlMesh,pearl,s.transform,new Vector3(0,.355f,0),default,new Vector3(1/1.15f,1/hgt,1/.4f)*(i==0?1.25f:1f));
            // Jewels on the band: a cut sapphire in front, cabochon rubies and emeralds around.
            if(i%2==1)continue;
            var jp=dir*new Vector3(0,.15f,-.425f);
            if(i==0){
                var j=Obj("Jewel",jewelMesh,gemMid,c,jp,default,Vector3.one*.12f);
                j.GetComponent<MeshRenderer>().sharedMaterials=new[]{gemLight,gemMid,gemDark};
                j.transform.localRotation=dir*Quaternion.Euler(-90,0,0);
            }else{
                var j=Obj("Cabochon",cabochon,(i/2)%2==0?ruby:emerald,c,jp,default,new Vector3(.12f,.12f,.07f));
                j.transform.localRotation=dir;
            }
        }
        Obj("Orb",ShapeKit.Sphere(.075f,24),gold,c,new Vector3(0,.55f,0));
    }

    // ---------- Deck ----------
    static void Deck(){
        var d=Group("Deck",root,new Vector3(0,-2.3f,0));
        Obj("Deck Body",ShapeKit.RoundedBox(new Vector3(CW,2.9f,1.8f),.16f),purple,d,new Vector3(0,-.05f,.2f));
        // Balance display.
        Obj("Display",ShapeKit.RoundedBox(new Vector3(2.9f,.62f,.12f),.1f,6),glass,d,new Vector3(0,.78f,-.72f));
        Obj("Display Trim",ShapeKit.Tube(ShapeKit.RoundedRect(new Vector2(2.94f,.66f),.12f,8),.025f,14,"Display Trim"),gold,d,new Vector3(0,.78f,-.78f));
        Coin(d,new Vector3(-1.08f,.78f,-.86f),new Vector3(-12,-18,0),.44f);
        var digits=TextMat(Hex("ffd66e"),Hex("6a3000"),.08f,true);
        Text("Balance","12.500",d,new Vector3(.18f,.79f,-.8f),new Vector2(2.2f,.6f),digits,5.2f);
        // Spin button: a glossy red dome in a gold bezel.
        var b=Group("Spin",d,new Vector3(0,-.42f,-.72f));
        var bezel=new List<Vector2>{new(0,.06f),new(.56f,.06f),new(.6f,.05f),new(.635f,.02f),new(.645f,-.04f),new(.6f,-.08f),new(0,-.08f)};
        Obj("Bezel",ShapeKit.Lathe(bezel,96,"Spin Bezel",true),gold,b,Vector3.zero,new Vector3(-90,0,0));
        var dome=new List<Vector2>();ShapeKit.Arc(dome,new Vector2(0,-.8f),1.0f,90,53.13f,24);dome.Add(new Vector2(.6f,-.02f));dome.Add(new Vector2(0,-.02f));
        dome[0]=new Vector2(0,dome[0].y);
        Obj("Dome",ShapeKit.Lathe(dome,96,"Spin Dome",true),redButton,b,new Vector3(0,0,-.05f),new Vector3(-90,0,0),new Vector3(.88f,.88f,.88f));
        var label=TextMat(Hex("fff6e0"),Hex("5a0010"),.16f,true,new Color(.2f,0,0,.6f));
        Text("Spin Label","GIRAR",b,new Vector3(0,.01f,-.27f),new Vector2(1.0f,.4f),label,3.3f);
        // Bet buttons.
        var small=new List<Vector2>();ShapeKit.Arc(small,new Vector2(0,-.24f),.36f,90,48,14);small.Add(new Vector2(.27f,0));small.Add(new Vector2(0,0));small[0]=new Vector2(0,small[0].y);
        var smallDome=ShapeKit.Lathe(small,64,"Bet Dome",true);
        var smallBezel=ShapeKit.Lathe(new List<Vector2>{new(0,.04f),new(.29f,.04f),new(.33f,.0f),new(.32f,-.05f),new(0,-.05f)},64,"Bet Bezel",true);
        var betMat=Mat("Bet Button",Hex("5b2bd0"),0,.72f,Hex("10042a"),1);
        var signMat=TextMat(Hex("ffffff"),Hex("1a0848"),.12f,true);
        foreach(var (x,s) in new[]{(-1.2f,"−"),(1.2f,"+")}){
            var bb=Group("Bet "+s,d,new Vector3(x,-.42f,-.72f));
            Obj("Bezel",smallBezel,gold,bb,Vector3.zero,new Vector3(-90,0,0));
            Obj("Dome",smallDome,betMat,bb,new Vector3(0,0,-.03f),new Vector3(-90,0,0));
            Text("Sign",s,bb,new Vector3(0,.03f,-.16f),new Vector2(.5f,.5f),signMat,6.5f);
        }
        var betLabel=TextMat(Hex("ffe6a6"),Hex("2a0838"),.1f,false);
        Text("Bet","APOSTA  25",d,new Vector3(0,-1.2f,-.72f),new Vector2(2.6f,.4f),betLabel,2.6f);
    }

    // ---------- Post and reflections ----------
    static void Post(){
        var profile=ScriptableObject.CreateInstance<VolumeProfile>();
        var bloom=profile.Add<Bloom>(true);bloom.threshold.Override(1.0f);bloom.intensity.Override(1.9f);bloom.scatter.Override(.78f);bloom.tint.Override(Hex("ffd9a0"));bloom.highQualityFiltering.Override(true);
        var tone=profile.Add<Tonemapping>(true);tone.mode.Override(TonemappingMode.Neutral);
        var grade=profile.Add<ColorAdjustments>(true);grade.contrast.Override(14);grade.saturation.Override(10);grade.postExposure.Override(.15f);
        var vig=profile.Add<Vignette>(true);vig.intensity.Override(.32f);vig.smoothness.Override(.45f);vig.color.Override(Hex("0a0010"));
        var dof=profile.Add<DepthOfField>(true);dof.mode.Override(DepthOfFieldMode.Gaussian);dof.gaussianStart.Override(20);dof.gaussianEnd.Override(42);dof.gaussianMaxRadius.Override(1.4f);dof.highQualitySampling.Override(true);
        var go=new GameObject("Post");var v=go.AddComponent<Volume>();v.isGlobal=true;v.sharedProfile=profile;
    }
    static void Reflections(){
        // Render the environment (tent, stage, soft boxes, bulbs) into an HDR cubemap from the machine's
        // position, without the machine in it, and use it as the scene's reflection source.
        root.gameObject.SetActive(false);
        var go=new GameObject("Env Capture");go.transform.position=new Vector3(0,.5f,-4);
        var cam=go.AddComponent<Camera>();cam.nearClipPlane=.3f;cam.farClipPlane=120;cam.allowHDR=true;cam.allowMSAA=false;
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Color.black;
        var cd=cam.GetUniversalAdditionalCameraData();cd.renderPostProcessing=false;cd.renderShadows=false;
        const int size=256;
        var cube=new Cubemap(size,TextureFormat.RGBAHalf,true);
        var rt=new RenderTexture(size,size,24,RenderTextureFormat.ARGBHalf,RenderTextureReadWrite.Linear);rt.Create();
        cam.targetTexture=rt;cam.fieldOfView=90;cam.aspect=1;
        var faces=new[]{(CubemapFace.PositiveX,Vector3.right,Vector3.down),(CubemapFace.NegativeX,Vector3.left,Vector3.down),
            (CubemapFace.PositiveY,Vector3.up,Vector3.forward),(CubemapFace.NegativeY,Vector3.down,Vector3.back),
            (CubemapFace.PositiveZ,Vector3.forward,Vector3.down),(CubemapFace.NegativeZ,Vector3.back,Vector3.down)};
        var read=new Texture2D(size,size,TextureFormat.RGBAHalf,false,true);
        float peak=0;
        foreach(var (face,fwd,up) in faces){
            cam.transform.rotation=Quaternion.LookRotation(fwd,up);
            cam.Render();cam.Render();
            RenderTexture.active=rt;read.ReadPixels(new Rect(0,0,size,size),0,0);read.Apply();RenderTexture.active=null;
            var px=read.GetPixels();
            // ReadPixels rows run bottom-up; cubemap faces run top-down.
            var flipped=new Color[px.Length];
            for(int y=0;y<size;y++)System.Array.Copy(px,y*size,flipped,(size-1-y)*size,size);
            foreach(var c in px)peak=Mathf.Max(peak,c.maxColorComponent);
            cube.SetPixels(flipped,face);
        }
        cube.Apply(true);
        Object.DestroyImmediate(go);
        root.gameObject.SetActive(true);
        Debug.Log("KR_PROBE peak="+peak);
        RenderSettings.defaultReflectionMode=DefaultReflectionMode.Custom;RenderSettings.customReflectionTexture=cube;
        RenderSettings.reflectionIntensity=1;
        var probeGo=new GameObject("Env Probe");probeGo.transform.position=new Vector3(0,.5f,-4);
        var probe=probeGo.AddComponent<ReflectionProbe>();probe.mode=ReflectionProbeMode.Custom;probe.customBakedTexture=cube;probe.size=new Vector3(80,80,80);probe.importance=1;
        DynamicGI.UpdateEnvironment();
    }
    static void Debug_(){
        var data=AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Settings/Renderer.asset");
        Debug.Log("KR_DBG ppdata="+(data.postProcessData!=null)+" pipeline="+GraphicsSettings.currentRenderPipeline);
        var cam=Object.FindFirstObjectByType<Camera>();
        root.gameObject.SetActive(false);
        cam.transform.position=new Vector3(0,.5f,-4);cam.transform.rotation=Quaternion.LookRotation(Vector3.back);cam.fieldOfView=100;
        Shoot(cam,Path.Combine(Out,"behind.png"));
        cam.transform.rotation=Quaternion.LookRotation(Vector3.up+Vector3.back*.3f);
        Shoot(cam,Path.Combine(Out,"up.png"));
        var ball=Obj("Chrome",ShapeKit.Sphere(1.2f,64),Mat("Chrome",Color.white,1,1),null,new Vector3(0,.4f,-3));
        cam.transform.position=new Vector3(0,.6f,-15.8f);cam.transform.LookAt(new Vector3(0,.42f,0));cam.fieldOfView=33.5f;
        Shoot(cam,Path.Combine(Out,"chrome.png"));Object.DestroyImmediate(ball);
        root.gameObject.SetActive(true);
    }
    static void Shoot(Camera cam,string path){
        var rt=cam.targetTexture;for(int i=0;i<2;i++)cam.Render();
        var prev=RenderTexture.active;RenderTexture.active=rt;
        var tex=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false,false);tex.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);tex.Apply();
        RenderTexture.active=prev;File.WriteAllBytes(path,tex.EncodeToJPG(85));
    }

    // ---------- Capture ----------
    static void Render(string path){
        var camGo=new GameObject("Camera");
        var cam=camGo.AddComponent<Camera>();
        cam.transform.position=new Vector3(0,.6f,-15.8f);cam.transform.LookAt(new Vector3(0,.42f,0));
        cam.fieldOfView=33.5f;cam.nearClipPlane=.3f;cam.farClipPlane=120;cam.allowHDR=true;cam.allowMSAA=true;
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Hex("0a0210");
        var data=cam.GetUniversalAdditionalCameraData();
        data.renderPostProcessing=true;data.antialiasing=AntialiasingMode.SubpixelMorphologicalAntiAliasing;data.antialiasingQuality=AntialiasingQuality.High;
        data.renderShadows=true;data.requiresDepthTexture=true;
        var rt=new RenderTexture(new RenderTextureDescriptor(W,H,RenderTextureFormat.ARGB32,24){sRGB=true,msaaSamples=1});
        rt.Create();
        cam.targetTexture=rt;
        for(int i=0;i<3;i++)cam.Render();
        var prev=RenderTexture.active;RenderTexture.active=rt;
        var tex=new Texture2D(W,H,TextureFormat.RGB24,false,false);tex.ReadPixels(new Rect(0,0,W,H),0,0);tex.Apply();
        RenderTexture.active=prev;
        File.WriteAllBytes(path,tex.EncodeToPNG());
        Debug.Log("KR_LOOK wrote "+path);
    }
}
