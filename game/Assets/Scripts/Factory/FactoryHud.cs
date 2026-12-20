using TMPro;
using UnityEngine;
using UnityEngine.UI;
using static KingRico.Factory.FactoryPalette;

namespace KingRico.Factory {
    // The screen layer of the factory, built in code on a 1080 x 2340 reference: stage and goal on top, the wallet
    // at the top right and three big buttons at the bottom. Everything shown here is live game state.
    public class FactoryHud {
        public RectTransform root,stage,bar,fill,money,coinIcon,drop,valor,rapid;
        public TextMeshProUGUI stageText,barText,moneyText,dropText,rateText,valorPrice,rapidPrice,valorLevel,rapidLevel,banner;
        public HoldButton dropButton,valorButton,rapidButton;
        public Image valorTag,rapidTag;
        public CanvasGroup bannerGroup;
        readonly TMP_FontAsset font;readonly Material text;
        readonly Sprite pill,round;
        public const float BarWidth=428;

        public FactoryHud(Camera cam,TMP_FontAsset font,Material text){
            this.font=font;this.text=text;
            pill=Rounded(128,60);round=Rounded(128,64);
            var go=new GameObject("HUD");var canvas=go.AddComponent<Canvas>();canvas.renderMode=RenderMode.ScreenSpaceCamera;canvas.worldCamera=cam;canvas.planeDistance=2;
            var scaler=go.AddComponent<CanvasScaler>();scaler.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;scaler.referenceResolution=new Vector2(1080,2340);scaler.matchWidthOrHeight=0;
            go.AddComponent<GraphicRaycaster>();
            root=(RectTransform)go.transform;
            // Leave room for the notch and the gesture bar on phones.
            var safe=new GameObject("Safe",typeof(RectTransform));safe.transform.SetParent(root,false);var sr=(RectTransform)safe.transform;
            sr.anchorMin=Vector2.zero;sr.anchorMax=Vector2.one;sr.offsetMin=sr.offsetMax=Vector2.zero;
            var area=Screen.safeArea;
            if(Screen.width>0&&Screen.height>0){sr.anchorMin=new Vector2(area.xMin/Screen.width,area.yMin/Screen.height);sr.anchorMax=new Vector2(area.xMax/Screen.width,area.yMax/Screen.height);}
            var p=sr;

            stage=Shadowed("Stage",p,new Vector2(.5f,1),new Vector2(0,-92),new Vector2(250,62),Hex("8a3cf0"),Hex("4a148c"));stageText=Text(stage,40,Color.white);
            bar=Shadowed("Goal",p,new Vector2(.5f,1),new Vector2(0,-162),new Vector2(440,54),Hex("2a0f4a"),Hex("12052a"));
            fill=Panel("Fill",bar,new Vector2(0,.5f),new Vector2(6,0),new Vector2(60,42),Hex("ffc21a"));fill.pivot=new Vector2(0,.5f);
            barText=Text(bar,32,Color.white);

            money=Shadowed("Money",p,new Vector2(1,1),new Vector2(-170,-92),new Vector2(300,76),Hex("1c0a33",.92f),Hex("0b0418"));
            moneyText=Text(money,46,Hex("ffd34d"),new Vector2(26,0));
            coinIcon=Panel("Coin",money,new Vector2(0,.5f),new Vector2(38,0),new Vector2(66,66),Hex("ff9e1a"),round);
            var face=Panel("Face",coinIcon,new Vector2(.5f,.5f),Vector2.zero,new Vector2(46,46),Hex("ffd04a"),round);Text(face,34,Hex("b35a00"),new Vector2(0,2)).text="$";

            drop=Shadowed("Soltar",p,new Vector2(.5f,0),new Vector2(0,190),new Vector2(420,170),Hex("8a3cf0"),Hex("4a148c"));
            dropText=Text(drop,66,Color.white,new Vector2(0,22));dropText.text="SOLTAR";
            rateText=Text(drop,32,Hex("ffe08a"),new Vector2(0,-44));
            dropButton=drop.gameObject.AddComponent<HoldButton>();

            valor=Upgrade("Valor","VALOR",p,new Vector2(0,0),new Vector2(150,190),out valorPrice,out valorLevel,out valorTag);valorButton=valor.gameObject.AddComponent<HoldButton>();
            rapid=Upgrade("Rapido","RÁPIDO",p,new Vector2(1,0),new Vector2(-150,190),out rapidPrice,out rapidLevel,out rapidTag);rapidButton=rapid.gameObject.AddComponent<HoldButton>();

            // Stage celebration banner across the middle of the screen.
            var b=Panel("Banner",p,new Vector2(.5f,.62f),Vector2.zero,new Vector2(760,190),Hex("ffc21a"));
            Panel("Inner",b,new Vector2(.5f,.5f),Vector2.zero,new Vector2(730,160),Hex("8a3cf0"));
            banner=Text(b,84,Color.white);bannerGroup=b.gameObject.AddComponent<CanvasGroup>();bannerGroup.alpha=0;bannerGroup.blocksRaycasts=false;
            foreach(var g in b.GetComponentsInChildren<Graphic>())g.raycastTarget=false;
        }
        RectTransform Upgrade(string name,string title,RectTransform p,Vector2 anchor,Vector2 pos,out TextMeshProUGUI price,out TextMeshProUGUI level,out Image tag){
            var r=Shadowed(name,p,anchor,pos,new Vector2(230,170),Hex("2f8cff"),Hex("1a4fb0"));
            Text(r,40,Color.white,new Vector2(0,38)).text=title;
            var t=Panel("Price",r,new Vector2(.5f,.5f),new Vector2(0,-26),new Vector2(170,56),Hex("3fd250"));tag=t.GetComponent<Image>();
            price=Text(t,34,Color.white);
            var lv=Panel("Level",r,new Vector2(1,1),new Vector2(-14,-6),new Vector2(64,64),Hex("ffc21a"),round);
            level=Text(lv,32,Hex("5a2a00"),new Vector2(0,2));
            return r;
        }
        public static Sprite Rounded(int size,int radius){
            var t=new Texture2D(size,size,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
            var px=new Color32[size*size];
            for(int y=0;y<size;y++)for(int x=0;x<size;x++){
                float dx=Mathf.Max(0,Mathf.Max(radius-x-.5f,x+.5f-(size-radius))),dy=Mathf.Max(0,Mathf.Max(radius-y-.5f,y+.5f-(size-radius)));
                float d=Mathf.Sqrt(dx*dx+dy*dy)-radius;px[y*size+x]=new Color32(255,255,255,(byte)(Mathf.Clamp01(.5f-d)*255));
            }
            t.SetPixels32(px);t.Apply(false,true);
            int b=Mathf.Min(radius,size/2-1);
            return Sprite.Create(t,new Rect(0,0,size,size),new Vector2(.5f,.5f),100,0,SpriteMeshType.FullRect,new Vector4(b,b,b,b));
        }
        RectTransform Panel(string name,RectTransform parent,Vector2 anchor,Vector2 pos,Vector2 size,Color c,Sprite s=null){
            var go=new GameObject(name,typeof(RectTransform));go.transform.SetParent(parent,false);
            var rt=(RectTransform)go.transform;rt.anchorMin=rt.anchorMax=anchor;rt.pivot=new Vector2(.5f,.5f);rt.anchoredPosition=pos;rt.sizeDelta=size;
            var img=go.AddComponent<Image>();img.sprite=s??pill;img.type=Image.Type.Sliced;img.color=c;return rt;
        }
        // A button over its own darker copy a few pixels lower: pressing it sinks it onto the shadow.
        RectTransform Shadowed(string name,RectTransform parent,Vector2 anchor,Vector2 pos,Vector2 size,Color c,Color under){
            Panel(name+" Shadow",parent,anchor,pos+new Vector2(0,-8),size,under).GetComponent<Image>().raycastTarget=false;
            return Panel(name,parent,anchor,pos,size,c);
        }
        TextMeshProUGUI Text(RectTransform parent,float size,Color c,Vector2 offset=default){
            var go=new GameObject("Text",typeof(RectTransform));go.transform.SetParent(parent,false);
            var rt=(RectTransform)go.transform;rt.anchorMin=Vector2.zero;rt.anchorMax=Vector2.one;rt.offsetMin=rt.offsetMax=Vector2.zero;rt.anchoredPosition=offset;
            var t=go.AddComponent<TextMeshProUGUI>();t.font=font;t.fontSharedMaterial=text;t.fontSize=size;t.color=c;t.alignment=TextAlignmentOptions.Center;t.textWrappingMode=TextWrappingModes.NoWrap;
            t.raycastTarget=false;return t;
        }
    }
}
