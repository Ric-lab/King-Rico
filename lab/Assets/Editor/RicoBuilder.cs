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
    const string AnticMat="Assets/Materials/RicoAntic.mat",StrokeMat="Assets/Materials/RicoStroke.mat";
    // Every character the texts show (wallet, prize, counters, x2): the font atlas is static.
    const string Glyphs="0123456789.,+-/x";
    // The words of the villain scenes (dado, resultado) and the rest of Portuguese, added to a second atlas.
    const string Letters="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzÁÀÂÃÉÊÍÓÔÕÚÇáàâãéêíóôõúç…!?:%$ ";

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
    // radial-gradient(circle, ...) in a square box: the gradient ray reaches the farthest corner
    // (half the diagonal); colors mix premultiplied, as browsers do.
    static void Radial(string name,int size,float[] at,Color[] col){
        string path=Art+"Shapes/"+name+".png";
        if(File.Exists(path))return;
        var t=new Texture2D(size,size,TextureFormat.RGBA32,false);
        var px=new Color[size*size];float c=size/2f,ray=size*.70710678f;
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
        var fx=BuildWinFx();
        var specials=BuildSpecials();
        var dice=BuildDice();
        new Wire(game).Set("sky",sky).Set("hud",hud).Set("reels",reels).Set("winFx",fx).Set("king",king).Set("specials",specials).Set("dice",dice).Apply();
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
        var wallet=Img(g,"Wallet",Need("wallet"),ws.x+ws.width/2,ws.y+ws.height/2,ws.width,ws.height);
        wallet.type=Image.Type.Sliced;wallet.pixelsPerUnitMultiplier=3;
        Img(g,"Coin",Need("coin"),6.89f+3*k+14.25f*k,25.78f+2*k+14.25f*k,28.5f*k,28.5f*k);
        var walletText=Text(g,"Balance","5.050",90,25.78f+16.25f*k,19*k,Hex("662c2c"),200,40);
        Put(g,"menu","Speed");Put(g,"park","Park");Put(g,"ad","Reward");
        // The x2 pill of the fast mode: a CSS plate (Rico/UIPlate, 24 px of room around it) and its label.
        var turbo=Group(g,"Fast");
        var pill=Img(turbo,"Pill",null,367,68,24+48,15+48);
        pill.material=LoadMat(PlateMat);
        Text(turbo,"Shadow","x2",367,68+1.2f,12,Hex("340a63"),40,20);
        Text(turbo,"Label","x2",367,68,12,Hex("fff9e4"),40,20);
        turbo.gameObject.SetActive(false);
        new Wire(hud).Set("wallet",wallet).Set("walletText",walletText).Set("walletSpot",ws)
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
        var lines=new Image[8];var lg=Group(g,"Paylines");
        for(int i=0;i<8;i++){
            string key=i<3?"line_h":i<5?"line_d":"line_v";var ls=Spot(key);
            float lx=i<5?194.9f:LineX[i-5],ly=i<3?LineY[i]:i<5?373.98f:374.23f;
            lines[i]=Img(lg,"Payline "+i,Need(key),lx,ly,ls.width,ls.height,i<3?0:i==3?44.05f:i==4?-44.05f:90);
            lines[i].enabled=false;
        }
        var veil=Group(g,"Velvet",-1000,ReelTop,2390,wh,true);
        var velvets=new Image[3];
        for(int col=0;col<3;col++)velvets[col]=Img(veil,"Velvet "+col,Need("velvet"),-4.05f+col*ColPitch+132.69f/2,ReelTop+383.84f*1.5f,132.69f,383.84f*3);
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
            .Set("haloFrames",halos).Set("haloSize",new Vector2(fx.width,fx.height)).Set("paylines",lines).Set("velvets",velvets)
            .Set("dim",LoadMat(DimMat)).Set("antic",antic).Set("anticGlow",glow).Set("signs",signs)
            .Set("goldStar",Need("star_gold")).Set("amberStar",Need("star_amber")).Set("redCross",Need("cross_red")).Apply();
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
            Img(cg,"Icon",Need(d==0?"t5":"wheel"),cx,743.8f+10.32f,20.64f,20.64f);
            shadows[d]=Text(cg,"Emboss","0/5",cx,764.4f+6.9f+.86f,16*.86f,Color.white,60,24);
            counts[d]=Text(cg,"Count","0/5",cx,764.4f+6.9f,16*.86f,Hex("521c28"),60,24);
        }
        // Touch areas of the web hit boxes (the gear is a 26 px circle; its square box is close enough).
        var touch=Group(g,"Touch");
        Touch(touch,"Fast Key",game,RicoKey.Speed,355-26,45.2f-26,52,52);
        Touch(touch,"Minus Key",game,RicoKey.Minus,12.25f,631.1f,77.4f,93.4f);
        Touch(touch,"Plus Key",game,RicoKey.Plus,300.35f,631.1f,77.4f,93.4f);
        Touch(touch,"Spin Key",game,RicoKey.Spin,SpinX,601.43f,238.22f,147);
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

    // villain-dice.js over everything: the felt table (a 3D scene rendered into a texture), its vignette,
    // the caption, JOGAR DADO, the villain's portrait zoom and the number.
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
