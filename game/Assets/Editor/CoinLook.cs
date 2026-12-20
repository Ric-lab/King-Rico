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

// Visual proof for the coin-factory direction: stylized clean 3D (isometric camera, soft light, ambient
// occlusion, rounded blocks), coins settled by real physics. Run: -executeMethod CoinLook.Run -> /output/coins.png
public static class CoinLook {
    const int W=1080,H=2340;
    static readonly string Out=Directory.Exists("/output")?"/output":".";
    static Transform world;
    static TMP_FontAsset font;
    static Camera cam;

    public static void Run(){
        try{
            LookTest.Pipeline();
            AmbientOcclusion();
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var ttf=AssetDatabase.LoadAssetAtPath<Font>("Assets/Fonts/Baloo2-ExtraBold.ttf");
            font=TMP_FontAsset.CreateFontAsset(ttf,90,10,GlyphRenderMode.SDFAA,1024,1024,AtlasPopulationMode.Dynamic,true);
            Build();
            Render(Path.Combine(Out,"coins.png"));
            Debug.Log("KR_COINS done");
        }catch(System.Exception e){Debug.LogError("KR_FAIL "+e);EditorApplication.Exit(1);}
    }

    static void AmbientOcclusion(){
        var data=AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Settings/Renderer.asset");
        var ao=data.rendererFeatures.Find(f=>f is ScreenSpaceAmbientOcclusion) as ScreenSpaceAmbientOcclusion;
        if(ao==null){
            ao=ScriptableObject.CreateInstance<ScreenSpaceAmbientOcclusion>();ao.name="SSAO";
            AssetDatabase.AddObjectToAsset(ao,data);data.rendererFeatures.Add(ao);
            var so=new SerializedObject(data);var map=so.FindProperty("m_RendererFeatureMap");
            if(map!=null){AssetDatabase.TryGetGUIDAndLocalFileIdentifier(ao,out string _,out long id);map.arraySize++;map.GetArrayElementAtIndex(map.arraySize-1).longValue=id;so.ApplyModifiedPropertiesWithoutUndo();}
        }
        var s=new SerializedObject(ao);
        void F(string n,float v){var p=s.FindProperty("m_Settings."+n);if(p!=null)p.floatValue=v;else Debug.LogWarning("KR_NOPROP "+n);}
        F("Intensity",1.6f);F("Radius",.6f);F("DirectLightingStrength",.35f);F("Falloff",60);
        var src=s.FindProperty("m_Settings.Source");if(src!=null)src.enumValueIndex=1;
        s.ApplyModifiedPropertiesWithoutUndo();
        data.SetDirty();EditorUtility.SetDirty(data);AssetDatabase.SaveAssets();
    }

    // ---------- Materials ----------
    static Shader lit;
    static Material Mat(string name,Color c,float metal,float smooth,Color? emit=null,Texture tex=null){
        lit??=Shader.Find("Universal Render Pipeline/Lit");
        var m=new Material(lit){name=name};
        m.SetColor("_BaseColor",c);m.SetFloat("_Metallic",metal);m.SetFloat("_Smoothness",smooth);
        if(tex!=null)m.SetTexture("_BaseMap",tex);
        if(emit is Color e){m.EnableKeyword("_EMISSION");m.SetColor("_EmissionColor",e);m.globalIlluminationFlags=MaterialGlobalIlluminationFlags.None;}
        return m;
    }
    static Color Hex(string h,float k=1){ColorUtility.TryParseHtmlString("#"+h,out var c);return new Color(c.r*k,c.g*k,c.b*k,c.a);}
    static Material block,blockTop,coin,coinFace,belt,tray,trayDark,dispenser,dark,glowGreen,wallMat,floorMat,gold,cart;

    static Texture2D Stripes(int w,int h,int count,Color a,Color b,float soft,bool vertical=true){
        var t=new Texture2D(w,h,TextureFormat.RGBA32,true,false){wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear,anisoLevel=8};
        var px=new Color[w*h];
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            float u=(vertical?x/(float)w:y/(float)h)*count;float f=u-Mathf.Floor(u);
            float s=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.5f-soft,.5f+soft,f))-Mathf.SmoothStep(0,1,Mathf.InverseLerp(1-soft,1f,f))+Mathf.SmoothStep(0,1,Mathf.InverseLerp(soft,0,f))*0;
            px[y*w+x]=Color.Lerp(a,b,Mathf.Clamp01(s));
        }
        t.SetPixels(px);t.Apply(true);return t;
    }
    static Texture2D Chevrons(){
        const int w=256,h=256;var t=new Texture2D(w,h,TextureFormat.RGBA32,true,false){wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear,anisoLevel=8};
        Color a=Hex("2f8cff"),b=Hex("63b6ff");
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            float u=x/(float)w,v=y/(float)h;float f=(v+Mathf.Abs(u-.5f))*3;f-=Mathf.Floor(f);
            float s=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.42f,.5f,f))-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.9f,.98f,f));
            t.SetPixel(x,y,Color.Lerp(a,b,s));
        }
        t.Apply(true);return t;
    }
    static void Materials(){
        block=Mat("Block",Hex("f7f2fb"),0,.35f);
        blockTop=Mat("Block Top",Hex("ffffff"),0,.4f);
        coin=Mat("Coin",Hex("ffad1f"),.35f,.62f,Hex("5a2200",.6f));
        coinFace=Mat("Coin Star",Hex("ffd04a"),.4f,.7f,Hex("6a3a00",.7f));
        gold=Mat("Gold Trim",Hex("ffcc4d"),.8f,.7f);
        belt=Mat("Belt",Color.white,0,.35f,null,Stripes(8,256,10,Hex("3fbf3a"),Hex("6be05a"),.06f,false));
        tray=Mat("Tray Chevron",Color.white,0,.45f,null,Chevrons());
        trayDark=Mat("Tray Rim",Hex("2a6ee0"),0,.5f);
        dispenser=Mat("Dispenser",Hex("1e7bff"),0,.55f);
        dark=Mat("Dark",Hex("1a1024"),0,.2f);
        glowGreen=Mat("Glow",Hex("40ff60"),0,.5f,Hex("30ff50",3));
        cart=Mat("Cart",Hex("37c23d"),0,.45f);
        wallMat=Mat("Wall",Color.white,0,.15f,null,Stripes(1024,8,14,Hex("5a1aa8"),Hex("7a2fd0"),.03f));
        floorMat=Mat("Floor",Hex("4a1590"),0,.25f);
    }

    static GameObject Obj(string name,Mesh mesh,Material m,Transform parent,Vector3 pos,Vector3 euler=default,Vector3? scale=null){
        var go=new GameObject(name);go.transform.SetParent(parent,false);
        go.transform.localPosition=pos;go.transform.localEulerAngles=euler;go.transform.localScale=scale??Vector3.one;
        if(mesh!=null){go.AddComponent<MeshFilter>().sharedMesh=mesh;go.AddComponent<MeshRenderer>().sharedMaterial=m;}
        return go;
    }
    static GameObject Box(string name,Vector3 center,Vector3 size,Material m,float r=.08f,bool collide=true){
        var go=Obj(name,ShapeKit.RoundedBox(size,r,6),m,world,center);
        if(collide)go.AddComponent<BoxCollider>().size=size;
        return go;
    }

    // ---------- Scene ----------
    static readonly List<Rigidbody> coins=new();
    static Mesh coinMesh,coinStar,coinHull;
    static void Build(){
        Materials();
        world=new GameObject("World").transform;
        Room();
        Lights();
        // Pillars rising toward the back corner, each topped by a machine.
        Pillar(new Vector3(.9f,0,1.6f),new Vector2(2.4f,2.2f),7.2f);      // top: pusher tray
        Pillar(new Vector3(-1.3f,0,.4f),new Vector2(2.2f,2.4f),4.9f);     // conveyor
        Pillar(new Vector3(1.4f,0,-1.1f),new Vector2(2.0f,2.0f),3.1f);    // chevron tray
        Pillar(new Vector3(-1.6f,0,-2.3f),new Vector2(1.6f,1.6f),1.4f);   // collector stand
        Pillar(new Vector3(3.1f,0,-.2f),new Vector2(1.7f,1.7f),5.9f);      // empty slot for sale
        Obj("Slot",ShapeKit.RoundedBox(new Vector3(1.3f,.04f,1.3f),.02f,2),Mat("Slot",Hex("d9cdea"),0,.3f),world,new Vector3(3.1f,5.92f,-.2f));
        var plus=Text3D("Plus","+",new Vector3(3.1f,5.97f,-.2f),Hex("b9a6d6"),.9f);plus.transform.rotation=Quaternion.Euler(90,45,0);
        Dispenser(new Vector3(.9f,10.3f,1.6f));
        TrayWithLip(new Vector3(.9f,7.2f,1.6f),new Vector2(2.0f,1.8f),tray,"Pusher Tray");
        Obj("Pusher",ShapeKit.RoundedBox(new Vector3(1.9f,.32f,.22f),.08f,6),dispenser,world,new Vector3(.9f,7.4f,2.25f)).AddComponent<BoxCollider>().size=new Vector3(1.9f,.32f,.22f);
        Belt(new Vector3(-1.3f,4.9f,.4f),new Vector2(1.9f,2.1f));
        TrayWithLip(new Vector3(1.4f,3.1f,-1.1f),new Vector2(1.7f,1.7f),tray,"Chevron Tray");
        Collector(new Vector3(-1.6f,1.4f,-2.3f));
        Coins();
        Settle();
        Stream();
        Labels();
        Hud();
        Post();
        Reflections();
    }

    static void Room(){
        // Two striped walls meeting in the back corner and a floor: a circus booth in King Rico purple.
        float R=4.6f;
        Obj("Floor",ShapeKit.RoundedBox(new Vector3(30,.2f,30),.02f,1),floorMat,world,new Vector3(R-15,-.1f,R-15)).AddComponent<BoxCollider>().size=new Vector3(30,.2f,30);
        Obj("Wall X",ShapeKit.RoundedBox(new Vector3(.2f,30,30),.02f,1),wallMat,world,new Vector3(R+.1f,15,R-15));
        Obj("Wall Z",ShapeKit.RoundedBox(new Vector3(30,30,.2f),.02f,1),wallMat,world,new Vector3(R-15,15,R+.1f));
        // Gold rail along the floor edge.
        Obj("Rail X",ShapeKit.RoundedBox(new Vector3(.12f,.2f,30),.05f,3),gold,world,new Vector3(R-.05f,.4f,R-15));
        Obj("Rail Z",ShapeKit.RoundedBox(new Vector3(30,.2f,.12f),.05f,3),gold,world,new Vector3(R-15,.4f,R-.05f));
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=Hex("eee6ff",1.05f);RenderSettings.ambientEquatorColor=Hex("c4adf0",.95f);RenderSettings.ambientGroundColor=Hex("4a2a70",.7f);
        RenderSettings.fog=false;RenderSettings.skybox=null;
    }
    static void Lights(){
        var key=new GameObject("Key").AddComponent<Light>();key.transform.SetParent(world);
        key.type=LightType.Directional;key.color=Hex("fff4e8");key.intensity=1.35f;key.shadows=LightShadows.Soft;key.shadowStrength=.55f;key.shadowNormalBias=.4f;key.shadowBias=.03f;
        key.transform.rotation=Quaternion.Euler(52,-28,0);
        var rim=new GameObject("Fill").AddComponent<Light>();rim.transform.SetParent(world);
        rim.type=LightType.Directional;rim.color=Hex("c8b8ff");rim.intensity=.35f;rim.shadows=LightShadows.None;rim.transform.rotation=Quaternion.Euler(25,160,0);
    }
    static void Pillar(Vector3 basePos,Vector2 size,float height){
        Box("Pillar",basePos+Vector3.up*height/2,new Vector3(size.x,height,size.y),block,.12f);
        // A soft groove ring near the top, like a moulded cap.
        Obj("Cap",ShapeKit.RoundedBox(new Vector3(size.x+.08f,.16f,size.y+.08f),.07f,5),blockTop,world,basePos+Vector3.up*(height-.25f));
    }
    static void TrayWithLip(Vector3 top,Vector2 size,Material floorM,string name){
        Box(name,top+Vector3.up*.06f,new Vector3(size.x,.12f,size.y),floorM,.03f);
        float l=.14f,h=.32f;
        Box("Lip Back",top+new Vector3(0,h/2,size.y/2-l/2),new Vector3(size.x,h,l),trayDark,.05f);
        Box("Lip Side",top+new Vector3(size.x/2-l/2,h/2,0),new Vector3(l,h,size.y),trayDark,.05f);
    }
    static void Belt(Vector3 top,Vector2 size){
        Box("Belt Frame",top+Vector3.up*.08f,new Vector3(size.x+.18f,.16f,size.y),Mat("Belt Frame",Hex("2a2a38"),.2f,.5f),.05f);
        var b=Box("Belt",top+Vector3.up*.18f,new Vector3(size.x,.06f,size.y-.1f),belt,.02f);
        b.GetComponent<MeshRenderer>().sharedMaterial.SetTextureScale("_BaseMap",new Vector2(1,1));
        // Rollers at both ends.
        var roller=ShapeKit.Lathe(new List<Vector2>{new(0,size.x/2+.08f),new(.1f,size.x/2+.08f),new(.1f,-size.x/2-.08f),new(0,-size.x/2-.08f)},24,"Roller",false);
        Obj("Roller F",roller,Mat("Roller",Hex("c8c8d8"),.8f,.7f),world,top+new Vector3(0,.12f,-size.y/2),new Vector3(0,0,90));
        Obj("Roller B",roller,Mat("Roller",Hex("c8c8d8"),.8f,.7f),world,top+new Vector3(0,.12f,size.y/2),new Vector3(0,0,90));
        Box("Guard",top+new Vector3(-size.x/2-.05f,.32f,0),new Vector3(.1f,.28f,size.y),gold,.04f);
    }
    static void Dispenser(Vector3 at){
        Box("Dispenser",at,new Vector3(1.0f,.7f,.9f),dispenser,.16f,false);
        Obj("Spout",ShapeKit.RoundedBox(new Vector3(.6f,.12f,.5f),.05f,4),dark,world,at+new Vector3(0,-.36f,0));
        Obj("Lamp",ShapeKit.Sphere(.09f,16),Mat("Lamp",Hex("ffffff"),0,.8f,Hex("7ad0ff",6)),world,at+new Vector3(-.3f,.38f,-.3f));
        // Feed pipe into the wall.
        var pipe=ShapeKit.Lathe(new List<Vector2>{new(0,1.6f),new(.16f,1.6f),new(.16f,-1.6f),new(0,-1.6f)},24,"Pipe",false);
        Obj("Pipe",pipe,Mat("Pipe",Hex("b8bccc"),.7f,.65f),world,at+new Vector3(0,.1f,1.9f),new Vector3(90,0,0));
    }
    static void Collector(Vector3 top){
        // An open green cart on the stand: coins land inside it, over a soft green glow.
        float w=1.5f,d=1.3f,h=.8f,th=.12f;var b=top+Vector3.up*.22f;
        Box("Cart Floor",b+Vector3.up*th/2,new Vector3(w,th,d),cart,.05f);
        Box("Cart L",b+new Vector3(-w/2+th/2,h/2,0),new Vector3(th,h,d),cart,.05f);
        Box("Cart R",b+new Vector3(w/2-th/2,h/2,0),new Vector3(th,h,d),cart,.05f);
        Box("Cart B",b+new Vector3(0,h/2,d/2-th/2),new Vector3(w,h,th),cart,.05f);
        Box("Cart F",b+new Vector3(0,h/2,-d/2+th/2),new Vector3(w,h,th),cart,.05f);
        foreach(var (pos,size) in new[]{(new Vector3(-w/2+th/2,0,0),new Vector3(th+.04f,.07f,d+.04f)),(new Vector3(w/2-th/2,0,0),new Vector3(th+.04f,.07f,d+.04f)),(new Vector3(0,0,d/2-th/2),new Vector3(w+.04f,.07f,th+.04f)),(new Vector3(0,0,-d/2+th/2),new Vector3(w+.04f,.07f,th+.04f))})
            Obj("Cart Rim",ShapeKit.RoundedBox(size,.03f,4),gold,world,b+Vector3.up*h+pos);
        Obj("Glow",ShapeKit.RoundedBox(new Vector3(w-2*th-.02f,.03f,d-2*th-.02f),.015f,2),glowGreen,world,b+Vector3.up*(th+.02f));
        var wheel=ShapeKit.Lathe(new List<Vector2>{new(0,.07f),new(.17f,.07f),new(.2f,0),new(.17f,-.07f),new(0,-.07f)},24,"Wheel",true);
        foreach(var x in new[]{-.5f,.5f})foreach(var z in new[]{-.66f,.66f})Obj("Wheel",wheel,dark,world,b+new Vector3(x,.02f,z),new Vector3(90,0,0));
        var t=Text3D("Cart Label","GOLD",b+new Vector3(0,.4f,-d/2-.01f),Hex("ffffff"),.34f);t.transform.rotation=Quaternion.identity;
        // Rails under the stand.
        Obj("Rail A",ShapeKit.RoundedBox(new Vector3(.08f,.06f,4.2f),.03f,3),gold,world,new Vector3(top.x-.45f,.03f,top.z));
        Obj("Rail B",ShapeKit.RoundedBox(new Vector3(.08f,.06f,4.2f),.03f,3),gold,world,new Vector3(top.x+.45f,.03f,top.z));
    }

    // ---------- Coins ----------
    static void CoinMeshes(){
        if(coinMesh!=null)return;
        var p=new List<Vector2>{new(0,.03f),new(.17f,.03f),new(.18f,.038f),new(.205f,.042f),new(.22f,.034f),new(.225f,.02f),new(.225f,-.02f),new(.22f,-.034f),new(.205f,-.042f),new(.18f,-.038f),new(.17f,-.03f),new(0,-.03f)};
        coinMesh=ShapeKit.Lathe(p,40,"Coin",true);
        var star=new List<Vector2>();for(int i=0;i<10;i++){float a=Mathf.PI/2+i*Mathf.PI/5;float r=i%2==0?.13f:.055f;star.Add(new Vector2(Mathf.Cos(a)*r,Mathf.Sin(a)*r));}
        coinStar=ShapeKit.Extrude(star,.014f,.006f,"Coin Star");
        coinHull=ShapeKit.Lathe(new List<Vector2>{new(0,.042f),new(.225f,.042f),new(.225f,-.042f),new(0,-.042f)},12,"Coin Hull");
    }
    static Rigidbody Coin(Vector3 pos,Quaternion rot,bool physics=true){
        CoinMeshes();
        var go=Obj("Coin",coinMesh,coin,world,pos);go.transform.rotation=rot;
        // Stars on both faces (extrusion faces -Z; turned to face +Y and -Y of the coin).
        Obj("Star",coinStar,coinFace,go.transform,new Vector3(0,.03f,0),new Vector3(90,0,0));
        Obj("Star B",coinStar,coinFace,go.transform,new Vector3(0,-.03f,0),new Vector3(-90,0,0));
        if(!physics)return null;
        var mc=go.AddComponent<MeshCollider>();mc.sharedMesh=coinHull;mc.convex=true;
        var rb=go.AddComponent<Rigidbody>();rb.mass=.01f;rb.linearDamping=.05f;rb.angularDamping=.2f;rb.interpolation=RigidbodyInterpolation.None;
        coins.Add(rb);return rb;
    }
    static void Drop(Vector3 center,Vector2 spread,int count,float height,int seed){
        var r=new System.Random(seed);
        for(int i=0;i<count;i++){
            var p=center+new Vector3(((float)r.NextDouble()-.5f)*spread.x,height+i*.06f,((float)r.NextDouble()-.5f)*spread.y);
            Coin(p,Quaternion.Euler((float)r.NextDouble()*40-20,(float)r.NextDouble()*360,(float)r.NextDouble()*40-20));
        }
    }
    static void Coins(){
        Drop(new Vector3(.6f,7.3f,1.4f),new Vector2(1.3f,1.0f),26,.5f,1);
        Drop(new Vector3(-1.3f,5.1f,.5f),new Vector2(1.4f,1.5f),18,.5f,2);
        Drop(new Vector3(1.2f,3.2f,-1.2f),new Vector2(1.1f,1.0f),14,.5f,3);
        Drop(new Vector3(-1.6f,1.9f,-2.3f),new Vector2(1.0f,.8f),34,.4f,4);
    }
    static void Settle(){
        Physics.simulationMode=SimulationMode.Script;Physics.gravity=new Vector3(0,-9.81f,0);
        for(int i=0;i<400;i++)Physics.Simulate(1/120f);
        Physics.simulationMode=SimulationMode.FixedUpdate;
        int lost=0;foreach(var c in coins)if(c.position.y<.5f){lost++;Object.DestroyImmediate(c.gameObject);}
        Debug.Log("KR_COINS settled="+coins.Count+" fell="+lost);
    }
    static void Stream(){
        // Coins caught mid-air along the route: dispenser -> pusher tray -> belt -> chevron tray -> cart.
        void Arc(Vector3 a,Vector3 b,float lift,int n,int seed){
            var r=new System.Random(seed);
            for(int i=1;i<=n;i++){
                float t=i/(n+1f);var p=Vector3.Lerp(a,b,t)+Vector3.up*Mathf.Sin(t*Mathf.PI)*lift;
                Coin(p,Quaternion.Euler((float)r.NextDouble()*360,(float)r.NextDouble()*360,(float)r.NextDouble()*360),false);
            }
        }
        Arc(new Vector3(.9f,9.8f,1.6f),new Vector3(.7f,7.6f,1.4f),0,3,11);
        Arc(new Vector3(-.2f,7.4f,1.2f),new Vector3(-.9f,5.3f,.6f),.5f,4,12);
        Arc(new Vector3(-1.2f,5.0f,-.6f),new Vector3(.8f,3.4f,-.9f),.6f,4,13);
        Arc(new Vector3(.6f,3.2f,-1.9f),new Vector3(-1.4f,2.3f,-2.2f),.5f,4,14);
    }

    // ---------- Labels and HUD ----------
    static TextMeshPro Text3D(string name,string s,Vector3 pos,Color c,float size){
        var go=new GameObject(name);go.transform.SetParent(world,false);go.transform.position=pos;
        var t=go.AddComponent<TextMeshPro>();t.font=font;t.text=s;t.color=c;t.alignment=TextAlignmentOptions.Center;
        t.textWrappingMode=TextWrappingModes.NoWrap;t.fontSize=size*10;t.rectTransform.sizeDelta=new Vector2(4,1);
        var m=new Material(font.material);m.SetColor("_OutlineColor",new Color(0,0,0,.35f));m.SetFloat("_OutlineWidth",.12f);t.fontSharedMaterial=m;
        return t;
    }
    static void Label(Vector3 at,string value){
        // A green pill with the machine's value, facing the camera.
        var g=new GameObject("Label").transform;g.SetParent(world,false);g.position=at;g.rotation=camRot;
        Obj("Pill",Pill(new Vector2(1.0f,.4f),.07f,.025f),Mat("Pill",Hex("3ccf4e"),0,.55f,Hex("0a3a10",.5f)),g,Vector3.zero);
        Obj("Pill Edge",Pill(new Vector2(1.06f,.46f),.04f,.015f),Mat("Pill Edge",Hex("1a7a28"),0,.4f),g,new Vector3(0,-.025f,.05f));
        var t=Text3D("Value",value,Vector3.zero,Color.white,.3f);t.transform.SetParent(g,false);t.transform.localPosition=new Vector3(0,.01f,-.12f);t.transform.localRotation=Quaternion.identity;
    }
    static Mesh Pill(Vector2 size,float depth,float bevel){
        var p=new List<Vector2>();foreach(var q in ShapeKit.RoundedRect(size,size.y/2-.001f,12))p.Add(q);
        return ShapeKit.Extrude(p,depth,bevel,"Pill");
    }
    static readonly Quaternion camRot=Quaternion.Euler(33,45,0);
    static void Labels(){
        Label(new Vector3(2.3f,8.0f,1.0f),"$ 30");
        Label(new Vector3(-2.8f,6.0f,1.1f),"$ 20");
        Label(new Vector3(2.0f,4.0f,-2.4f),"$ 12");
        Label(new Vector3(3.0f,6.9f,-.6f),"$ 80");
        Pop(new Vector3(-.6f,3.4f,-2.9f),"+$1");Pop(new Vector3(-2.3f,3.0f,-1.7f),"+$1");Pop(new Vector3(-1.4f,3.9f,-2.0f),"+$1");
    }
    static void Pop(Vector3 at,string s){
        var t=Text3D("Pop",s,at,Hex("6dff7a"),.34f);t.transform.rotation=camRot;
        t.fontSharedMaterial.SetColor("_OutlineColor",Hex("0b4a14"));t.fontSharedMaterial.SetFloat("_OutlineWidth",.25f);
    }
    static Sprite Rounded(int size,int radius){
        var t=new Texture2D(size,size,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
        for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            float dx=Mathf.Max(0,Mathf.Max(radius-x-.5f,x+.5f-(size-radius))),dy=Mathf.Max(0,Mathf.Max(radius-y-.5f,y+.5f-(size-radius)));
            float d=Mathf.Sqrt(dx*dx+dy*dy)-radius;t.SetPixel(x,y,new Color(1,1,1,Mathf.Clamp01(.5f-d)));
        }
        t.Apply();return Sprite.Create(t,new Rect(0,0,size,size),new Vector2(.5f,.5f),100,0,SpriteMeshType.FullRect,new Vector4(radius,radius,radius,radius));
    }
    static void Hud(){
        var canvasGo=new GameObject("HUD");var canvas=canvasGo.AddComponent<Canvas>();canvas.renderMode=RenderMode.ScreenSpaceCamera;canvas.planeDistance=2;
        hud=canvas;
        var scaler=canvasGo.AddComponent<CanvasScaler>();scaler.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;scaler.referenceResolution=new Vector2(W,H);scaler.matchWidthOrHeight=0;
        var pill=Rounded(128,60);
        RectTransform Panel(string name,Vector2 anchor,Vector2 pos,Vector2 size,Color c,Transform parent=null){
            var go=new GameObject(name,typeof(RectTransform));go.transform.SetParent(parent??canvasGo.transform,false);
            var rt=(RectTransform)go.transform;rt.anchorMin=rt.anchorMax=anchor;rt.pivot=new Vector2(.5f,.5f);rt.anchoredPosition=pos;rt.sizeDelta=size;
            var img=go.AddComponent<Image>();img.sprite=pill;img.type=Image.Type.Sliced;img.color=c;return rt;
        }
        TextMeshProUGUI Label(string s,RectTransform parent,float size,Color c,Vector2 offset=default){
            var go=new GameObject("Text",typeof(RectTransform));go.transform.SetParent(parent,false);
            var rt=(RectTransform)go.transform;rt.anchorMin=Vector2.zero;rt.anchorMax=Vector2.one;rt.offsetMin=rt.offsetMax=Vector2.zero;rt.anchoredPosition=offset;
            var t=go.AddComponent<TextMeshProUGUI>();t.font=font;t.text=s;t.fontSize=size;t.color=c;t.alignment=TextAlignmentOptions.Center;t.textWrappingMode=TextWrappingModes.NoWrap;
            return t;
        }
        // Stage and progress.
        var stage=Panel("Stage",new Vector2(.5f,1),new Vector2(0,-110),new Vector2(250,62),Hex("7b2fd6"));Label("Fase 3",stage,40,Color.white);
        var bar=Panel("Progress",new Vector2(.5f,1),new Vector2(0,-180),new Vector2(420,48),Hex("2a0f4a"));
        var fill=Panel("Fill",new Vector2(0,.5f),new Vector2(140,0),new Vector2(272,36),Hex("ffc21a"),bar);
        Label("350 / 800",bar,34,Color.white);
        // Wallet.
        var money=Panel("Money",new Vector2(1,1),new Vector2(-170,-110),new Vector2(260,72),Hex("1c0a33",.9f));Label("1.250",money,44,Hex("ffd34d"),new Vector2(24,0));
        var gems=Panel("Gems",new Vector2(1,1),new Vector2(-170,-195),new Vector2(260,72),Hex("1c0a33",.9f));Label("50",gems,44,Hex("8fe3ff"),new Vector2(24,0));
        var ci=Panel("Coin Icon",new Vector2(0,.5f),new Vector2(36,0),new Vector2(64,64),Hex("ffb21f"),money);var cs=Panel("Coin Star",new Vector2(.5f,.5f),Vector2.zero,new Vector2(44,44),Hex("ffd65a"),ci);Label("$",cs,34,Hex("c26a00"),new Vector2(0,2));
        var gi=Panel("Gem Icon",new Vector2(0,.5f),new Vector2(36,0),new Vector2(46,46),Hex("44d2ff"),gems);gi.localRotation=Quaternion.Euler(0,0,45);var gim=gi.GetComponent<Image>();gim.sprite=Rounded(128,22);gim.type=Image.Type.Simple;
        var gear=Panel("Menu",new Vector2(0,1),new Vector2(90,-110),new Vector2(96,96),Hex("3a8bff"));Label("≡",gear,64,Color.white);
        // Bottom: drop button and rate.
        var drop=Panel("Drop",new Vector2(.5f,0),new Vector2(0,190),new Vector2(420,170),Hex("7b2fd6"));
        Label("SOLTAR",drop,64,Color.white,new Vector2(0,18));Label("1,4 moeda/s",drop,34,Hex("ffe08a"),new Vector2(0,-42));
        var up1=Panel("Valor",new Vector2(0,0),new Vector2(150,190),new Vector2(220,150),Hex("2f8cff"));Label("VALOR",up1,40,Color.white,new Vector2(0,24));Label("$ 50",up1,34,Hex("c8f7c5"),new Vector2(0,-30));
        var up2=Panel("Rapido",new Vector2(1,0),new Vector2(-150,190),new Vector2(220,150),Hex("2f8cff"));Label("RÁPIDO",up2,40,Color.white,new Vector2(0,24));Label("$ 75",up2,34,Hex("c8f7c5"),new Vector2(0,-30));
    }
    static Canvas hud;

    // ---------- Post, reflections, capture ----------
    static void Post(){
        var profile=ScriptableObject.CreateInstance<VolumeProfile>();
        var bloom=profile.Add<Bloom>(true);bloom.threshold.Override(1.15f);bloom.intensity.Override(.6f);bloom.scatter.Override(.6f);
        var tone=profile.Add<Tonemapping>(true);tone.mode.Override(TonemappingMode.Neutral);
        var grade=profile.Add<ColorAdjustments>(true);grade.contrast.Override(14);grade.saturation.Override(14);grade.postExposure.Override(.22f);
        var vig=profile.Add<Vignette>(true);vig.intensity.Override(.14f);vig.color.Override(Hex("12002a"));
        var go=new GameObject("Post");var v=go.AddComponent<Volume>();v.isGlobal=true;v.sharedProfile=profile;
    }
    static void Reflections(){
        // A soft studio environment: bright overhead, warm sides, purple floor; coins and trims reflect it.
        const int size=64;var cube=new Cubemap(size,TextureFormat.RGBAHalf,true);
        foreach(CubemapFace f in System.Enum.GetValues(typeof(CubemapFace))){
            if(f==CubemapFace.Unknown)continue;
            var px=new Color[size*size];
            for(int y=0;y<size;y++)for(int x=0;x<size;x++){
                float v=1-y/(size-1f);
                Color c=f==CubemapFace.PositiveY?Hex("fff6ec",2.2f):f==CubemapFace.NegativeY?Hex("3a1470",.5f):Color.Lerp(Hex("4a1a8a",.7f),Hex("ffe6c8",1.6f),Mathf.SmoothStep(0,1,v));
                px[y*size+x]=c;
            }
            cube.SetPixels(px,f);
        }
        cube.Apply(true);
        RenderSettings.defaultReflectionMode=DefaultReflectionMode.Custom;RenderSettings.customReflectionTexture=cube;
        DynamicGI.UpdateEnvironment();
    }
    static void Render(string path){
        var go=new GameObject("Camera");cam=go.AddComponent<Camera>();
        cam.orthographic=true;cam.orthographicSize=8.0f;
        cam.transform.rotation=camRot;cam.transform.position=new Vector3(.3f,5.0f,-.3f)-camRot*Vector3.forward*40;
        cam.nearClipPlane=1;cam.farClipPlane=120;cam.allowHDR=true;cam.allowMSAA=true;
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Hex("3a1070");
        var d=cam.GetUniversalAdditionalCameraData();d.renderPostProcessing=true;d.antialiasing=AntialiasingMode.SubpixelMorphologicalAntiAliasing;d.antialiasingQuality=AntialiasingQuality.High;d.renderShadows=true;
        hud.worldCamera=cam;
        var rt=new RenderTexture(new RenderTextureDescriptor(W,H,RenderTextureFormat.ARGB32,24){sRGB=true,msaaSamples=1});rt.Create();
        cam.targetTexture=rt;cam.aspect=W/(float)H;
        Canvas.ForceUpdateCanvases();
        for(int i=0;i<3;i++)cam.Render();
        RenderTexture.active=rt;var tex=new Texture2D(W,H,TextureFormat.RGB24,false,false);tex.ReadPixels(new Rect(0,0,W,H),0,0);tex.Apply();RenderTexture.active=null;
        File.WriteAllBytes(path,tex.EncodeToPNG());
    }
}
