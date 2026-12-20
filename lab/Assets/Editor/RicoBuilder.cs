using System.Collections.Generic;
using System.IO;
using TMPro;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.TextCore.LowLevel;
using UnityEngine.UI;
using static RicoLayout;

// Builds the committed UI of King Rico: Prefabs/Slot.prefab (the 390 x 844 stage with every image,
// text and touch area of the web preview V-23, in its stacking order) and Scenes/Main.unity
// (camera, EventSystem, a canvas scaled from 390 x 844 with Expand, and the Slot).
// It also prepares TextMesh Pro, the Baloo 2 SDF font, the UI materials and the shape sprites
// (circles, and the anticipation stars and cross drawn from the circus-aaa-fx.js canvas code).
// Static pieces are placed here from Art/bake.txt; the components move the animated ones.
// Run it after Tools/bake-art.sh or a layout change, from the menu or in batch mode:
//   Unity -batchmode -quit -projectPath lab -executeMethod RicoBuilder.All
public static class RicoBuilder {
    public const string ScenePath="Assets/Scenes/Main.unity",SlotPath="Assets/Prefabs/Slot.prefab";
    const string Art="Assets/Art/",FontPath="Assets/Fonts/Baloo.ttf",SdfPath="Assets/Fonts/Baloo SDF.asset";
    const string DimMat="Assets/Materials/RicoDim.mat",PlateMat="Assets/Materials/RicoPlate.mat",RingMat="Assets/Materials/RicoRing.mat";
    const string AnticMat="Assets/Materials/RicoAntic.mat",StrokeMat="Assets/Materials/RicoStroke.mat",BlurMat="Assets/Materials/RicoBlur.mat";
    const string BoltMat="Assets/Materials/RicoBolt.mat",GlowMat="Assets/Materials/RicoGlow.mat",TextGlowMat="Assets/Materials/RicoTextGlow.mat";
    const string LawnMat="Assets/Materials/RicoFlightLawn.mat",HighSkyMat="Assets/Materials/RicoFlightHighSky.mat",StarMat="Assets/Materials/RicoFlightStar.mat",
        DiscMat="Assets/Materials/RicoPropellerDisc.mat",RotorMat="Assets/Materials/RicoPropellerRotor.mat",GhostMat="Assets/Materials/RicoPropellerGhost.mat";
    // Every character the texts show (wallet, prize, counters, x2): the font atlas is static.
    const string Glyphs="0123456789.,+-/x";
    // The words of the villain scenes (dado, resultado) and the rest of Portuguese, added to a second atlas.
    const string Letters="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzÁÀÂÃÉÊÍÓÔÕÚÇáàâãéêíóôõúç…!?:%$ ×−›";
    // Menu icons the web takes from the system font (♪ ♫ ≈ ◇ ✕): DejaVu Sans Bold, a free font.
    const string SymbolPath="Assets/Fonts/DejaVuSans-Bold.ttf",SymbolSdf="Assets/Fonts/Symbols SDF.asset",SymbolGlyphs="♪♫≈◇✕";
    static TMP_FontAsset symbols,body;
    // Baloo 2 Regular (400) for the menu paragraphs.
    const string Details="Gire os símbolos e veja os prêmios na tabela. A barra lateral ativa os 5 giros Good Luck e 5 roletas abrem a Roleta Bônus.",Saved="Saldo e ajustes salvos neste aparelho.",Virtual="Moedas virtuais, sem dinheiro real.";
    const string BodyText=Details+Saved+Virtual;
    const string BodyPath="Assets/Fonts/BalooRegular.ttf",BodySdf="Assets/Fonts/Baloo Regular SDF.asset";
    // The test ad (reward-ad.js): its paragraph in Baloo 2 SemiBold (600, an instance of the web's variable
    // font) and its footer in Regular.
    const string AdNote0="Ao terminar, você volta ao jogo com as",AdNote1="moedas.",AdFooter="Tela de teste • nenhum anúncio real é exibido";
    const string SemiPath="Assets/Fonts/BalooSemi.ttf",SemiSdf="Assets/Fonts/Baloo SemiBold SDF.asset";
    static TMP_FontAsset semi;

    static Dictionary<string,Rect> spots;
    static TMP_FontAsset font;
    static RectTransform stage;

    [MenuItem("King Rico/Rebuild UI and scene")]
    public static void All(){
        Player();
        Prepare();
        BuildSlot();
        BuildScene();
        Debug.Log("RICO_BUILT "+SlotPath+" "+ScenePath);
    }

    // ---------- player (ProjectSettings.asset) ----------
    // A small download for phones: compressed build files that the loader decompresses itself
    // (GitHub Pages cannot send Content-Encoding headers), unused engine and managed code stripped,
    // IL2CPP tuned for size.
    static void Player(){
        PlayerSettings.WebGL.compressionFormat=WebGLCompressionFormat.Gzip;
        PlayerSettings.WebGL.decompressionFallback=true;
        PlayerSettings.stripEngineCode=true;
        PlayerSettings.SetManagedStrippingLevel(NamedBuildTarget.WebGL,ManagedStrippingLevel.High);
        PlayerSettings.SetIl2CppCodeGeneration(NamedBuildTarget.WebGL,Il2CppCodeGeneration.OptimizeSize);
        // The page shows its own loader (index.html): no Unity splash screen and its logo texture.
        PlayerSettings.SplashScreen.show=false;
        PlayerSettings.SplashScreen.showUnityLogo=false;
        AssetDatabase.SaveAssets();
    }

    // ---------- assets ----------
    static void Prepare(){
        // TMP Essential Resources are committed (imported once with Unity -importPackage, see lab/README.md).
        if(!AssetDatabase.LoadAssetAtPath<TMP_Settings>("Assets/TextMesh Pro/Resources/TMP Settings.asset"))
            throw new System.Exception("Missing TMP Essential Resources: import them (lab/README.md)");
        Folder("Assets/Art/Shapes");Folder("Assets/Materials");Folder("Assets/Prefabs");
        Shape("dot",64);
        Shape("disc",256);
        Ramp("fade_h",64);
        Silhouette("wheel_mask","wheel");Silhouette("shield_mask","t5");
        Sign("star_gold",false,Hex("ffe066"));
        Sign("star_amber",false,Hex("ffaa18"));
        Sign("cross_red",true,Color.white);
        // Specials (Fortune Circus dance, celebrateClover, flyTickets): CSS radial-gradient(circle) glows.
        Radial("glow_wheel",128,new[]{0f,.42f,.7f},new[]{new Color(1,240/255f,175/255f,.95f),new Color(1,190/255f,60/255f,.5f),new Color(1,190/255f,60/255f,0)});
        Radial("glow_pop",128,new[]{0f,.7f},new[]{new Color(1,240/255f,180/255f,.95f),new Color(1,190/255f,60/255f,0)});
        Radial("glow_clover",128,new[]{.24f,.45f,.7f},new[]{Hex("ffd855",0),Hex("ffe081",.533f),Hex("ffc132",0)});
        string[] tw={"fff6c8","ffd257","ff8cc0","ffffff","ffb347"};
        for(int i=0;i<tw.Length;i++)Twinkle("twinkle"+i,Hex(tw[i]));
        // defense.js: the red warning (stroke 4 px #ff3c50, drop-shadow 6 px #ff223388) and the
        // .park-defense-impact ring (90 px box, 4 px #fff5ac border, 22 px glow out, 18 px in).
        Stroke("red_ring",256,64,45,4,Hex("ff3c50"),Hex("ff2233",.53f),3,0);
        Stroke("red_bar",64,16,0,4,Hex("ff3c50"),Hex("ff2233",.53f),3,0);
        Stroke("gold_ring",256,82,47,4,Hex("fff5ac"),Hex("ffdc60"),11,9);
        // tony.js lines(): ellipses (stroke 3 px #e82839, fill #ff354410) and the polyline (3 px #ed3041)
        // under drop-shadow(0 0 3px #ffb3a5).
        Stroke("villain_ring",256,64,45,3,Hex("e82839"),Hex("ffb3a5",.48f),1.5f,1.5f,Hex("ff3544",16/255f));
        Stroke("villain_bar",64,16,0,3,Hex("ed3041"),Hex("ffb3a5",.48f),1.5f,0);
        // .park-dice-table:after: box-shadow inset 0 0 120px #0c0416 (.46), 9-sliced (Assets/Editor/RicoTextures).
        Inset("inset_shadow",180,60,Hex("0c0416",.46f));
        // spinFx bitmaps (Fortune Circus): canvas radial gradients reach half the side, not the corner.
        Radial("pulse_wave",256,new[]{0f,.24f,.34f,.43f,.52f,.64f,.80f,.94f,1f},new[]{Rgba(255,252,216,0),Rgba(255,248,196,0),Rgba(255,255,240,.92f),
            Rgba(255,212,64,.55f),Rgba(255,255,240,1),Rgba(255,204,48,1),Rgba(255,164,20,.58f),Rgba(255,164,20,0),Rgba(255,164,20,0)},.5f);
        Radial("pulse_comet",64,new[]{0f,.32f,.58f,.86f},new[]{Rgba(255,255,255,1),Hex("fff8c4"),Rgba(255,204,54,.95f),Rgba(255,168,24,0)},.5f);
        Astroid("pulse_star",48);
        FrameGlow("pulse_halo");
        // tony.js claw marks and the result portraits' drop-shadow (park.css .park-tony-portrait).
        Claws("tony_claws");
        foreach(var k in new[]{"tony","tucker","ray"})HeadShadow(k+"_head_shadow",k+"_head");
        // The reward receipt coin's drop-shadow (0 8px 10px: sigma 5 px at 110 px) and the ad clock ring.
        HeadShadow("coin_shadow","coin",5*250/110f);
        // The free spin shield's drop-shadow(0 0 9px #ffd85d): sigma 4.5 px at 56 px.
        HeadShadow("shield_glow","s5",4.5f*250/56f);
        Annulus("ad_ring",400,82*400/180f,5*400/180f);
        // Good Luck: the blank cell shimmer (radial-gradient(circle, rgba(255,220,140,.38), transparent 66%))
        // and the banner's box-shadows (0 10px 30px and 0 0 40px around its 155 x 103.2 stage px box, radius 20).
        Radial("luck_empty",128,new[]{0f,1f},new[]{Rgba(255,220,140,.38f),Rgba(255,200,100,0)},.5f);
        RectBlur("luck_shadow",133.4f,88.85f,20*Sk,15*Sk);
        RectBlur("luck_glow",133.4f,88.85f,20*Sk,20*Sk);
        // .park-gl-spark glow: box-shadow 0 0 10px 2px around the 8 px dot (a 12 px disc, sigma 5).
        RectBlur("gl_spark",12,12,6,5);
        spots=new Dictionary<string,Rect>();
        foreach(var line in File.ReadAllLines(Art+"bake.txt")){
            var f=line.Trim().Split(' ');if(f.Length!=5)continue;
            spots[f[0]]=new Rect(P(f[1]),P(f[2]),P(f[3]),P(f[4]));
        }
        font=AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(SdfPath);
        if(!font){
            var ttf=AssetDatabase.LoadAssetAtPath<Font>(FontPath);
            if(!ttf)throw new System.Exception("Missing "+FontPath);
            font=TMP_FontAsset.CreateFontAsset(ttf,90,9,GlyphRenderMode.SDFAA,512,512,AtlasPopulationMode.Dynamic,false);
            font.name="Baloo SDF";
            AssetDatabase.CreateAsset(font,SdfPath);
            font.material.name="Baloo SDF Material";font.atlasTexture.name="Baloo SDF Atlas";
            AssetDatabase.AddObjectToAsset(font.material,font);
            AssetDatabase.AddObjectToAsset(font.atlasTexture,font);
            if(!font.TryAddCharacters(Glyphs,out string missing))throw new System.Exception("Baloo lacks "+missing);
            font.atlasPopulationMode=AtlasPopulationMode.Static;
            EditorUtility.SetDirty(font);
            AssetDatabase.SaveAssets();
        }
        // The letters go to further atlas textures, so the digits keep theirs exactly.
        if(!font.HasCharacters(Letters,out _)){
            font.atlasPopulationMode=AtlasPopulationMode.Dynamic;font.isMultiAtlasTexturesEnabled=true;
            if(!font.TryAddCharacters(Letters,out string missing))throw new System.Exception("Baloo lacks "+missing);
            for(int i=1;i<font.atlasTextures.Length;i++){
                var tex=font.atlasTextures[i];
                if(tex&&!AssetDatabase.Contains(tex)){tex.name="Baloo SDF Atlas "+i;AssetDatabase.AddObjectToAsset(tex,font);}
            }
            font.atlasPopulationMode=AtlasPopulationMode.Static;
            EditorUtility.SetDirty(font);
            AssetDatabase.SaveAssets();
        }
        symbols=StaticFont(SymbolPath,SymbolSdf,"Symbols SDF",SymbolGlyphs,256);
        body=StaticFont(BodyPath,BodySdf,"Baloo Regular SDF",BodyText+AdFooter,512,64,6);
        semi=StaticFont(SemiPath,SemiSdf,"Baloo SemiBold SDF",AdNote0+AdNote1,256,64,6);
        // TMP defaults: Baloo is the only font, with no emoji sprites (the TMP sample font and
        // EmojiOne were removed from the Essentials: whatever sits in Resources ships in the build).
        var settings=new SerializedObject(AssetDatabase.LoadAssetAtPath<TMP_Settings>("Assets/TextMesh Pro/Resources/TMP Settings.asset"));
        settings.FindProperty("m_defaultFontAsset").objectReferenceValue=font;
        settings.FindProperty("m_defaultSpriteAsset").objectReferenceValue=null;
        settings.ApplyModifiedPropertiesWithoutUndo();
        Mat(DimMat,"Rico/UIFilter").SetVector("_Filter",new Vector4(.64f,.78f,0,0));
        Mat(PlateMat,"Rico/UIPlate");
        Mat(RingMat,"Rico/UIRing");
        Mat(AnticMat,"Rico/UIAntic");
        Mat(StrokeMat,"Rico/UIStroke");
        Mat(BlurMat,"Rico/UIBlur");
        Mat(BoltMat,"Rico/UIBolt");
        Mat(GlowMat,"Rico/UIGlow");
        Mat(TextGlowMat,"Hidden/RicoTextGlow");
        AssetDatabase.SaveAssets();
    }
    static float P(string s)=>float.Parse(s,System.Globalization.CultureInfo.InvariantCulture);
    static void Folder(string path){
        if(AssetDatabase.IsValidFolder(path))return;
        int cut=path.LastIndexOf('/');AssetDatabase.CreateFolder(path.Substring(0,cut),path.Substring(cut+1));
    }
    // A white antialiased circle filling a size x size sprite: `dot` for round specks, `disc` for circle masks.
    static void Shape(string name,int size){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        var t=new Texture2D(size,size,TextureFormat.RGBA32,false);
        var px=new Color32[size*size];float c=(size-1)/2f,r=size/2f-.5f;
        for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            float d=Mathf.Sqrt((x-c)*(x-c)+(y-c)*(y-c));
            px[y*size+x]=new Color32(255,255,255,(byte)Mathf.RoundToInt(Mathf.Clamp01(r-d+.5f)*255));
        }
        t.SetPixels32(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // A white antialiased ring (an SVG circle stroke) centred in a size x size sprite.
    static void Annulus(string name,int size,float radius,float width){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        var t=new Texture2D(size,size,TextureFormat.RGBA32,false);
        var px=new Color32[size*size];float c=(size-1)/2f;
        for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            float d=Mathf.Abs(Mathf.Sqrt((x-c)*(x-c)+(y-c)*(y-c))-radius);
            px[y*size+x]=new Color32(255,255,255,(byte)Mathf.RoundToInt(Mathf.Clamp01(width/2-d+.5f)*255));
        }
        t.SetPixels32(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // A static SDF font asset of a few glyphs (created once, committed; topped up when texts gain letters).
    static TMP_FontAsset StaticFont(string ttfPath,string sdfPath,string name,string chars,int atlas,int sampling=90,int padding=9){
        var f=AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(sdfPath);
        if(f){
            if(f.HasCharacters(chars,out _))return f;
            // New characters go to a further atlas texture, so the glyphs already there stay exactly.
            f.atlasPopulationMode=AtlasPopulationMode.Dynamic;f.isMultiAtlasTexturesEnabled=true;
            if(!f.TryAddCharacters(chars,out string lacking))throw new System.Exception(name+" lacks "+lacking);
            for(int i=1;i<f.atlasTextures.Length;i++){
                var tex=f.atlasTextures[i];
                if(tex&&!AssetDatabase.Contains(tex)){tex.name=name+" Atlas "+i;AssetDatabase.AddObjectToAsset(tex,f);}
            }
            f.atlasPopulationMode=AtlasPopulationMode.Static;
            EditorUtility.SetDirty(f);AssetDatabase.SaveAssets();
            return f;
        }
        var ttf=AssetDatabase.LoadAssetAtPath<Font>(ttfPath);
        if(!ttf)throw new System.Exception("Missing "+ttfPath);
        f=TMP_FontAsset.CreateFontAsset(ttf,sampling,padding,GlyphRenderMode.SDFAA,atlas,atlas,AtlasPopulationMode.Dynamic,false);
        f.name=name;
        AssetDatabase.CreateAsset(f,sdfPath);
        f.material.name=name+" Material";f.atlasTexture.name=name+" Atlas";
        AssetDatabase.AddObjectToAsset(f.material,f);
        AssetDatabase.AddObjectToAsset(f.atlasTexture,f);
        if(!f.TryAddCharacters(chars,out string missing))throw new System.Exception(name+" lacks "+missing);
        f.atlasPopulationMode=AtlasPopulationMode.Static;
        EditorUtility.SetDirty(f);
        AssetDatabase.SaveAssets();
        return f;
    }
    // A horizontal alpha ramp (white, transparent on the left), for the linear-gradient title rules.
    static void Ramp(string name,int size){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        var t=new Texture2D(size,4,TextureFormat.RGBA32,false);
        var px=new Color32[size*4];
        for(int y=0;y<4;y++)for(int x=0;x<size;x++)px[y*size+x]=new Color32(255,255,255,(byte)Mathf.RoundToInt((x+.5f)/size*255));
        t.SetPixels32(px);t.Apply();t.wrapMode=TextureWrapMode.Clamp;
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // A white silhouette of an art sprite (CSS mask: ... background: color), tinted by the image color.
    static void Silhouette(string name,string source){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        var t=new Texture2D(2,2,TextureFormat.RGBA32,false);
        t.LoadImage(File.ReadAllBytes(Art+source+".png"));
        var px=t.GetPixels32();
        for(int i=0;i<px.Length;i++)px[i]=new Color32(255,255,255,px[i].a);
        t.SetPixels32(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // radial-gradient(circle, ...) in a square box: the gradient ray reaches the farthest corner
    // (half the diagonal); colors mix premultiplied, as browsers do.
    static void Radial(string name,int size,float[] at,Color[] col,float reach=.70710678f){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        var t=new Texture2D(size,size,TextureFormat.RGBA32,false);
        var px=new Color[size*size];float c=size/2f,ray=size*reach;
        for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            float d=Mathf.Sqrt((x+.5f-c)*(x+.5f-c)+(y+.5f-c)*(y+.5f-c))/ray;
            int k=0;while(k<at.Length-1&&d>at[k+1])k++;
            Color a=col[k],b=col[Mathf.Min(k+1,at.Length-1)];
            float u=d<=at[0]?0:k==at.Length-1?1:Mathf.Clamp01((d-at[k])/(at[k+1]-at[k]));
            if(d<=at[0]){b=a;}
            float alpha=Mathf.Lerp(a.a,b.a,u);
            Color pre=Color.Lerp(new Color(a.r*a.a,a.g*a.a,a.b*a.a),new Color(b.r*b.a,b.g*b.a,b.b*b.a),u);
            px[y*size+x]=alpha>0?new Color(pre.r/alpha,pre.g/alpha,pre.b/alpha,alpha):new Color(b.r,b.g,b.b,0);
        }
        t.SetPixels(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // A stroke of width w at radius r (a ring; r = 0 draws a horizontal bar) with a gaussian glow
    // (sigma out and in, in px), in a texture of `size` px spanning +-extent px.
    static void Stroke(string name,int size,float extent,float r,float w,Color core,Color glow,float sigmaOut,float sigmaIn,Color fill=default){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        bool bar=r==0;
        var t=new Texture2D(bar?16:size,size,TextureFormat.RGBA32,false);
        int W=t.width;var px=new Color[W*size];float k=2*extent/size;
        for(int y=0;y<size;y++)for(int x=0;x<W;x++){
            float py=(y+.5f)*k-extent,qx=bar?0:(x+.5f)*k-extent;
            float d=bar?Mathf.Abs(py):Mathf.Abs(Mathf.Sqrt(qx*qx+py*py)-r);
            bool inner=!bar&&Mathf.Sqrt(qx*qx+py*py)<r;
            float a=Mathf.Clamp01(w/2-d+.5f*k);
            float beyond=Mathf.Max(0,d-w/2),sg=inner?sigmaIn:sigmaOut;
            float ga=sg>0?glow.a*Mathf.Exp(-beyond*beyond/(2*sg*sg)):0;
            float alpha=a+ga*(1-a);
            if(inner&&fill.a>0){
                // The ring over the fill (premultiplied).
                float cr=core.r*a+glow.r*ga*(1-a),cg=core.g*a+glow.g*ga*(1-a),cb=core.b*a+glow.b*ga*(1-a),fa=fill.a*(1-alpha);
                float oa=alpha+fa;px[y*W+x]=new Color((cr+fill.r*fa)/oa,(cg+fill.g*fa)/oa,(cb+fill.b*fa)/oa,oa);continue;
            }
            px[y*W+x]=alpha>0?new Color((core.r*a+glow.r*ga*(1-a))/alpha,(core.g*a+glow.g*ga*(1-a))/alpha,(core.b*a+glow.b*ga*(1-a))/alpha,alpha):new Color(glow.r,glow.g,glow.b,0);
        }
        t.SetPixels(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // An inset box-shadow (blur b = 2 sigma, no offset) of a box larger than 2 x border: the corner
    // `border` px square, mirrored to four, with a one-pixel center the 9-slice stretches.
    static void Inset(string name,int border,float sigma,Color color){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        int N=border*2+1;var t=new Texture2D(N,N,TextureFormat.RGBA32,false);var px=new Color[N*N];
        float Lit(int i){float d=Mathf.Min(i,N-1-i)+.5f;return d>=border?1:Phi(d/sigma);}
        for(int y=0;y<N;y++)for(int x=0;x<N;x++)px[y*N+x]=new Color(color.r,color.g,color.b,color.a*(1-Lit(x)*Lit(y)));
        t.SetPixels(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // A white rounded box (w x h design px, radius r) blurred by a gaussian of `sigma` (CSS blur = 2 sigma),
    // with 3 sigma of room around it, at 2 texture px per design px (RicoLuck.BlurPad).
    static void RectBlur(string name,float w,float h,float r,float sigma){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        const float K=2;float pad=3*sigma;
        int W=Mathf.CeilToInt((w+2*pad)*K),H=Mathf.CeilToInt((h+2*pad)*K);
        var t=new Texture2D(W,H,TextureFormat.RGBA32,false);var px=new Color[W*H];
        for(int y=0;y<H;y++)for(int x=0;x<W;x++){
            float u=(x+.5f)/K-pad-w/2,v=(y+.5f)/K-pad-h/2;
            float qx=Mathf.Abs(u)-(w/2-r),qy=Mathf.Abs(v)-(h/2-r);
            float d=new Vector2(Mathf.Max(qx,0),Mathf.Max(qy,0)).magnitude+Mathf.Min(Mathf.Max(qx,qy),0)-r;
            px[y*W+x]=new Color(1,1,1,Phi(-d/sigma));
        }
        t.SetPixels(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    static Color Rgba(int r,int g,int b,float a)=>new Color(r/255f,g/255f,b/255f,a);
    // spinFx star: four quadratic curves through the center, sqrt|x| + sqrt|y| <= 1 (white, tinted
    // by the image), supersampled 4 x 4.
    static void Astroid(string name,int size){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        var t=new Texture2D(size,size,TextureFormat.RGBA32,false);var px=new Color[size*size];
        for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            int n=0;
            for(int sy=0;sy<4;sy++)for(int sx=0;sx<4;sx++){
                float u=(x+(sx+.5f)/4)/size*2-1,v=(y+(sy+.5f)/4)/size*2-1;
                if(Mathf.Sqrt(Mathf.Abs(u))+Mathf.Sqrt(Mathf.Abs(v))<=1)n++;
            }
            px[y*size+x]=new Color(1,1,1,n/16f);
        }
        t.SetPixels(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // spinFx frame halo: a rounded rectangle (r 6) stroked three times with canvas shadows, 11 px
    // #ffaa14 (blur 26), 7 px #ffcf40 (blur 14) and 2.5 px #fffce1 (blur 5), in stage units (x Sk).
    // 9-sliced at 2 texture px per design px: 74 design px corners (the PAD of 34 units outside the
    // line, the glow inside), RicoTextures sets the 148 px border.
    static void FrameGlow(string name){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        const int Bp=148;const float K=.5f,B=Bp*K;int N=Bp*2+1;
        float pad=RicoPulse.HaloPad,r=6*Sk,half=B-pad;
        var layers=new[]{(w:11*Sk,s:13*Sk,c:Hex("ffaa14")),(w:7*Sk,s:7*Sk,c:Hex("ffcf40")),(w:2.5f*Sk,s:2.5f*Sk,c:Hex("fffce1"))};
        var t=new Texture2D(N,N,TextureFormat.RGBA32,false);var px=new Color[N*N];
        for(int y=0;y<N;y++)for(int x=0;x<N;x++){
            // The texture is a 2B square whose line runs `pad` inside its edges (the center pixel stretches).
            float qx=Mathf.Abs((x+.5f)*K-(B+K/2))-(half-r),qy=Mathf.Abs((y+.5f)*K-(B+K/2))-(half-r);
            float sd=new Vector2(Mathf.Max(qx,0),Mathf.Max(qy,0)).magnitude+Mathf.Min(Mathf.Max(qx,qy),0)-r,d=Mathf.Abs(sd);
            float pr=0,pg=0,pb=0,pa=0;
            foreach(var l in layers){
                float sh=Phi((l.w/2-d)/l.s)-Phi((-l.w/2-d)/l.s);
                pr=l.c.r*sh+pr*(1-sh);pg=l.c.g*sh+pg*(1-sh);pb=l.c.b*sh+pb*(1-sh);pa=sh+pa*(1-sh);
                float st=Mathf.Clamp01((l.w/2-d)/K+.5f);
                pr=l.c.r*st+pr*(1-st);pg=l.c.g*st+pg*(1-st);pb=l.c.b*st+pb*(1-st);pa=st+pa*(1-st);
            }
            px[y*N+x]=pa>0?new Color(pr/pa,pg/pa,pb/pa,pa):new Color(1,.67f,.08f,0);
        }
        t.SetPixels(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // tony.js claw marks: the three slashes of its 320 x 180 SVG (quadratic curves and lines), white
    // (tinted #101018 by the image), at 3 texture px per unit, 4 rows a pixel with exact spans.
    static void Claws(string name){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        const int K=3,W=320*K,H=180*K;
        float[][] paths={
            new float[]{8,49, 111,7,310,10, 237,16,168,32, 154,29, 143,36, 62,39,8,49},
            new float[]{0,105, 116,55,320,62, 244,68,182,84, 165,80, 151,88, 58,94,0,105},
            new float[]{18,164, 123,111,303,121, 222,125,175,144, 158,140, 149,146, 68,150,18,164}};
        // Each path: M p0, Q c p1, Q c p2, L p3, L p4, Q c p5 (back to p0), Z.
        var polys=new List<List<Vector2>>();
        foreach(var d in paths){
            var pts=new List<Vector2>{new Vector2(d[0],d[1])};
            void Quad(float cx,float cy,float x,float y){var a=pts[pts.Count-1];for(int i=1;i<=32;i++){float t=i/32f,u=1-t;pts.Add(new Vector2(u*u*a.x+2*u*t*cx+t*t*x,u*u*a.y+2*u*t*cy+t*t*y));}}
            Quad(d[2],d[3],d[4],d[5]);Quad(d[6],d[7],d[8],d[9]);
            pts.Add(new Vector2(d[10],d[11]));pts.Add(new Vector2(d[12],d[13]));
            Quad(d[14],d[15],d[16],d[17]);
            for(int i=0;i<pts.Count;i++)pts[i]*=K;
            polys.Add(pts);
        }
        var cover=new float[W*H];var xs=new List<float>();
        for(int y=0;y<H;y++)for(int sub=0;sub<4;sub++){
            float sy=y+(sub+.5f)/4;
            foreach(var pts in polys){
                xs.Clear();
                for(int i=0;i<pts.Count;i++){var a=pts[i];var b=pts[(i+1)%pts.Count];if(a.y<=sy==b.y<=sy)continue;xs.Add(a.x+(sy-a.y)/(b.y-a.y)*(b.x-a.x));}
                xs.Sort();
                for(int i=0;i+1<xs.Count;i+=2){
                    float x0=Mathf.Clamp(xs[i],0,W),x1=Mathf.Clamp(xs[i+1],0,W);
                    for(int x=(int)x0;x<Mathf.Min(W,Mathf.CeilToInt(x1));x++)cover[y*W+x]+=(Mathf.Min(x+1,x1)-Mathf.Max(x,x0))/4;
                }
            }
        }
        var t=new Texture2D(W,H,TextureFormat.RGBA32,false);var px=new Color32[W*H];
        // Texture rows run bottom-up; the SVG runs top-down.
        for(int y=0;y<H;y++)for(int x=0;x<W;x++)px[(H-1-y)*W+x]=new Color32(255,255,255,(byte)Mathf.RoundToInt(Mathf.Clamp01(cover[y*W+x])*255));
        t.SetPixels32(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // filter: drop-shadow(0 8px 14px) of a 125 px portrait: its silhouette at 2 texture px per design px,
    // 24 design px of room around it, blurred with a 7 px standard deviation (CSS blur radius / 2).
    static void HeadShadow(string name,string source,float sigma=14){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        var src=new Texture2D(2,2,TextureFormat.RGBA32,false);src.LoadImage(File.ReadAllBytes(Art+source+".png"));
        const int Side=250,Pad=48,N=Side+2*Pad;float Sigma=sigma;
        var a=new float[N*N];
        int sw=src.width,sh=src.height;var sp=src.GetPixels32();
        // Box-average the source alpha onto the 250 px square (object-fit: contain of a square image).
        for(int y=0;y<Side;y++)for(int x=0;x<Side;x++){
            int x0=x*sw/Side,x1=(x+1)*sw/Side,y0=y*sh/Side,y1=(y+1)*sh/Side;float sum=0;int n=0;
            for(int yy=y0;yy<y1;yy++)for(int xx=x0;xx<x1;xx++){sum+=sp[yy*sw+xx].a;n++;}
            a[(y+Pad)*N+x+Pad]=n>0?sum/n/255:0;
        }
        Object.DestroyImmediate(src);
        int r=Mathf.CeilToInt(3*Sigma);var k=new float[2*r+1];float kt=0;
        for(int i=-r;i<=r;i++){k[i+r]=Mathf.Exp(-i*i/(2*Sigma*Sigma));kt+=k[i+r];}
        for(int i=0;i<k.Length;i++)k[i]/=kt;
        var b=new float[N*N];
        for(int y=0;y<N;y++)for(int x=0;x<N;x++){float s2=0;for(int i=-r;i<=r;i++){int xx=x+i;if(xx>=0&&xx<N)s2+=a[y*N+xx]*k[i+r];}b[y*N+x]=s2;}
        for(int y=0;y<N;y++)for(int x=0;x<N;x++){float s2=0;for(int i=-r;i<=r;i++){int yy=y+i;if(yy>=0&&yy<N)s2+=b[yy*N+x]*k[i+r];}a[y*N+x]=s2;}
        var t=new Texture2D(N,N,TextureFormat.RGBA32,false);var px=new Color32[N*N];
        for(int i=0;i<px.Length;i++)px[i]=new Color32(255,255,255,(byte)Mathf.RoundToInt(Mathf.Clamp01(a[i])*255));
        t.SetPixels32(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // The standard normal distribution (Abramowitz and Stegun 7.1.26).
    static float Phi(float z){
        float x=Mathf.Abs(z)/Mathf.Sqrt(2),t=1/(1+.3275911f*x);
        float e=1-(((((1.061405429f*t-1.453152027f)*t)+1.421413741f)*t-.284496736f)*t+.254829592f)*t*Mathf.Exp(-x*x);
        return .5f*(1+(z<0?-e:e));
    }
    // Fortune Circus starUrls: a 48 px canvas with a warm radial glow and an eight-point star, at 2x
    // with 4 x 4 supersampling.
    static void Twinkle(string name,Color tone){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        const int N=96;const float K=48f/N;
        var star=new[]{new Vector2(24,4),new Vector2(29,19),new Vector2(44,24),new Vector2(29,29),new Vector2(24,44),new Vector2(19,29),new Vector2(4,24),new Vector2(19,19)};
        bool Inside(Vector2 p){bool o=false;for(int i=0,j=star.Length-1;i<star.Length;j=i++){var a=star[i];var b=star[j];if((a.y>p.y)!=(b.y>p.y)&&p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x)o=!o;}return o;}
        var t=new Texture2D(N,N,TextureFormat.RGBA32,false);var px=new Color[N*N];
        for(int y=0;y<N;y++)for(int x=0;x<N;x++){
            float r=0,g=0,b=0,a=0;
            for(int sy=0;sy<4;sy++)for(int sx=0;sx<4;sx++){
                var p=new Vector2((x+(sx+.5f)/4)*K,48-(y+(sy+.5f)/4)*K);
                float u=Mathf.Clamp01(Vector2.Distance(p,new Vector2(24,24))/24);
                float ga=.55f*(1-u);Color under=Color.Lerp(new Color(1,230/255f,140/255f),new Color(1,220/255f,120/255f),u);
                float pr=under.r*ga,pg=under.g*ga,pb=under.b*ga,pa=ga;
                if(Inside(p)){pr=tone.r;pg=tone.g;pb=tone.b;pa=1;}
                r+=pr;g+=pg;b+=pb;a+=pa;
            }
            r/=16;g/=16;b/=16;a/=16;
            px[y*N+x]=a>0?new Color(r/a,g/a,b/a,a):new Color(1,1,1,0);
        }
        t.SetPixels(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    // circus-aaa-fx.js anticipation signs at r = 1 in a square of half side 1.16 r, supersampled 4 x 4:
    // the gold sparkle (aura of 1.15 r, concave four-point star with a diagonal gradient through
    // `tone`, white core of .36 r) or the red cross (aura of 1.6 rad, three stroked diagonals, rad = .72 r).
    static void Sign(string name,bool cross,Color tone){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        const int N=128;const float E=1.16f;
        var t=new Texture2D(N,N,TextureFormat.RGBA32,false);
        var px=new Color[N*N];
        Color Over(Color top,Color under)=>new Color(top.r+under.r*(1-top.a),top.g+under.g*(1-top.a),top.b+under.b*(1-top.a),top.a+under.a*(1-top.a));
        Color Pre(Color c,float a){a*=c.a;return new Color(c.r*a,c.g*a,c.b*a,a);}
        Color Mix(Color a,Color b,float k)=>Color.Lerp(a,b,Mathf.Clamp01(k));
        bool Star(float x,float y,float r)=>Mathf.Sqrt(Mathf.Abs(x))+Mathf.Sqrt(Mathf.Abs(y))<=Mathf.Sqrt(r);
        float Seg(float x,float y,float ax,float ay,float bx,float by){
            float dx=bx-ax,dy=by-ay,h=Mathf.Clamp01(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy));
            float ex=x-ax-dx*h,ey=y-ay-dy*h;return Mathf.Sqrt(ex*ex+ey*ey);
        }
        bool X(float x,float y,float half,float w)=>Seg(x,y,-half,-half,half,half)<=w/2||Seg(x,y,half,-half,-half,half)<=w/2;
        for(int j=0;j<N;j++)for(int i=0;i<N;i++){
            var sum=new Color(0,0,0,0);
            for(int sj=0;sj<4;sj++)for(int si=0;si<4;si++){
                // Canvas coordinates: x right, y down, r = 1.
                float x=((i+(si+.5f)/4)/N*2-1)*E,y=-((j+(sj+.5f)/4)/N*2-1)*E,d=Mathf.Sqrt(x*x+y*y);
                var c=new Color(0,0,0,0);
                if(!cross){
                    if(d<1.15f)c=Pre(Mix(new Color(1,210/255f,64/255f,.52f),new Color(1,180/255f,32/255f,0),d/1.15f),1);
                    if(Star(x,y,1)){
                        float g=(x+y+2)/4;
                        var fill=g<.5f?Mix(Hex("fff7bd"),tone,g*2):Mix(tone,Hex("e68c08"),g*2-1);
                        c=Over(Pre(fill,1),c);
                    }
                    if(Star(x,y,.36f))c=Over(Pre(Color.white,.92f),c);
                }else{
                    float rad=.72f;
                    if(d<rad*1.6f)c=Pre(Mix(new Color(1,42/255f,62/255f,.55f),new Color(220/255f,16/255f,36/255f,0),d/(rad*1.6f)),1);
                    if(X(x,y,rad,rad*.62f))c=Over(Pre(Hex("7a0616"),1),c);
                    if(X(x,y,rad,rad*.42f))c=Over(Pre(Hex("ff384c"),1),c);
                    if(X(x,y,rad*.75f,rad*.16f))c=Over(Pre(Hex("ffd6dc"),1),c);
                }
                sum+=c/16;
            }
            px[j*N+i]=sum.a>0?new Color(sum.r/sum.a,sum.g/sum.a,sum.b/sum.a,sum.a):new Color(1,1,1,0);
        }
        t.SetPixels(px);t.Apply();
        File.WriteAllBytes(path,t.EncodeToPNG());
        Object.DestroyImmediate(t);
        AssetDatabase.ImportAsset(path);
    }
    static Material Mat(string path,string shader){
        var s=Shader.Find(shader);
        if(!s)throw new System.Exception("Missing shader "+shader);
        var m=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(!m){m=new Material(s);AssetDatabase.CreateAsset(m,path);}
        else if(m.shader!=s)m.shader=s;
        EditorUtility.SetDirty(m);
        return m;
    }
    static Material LoadMat(string path)=>AssetDatabase.LoadAssetAtPath<Material>(path);
    static Sprite S(string key)=>AssetDatabase.LoadAssetAtPath<Sprite>(Art+key+".png")??AssetDatabase.LoadAssetAtPath<Sprite>(Art+"Shapes/"+key+".png");
    static Sprite Need(string key){var s=S(key);if(!s)throw new System.Exception("Missing sprite "+key);return s;}
    static Rect Spot(string key){if(!spots.TryGetValue(key,out var r))throw new System.Exception("Missing spot "+key);return r;}

    // ---------- hierarchy (RicoUI: containers pivot at their top-left, elements at their center) ----------
    static RectTransform Group(Transform parent,string name,float x=0,float y=0,float w=Width,float h=Height,bool clip=false){
        var go=new GameObject(name,typeof(RectTransform));
        var rt=(RectTransform)go.transform;rt.SetParent(parent,false);
        rt.anchorMin=rt.anchorMax=rt.pivot=new Vector2(0,1);
        RicoUI.Frame(rt,x,y,w,h);
        if(clip)go.AddComponent<RectMask2D>();
        return rt;
    }
    // A hidden disc stencil for the CSS clip-path circle and ellipse reveals.
    static RectTransform CircleMask(Transform parent,string name){
        var rt=Group(parent,name,0,0,10,10);
        var img=rt.gameObject.AddComponent<Image>();img.sprite=Need("disc");img.raycastTarget=false;
        rt.gameObject.AddComponent<Mask>().showMaskGraphic=false;
        return rt;
    }
    static Image Img(Transform parent,string name,Sprite sprite,float x,float y,float w,float h,float turn=0,bool flipX=false){
        var go=new GameObject(name,typeof(RectTransform));
        var rt=(RectTransform)go.transform;rt.SetParent(parent,false);
        rt.anchorMin=rt.anchorMax=new Vector2(0,1);rt.pivot=new Vector2(.5f,.5f);
        var img=go.AddComponent<Image>();img.sprite=sprite;img.raycastTarget=false;
        RicoUI.Place(img,x,y,w,h,turn,flipX);
        return img;
    }
    // A baked piece at its web rectangle.
    static Image Put(Transform parent,string key,string name){
        var r=Spot(key);return Img(parent,name,Need(key),r.x+r.width/2,r.y+r.height/2,r.width,r.height);
    }
    static Image Pool(Transform parent,string name,Sprite sprite){var img=Img(parent,name,sprite,0,0,10,10);img.enabled=false;return img;}
    static Image[] Pool(Transform parent,string name,int n,Sprite sprite){
        var list=new Image[n];for(int i=0;i<n;i++)list[i]=Pool(parent,name+" "+i,sprite);return list;
    }
    static Image Filled(Image img,Image.FillMethod method){img.type=Image.Type.Filled;img.fillMethod=method;img.fillOrigin=0;img.fillAmount=1;return img;}
    static TMP_Text Text(Transform parent,string name,string text,float x,float y,float size,Color color,float w,float h){
        var go=new GameObject(name,typeof(RectTransform));
        var rt=(RectTransform)go.transform;rt.SetParent(parent,false);
        rt.anchorMin=rt.anchorMax=new Vector2(0,1);rt.pivot=new Vector2(.5f,.5f);
        var t=go.AddComponent<TextMeshProUGUI>();
        t.font=font;t.fontSize=size;t.color=color;t.text=text;t.raycastTarget=false;
        t.alignment=TextAlignmentOptions.Center;t.textWrappingMode=TextWrappingModes.NoWrap;t.overflowMode=TextOverflowModes.Overflow;
        // Baloo 2 digits sit .0265 em below the middle of the CSS line box.
        RicoUI.Place(rt,x,y+.0265f*size,w,h);
        return t;
    }
    // An invisible raycast target that forwards touches to RicoGame.KeyDown/KeyUp.
    static void Touch(Transform parent,string name,RicoGame game,int key,float x,float y,float w,float h){
        var img=Img(parent,name,null,x+w/2,y+h/2,w,h);
        img.color=Color.clear;img.raycastTarget=true;
        var so=new SerializedObject(img.gameObject.AddComponent<RicoKey>());
        so.FindProperty("game").objectReferenceValue=game;so.FindProperty("key").intValue=key;
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // Serialized references of a component, set by field name.
    sealed class Wire {
        readonly SerializedObject so;
        public Wire(Object target){so=new SerializedObject(target);}
        SerializedProperty F(string name){var p=so.FindProperty(name);if(p==null)throw new System.Exception("No field "+name+" on "+so.targetObject.GetType().Name);return p;}
        public Wire Set(string name,Object value){F(name).objectReferenceValue=value;return this;}
        public Wire Set(string name,Rect value){F(name).rectValue=value;return this;}
        public Wire Set(string name,Vector2 value){F(name).vector2Value=value;return this;}
        public Wire Set<T>(string name,IList<T> values) where T:Object{
            var p=F(name);p.arraySize=values.Count;
            for(int i=0;i<values.Count;i++)p.GetArrayElementAtIndex(i).objectReferenceValue=values[i];
            return this;
        }
        public Wire Set(string name,IList<Rect> values){
            var p=F(name);p.arraySize=values.Count;
            for(int i=0;i<values.Count;i++)p.GetArrayElementAtIndex(i).rectValue=values[i];
            return this;
        }
        public void Apply()=>so.ApplyModifiedPropertiesWithoutUndo();
    }

    // ---------- Slot prefab ----------
    static void BuildSlot(){
        var root=new GameObject("Slot",typeof(RectTransform));
        stage=(RectTransform)root.transform;
        stage.anchorMin=stage.anchorMax=stage.pivot=new Vector2(.5f,.5f);stage.sizeDelta=new Vector2(Width,Height);
        var game=root.AddComponent<RicoGame>();
        var hud=root.AddComponent<RicoHud>();
        var sky=BuildSky();
        var king=BuildTop(hud);
        var reels=BuildReels();
        BuildKeys(hud,game);
        var pulse=BuildPulse(reels);
        var fx=BuildWinFx();
        var specials=BuildSpecials();
        var clover=BuildClover();
        var luck=BuildLuck();
        var storm=BuildStorm();
        var dice=BuildDice();
        var villain=BuildVillain();
        var reward=BuildReward();
        var menu=BuildMenu();
        var flight=BuildFlight();
        new Wire(game).Set("sky",sky).Set("hud",hud).Set("reels",reels).Set("winFx",fx).Set("king",king).Set("specials",specials).Set("dice",dice).Set("menu",menu).Set("pulse",pulse).Set("villainFx",villain).Set("reward",reward).Set("clover",clover).Set("luck",luck).Set("storm",storm).Set("flight",flight).Apply();
        var wood=new AudioClip[9];
        for(int i=0;i<9;i++){wood[i]=AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/Audio/dice"+i+".wav");if(!wood[i])throw new System.Exception("Missing Assets/Audio/dice"+i+".wav");}
        new Wire(root.GetComponent<RicoSound>()).Set("wood",wood).Apply();
        if(!game.Wired)throw new System.Exception("Slot: RicoGame references not set");
        PrefabUtility.SaveAsPrefabAsset(root,SlotPath);
        Object.DestroyImmediate(root);
    }

    static RicoSky BuildSky(){
        var g=Group(stage,"Sky");var sky=g.gameObject.AddComponent<RicoSky>();
        var garden=Img(g,"Garden",Need("garden"),195,422,475,844);
        var sg=Spot("sky_grad");
        var band=Img(g,"Sky Band",Need("sky_grad"),195,sg.y+sg.height/2,sg.width,sg.height);
        Img(g,"Horizon",Need("sky"),195,37.65f,520,292.7f);
        // The sky canvas: 453 x 260 stage units shown at Sk from (Sx, Sy), clipped to its rectangle.
        float cw=453*Sk,ch=260*Sk;
        var living=Group(g,"Living",Sx,Sy,cw,ch,true);
        var back=Pool(living,"Back Cloud",12,Need("cloud0"));
        var puffs=Pool(living,"Puff",32,Need("dot"));
        var visitor=Pool(living,"Visitor",Need("plane"));
        var front=Pool(living,"Front Cloud",12,Need("cloud0"));
        var motes=Pool(living,"Mote",8,Need("dot"));
        Img(g,"Park",Need("skyline"),195,37.65f,520,292.7f);
        Shrubs(Group(g,"Shrubs",Sx,Sy,cw,ch,true));
        // Forest cameos, clipped to the forest band (206 stage units); the front shrubs cover their feet.
        var cameo=Group(g,"Cameo",Sx,Sy,cw,206*Sk,true);
        var shadow=Pool(cameo,"Shadow",Need("dot"));
        var parts=new Image[3];for(int i=0;i<3;i++)parts[i]=Img(cameo,"Part "+i,Need("tony_leg0"),0,0,10,10);
        var leavesMask=CircleMask(cameo,"Leaves Mask");
        var leaves=Img(leavesMask,"Leaves",Need("skyline"),0,0,10,10);
        leavesMask.gameObject.SetActive(false);cameo.gameObject.SetActive(false);
        var shrubsFront=Group(g,"Shrubs Front",Sx,Sy,cw,ch,true);
        Shrubs(shrubsFront);shrubsFront.gameObject.SetActive(false);
        new Wire(sky).Set("garden",garden).Set("skyGrad",band).Set("skyGradSpot",sg)
            .Set("backClouds",back).Set("frontClouds",front).Set("puffImages",puffs).Set("moteImages",motes).Set("visitorImage",visitor)
            .Set("clouds",new[]{Need("cloud0"),Need("cloud1")}).Set("plane",Need("plane")).Set("ufo",Need("ufo")).Set("rocket",Need("rocket"))
            .Set("shrubsFront",shrubsFront.gameObject).Set("cameo",cameo.gameObject).Set("cameoShadow",shadow).Set("leaves",leaves)
            .Set("cameoParts",parts).Set("leavesMask",leavesMask)
            .Set("tony",new[]{Need("tony_leg0"),Need("tony_leg1"),Need("tony_body")})
            .Set("ray",new[]{Need("ray_leg0"),Need("ray_leg1"),Need("ray_body")})
            .Set("tucker",new[]{Need("tucker_lw"),Need("tucker_rw"),Need("tucker_body")}).Apply();
        return sky;
    }
    // The three park shrubs standing on the forest floor (y 206 of the sky canvas).
    static void Shrubs(Transform g){
        float h=82*94f/256;var s=Need("shrub");
        Img(g,"Shrub 0",s,Sx+(-15+31)*Sk,Sy+(206-h*.72f/2)*Sk,62*Sk,h*.72f*Sk);
        Img(g,"Shrub 1",s,Sx+(35+41)*Sk,Sy+(206-h/2)*Sk,82*Sk,h*Sk);
        Img(g,"Shrub 2",s,Sx+(411-41)*Sk,Sy+(206-h/2)*Sk,82*Sk,h*Sk,0,true);
    }

    static RicoKing BuildTop(RicoHud hud){
        var g=Group(stage,"Top");
        // King Rico: the drawing and, above it, the one dissolving out; both turn around 50% 92%.
        var king=g.gameObject.AddComponent<RicoKing>();
        var body=Img(g,"King Rico",Need("master"),193.71f,44.76f+204.34f/2,203.48f,204.34f);
        var fade=Img(g,"King Fade",Need("master"),193.71f,44.76f+204.34f/2,203.48f,204.34f);
        fade.enabled=false;
        foreach(var img in new[]{body,fade}){img.rectTransform.pivot=new Vector2(.5f,.08f);RicoUI.Place(img,193.71f,44.76f+.92f*204.34f,203.48f,204.34f);}
        var w=new Wire(king).Set("body",body).Set("fade",fade);
        foreach(var pose in new[]{"master","blink","wink","look","happy","sad","surprised","cheerRise","cheer","cheerFall","land"})w.Set(pose,Need(pose));
        w.Apply();
        const float k=1.25f*.8609f;
        var ws=Spot("wallet");
        var wallet=Img(g,"Wallet",Need("wallet"),ws.x+ws.width/2,ws.y+ws.height/2,ws.width,ws.height);wallet.material=LoadMat(DimMat);
        wallet.type=Image.Type.Sliced;wallet.pixelsPerUnitMultiplier=3;
        var walletRing=Img(g,"Wallet Hit",null,ws.x+ws.width/2,ws.y+ws.height/2,10,10);walletRing.material=LoadMat(PlateMat);walletRing.enabled=false;
        var walletCoin=Img(g,"Coin",Need("coin"),6.89f+3*k+14.25f*k,25.78f+2*k+14.25f*k,28.5f*k,28.5f*k);walletCoin.material=LoadMat(DimMat);
        var walletText=Text(g,"Balance","5.050",90,25.78f+16.25f*k,19*k,Hex("662c2c"),200,40);
        Put(g,"menu","Speed");Put(g,"park","Park");Put(g,"ad","Reward");
        // The x2 pill of the fast mode: a CSS plate (Rico/UIPlate, 24 px of room around it) and its label.
        var turbo=Group(g,"Fast");
        var pill=Img(turbo,"Pill",null,367,68,24+48,15+48);
        pill.material=LoadMat(PlateMat);
        Text(turbo,"Shadow","x2",367,68+1.2f,12,Hex("340a63"),40,20);
        Text(turbo,"Label","x2",367,68,12,Hex("fff9e4"),40,20);
        turbo.gameObject.SetActive(false);
        new Wire(hud).Set("wallet",wallet).Set("walletCoin",walletCoin).Set("walletRing",walletRing).Set("walletText",walletText).Set("walletSpot",ws)
            .Set("turbo",turbo.gameObject).Set("turboPill",pill).Apply();
        return king;
    }

    static RicoReels BuildReels(){
        var g=Group(stage,"Reels");var reels=g.gameObject.AddComponent<RicoReels>();
        float wh=ReelBottom-ReelTop;
        var paper=Img(g,"Paper",null,195,ReelTop+wh/2,394,wh);paper.color=Hex("fff9ec");
        // Each cell slot: two prize halo frames (not clipped), then its symbols clipped to the reel window.
        Image[] ha=new Image[12],hb=new Image[12],a=new Image[12],b=new Image[12];
        var cells=Group(g,"Cells");
        for(int col=0;col<3;col++)for(int row=-1;row<3;row++){
            int i=col*4+row+1;var cell=Group(cells,"Cell "+col+" "+row);
            ha[i]=Pool(cell,"Halo",Need("winfx0"));hb[i]=Pool(cell,"Halo Next",Need("winfx1"));
            var window=Group(cell,"Window",-1000,ReelTop,2390,wh,true);
            a[i]=Pool(window,"Symbol",Need("s0"));b[i]=Pool(window,"Symbol Blur",Need("n0"));
        }
        // Good Luck cells: the paper over held cells, the blank shimmer, the held symbols and their green rings.
        var lk=Group(g,"Good Luck");
        var patch=Pool(lk,"Paper",9,null);foreach(var pp in patch)pp.color=Hex("fff9ec");
        var blank=Pool(lk,"Blank",9,Need("luck_empty"));
        var held=Pool(lk,"Held",9,Need("s0"));
        var lockA=Pool(lk,"Lock",9,Need("lockfx0"));var lockB=Pool(lk,"Lock Next",9,Need("lockfx1"));
        var lockFrames=new Sprite[5];for(int i=0;i<5;i++)lockFrames[i]=Need("lockfx"+i);
        var lsz=Spot("lockfx0");
        var lines=new Image[8];var lg=Group(g,"Paylines");
        for(int i=0;i<8;i++){
            string key=i<3?"line_h":i<5?"line_d":"line_v";var ls=Spot(key);
            float lx=i<5?194.9f:LineX[i-5],ly=i<3?LineY[i]:i<5?373.98f:374.23f;
            lines[i]=Img(lg,"Payline "+i,Need(key),lx,ly,ls.width,ls.height,i<3?0:i==3?44.05f:i==4?-44.05f:90);
            lines[i].enabled=false;
        }
        // Third reel anticipation: glow (Rico/UIAntic) and ten signs, clipped to the third reel shell.
        var antic=Group(g,"Anticipation",263.38f,ReelTop,128.62f,383.84f,true);
        var glow=Img(antic,"Glow",null,263.38f+128.62f/2,ReelTop+383.84f/2,128.62f,383.84f);glow.material=LoadMat(AnticMat);
        var signs=Pool(antic,"Sign",10,Need("star_gold"));foreach(var sg in signs)sg.enabled=true;
        antic.gameObject.SetActive(false);
        Put(g,"reel_shade","Drum Shade");
        foreach(float dx in new[]{128.65f,261.35f})Img(g,"Divider",Need("divider"),dx,ReelTop+383.84f/2,5.1f,383.84f);
        var bt=Spot("bar_top");var bb=Spot("bar_bot");
        var barTop=Img(g,"Bar Top",Need("bar_top"),195,bt.y+bt.height/2,bt.width,bt.height);
        var barBot=Img(g,"Bar Bottom",Need("bar_bot"),195,bb.y+bb.height/2,bb.width,bb.height);
        Sprite[] sharp=new Sprite[16],soft=new Sprite[16],softer=new Sprite[16];var symSpots=new Rect[16];
        for(int i=0;i<16;i++){sharp[i]=S("s"+i);soft[i]=S("n"+i);softer[i]=S("m"+i);spots.TryGetValue("sym"+i,out symSpots[i]);}
        var halos=new Sprite[5];for(int i=0;i<5;i++)halos[i]=Need("winfx"+i);
        var fx=Spot("winfx0");
        new Wire(reels).Set("paper",paper).Set("barTop",barTop).Set("barBot",barBot).Set("barTopSpot",bt).Set("barBotSpot",bb)
            .Set("haloA",ha).Set("haloB",hb).Set("symA",a).Set("symB",b)
            .Set("sharp",sharp).Set("soft",soft).Set("softer",softer).Set("symbolSpots",symSpots)
            .Set("haloFrames",halos).Set("haloSize",new Vector2(fx.width,fx.height)).Set("paylines",lines)
            .Set("dim",LoadMat(DimMat)).Set("antic",antic).Set("anticGlow",glow).Set("signs",signs)
            .Set("goldStar",Need("star_gold")).Set("amberStar",Need("star_amber")).Set("redCross",Need("cross_red"))
            .Set("lockPatch",patch).Set("lockSym",held).Set("lockA",lockA).Set("lockB",lockB).Set("emptyGlow",blank)
            .Set("lockFrames",lockFrames).Set("lockSize",new Vector2(lsz.width,lsz.height)).Apply();
        return reels;
    }

    static void BuildKeys(RicoHud hud,RicoGame game){
        var g=Group(stage,"Keys");
        // SPIN: gold base, purple side, its light, cap, cap light, bet value, lit value, rim flash, Good Luck bar.
        var spin=Group(g,"Spin");
        Put(spin,"spin_base","Base");
        var edge=Filled(Put(spin,"spin_edge","Side"),Image.FillMethod.Vertical);
        var sideMask=CircleMask(spin,"Side Light");var side=Filled(Put(sideMask,"side_wash","Light"),Image.FillMethod.Vertical);
        var face=Put(spin,"spin_face","Cap");
        var washMask=CircleMask(spin,"Cap Light");var wash=Put(washMask,"spin_wash","Light");
        var label=Put(spin,"label3","Bet");
        var litMask=CircleMask(spin,"Bet Light");var lit=Put(litMask,"lit3","Lit Bet");
        var rim=Put(spin,"spin_rim","Rim");rim.enabled=false;
        // Hold line: the cap outline (277 x 107 SVG units), 3.5 wide #fff8a8, drop-shadow 3 px #ffe06d.
        var holdGo=new GameObject("Hold Line",typeof(RectTransform));
        var holdRt=(RectTransform)holdGo.transform;holdRt.SetParent(spin,false);
        holdRt.anchorMin=holdRt.anchorMax=new Vector2(0,1);holdRt.pivot=new Vector2(.5f,.5f);
        var hold=holdGo.AddComponent<RicoStroke>();hold.material=LoadMat(StrokeMat);hold.raycastTarget=false;
        RicoUI.Place(holdRt,SpinX+277*SpinK/2,SpinY-6*SpinK+107*SpinK/2,277*SpinK,107*SpinK);
        hold.enabled=false;
        Put(spin,"luck_track","Luck Track");
        var fill=Filled(Put(spin,"luck_fill","Luck Fill"),Image.FillMethod.Horizontal);fill.enabled=false;
        Put(spin,"luck_bolt","Luck Bolt");
        sideMask.gameObject.SetActive(false);washMask.gameObject.SetActive(false);litMask.gameObject.SetActive(false);
        // Bet keys: base, side, cap.
        var edges=new Image[2];var faces=new Image[2];var faceSpots=new Rect[2];var keys=new CanvasGroup[2];
        for(int s=0;s<2;s++){
            string name=s==0?"left":"right";var bg=Group(g,s==0?"Minus":"Plus");
            keys[s]=bg.gameObject.AddComponent<CanvasGroup>();keys[s].blocksRaycasts=false;keys[s].interactable=false;
            Put(bg,"bet_"+name+"_base","Base");
            edges[s]=Filled(Put(bg,"bet_"+name+"_edge","Side"),Image.FillMethod.Vertical);
            faces[s]=Put(bg,"bet_"+name+"_face","Cap");faceSpots[s]=Spot("bet_"+name+"_face");
        }
        // Shield and wheel medallions with their counts (white emboss 0.86 px below).
        var cnt=Spot("counter");var counts=new TMP_Text[2];var shadows=new TMP_Text[2];
        for(int d=0;d<2;d++){
            float left=d==0?16.55f:315f,cx=left+58.48f/2;var cg=Group(g,d==0?"Shields":"Wheels");
            Img(cg,"Medallion",Need("counter"),left+cnt.x+cnt.width/2,737.74f+cnt.y+cnt.height/2,cnt.width,cnt.height);
            // Icon and count centred on the white face (its centre is 752.3; the web sits them 7 px low).
            Img(cg,"Icon",Need(d==0?"t5":"wheel"),cx,743.8f-CounterLift+10.32f,20.64f,20.64f);
            shadows[d]=Text(cg,"Emboss","0/5",cx,764.4f-CounterLift+6.9f+.86f,16*.86f,Color.white,60,24);
            counts[d]=Text(cg,"Count","0/5",cx,764.4f-CounterLift+6.9f,16*.86f,Hex("521c28"),60,24);
        }
        // Touch areas of the web hit boxes (the gear is a 26 px circle; its square box is close enough).
        var touch=Group(g,"Touch");
        Touch(touch,"Menu Key",game,RicoKey.Menu,355-26,45.2f-26,52,52);
        Touch(touch,"Minus Key",game,RicoKey.Minus,12.25f,631.1f,77.4f,93.4f);
        Touch(touch,"Plus Key",game,RicoKey.Plus,300.35f,631.1f,77.4f,93.4f);
        Touch(touch,"Spin Key",game,RicoKey.Spin,SpinX,601.43f,238.22f,147);
        var ad=Spot("ad");
        Touch(touch,"Reward Key",game,RicoKey.Reward,ad.x,ad.y,ad.width,ad.height);
        var labels=new Sprite[13];var lits=new Sprite[13];var labelSpots=new Rect[13];var litSpots=new Rect[13];
        for(int i=0;i<13;i++){labels[i]=Need("label"+i);lits[i]=Need("lit"+i);labelSpots[i]=Spot("label"+i);litSpots[i]=Spot("lit"+i);}
        new Wire(hud).Set("spinEdge",edge).Set("spinFace",face).Set("label",label).Set("rim",rim).Set("luckFill",fill)
            .Set("sideWashMask",sideMask).Set("spinWashMask",washMask).Set("litMask",litMask)
            .Set("sideWash",side).Set("spinWash",wash).Set("lit",lit)
            .Set("spinFaceSpot",Spot("spin_face")).Set("spinWashSpot",Spot("spin_wash")).Set("sideWashSpot",Spot("side_wash"))
            .Set("rimSpot",Spot("spin_rim")).Set("luckFillSpot",Spot("luck_fill"))
            .Set("labels",labels).Set("lits",lits).Set("labelSpots",labelSpots).Set("litSpots",litSpots)
            .Set("holdLine",hold).Set("betKeys",keys)
            .Set("betEdges",edges).Set("betFaces",faces).Set("betFaceSpots",faceSpots)
            .Set("counts",counts).Set("countShadows",shadows).Apply();
    }

    // Wheel trio dance, shield lines and counter flights (pooled images, placed each frame).
    static RicoSpecials BuildSpecials(){
        var g=Group(stage,"Specials");var sp=g.gameObject.AddComponent<RicoSpecials>();
        var glows=Pool(g,"Glow",9,Need("glow_clover"));
        var copies=Pool(g,"Symbol",9,Need("s11"));
        var stars=Pool(g,"Star",7,Need("twinkle0"));
        var pop=Pool(g,"Pop",Need("glow_pop"));
        var flyer=Pool(g,"Flyer",Need("s11"));
        var warns=Pool(g,"Warning",3,Need("red_ring"));var bar=Pool(g,"Warning Line",Need("red_bar"));
        var impact=Pool(g,"Impact",Need("gold_ring"));
        var tw=new Sprite[5];for(int i=0;i<5;i++)tw[i]=Need("twinkle"+i);
        new Wire(sp).Set("glows",glows).Set("copies",copies).Set("stars",stars).Set("pop",pop).Set("flyer",flyer)
            .Set("twinkles",tw).Set("wheelGlow",Need("glow_wheel")).Set("cloverGlow",Need("glow_clover"))
            .Set("wheel",Need("s11")).Set("shield",Need("s5"))
            .Set("warns",warns).Set("warnLine",bar).Set("impact",impact).Set("filter",LoadMat(DimMat)).Set("popGlow",Need("glow_pop"))
            .Set("marks",Pool(g,"Villain Ring",3,Need("villain_ring"))).Set("markLine",Pool(g,"Villain Line",Need("villain_bar"))).Apply();
        return sp;
    }

    // spinFx: the wave, comets and sparks over the keys; the frame halo in the reels group (it follows
    // the reel camera), above the gold bars.
    static RicoPulse BuildPulse(RicoReels reels){
        var g=Group(stage,"Pulse");var pulse=g.gameObject.AddComponent<RicoPulse>();
        var halo=Pool(reels.transform,"Pulse Halo",Need("pulse_halo"));
        halo.type=Image.Type.Sliced;halo.pixelsPerUnitMultiplier=2;halo.fillCenter=true;
        var wave=Pool(g,"Wave",Need("pulse_wave"));
        var a=Pool(g,"Comet",Need("pulse_comet"));var b=Pool(g,"Comet",Need("pulse_comet"));
        var sparks=Pool(g,"Spark",8,Need("pulse_star"));
        new Wire(pulse).Set("wave",wave).Set("halo",halo).Set("cometA",a).Set("cometB",b).Set("sparks",sparks).Apply();
        return pulse;
    }

    // villain-dice.js over everything: the felt table (a 3D scene rendered into a texture), its vignette,
    // the caption, JOGAR DADO, the villain's portrait zoom and the number.
    // ---------- Menu and paytable (ui/menu.js, park.css, the pays overlay) ----------
    static List<Image> plateList;static List<Vector2> plateSizes;static List<int> plateLooks;
    // A CSS plate with its top-left at (x, y): the image has 24 px of room around it (Rico/UIPlate).
    static Image Plate(Transform parent,string name,float x,float y,float w,float h,int look){
        var img=Img(parent,name,null,x+w/2,y+h/2,w+48,h+48);img.material=LoadMat(PlateMat);
        plateList.Add(img);plateSizes.Add(new Vector2(w,h));plateLooks.Add(look);
        return img;
    }
    static Image Fill(Transform parent,string name,float x,float y,float w,float h,Color c){
        var img=Img(parent,name,null,x+w/2,y+h/2,w,h);img.color=c;return img;
    }
    // Text on one line, its CSS line box centered on cy, from `left` (or centered on it).
    static TMP_Text Line(Transform parent,string name,string text,float left,float cy,float size,Color c,float w,TextAlignmentOptions align=TextAlignmentOptions.Left){
        var t=Text(parent,name,text,left+w/2,cy,size,c,w,size*3);t.alignment=align;return t;
    }
    // A wrapped paragraph: CSS line-height `line` px from the line box top `top` (TMP sets the first
    // ascender at the rect top; CSS centers the content area in the line box).
    static TMP_Text Para(Transform parent,string name,string text,float left,float top,float w,float size,float line,Color c,int lines,TextAlignmentOptions align=TextAlignmentOptions.TopLeft){
        float ratio=(font.faceInfo.ascentLine-font.faceInfo.descentLine)/font.faceInfo.pointSize,h=line*lines+line;
        var t=Text(parent,name,text,left+w/2,0,size,c,w,h);
        t.alignment=align;t.textWrappingMode=TextWrappingModes.Normal;
        t.lineSpacing=(line/size-ratio)*100;
        float pad=(line-ratio*size)/2;
        // Middle alignment: `top` is the center of the block.
        if(align==TextAlignmentOptions.Left)RicoUI.Place(t.rectTransform,left+w/2,top,w,h);
        else RicoUI.Place(t.rectTransform,left+w/2,top+pad+h/2,w,h);
        return t;
    }
    static TMP_Text Icon(Transform parent,string name,string glyph,float cx,float cy,float size,Color c){
        var t=Text(parent,name,glyph,cx,cy,size,c,size*2,size*2);t.font=symbols;return t;
    }
    static void TapArea(Transform parent,string name,RicoMenu menu,int action,float x,float y,float w,float h){
        var img=Img(parent,name,null,x+w/2,y+h/2,w,h);
        img.color=Color.clear;img.raycastTarget=true;
        var so=new SerializedObject(img.gameObject.AddComponent<RicoTap>());
        so.FindProperty("menu").objectReferenceValue=menu;so.FindProperty("action").intValue=action;
        so.ApplyModifiedPropertiesWithoutUndo();
    }
    static RicoMenu BuildMenu(){
        plateList=new List<Image>();plateSizes=new List<Vector2>();plateLooks=new List<int>();
        var root=Group(stage,"Menu");var menu=root.gameObject.AddComponent<RicoMenu>();
        Color gold=Hex("ffd257"),cream=Hex("fff3c4"),label=Hex("f6e8ff"),rule=new Color(1,1,1,.08f);
        // The menu: shade (a touch outside closes), dialog 358 px wide at 72 px from the top.
        var open=Group(root,"Open");
        var shade=Img(open,"Shade",null,195,422,Width+48,Height+48);shade.material=LoadMat(PlateMat);shade.raycastTarget=true;
        var so=new SerializedObject(shade.gameObject.AddComponent<RicoTap>());
        so.FindProperty("menu").objectReferenceValue=menu;so.FindProperty("action").intValue=RicoMenu.Close;so.ApplyModifiedPropertiesWithoutUndo();
        var panel=Group(open,"Panel");
        Plate(panel,"Ring",14,70,362,716,0);
        Plate(panel,"Dialog",16,72,358,712,1);
        var blocker=Fill(panel,"Blocker",16,72,358,712,Color.clear);blocker.raycastTarget=true;
        Plate(panel,"Header",19,75,352,71,2);
        Fill(panel,"Header Rule",19,144.5f,352,1.5f,Hex("ffd660",.36f));
        // h2: 26 px 800 #fff3c4, text-shadow 0 2px 0 #3a0b5c.
        Line(panel,"Title Shadow","Menu",37,111+2,26,Hex("3a0b5c"),120);
        Line(panel,"Title","Menu",37,111,26,cream,120);
        Plate(panel,"Close",309,89,44,44,3);
        Icon(panel,"Close Mark","✕",331,111,22,Hex("fff8dc"));
        var screen=Line(panel,"Screen","Fortune Circus",37,169,14,Hex("c9a3e6"),300);screen.characterSpacing=100f/14;
        // Fullscreen row (offered when the browser has the Fullscreen API): ⛶ drawn as four corners.
        var full=Group(panel,"Fullscreen");
        for(int k=0;k<4;k++){
            float sx=k%2==0?-1:1,sy=k<2?-1:1,px=49+sx*7.5f,py=213+sy*7.5f;
            Fill(full,"Corner H",sx<0?px:px-5,sy<0?py:py-2.2f,5,2.2f,gold);
            Fill(full,"Corner V",sx<0?px:px-2.2f,sy<0?py:py-5,2.2f,5,gold);
        }
        var fullLabel=Line(full,"Label","Tela cheia",71,213,19,label,263.5f);
        Line(full,"Arrow","›",344.5f,213,26,gold,8.5f,TextAlignmentOptions.Center);
        var lower=Group(panel,"Lower");
        string[] names={"Música","Efeitos sonoros","Vibração"},icons={"♪","♫","≈"},levelNames={"OFF","50%","100%"};
        var pills=new Image[9];var levelTexts=new TMP_Text[9];
        for(int r=0;r<3;r++){
            float top=246+75*r,cy=top+37.5f;
            Icon(lower,names[r]+" Icon",icons[r],49,cy,22,gold);
            Para(lower,names[r],names[r],71,cy,122,19,22.8f,label,1,TextAlignmentOptions.Left);
            Plate(lower,names[r]+" Levels",203,top+12,150,50,4);
            for(int i=0;i<3;i++){
                pills[r*3+i]=Plate(lower,levelNames[i]+" Pill",206+49*i,top+15,46,44,5);
                levelTexts[r*3+i]=Line(lower,levelNames[i],levelNames[i],206+49*i,top+37,14,Hex("e8d4ff"),46,TextAlignmentOptions.Center);
            }
            Fill(lower,"Rule",37,top+74,316,1,rule);
        }
        Icon(lower,"Paytable Icon","◇",49,504,22,gold);
        Line(lower,"Paytable","Tabela de pagamentos",71,504,19,label,263.5f);
        Line(lower,"Paytable Arrow","›",344.5f,504,26,gold,8.5f,TextAlignmentOptions.Center);
        // Seu progresso: padding 14 18, h3 19 px, paragraphs 16 px / 1.45 (the balance is not kept yet).
        Plate(lower,"Progress",33,545,324,224.2f,6);
        Line(lower,"Progress Title","Seu progresso",52,575,19,cream,286);
        Color paper=Hex("dcc2f0");
        Para(lower,"Details",Details,52,597,286,16,23.2f,paper,4).font=body;
        Para(lower,"Saved",Saved,52,695.8f,286,16,23.2f,paper,1).font=body;
        Para(lower,"Coins",Virtual,52,725,286,16,23.2f,paper,1).font=body;
        // Touch areas over everything of the dialog.
        TapArea(panel,"Close Key",menu,RicoMenu.Close,309,89,44,44);
        TapArea(full,"Fullscreen Key",menu,RicoMenu.Full,37,180,316,66);
        for(int r=0;r<3;r++)for(int i=0;i<3;i++)TapArea(lower,names[r]+" "+levelNames[i]+" Key",menu,RicoMenu.Level+r*3+i,206+49*i,246+75*r+15,46,44);
        TapArea(lower,"Paytable Key",menu,RicoMenu.Pays,37,471,316,66);
        // The paytable, laid out in the stage (453 px scaled to 390): a touch anywhere goes back to the menu.
        var pays=Group(root,"Paytable");
        var paysShade=Img(pays,"Shade",null,195,422,Width+48,Height+48);paysShade.material=LoadMat(PlateMat);paysShade.raycastTarget=true;
        so=new SerializedObject(paysShade.gameObject.AddComponent<RicoTap>());
        so.FindProperty("menu").objectReferenceValue=menu;so.FindProperty("action").intValue=RicoMenu.ClosePays;so.ApplyModifiedPropertiesWithoutUndo();
        const float k8=.8609f;
        void Title(string text,Color c,float top,float rule){
            float cy=top+10.75f;
            var left=Img(pays,text+" Rule",Need("fade_h"),43.6f+rule/2,cy,rule,1.7f);left.color=c;
            var right=Img(pays,text+" Rule",Need("fade_h"),346.3f-rule/2,cy,rule,1.7f,0,true);right.color=c;
            var t=Line(pays,text,text,0,cy,16*k8,c,390,TextAlignmentOptions.Center);t.characterSpacing=200f/16;
        }
        float[] cols={43.6f,146.8f,250};
        Image Tile(float x,float y,float h,int look,string sprite){
            Plate(pays,"Tile",x,y,96.3f,h,look);
            if(sprite==null)return null;
            var art=Img(pays,sprite,Need(sprite),x+25+23.2f,y+8.6f+23.2f,46.4f,46.4f);art.preserveAspect=true;return art;
        }
        Title("PRÊMIOS",gold,240.8f,108.5f);
        string[] prizes={"s10","s2","s0","s6","s8"},mults={"x0,3","x0,5","x0,7","x1,0","x1,5"};
        for(int i=0;i<5;i++){
            float x=cols[i%3],y=i<3?272.6f:363.8f;
            Tile(x,y,84.3f,7,prizes[i]);
            Line(pays,mults[i],mults[i],x,y+54.2f+13.75f,20*k8,gold,96.3f,TextAlignmentOptions.Center);
        }
        // Coluna x1, linha x2, diagonal x3: the 24-unit SVG glyphs at 20.6 px.
        Tile(250,363.8f,84.3f,8,null);
        Color dim=new Color(1,1,1,.22f);
        int[][] grey={new[]{5,5,19,5,5,12,19,12,5,19,19,19},new[]{5,5,12,5,19,5,5,19,12,19,19,19},new[]{12,5,19,5,5,12,19,12,5,19,12,19}};
        int[][] lit={new[]{12,5,12,12,12,19},new[]{5,12,12,12,19,12},new[]{5,5,12,12,19,19}};
        Color[] litColor={cream,gold,Hex("ffe27a")};
        for(int d=0;d<3;d++){
            float ox=258.6f,oy=370.7f+24.9f*d,u=20.6f/24;
            for(int i=0;i<12;i+=2)Img(pays,"Dot",Need("dot"),ox+grey[d][i]*u,oy+grey[d][i+1]*u,4*u,4*u).color=dim;
            Vector2 a=new Vector2(lit[d][0],lit[d][1]),b=new Vector2(lit[d][4],lit[d][5]);
            Img(pays,"Path",null,ox+(a.x+b.x)/2*u,oy+(a.y+b.y)/2*u,(b-a).magnitude*u,2.6f*u,Mathf.Atan2(b.y-a.y,b.x-a.x)*Mathf.Rad2Deg).color=gold;
            for(int i=0;i<6;i+=2)Img(pays,"Dot",Need("dot"),ox+lit[d][i]*u,oy+lit[d][i+1]*u,5.4f*u,5.4f*u).color=litColor[d];
            Line(pays,"x"+(d+1),"×"+(d+1),300,oy+10.3f,18*k8,litColor[d],37.7f,TextAlignmentOptions.Right);
        }
        Color green=Hex("7fe3a0"),red=Hex("ff7a7a");
        Title("POWER-UPS",green,458.4f,97.6f);
        Tile(cols[0],490.2f,62.8f,7,"s11");Tile(cols[1],490.2f,62.8f,7,"t5");
        Title("VILÕES",red,563.3f,115.4f);
        string[] heads={"tony_head","tucker_head","ray_head"};
        for(int i=0;i<3;i++)Tile(cols[i],595.1f,86,7,heads[i]);
        Line(pays,"Tony Takes","− $",cols[0],663.6f,19*k8,red,96.3f,TextAlignmentOptions.Center);
        for(int i=1;i<3;i++){
            Line(pays,"Takes","−",cols[i]+32.5f,663.6f,19*k8,red,8,TextAlignmentOptions.Center);
            Img(pays,i==1?"Wheels":"Shields",Need(i==1?"wheel_mask":"shield_mask"),cols[i]+53.95f,663.95f,18.9f,18.9f).color=red;
            pays.GetChild(pays.childCount-1).GetComponent<Image>().preserveAspect=true;
        }
        Plate(pays,"OK",148.4f,694.9f,93.2f,44.7f,9);
        var ok=Line(pays,"OK Label","OK",148.4f,717.25f,20*k8,Hex("4a1a00"),93.2f,TextAlignmentOptions.Center);ok.characterSpacing=100f/20;
        new Wire(menu).Set("menu",open.gameObject).Set("pays",pays.gameObject).Set("panel",panel).Set("lower",lower)
            .Set("shade",shade).Set("paysShade",paysShade).Set("blocker",blocker)
            .Set("plates",plateList).Set("pills",pills).Set("levelTexts",levelTexts)
            .Set("fullRow",full.gameObject).Set("fullLabel",fullLabel).Apply();
        var w=new SerializedObject(menu);
        var ps=w.FindProperty("plateSizes");ps.arraySize=plateSizes.Count;for(int i=0;i<plateSizes.Count;i++)ps.GetArrayElementAtIndex(i).vector2Value=plateSizes[i];
        var pl=w.FindProperty("plateLooks");pl.arraySize=plateLooks.Count;for(int i=0;i<plateLooks.Count;i++)pl.GetArrayElementAtIndex(i).intValue=plateLooks[i];
        w.ApplyModifiedPropertiesWithoutUndo();
        open.gameObject.SetActive(false);pays.gameObject.SetActive(false);
        return menu;
    }

    static RicoDice BuildDice(){
        var g=Group(stage,"Dice");var dice=g.gameObject.AddComponent<RicoDice>();
        var tableGo=new GameObject("Table",typeof(RectTransform));
        var trt=(RectTransform)tableGo.transform;trt.SetParent(g,false);trt.anchorMin=trt.anchorMax=new Vector2(0,1);trt.pivot=new Vector2(.5f,.5f);
        var table=tableGo.AddComponent<RawImage>();table.raycastTarget=true;table.material=Mat("Assets/Materials/RicoOpaque.mat","Rico/UIOpaque");RicoUI.Place(table,195,422,Width,Height);
        var tray=Img(g,"Vignette",Need("inset_shadow"),195,422,Width,Height);tray.type=Image.Type.Sliced;tray.fillCenter=true;
        var captionShadow=Text(g,"Caption Shadow","Preparando o dado…",195,620,25,Hex("180822",.62f),Width,30);
        var caption=Text(g,"Caption","Preparando o dado…",195,617,25,Hex("fff7e8"),Width,30);
        var button=Img(g,"Throw",null,195,790,308,96);button.material=LoadMat(PlateMat);button.raycastTarget=true;
        var labelShadow=Text(g,"Label Shadow","JOGAR DADO",195,791,20,new Color(1,1,1,.65f),260,48);
        var label=Text(g,"Label","JOGAR DADO",195,790,20,Hex("823318"),260,48);
        var zoom=Img(g,"Zoom",null,195,422,100,100);zoom.preserveAspect=true;
        var numberShadow=Text(g,"Number Shadow","0",195,430,240,new Color(0,0,0,.133f),480,288);
        var number=Text(g,"Number","0",195,422,240,Hex("fff6e3"),480,288);
        string[] kinds={"tony","tucker","ray"};
        var faces=new Texture2D[18];var heads=new Sprite[3];
        for(int k=0;k<3;k++){
            heads[k]=Need(kinds[k]+"_head");
            for(int n=0;n<6;n++){faces[k*6+n]=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Dice/"+kinds[k]+n+".png");if(!faces[k*6+n])throw new System.Exception("Missing die face "+kinds[k]+n);}
        }
        Texture2D Tex(string name){var t=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Dice/"+name+".png");if(!t)throw new System.Exception("Missing Assets/Dice/"+name+".png");return t;}
        // table.js: felt (roughness .96, bump), die (roughness .3), gold rail and wood base. The specular
        // setup keeps reflectance at 4%: the metallic one in Gamma space reflects 22% and greys the colors.
        Material Lit(string name,Color color,float gloss,float spec){
            var m=Mat("Assets/Materials/"+name+".mat","Standard (Specular setup)");
            m.color=color;m.SetFloat("_Glossiness",gloss);m.SetColor("_SpecColor",new Color(spec,spec,spec));
            m.SetFloat("_GlossyReflections",0);m.EnableKeyword("_GLOSSYREFLECTIONS_OFF");
            EditorUtility.SetDirty(m);return m;
        }
        var felt=Lit("DiceFelt",Color.white,.1f,.04f);
        felt.SetTexture("_MainTex",Tex("felt"));felt.SetTexture("_BumpMap",Tex("felt_bump"));felt.EnableKeyword("_NORMALMAP");
        var die=Lit("DiceDie",Color.white,.74f,.04f);
        var gold=Lit("DiceGold",new Color32(255,183,63,255),.45f,.04f);
        var wood=Lit("DiceWood",Hex("d98b16"),.3f,.04f);
        var emblem=Mat("Assets/Materials/DiceEmblem.mat","Sprites/Default");emblem.color=new Color(1,1,1,.3f);
        EditorUtility.SetDirty(emblem);
        new Wire(dice).Set("table",table).Set("tray",tray).Set("zoom",zoom).Set("button",button)
            .Set("caption",caption).Set("captionShadow",captionShadow).Set("label",label).Set("labelShadow",labelShadow)
            .Set("number",number).Set("numberShadow",numberShadow).Set("heads",heads).Set("faces",faces)
            .Set("felt",felt).Set("die",die).Set("gold",gold).Set("wood",wood).Set("emblem",emblem).Apply();
        AssetDatabase.SaveAssets();
        return dice;
    }

    // tony.js strikes (veil, claw marks) and the villains' result (.park-modal with .park-tony-result):
    // above the die table, under the Menu. RicoVillain sizes everything to the view each frame.
    static RicoVillain BuildVillain(){
        var g=Group(stage,"Villain");var fx=g.gameObject.AddComponent<RicoVillain>();
        var veil=Img(g,"Veil",null,195,422,Width,Height);veil.material=LoadMat(BlurMat);veil.enabled=false;
        var marks=new Image[6];var shadows=new Image[6];
        for(int i=0;i<6;i++){
            shadows[i]=Filled(Pool(g,"Claw Shadow "+i,Need("tony_claws")),Image.FillMethod.Horizontal);
            marks[i]=Filled(Pool(g,"Claw "+i,Need("tony_claws")),Image.FillMethod.Horizontal);
        }
        var result=Group(g,"Result");
        var shade=Img(result,"Shade",null,195,422,Width,Height);shade.material=LoadMat(BlurMat);shade.raycastTarget=true;
        var ring=Img(result,"Ring",null,195,422,410,375);ring.material=LoadMat(PlateMat);
        var panel=Img(result,"Panel",null,195,422,406,371);panel.material=LoadMat(PlateMat);panel.raycastTarget=true;
        string[] kinds={"tony","tucker","ray"};var heads=new Sprite[3];var headShadows=new Sprite[3];
        for(int k=0;k<3;k++){heads[k]=Need(kinds[k]+"_head");headShadows[k]=Need(kinds[k]+"_head_shadow");}
        var portraitShadow=Img(result,"Portrait Shadow",headShadows[0],195,330,173,173);portraitShadow.color=new Color(42/255f,10/255f,8/255f,.35f);
        var portrait=Img(result,"Portrait",heads[0],195,322,125,125);portrait.preserveAspect=true;
        var total=Text(result,"Total","0",195,452,42.9f,Hex("c22036"),358,94);
        var button=Img(result,"Continue",null,195,528,356,104);button.material=LoadMat(PlateMat);button.raycastTarget=true;
        // .park-action-blue: 800 18 px #fff5c6, text-shadow 0 2px #254572.
        var labelShadow=Text(result,"Label Shadow","CONTINUAR",195,530,18,Hex("254572"),308,30);
        var label=Text(result,"Label","CONTINUAR",195,528,18,Hex("fff5c6"),308,30);
        foreach(var x in new Graphic[]{shade,ring,panel,portraitShadow,portrait,total,button,labelShadow,label})x.enabled=false;
        new Wire(fx).Set("veil",veil).Set("shade",shade).Set("ring",ring).Set("panel",panel).Set("portrait",portrait).Set("portraitShadow",portraitShadow)
            .Set("button",button).Set("marks",marks).Set("markShadows",shadows).Set("total",total).Set("label",label).Set("labelShadow",labelShadow)
            .Set("heads",heads).Set("headShadows",headShadows).Set("layer",g).Apply();
        return fx;
    }

    // The +1.000 test ad, its receipt and the coins flying to the wallet (reward-ad.js, reward-receipt.js):
    // over everything but the Menu. RicoReward lays them out to the view each frame.
    static RicoReward BuildReward(){
        var g=Group(stage,"Reward");var fx=g.gameObject.AddComponent<RicoReward>();
        var ad=Group(g,"Ad");
        var back=Img(ad,"Back",null,195,422,Width,Height);back.color=Color.black;back.raycastTarget=true;
        var title=Text(ad,"Title","SIMULAÇÃO DE ANÚNCIO",170,38,12,Hex("c5bca9"),300,24);title.alignment=TextAlignmentOptions.Left;title.characterSpacing=1.3f/12*100;
        var close=Img(ad,"Close",null,348,38,92,92);close.material=LoadMat(PlateMat);close.raycastTarget=true;
        var mark=Text(ad,"Close Mark","✕",348,38,20,Hex("fff3c4"),44,44);mark.font=symbols;
        var track=Img(ad,"Track",Need("ad_ring"),195,352,200,200);track.color=Hex("292319");
        var progress=Filled(Img(ad,"Progress",Need("ad_ring"),195,352,200,200),Image.FillMethod.Radial360);
        progress.fillOrigin=(int)Image.Origin360.Top;progress.fillClockwise=true;progress.color=Hex("ffd257");
        var capStart=Img(ad,"Cap Start",Need("dot"),195,261,6,6);capStart.color=Hex("ffd257");
        var capEnd=Img(ad,"Cap End",Need("dot"),195,261,6,6);capEnd.color=Hex("ffd257");
        var digits=Text(ad,"Digits","30",195,338,76,Hex("fff3c4"),120,152);
        var seconds=Text(ad,"Seconds","SEGUNDOS",195,394,12,Hex("b9a982"),120,24);seconds.characterSpacing=2f/12*100;
        var heading=Text(ad,"Heading","Aguarde para ganhar",195,485,25,Hex("fff3c4"),360,50);
        var prizeCoin=Img(ad,"Prize Coin",Need("coin"),103,536,36,36);
        var prize=Text(ad,"Prize","+1.000 MOEDAS",217,536,25,Hex("ffd257"),180,50);
        var note0=Text(ad,"Note 0",AdNote0,195,584,17,Hex("c5bca9"),300,34);note0.font=semi;
        var note1=Text(ad,"Note 1",AdNote1,195,608,17,Hex("c5bca9"),300,34);note1.font=semi;
        var footer=Text(ad,"Footer",AdFooter,195,820,12,Hex("8e887e"),360,24);footer.font=body;
        var rc=Group(g,"Receipt");
        var shade=Img(rc,"Shade",null,195,422,Width,Height);shade.raycastTarget=true;
        var panel=Img(rc,"Panel",null,195,422,396,443);panel.material=LoadMat(PlateMat);panel.raycastTarget=true;
        var head=Text(rc,"Heading","Você ganhou!",195,270,27,Hex("ffd257"),342,54);
        var coinShadow=Img(rc,"Coin Shadow",Need("coin_shadow"),195,366,152,152);coinShadow.color=new Color(33/255f,3/255f,61/255f,.4f);
        var coin=Img(rc,"Coin",Need("coin"),195,358,110,110);coin.preserveAspect=true;
        var amount=Text(rc,"Amount","1.000",195,455,48,Hex("fff3c4"),342,96);
        var unit=Text(rc,"Unit","moedas",195,498,25,Hex("fff3c4"),342,50);
        var ok=Img(rc,"OK",null,195,558,348,114);ok.material=LoadMat(PlateMat);ok.raycastTarget=true;
        var okShadow=Text(rc,"OK Shadow","OK",195,560,22,Hex("147a36"),294,44);
        var okLabel=Text(rc,"OK Label","OK",195,558,22,Hex("fff3c4"),294,44);
        var flying=Pool(g,"Flying Coin",12,Need("coin"));
        foreach(var x in new Graphic[]{back,title,close,mark,track,progress,capStart,capEnd,digits,seconds,heading,prizeCoin,prize,note0,note1,footer,
            shade,panel,head,coinShadow,coin,amount,unit,ok,okShadow,okLabel})x.enabled=false;
        new Wire(fx).Set("adBack",back).Set("close",close).Set("track",track).Set("progress",progress).Set("capStart",capStart).Set("capEnd",capEnd)
            .Set("prizeCoin",prizeCoin).Set("adTitle",title).Set("closeMark",mark).Set("digits",digits).Set("seconds",seconds).Set("adHeading",heading)
            .Set("prize",prize).Set("note0",note0).Set("note1",note1).Set("footer",footer)
            .Set("shade",shade).Set("panel",panel).Set("coin",coin).Set("coinShadow",coinShadow).Set("ok",ok)
            .Set("heading",head).Set("amount",amount).Set("unit",unit).Set("okLabel",okLabel).Set("okShadow",okShadow)
            .Set("flying",flying).Apply();
        return fx;
    }

    // The clover free spin's shield flying to SPIN (clover-free-spin.js): over the reels and keys.
    static RicoClover BuildClover(){
        var g=Group(stage,"Clover");var fx=g.gameObject.AddComponent<RicoClover>();
        var glow=Pool(g,"Glow",Need("shield_glow"));
        var shield=Pool(g,"Shield",Need("s5"));shield.preserveAspect=true;
        new Wire(fx).Set("shield",shield).Set("glow",glow).Apply();
        return fx;
    }

    // The GOOD LUCK! banner (featBanner): shadows, the pink plate (Rico/UIPlate) and two lines of Baloo 800
    // at 32 stage px, line-height 1.05 (Baloo's own line is 1.602 em), with its 3 px text-shadow.
    static RicoLuck BuildLuck(){
        var g=Group(stage,"Good Luck");var fx=g.gameObject.AddComponent<RicoLuck>();
        var shadow=Pool(g,"Shadow",Need("luck_shadow"));var glow=Pool(g,"Glow",Need("luck_glow"));
        var plate=Pool(g,"Plate",null);plate.material=LoadMat(PlateMat);
        var ts=Text(g,"Text Shadow","GOOD\nLUCK!",195,292,32*Sk,Hex("780028"),200,120);
        var tx=Text(g,"Text","GOOD\nLUCK!",195,292,32*Sk,Color.white,200,120);
        foreach(var t in new[]{ts,tx}){t.lineSpacing=(1.05f-1.602f)*100;t.enabled=false;}
        new Wire(fx).Set("plate",plate).Set("shadow",shadow).Set("glow",glow).Set("text",tx).Set("textShadow",ts).Apply();
        return fx;
    }

    // The Good Luck charge's lightning (goodluck-energy.js strike, park.css .park-gl-*), over the stage in
    // the page's order: the storm (backdrop and clouds), the bolt, the sparks and the white flash.
    static RicoStorm BuildStorm(){
        var g=Group(stage,"Storm");var fx=g.gameObject.AddComponent<RicoStorm>();
        var sky=Group(g,"Sky");var layer=sky.gameObject.AddComponent<CanvasGroup>();layer.blocksRaycasts=false;layer.interactable=false;
        var back=Img(sky,"Back",null,195,422,Width,Height);back.material=LoadMat(GlowMat);
        var clouds=Pool(sky,"Cloud",8,null);foreach(var c in clouds){c.material=LoadMat(GlowMat);c.enabled=true;}
        var bolt=Pool(g,"Bolt",Need("bolt0"));bolt.material=LoadMat(BoltMat);
        var glows=Pool(g,"Spark Glow",14,Need("gl_spark"));
        var sparks=Pool(g,"Spark",14,Need("dot"));
        var flash=Img(g,"Flash",null,195,422,Width,Height);flash.enabled=false;
        // The backdrop and clouds show with their layer (RicoStorm turns the whole Sky on and off).
        sky.gameObject.SetActive(false);
        new Wire(fx).Set("storm",layer).Set("back",back).Set("bolt",bolt).Set("flash",flash)
            .Set("clouds",clouds).Set("sparks",sparks).Set("sparkGlows",glows)
            .Set("bolts",new[]{Need("bolt0"),Need("bolt1"),Need("bolt2")}).Apply();
        return fx;
    }

    // The big win flight (bigwin-flight.js/.css) over everything, in the page's order: the sky (lawn, high
    // sky, space with its stars, the two cloud banks), the plane (propeller, body, pilot, front), the
    // jumping King and the score. A clear image over the whole view takes the touches. All of its art is
    // the repository's own files in Assets/Originals (Tools/originals.py), shown as the page shows them:
    // the plane through the regions of its SVG masks, the scenery atlas by halves, the stars drawn from
    // their SVG, and the page's blur, fades and gradients done by Rico/UISoft and Rico/UIGradient.
    static RicoFlight BuildFlight(){
        var g=Group(stage,"Flight");var fx=g.gameObject.AddComponent<RicoFlight>();
        var planeTex=Original<Texture2D>("assets/circus/bonus-plane.png");
        var atlas=Original<Texture2D>("assets/circus/flight-scenery-atlas.png");
        var lawnTex=Original<Texture2D>("assets/scenes/circus-garden-lawn-v2.png");
        var bankTex=Original<Texture2D>("assets/circus/flight-cloud-bank.png");
        var scene=Group(g,"Scene");var fade=scene.gameObject.AddComponent<CanvasGroup>();
        var shield=Img(scene,"Shield",null,195,422,Width*4,Height*4);shield.color=Color.clear;shield.raycastTarget=true;
        CanvasGroup Layer(RectTransform rt){var cg=rt.gameObject.AddComponent<CanvasGroup>();cg.blocksRaycasts=false;cg.interactable=false;return cg;}
        RectTransform Box(Transform parent,string name,float x0,float y0,float x1,float y1,Vector2 pivot){
            var rt=new GameObject(name,typeof(RectTransform)).GetComponent<RectTransform>();rt.SetParent(parent,false);
            rt.anchorMin=new Vector2(x0,y0);rt.anchorMax=new Vector2(x1,y1);rt.pivot=pivot;rt.offsetMin=rt.offsetMax=Vector2.zero;
            return rt;
        }
        // A texture shown whole or in part (uv in Unity's y-up units), as a free box or filling anchors.
        RawImage Raw(Transform parent,string name,Texture tex,Rect uv,Material mat=null){
            var go=new GameObject(name,typeof(RectTransform));var rt=(RectTransform)go.transform;rt.SetParent(parent,false);
            rt.anchorMin=rt.anchorMax=new Vector2(0,1);rt.pivot=new Vector2(.5f,.5f);
            var raw=go.AddComponent<RawImage>();raw.texture=tex;raw.uvRect=uv;raw.material=mat;raw.raycastTarget=false;return raw;
        }
        // An SVG region (viewBox units, y down) of the plane box: the same part of the image, sharp or blurred.
        RawImage Region(Transform parent,string name,Rect r,Vector2 view,Material mat=null,float alpha=1){
            var uv=new Rect(r.xMin/view.x,1-r.yMax/view.y,r.width/view.x,r.height/view.y);
            var raw=Raw(parent,name,planeTex,uv,mat);var rt=raw.rectTransform;
            rt.anchorMin=uv.min;rt.anchorMax=uv.max;rt.offsetMin=rt.offsetMax=Vector2.zero;
            raw.color=new Color(1,1,1,alpha);return raw;
        }
        var skyRt=Group(scene,"Sky");var sky=Layer(skyRt);
        // .park-bigwin-sky and .park-flight-highsky show the atlas's left half, .park-flight-space its right.
        var skyBack=Raw(skyRt,"Back",atlas,new Rect(0,0,.5f,1));
        var ground=Group(skyRt,"Ground");
        // .park-flight-ground: mask-image linear-gradient(transparent, #000 22%) over the lawn's own height.
        var lawnMat=Mat(LawnMat,"Rico/UISoft");lawnMat.SetFloat("_Sigma",0);lawnMat.SetFloat("_Fade",.22f);
        var lawn=new RawImage[4];for(int i=0;i<4;i++)lawn[i]=Raw(ground,"Lawn "+i,lawnTex,new Rect(0,0,1,1),lawnMat);
        var highRt=Group(skyRt,"High Sky");var high=Layer(highRt);
        var highBack=Raw(highRt,"Back",atlas,new Rect(0,0,.5f,1));
        var highMat=Gradient(HighSkyMat,0,new[]{0,.55f,1,1},new[]{"164b9eaa","3b8bd466","a6e7ff22","a6e7ff22"});
        var highTint=Img(highRt,"Tint",null,195,422,Width,Height);highTint.material=highMat;
        var spaceRt=Group(skyRt,"Space");var space=Layer(spaceRt);
        var spaceBack=Raw(spaceRt,"Back",atlas,new Rect(.5f,0,.5f,1));
        // .park-flight-stars: the SVG pattern (1000 x 1700) at the full width, three tiles, opacity .45.
        var starSvg=System.IO.File.ReadAllText(OriginalPath("ui/park/flight-stars.svg"));
        var starView=SvgView(starSvg);var starMat=Gradient(StarMat,1,new[]{0f,0,0,1},new[]{"ffffffff","ffffffff","ffffffff","ffffffff"});
        starMat.SetFloat("_Clip",1);starMat.SetVector("_Box",new Vector4(.5f,.5f,0,0));
        var stars=new RectTransform[3];
        for(int i=0;i<3;i++){
            var tile=Group(spaceRt,"Stars "+i);tile.pivot=new Vector2(.5f,.5f);stars[i]=tile;
            tile.gameObject.AddComponent<CanvasGroup>().alpha=.45f;
            foreach(var c in SvgCircles(starSvg)){
                // Each quad is twice the dot (_Box .5), room for its antialiased edge.
                var dot=Box(tile,"Star",(c.x-2*c.z)/starView.x,1-(c.y+2*c.z)/starView.y,(c.x+2*c.z)/starView.x,1-(c.y-2*c.z)/starView.y,new Vector2(.5f,.5f))
                    .gameObject.AddComponent<Image>();
                dot.material=starMat;dot.raycastTarget=false;var col=c.color;col.a*=c.w;dot.color=col;
            }
        }
        var cloudsRt=Group(skyRt,"Clouds");var clouds=Layer(cloudsRt);
        var bank=new RawImage[5];for(int i=0;i<5;i++)bank[i]=Raw(cloudsRt,"Cloud "+i,bankTex,new Rect(0,0,1,1));
        var nearRt=Group(skyRt,"Near Clouds");var near=Layer(nearRt);
        var nearBank=new RawImage[2];for(int i=0;i<2;i++)nearBank[i]=Raw(nearRt,"Cloud "+i,bankTex,new Rect(0,0,1,1));
        // The plane box (S px, pivot at 51.5% 42%); its parts sit at fractions of it (Unity's y up).
        var plane=Group(scene,"Plane",0,0,241.8f,241.8f);plane.pivot=new Vector2(.515f,.58f);
        var bodyMask=MaskRects(OriginalPath("ui/park/plane-body-mask.svg"),out var view);
        var bladeMask=MaskRects(OriginalPath("ui/park/plane-propeller-mask.svg"),out var bladeView);
        var propeller=Box(plane,"Propeller",0,0,1,1,new Vector2(.5f,.5f));
        // .park-propeller-disc: left 88%, top 22%, 9% x 54%, a radial gradient cut round, blur(.5px); its
        // quad has 2 px of room on each side for that edge.
        float pad=2/241.8f;
        var discMat=Gradient(DiscMat,1,new[]{.2f,.65f,.72f,.74f},new[]{"fff0ba0a","fff9df33","fff6db09","00000000"});
        discMat.SetFloat("_Clip",1);discMat.SetFloat("_Soft",2);discMat.SetVector("_Box",new Vector4(.09f/(.09f+2*pad),.54f/(.54f+2*pad),0,0));
        var disc=Box(propeller,"Disc",.88f-pad,.24f-pad,.97f+pad,.78f+pad,new Vector2(.5f,.5f)).gameObject.AddComponent<Image>();
        disc.material=discMat;disc.raycastTarget=false;
        // The rotors (.park-propeller-rotor): the whole image blurred (1.4 px, the ghost 1 px, RicoFlight
        // keeps it at the plane's size), seen through the blade mask, turning around 92.5% 49.2%.
        var rotorMat=Mat(RotorMat,"Rico/UISoft");rotorMat.SetFloat("_Sigma",1.4f/241.8f);rotorMat.SetFloat("_Fade",0);
        var ghostMat=Mat(GhostMat,"Rico/UISoft");ghostMat.SetFloat("_Sigma",1f/241.8f);ghostMat.SetFloat("_Fade",0);
        var ghost=Box(propeller,"Ghost",0,0,1,1,new Vector2(.925f,.508f));
        foreach(var r in bladeMask)Region(ghost,"Blade",r,bladeView,ghostMat,.28f);
        var rotor=Box(propeller,"Rotor",0,0,1,1,new Vector2(.925f,.508f));
        foreach(var r in bladeMask)Region(rotor,"Blade",r,bladeView,rotorMat,.46f);
        var body=Box(plane,"Body",0,0,1,1,new Vector2(.5f,.5f));
        foreach(var r in bodyMask)Region(body,"Part",r,view);
        var pilotBox=Box(plane,"Pilot",.31f,.44f,.74f,.87f,new Vector2(.5f,.5f));
        var pilotActor=Box(pilotBox,"Actor",0,0,1,1,new Vector2(.5f,.03f));
        Image Drawing(Transform parent,string name){
            var img=Box(parent,name,0,0,1,1,new Vector2(.5f,.5f)).gameObject.AddComponent<Image>();
            img.sprite=Need("master");img.raycastTarget=false;img.preserveAspect=true;return img;
        }
        var pilot=Drawing(pilotActor,"Drawing");var pilotOld=Drawing(pilotActor,"Leaving");pilotOld.enabled=false;
        // .park-bigwin-front: the masked image again, clip-path polygon(0 47%, 100% 47%, 100% 100%, 0 100%).
        var front=Box(plane,"Front",0,0,1,1,new Vector2(.5f,.5f));
        foreach(var r in bodyMask){
            float top=Mathf.Max(r.yMin,.47f*view.y);
            if(top<r.yMax)Region(front,"Part",Rect.MinMaxRect(r.xMin,top,r.xMax,r.yMax),view);
        }
        var jumper=Group(scene,"Jumper",0,0,203.48f,204.34f);jumper.pivot=new Vector2(.5f,.5f);
        var jumpActor=Box(jumper,"Actor",0,0,1,1,new Vector2(.5f,.03f));
        var jump=Drawing(jumpActor,"Drawing");var jumpOld=Drawing(jumpActor,"Leaving");jumpOld.enabled=false;
        var scoreRt=Group(scene,"Score");var score=Layer(scoreRt);
        RawImage GlowImage(Transform parent,string name){
            var raw=Raw(parent,name,null,new Rect(0,0,1,1));return raw;
        }
        // The tier (.park-bigwin-score>span): its result halo, its glow, two shadows and the stroked text.
        var tierHalo=GlowImage(scoreRt,"Tier Halo");var tierGlow=GlowImage(scoreRt,"Tier Glow");
        var tierDrop=Text(scoreRt,"Tier Drop","",195,500,31.2f,Color.black,600,80);
        var tierShade=Text(scoreRt,"Tier Shadow","",195,500,31.2f,Color.black,600,80);
        var tierFace=Text(scoreRt,"Tier","",195,500,31.2f,Color.white,600,80);
        var amount=Group(scoreRt,"Amount",195,600,100,100);amount.pivot=new Vector2(.5f,.5f);
        var glow=GlowImage(amount,"Glow");
        var drop=Text(amount,"Drop","",195,600,72,Color.black,600,144);
        var shade=Text(amount,"Shadow","",195,600,72,Color.black,600,144);
        var face=Text(amount,"Face","",195,600,72,Color.white,600,144);
        new Wire(fx).Set("scene",scene.gameObject).Set("fade",fade).Set("sky",sky).Set("high",high).Set("space",space).Set("clouds",clouds).Set("near",near).Set("score",score)
            .Set("skyBack",skyBack).Set("highBack",highBack).Set("highTint",highTint).Set("spaceBack",spaceBack).Set("lawn",lawn).Set("stars",stars)
            .Set("cloudBank",bank).Set("nearBank",nearBank).Set("plane",plane).Set("rotor",rotor).Set("ghost",ghost).Set("pilotBox",pilotBox).Set("jumper",jumper)
            .Set("rotorBlur",rotorMat).Set("ghostBlur",ghostMat)
            .Set("pilot",pilot).Set("pilotOld",pilotOld).Set("jump",jump).Set("jumpOld",jumpOld)
            .Set("tierFace",tierFace).Set("tierShadow",tierShade).Set("tierDrop",tierDrop).Set("tierGlow",tierGlow).Set("tierHalo",tierHalo)
            .Set("amount",amount).Set("amountGlow",glow).Set("amountFace",face).Set("amountShadow",shade).Set("amountDrop",drop)
            .Set("blur",LoadMat(TextGlowMat))
            .Set("master",Need("master")).Set("cheerRise",Need("cheerRise")).Set("cheer",Need("cheer")).Set("cheerFall",Need("cheerFall"))
            .Set("land",Need("land")).Set("happy",Need("happy")).Set("pilotSide",Need("pilotSide")).Apply();
        scene.gameObject.SetActive(false);
        return fx;
    }

    // ---------- the repository's original files (Assets/Originals, Tools/originals.py) ----------
    static string OriginalPath(string path)=>"Assets/Originals/"+path;
    static T Original<T>(string path) where T:Object{
        var a=AssetDatabase.LoadAssetAtPath<T>(OriginalPath(path));
        if(!a)throw new System.Exception("Missing original "+path);
        return a;
    }
    // A CSS gradient material (Rico/UIGradient): mode 0 linear top to bottom, 1 radial; four stops of
    // #rrggbbaa colors, premultiplied as the browser interpolates them.
    static Material Gradient(string path,int mode,float[] at,string[] colors){
        var m=Mat(path,"Rico/UIGradient");m.SetFloat("_Mode",mode);m.SetFloat("_Clip",0);m.SetFloat("_Soft",1);
        m.SetVector("_Box",new Vector4(1,1,0,0));m.SetVector("_Stops",new Vector4(at[0],at[1],at[2],at[3]));
        for(int i=0;i<4;i++){var c=Hex8(colors[i]);m.SetColor("_C"+i,new Color(c.r*c.a,c.g*c.a,c.b*c.a,c.a));}
        return m;
    }
    static Color Hex8(string h)=>new Color(System.Convert.ToInt32(h.Substring(0,2),16)/255f,System.Convert.ToInt32(h.Substring(2,2),16)/255f,
        System.Convert.ToInt32(h.Substring(4,2),16)/255f,System.Convert.ToInt32(h.Substring(6,2),16)/255f);
    static Vector2 SvgView(string svg){
        var v=System.Text.RegularExpressions.Regex.Match(svg,"viewBox=\"([^\"]+)\"").Groups[1].Value.Split(' ');
        return new Vector2(P(v[2]),P(v[3]));
    }
    // The circles of an SVG (cx, cy, r as xyz, opacity as w) with the fill they inherit.
    static List<(float x,float y,float z,float w,Color color)> SvgCircles(string svg){
        var list=new List<(float,float,float,float,Color)>();
        var fill=System.Text.RegularExpressions.Regex.Match(svg,"fill=\"#([0-9a-fA-F]{6})\"").Groups[1].Value;
        var color=Hex8(fill+"ff");
        foreach(System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(svg,"<circle([^>]*)/>")){
            string A(string name){var a=System.Text.RegularExpressions.Regex.Match(m.Groups[1].Value,name+"=\"([^\"]+)\"");return a.Success?a.Groups[1].Value:null;}
            list.Add((P(A("cx")),P(A("cy")),P(A("r")),A("opacity")!=null?P(A("opacity")):1,color));
        }
        if(list.Count==0)throw new System.Exception("No circles in the stars SVG");
        return list;
    }
    // The filled area of an SVG mask drawn with straight horizontal and vertical lines (M, H, V, L, Z),
    // as rectangles in viewBox units (y down): the area between the x of its corners, strip by strip,
    // inside where an odd number of its horizontal edges lie above (the even-odd rule, which equals
    // nonzero for these simple shapes); strips with the same rows merge.
    static List<Rect> MaskRects(string path,out Vector2 view){
        var svg=System.IO.File.ReadAllText(path);view=SvgView(svg);
        var edges=new List<(float y,float x0,float x1)>();var xs=new SortedSet<float>();
        foreach(System.Text.RegularExpressions.Match d in System.Text.RegularExpressions.Regex.Matches(svg," d=\"([^\"]+)\"")){
            var tokens=System.Text.RegularExpressions.Regex.Matches(d.Groups[1].Value,@"[MHVLZ]|-?\d*\.?\d+");
            float x=0,y=0,sx=0,sy=0;char cmd='M';
            void Line(float nx,float ny){if(ny==y&&nx!=x)edges.Add((y,Mathf.Min(x,nx),Mathf.Max(x,nx)));else if(nx!=x)throw new System.Exception("Diagonal edge in "+path);x=nx;y=ny;xs.Add(x);}
            for(int i=0;i<tokens.Count;i++){
                var t=tokens[i].Value;
                if(char.IsLetter(t[0])){cmd=t[0];if(cmd=='Z'){Line(sx,y);Line(sx,sy);}continue;}
                switch(cmd){
                    case 'M':x=sx=P(t);y=sy=P(tokens[++i].Value);xs.Add(x);cmd='L';break;
                    case 'L':Line(P(t),P(tokens[++i].Value));break;
                    case 'H':Line(P(t),y);break;
                    case 'V':Line(x,P(t));break;
                    default:throw new System.Exception("Unsupported path command in "+path);
                }
            }
        }
        var rects=new List<Rect>();var cut=new List<float>(xs);
        for(int i=0;i+1<cut.Count;i++){
            float mid=(cut[i]+cut[i+1])/2;var ys=new List<float>();
            foreach(var e in edges)if(e.x0<mid&&mid<e.x1)ys.Add(e.y);
            ys.Sort();
            for(int k=0;k+1<ys.Count;k+=2){
                var r=Rect.MinMaxRect(cut[i],ys[k],cut[i+1],ys[k+1]);
                int j=rects.FindIndex(o=>o.xMax==r.xMin&&o.yMin==r.yMin&&o.yMax==r.yMax);
                if(j>=0)rects[j]=Rect.MinMaxRect(rects[j].xMin,r.yMin,r.xMax,r.yMax);else rects.Add(r);
            }
        }
        if(rects.Count==0)throw new System.Exception("Empty mask "+path);
        return rects;
    }

    static RicoWinFx BuildWinFx(){
        var g=Group(stage,"Win FX");var fx=g.gameObject.AddComponent<RicoWinFx>();
        var rings=Pool(g,"Ring",6,null);foreach(var r in rings)r.material=LoadMat(RingMat);
        var sparks=Pool(g,"Spark",64,Need("coin"));
        var pop=Group(g,"Prize");
        var group=pop.gameObject.AddComponent<CanvasGroup>();group.blocksRaycasts=false;group.interactable=false;
        var plate=Img(pop,"Plate",null,195,300,148,80);plate.material=LoadMat(PlateMat);
        var shadow=Text(pop,"Shadow","+0,00",195,300,32*Sk,Hex("6b3404"),300,80);
        var text=Text(pop,"Amount","+0,00",195,300,32*Sk,Hex("fff8c8"),300,80);
        pop.gameObject.SetActive(false);
        new Wire(fx).Set("ringImages",rings).Set("sparkImages",sparks).Set("coin",Need("coin"))
            .Set("sparkSprites",new[]{Need("spark0"),Need("spark1"),Need("spark2")})
            .Set("pop",group).Set("popPlate",plate).Set("popText",text).Set("popShadow",shadow).Apply();
        return fx;
    }

    // ---------- scene ----------
    static void BuildScene(){
        // Open the new scene first: NewScene unloads assets loaded before it.
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        var camGo=new GameObject("Main Camera"){tag="MainCamera"};
        camGo.transform.position=new Vector3(0,0,-10);
        var cam=camGo.AddComponent<Camera>();
        cam.orthographic=true;cam.orthographicSize=5;
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=new Color(.1f,.47f,.88f);
        cam.allowHDR=false;cam.allowMSAA=false;
        // Layer 30 is the dice table, drawn only by its own camera (RicoDice).
        cam.cullingMask=~(1<<30);
        camGo.AddComponent<AudioListener>();
        var es=new GameObject("EventSystem");es.AddComponent<EventSystem>();es.AddComponent<StandaloneInputModule>();
        var canvasGo=new GameObject("Canvas",typeof(RectTransform));
        var canvas=canvasGo.AddComponent<Canvas>();
        canvas.renderMode=RenderMode.ScreenSpaceCamera;canvas.worldCamera=cam;canvas.planeDistance=100;
        var scaler=canvasGo.AddComponent<CanvasScaler>();
        scaler.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution=new Vector2(Width,Height);
        scaler.screenMatchMode=CanvasScaler.ScreenMatchMode.Expand;
        scaler.referencePixelsPerUnit=100;
        canvasGo.AddComponent<GraphicRaycaster>();
        var slot=(GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(SlotPath),scene);
        slot.transform.SetParent(canvasGo.transform,false);
        if(!slot.GetComponent<RicoGame>().Wired)throw new System.Exception("Main.unity: Slot not wired");
        EditorSceneManager.SaveScene(scene,ScenePath);
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(ScenePath,true)};
    }
}
