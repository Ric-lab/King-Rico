using TMPro;
using UnityEngine;
using UnityEngine.UI;
using static KingRico.Factory.FactoryPalette;

namespace KingRico.Factory {
    // The screen layer of the factory in the King Rico look of the slot: cream panels framed in gold with brown
    // text, the King's violet for the big SOLTAR button (like SPIN) and sky blue for the two upgrades.
    // Built in code on a 1080 x 2340 reference; everything shown here is live game state.
    public class FactoryHud {
        public RectTransform root,stage,bar,fill,money,coinIcon,drop,valor,rapid,shake;
        public Image shakeWait;public TextMeshProUGUI shakeText;
        public TextMeshProUGUI stageText,barText,moneyText,dropText,rateText,valorPrice,rapidPrice,valorLevel,rapidLevel,banner;
        public HoldButton dropButton,valorButton,rapidButton,shakeButton;
        public Image valorTag,rapidTag;
        public CanvasGroup bannerGroup;
        readonly TMP_FontAsset font;readonly Material text,plain;
        readonly Sprite pill,round,crown,soft;
        public const float BarWidth=452;
        static readonly Color Cream=Hex("fff3dc"),Gold=Hex("f2b632"),GoldDark=Hex("b9761a"),Brown=Hex("6b3a12"),
            Violet=Hex("7a3ff0"),VioletDark=Hex("4a1aa8"),Blue=Hex("3d8bff"),BlueDark=Hex("1f5fd0"),Green=Hex("3fc94e");

        public FactoryHud(Camera cam,TMP_FontAsset font,Material text,Material plain){
            this.font=font;this.text=text;this.plain=plain;
            pill=Rounded(128,60);round=Rounded(128,64);crown=Crown(128);soft=Soft(64);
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

            // Top left: the stage and its goal. Top right: the wallet.
            stage=Framed("Stage",p,new Vector2(0,1),new Vector2(190,-92),new Vector2(300,76),Cream);stageText=Text(stage,44,Brown,default,true);
            bar=Framed("Goal",p,new Vector2(0,1),new Vector2(270,-178),new Vector2(460,58),Hex("f3e2c0"));
            fill=Panel("Fill",bar,new Vector2(0,.5f),new Vector2(4,0),new Vector2(60,44),Gold);fill.pivot=new Vector2(0,.5f);
            var shine=Panel("Shine",fill,new Vector2(.5f,1),new Vector2(0,-10),new Vector2(-18,9),Hex("ffe39a"));shine.anchorMin=new Vector2(0,1);shine.anchorMax=new Vector2(1,1);
            barText=Text(bar,32,Brown,default,true);

            money=Framed("Money",p,new Vector2(1,1),new Vector2(-185,-92),new Vector2(330,84),Cream);
            moneyText=Text(money,50,Brown,new Vector2(30,0),true);
            coinIcon=Coin(money,new Vector2(0,.5f),new Vector2(40,0),78);

            // Bottom: SOLTAR in the King's violet on a gold plate, the upgrades in sky blue at its sides.
            // A soft dark contact shadow sits the row on the lawn and calms the grass stripes behind it (GPT, #31).
            var ground=Panel("Ground Shadow",p,new Vector2(.5f,0),new Vector2(0,150),new Vector2(1180,330),new Color(.02f,.12f,.01f,.7f),soft);
            ground.GetComponent<Image>().type=Image.Type.Simple;ground.GetComponent<Image>().raycastTarget=false;
            var dropShadow=Panel("Soltar Contact",p,new Vector2(.5f,0),new Vector2(0,82),new Vector2(560,90),new Color(0,.08f,0,.55f),soft);
            dropShadow.GetComponent<Image>().type=Image.Type.Simple;dropShadow.GetComponent<Image>().raycastTarget=false;
            var plate=Panel("Soltar Plate",p,new Vector2(.5f,0),new Vector2(0,176),new Vector2(470,200),Gold);plate.GetComponent<Image>().raycastTarget=false;
            Panel("Soltar Plate Edge",plate,new Vector2(.5f,0),new Vector2(0,10),new Vector2(470,24),GoldDark).GetComponent<Image>().raycastTarget=false;
            drop=Shadowed("Soltar",p,new Vector2(.5f,0),new Vector2(0,196),new Vector2(420,164),Hex("6a2fe6"),Hex("3a1090"));
            Panel("Soltar Shine",drop,new Vector2(.5f,1),new Vector2(0,-26),new Vector2(360,26),Hex("9a6bff")).GetComponent<Image>().raycastTarget=false;
            dropText=Text(drop,74,Color.white,new Vector2(0,18));dropText.text="SOLTAR";
            rateText=Text(drop,30,Hex("ffe08a"),new Vector2(0,-46));
            dropButton=drop.gameObject.AddComponent<HoldButton>();

            valor=Upgrade("Valor","VALOR",p,new Vector2(0,0),new Vector2(150,196),out valorPrice,out valorLevel,out valorTag);valorButton=valor.gameObject.AddComponent<HoldButton>();
            rapid=Upgrade("Auto","AUTO",p,new Vector2(1,0),new Vector2(-150,196),out rapidPrice,out rapidLevel,out rapidTag);rapidButton=rapid.gameObject.AddComponent<HoldButton>();

            // SACUDIR: a round gold button above AUTO; a dark wedge shows the 12 s it needs to recharge.
            Panel("Sacudir Contact",p,new Vector2(1,0),new Vector2(-150,346),new Vector2(220,60),new Color(0,.08f,0,.45f),soft).GetComponent<Image>().raycastTarget=false;
            var ssh=Panel("Sacudir Shadow",p,new Vector2(1,0),new Vector2(-150,410),new Vector2(188,188),GoldDark,round).GetComponent<Image>();ssh.raycastTarget=false;ssh.type=Image.Type.Simple;
            shake=Panel("Sacudir",p,new Vector2(1,0),new Vector2(-150,420),new Vector2(188,188),Gold,round);shake.GetComponent<Image>().type=Image.Type.Simple;
            var sf=Panel("Sacudir Face",shake,new Vector2(.5f,.5f),new Vector2(0,2),new Vector2(160,160),Hex("ffd45a"),round).GetComponent<Image>();sf.raycastTarget=false;sf.type=Image.Type.Simple;
            var wait=Panel("Sacudir Wait",shake,new Vector2(.5f,.5f),Vector2.zero,new Vector2(188,188),new Color(.2f,.08f,0,.55f),round);
            shakeWait=wait.GetComponent<Image>();shakeWait.type=Image.Type.Filled;shakeWait.fillMethod=Image.FillMethod.Radial360;shakeWait.fillOrigin=2;shakeWait.fillClockwise=false;shakeWait.fillAmount=0;shakeWait.raycastTarget=false;
            shakeText=Text(shake,38,Brown,new Vector2(0,0),true);shakeText.text="SACUDIR";
            shakeButton=shake.gameObject.AddComponent<HoldButton>();

            // Stage celebration banner across the middle of the screen.
            var b=Framed("Banner",p,new Vector2(.5f,.62f),Vector2.zero,new Vector2(760,200),Cream);
            banner=Text(b,92,Violet,default,true);bannerGroup=b.parent.parent.gameObject.AddComponent<CanvasGroup>();bannerGroup.alpha=0;bannerGroup.blocksRaycasts=false;
            foreach(var g in b.parent.parent.GetComponentsInChildren<Graphic>())g.raycastTarget=false;
        }
        public void SetFill(float f)=>fill.sizeDelta=new Vector2(Mathf.Lerp(44,BarWidth,f),44);
        public void SetUpgrade(TextMeshProUGUI price,TextMeshProUGUI level,Image tag,int lv,string label,bool can,bool max){
            level.text=lv.ToString();price.text=label;
            tag.color=max?Gold:can?Green:Cream;
            price.color=can||max?Color.white:Brown;price.fontSharedMaterial=can?text:plain;
        }
        RectTransform Upgrade(string name,string title,RectTransform p,Vector2 anchor,Vector2 pos,out TextMeshProUGUI price,out TextMeshProUGUI level,out Image tag){
            var r=Shadowed(name,p,anchor,pos,new Vector2(236,176),Blue,BlueDark);
            Panel(name+" Shine",r,new Vector2(.5f,1),new Vector2(0,-22),new Vector2(190,22),Hex("7ab6ff")).GetComponent<Image>().raycastTarget=false;
            Text(r,42,Color.white,new Vector2(0,36)).text=title;
            var edge=Panel("Price Edge",r,new Vector2(.5f,.5f),new Vector2(0,-30),new Vector2(184,64),Gold);edge.GetComponent<Image>().raycastTarget=false;
            var t=Panel("Price",edge,new Vector2(.5f,.5f),Vector2.zero,new Vector2(172,52),Cream);tag=t.GetComponent<Image>();tag.raycastTarget=false;
            price=Text(t,34,Brown,default,true);
            var lv=Panel("Level",r,new Vector2(1,1),new Vector2(-14,-6),new Vector2(68,68),GoldDark,round);
            Panel("Level Face",lv,new Vector2(.5f,.5f),new Vector2(0,2),new Vector2(58,58),Gold,round);
            level=Text(lv,34,Brown,new Vector2(0,2),true);
            return r;
        }
        // A gold coin with the King's crown, as on the slot's wallet.
        RectTransform Coin(RectTransform parent,Vector2 anchor,Vector2 pos,float size){
            var c=Panel("Coin",parent,anchor,pos,new Vector2(size,size),GoldDark,round);
            Panel("Coin Face",c,new Vector2(.5f,.5f),new Vector2(0,2),new Vector2(size-10,size-10),Gold,round);
            Panel("Coin Inner",c,new Vector2(.5f,.5f),new Vector2(0,2),new Vector2(size-26,size-26),Hex("ffd45a"),round);
            var cr=Panel("Crown",c,new Vector2(.5f,.5f),new Vector2(0,3),new Vector2(size*.56f,size*.56f),Hex("c9781a"),crown);cr.GetComponent<Image>().type=Image.Type.Simple;
            return c;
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
        // A round soft blob for contact shadows.
        static Sprite Soft(int size){
            var t=new Texture2D(size,size,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
            var px=new Color32[size*size];
            for(int y=0;y<size;y++)for(int x=0;x<size;x++){
                float dx=(x+.5f)/size*2-1,dy=(y+.5f)/size*2-1,d=Mathf.Sqrt(dx*dx+dy*dy);
                float a=Mathf.Clamp01(1-d);a=a*a*(3-2*a);px[y*size+x]=new Color32(255,255,255,(byte)(a*255));
            }
            t.SetPixels32(px);t.Apply(false,true);
            return Sprite.Create(t,new Rect(0,0,size,size),new Vector2(.5f,.5f),100);
        }
        // The crown outline, filled with 4x4 supersampling for clean edges.
        static Sprite Crown(int size){
            Vector2[] poly={new(-.52f,-.36f),new(.52f,-.36f),new(.6f,.3f),new(.3f,.02f),new(0,.44f),new(-.3f,.02f),new(-.6f,.3f)};
            bool Inside(Vector2 q){bool c=false;for(int i=0,j=poly.Length-1;i<poly.Length;j=i++){if((poly[i].y>q.y)!=(poly[j].y>q.y)&&q.x<(poly[j].x-poly[i].x)*(q.y-poly[i].y)/(poly[j].y-poly[i].y)+poly[i].x)c=!c;}return c;}
            var t=new Texture2D(size,size,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
            var px=new Color32[size*size];
            for(int y=0;y<size;y++)for(int x=0;x<size;x++){
                int n=0;
                for(int sy=0;sy<4;sy++)for(int sx=0;sx<4;sx++){
                    var q=new Vector2((x+(sx+.5f)/4)/size*2-1,(y+(sy+.5f)/4)/size*2-1)*.75f;
                    bool ball=(q-new Vector2(0,.48f)).sqrMagnitude<.0064f||(q-new Vector2(.6f,.34f)).sqrMagnitude<.0049f||(q-new Vector2(-.6f,.34f)).sqrMagnitude<.0049f;
                    if(ball||Inside(q))n++;
                }
                px[y*size+x]=new Color32(255,255,255,(byte)(n*255/16));
            }
            t.SetPixels32(px);t.Apply(false,true);
            return Sprite.Create(t,new Rect(0,0,size,size),new Vector2(.5f,.5f),100);
        }
        public RectTransform Panel(string name,RectTransform parent,Vector2 anchor,Vector2 pos,Vector2 size,Color c,Sprite s=null){
            var go=new GameObject(name,typeof(RectTransform));go.transform.SetParent(parent,false);
            var rt=(RectTransform)go.transform;rt.anchorMin=rt.anchorMax=anchor;rt.pivot=new Vector2(.5f,.5f);rt.anchoredPosition=pos;rt.sizeDelta=size;
            var img=go.AddComponent<Image>();img.sprite=s??pill;img.type=Image.Type.Sliced;img.color=c;return rt;
        }
        // A button over its own darker copy a few pixels lower: pressing it sinks it onto the shadow.
        RectTransform Shadowed(string name,RectTransform parent,Vector2 anchor,Vector2 pos,Vector2 size,Color c,Color under){
            Panel(name+" Shadow",parent,anchor,pos+new Vector2(0,-10),size,under).GetComponent<Image>().raycastTarget=false;
            return Panel(name,parent,anchor,pos,size,c);
        }
        // A cream panel in a gold frame with a soft brown drop, the slot's panel style. Returns the inner panel.
        // Drop, frame and panel share one holder (the inner panel's grandparent), so they show and hide together.
        RectTransform Framed(string name,RectTransform parent,Vector2 anchor,Vector2 pos,Vector2 size,Color inner){
            var holder=new GameObject(name+" Holder",typeof(RectTransform)).transform as RectTransform;holder.SetParent(parent,false);
            holder.anchorMin=holder.anchorMax=anchor;holder.pivot=new Vector2(.5f,.5f);holder.anchoredPosition=pos;holder.sizeDelta=size;
            Panel(name+" Drop",holder,new Vector2(.5f,.5f),new Vector2(0,-8),size+new Vector2(12,12),Hex("8a5a1a",.55f)).GetComponent<Image>().raycastTarget=false;
            var frame=Panel(name+" Frame",holder,new Vector2(.5f,.5f),Vector2.zero,size+new Vector2(12,12),Gold);frame.GetComponent<Image>().raycastTarget=false;
            var r=Panel(name,frame,new Vector2(.5f,.5f),Vector2.zero,size,inner);
            return r;
        }
        public TextMeshProUGUI Text(RectTransform parent,float size,Color c,Vector2 offset=default,bool flat=false){
            var go=new GameObject("Text",typeof(RectTransform));go.transform.SetParent(parent,false);
            var rt=(RectTransform)go.transform;rt.anchorMin=Vector2.zero;rt.anchorMax=Vector2.one;rt.offsetMin=rt.offsetMax=Vector2.zero;rt.anchoredPosition=offset;
            var t=go.AddComponent<TextMeshProUGUI>();t.font=font;t.fontSharedMaterial=flat?plain:text;t.fontSize=size;t.color=c;t.alignment=TextAlignmentOptions.Center;t.textWrappingMode=TextWrappingModes.NoWrap;
            t.raycastTarget=false;return t;
        }
    }
}
