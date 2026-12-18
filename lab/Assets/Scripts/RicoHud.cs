using TMPro;
using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// King Rico and the HUD row above the reels; SPIN, the bet keys and the counters below them.
// Keys press in and out like the CSS transitions of the web preview; touches arrive through
// RicoKey (EventSystem) and RicoGame.
public sealed class RicoHud : RicoPart {
    [Header("King and HUD row")]
    [SerializeField] Image king;
    [SerializeField] Sprite master,look,blink,wink,happy,sad;
    [SerializeField] Image wallet;
    [SerializeField] TMP_Text walletText;
    [SerializeField] Rect walletSpot;
    [SerializeField] GameObject turbo;
    [SerializeField] Image turboPill;
    [Header("SPIN key")]
    [SerializeField] Image spinEdge,spinFace,label,rim,luckFill;
    [SerializeField] RectTransform sideWashMask,spinWashMask,litMask;
    [SerializeField] Image sideWash,spinWash,lit;
    [SerializeField] Rect spinFaceSpot,spinWashSpot,sideWashSpot,rimSpot,luckFillSpot;
    [SerializeField] Sprite[] labels,lits;
    [SerializeField] Rect[] labelSpots,litSpots;
    [Header("Bet keys and counters")]
    [SerializeField] Image[] betEdges=new Image[2],betFaces=new Image[2];
    [SerializeField] Rect[] betFaceSpots=new Rect[2];
    [SerializeField] TMP_Text[] counts=new TMP_Text[2],countShadows=new TMP_Text[2];

    // Keys: 1 spin, 2 minus, 3 plus.
    int held,releasedKey;float pressAt=-10,releaseAt=-10,releaseFrom;
    float activeAt=-10,idleAt=-10,idleFrom;
    string shownWallet;int shownCounts=-1;

    public int Held=>held;

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        // The x2 pill is a CSS plate drawn by Rico/UIPlate; its rect has 24 px of room on each side.
        turboPill.material=PlateMaterial(turboPill.material,PillLook,24,15);
    }
    // A plate material for one image (sizes in design px).
    public static Material PlateMaterial(Material shared,in Look l,float w,float h){
        var m=new Material(shared);
        m.SetVector("_Size",new Vector4(w,h,0,0));m.SetFloat("_Radius",l.radius);m.SetFloat("_Border",l.border);m.SetFloat("_Lip",l.lipH);
        m.SetColor("_Top",l.top);m.SetColor("_Mid",l.mid);m.SetColor("_Bot",l.bot);m.SetFloat("_MidStop",l.stop);
        m.SetColor("_Edge",l.edge);m.SetColor("_LipColor",l.lip);m.SetFloat("_Shine",l.shine);m.SetFloat("_Shade",l.shade);
        m.SetFloat("_Mode",l.mode);m.SetFloat("_Radial",l.radial);
        return m;
    }

    public void Press(int key,float now){held=key;pressAt=now;}
    public void Release(float now){
        if(held==0)return;
        releaseFrom=Pushed(held,now,held==1?.065f:.045f,1);releasedKey=held;releaseAt=now;held=0;
    }
    // How far key k is pushed: in over `fall` seconds while held, out over `rise` seconds (ease-out).
    float Pushed(int k,float now,float fall,float rise){
        if(held==k)return Mathf.Clamp01((now-pressAt)/fall);
        if(releasedKey!=k)return 0;
        float t=Mathf.Clamp01((now-releaseAt)/rise);
        return releaseFrom*Mathf.Pow(1-t,3);
    }
    // Circle reveal of the lit SPIN layers, 0..1 of its 190 px radius (cubic-bezier(.25,.4,.3,1) in, 40 ms out).
    float Reveal(float now){
        if(activeAt>=0){float t=Mathf.Clamp01((now-activeAt)/.42f);return 1-Mathf.Pow(1-t,2.2f);}
        if(idleAt<0)return 0;
        return idleFrom*(1-Mathf.Clamp01((now-idleAt)/.04f));
    }
    // Text centered on (x, y) like the web: Baloo 2 digits sit .0265 em below the line-box middle.
    static void Label(TMP_Text t,float x,float y,float size){
        RicoUI.Place(t.rectTransform,x,y+.0265f*size,t.rectTransform.sizeDelta.x,t.rectTransform.sizeDelta.y);
        t.fontSize=size;
    }
    static void At(Image img,Rect spot,float dy){RicoUI.Place(img,spot.x+spot.width/2,spot.y+spot.height/2+dy,spot.width,spot.height);}

    public void PaintTop(float now,float age,bool showWin){
        // King Rico: breathing 3.4 s loop from the top edge, mood poses, jump on wins.
        float cycle=now%10.2f;
        king.sprite=game.Rolling?look:age<1.3f?(game.win>0?happy:sad):cycle<.14f?wink:cycle%3.4f<.13f?blink:master;
        float breathe=.5f-.5f*Mathf.Cos(now*2*Mathf.PI/3.4f);
        float jump=showWin&&age<.55f?Mathf.Sin(age/.55f*Mathf.PI)*14:0;
        float kw=203.48f*(1+.0087f*breathe),kh=204.34f*(1+.013f*breathe);
        RicoUI.Place(king,193.71f,44.76f-2.15f*breathe-jump+kh/2,kw,kh);

        // Wallet grows with its value (min 130 CSS px); gear, Park and reward buttons are fixed.
        string value=Money(game.coins,false);
        if(value!=shownWallet){
            shownWallet=value;
            const float hud=1.25f*.8609f;
            walletText.text=value;
            float textW=walletText.GetPreferredValues(value,1000,100).x;
            float plateW=Mathf.Max(130*hud,(2+33+8+2)*hud+textW);
            float pad=(walletSpot.width-130*hud)/2;
            RicoUI.Place(wallet,6.89f-pad+(plateW+2*pad)/2,walletSpot.y+walletSpot.height/2,plateW+2*pad,walletSpot.height);
            Label(walletText,6.89f+(2+33)*hud+(plateW-(2+33+8+2)*hud)/2,25.78f+16.25f*hud,19*hud);
        }
        RicoUI.Show(turbo,game.turbo);
    }

    public void PaintKeys(float now){
        bool rolling=game.Rolling;int stake=game.stake;
        // Spin key: gold base, purple side clipped as the cap sinks 33 px, cap with its value, Good Luck bar.
        float spin=Pushed(1,now,.065f,.16f);
        float face=33*SpinK*spin,edgeTop=SpinY-6*SpinK,sideTop=edgeTop+125*SpinK*spin;
        // Active (held or running): lit value, cap light and side veil open as a circle up to 190 px in 420 ms.
        bool active=rolling||held==1;
        if(active&&activeAt<0){activeAt=now;}
        if(!active&&activeAt>=0){idleFrom=Reveal(now);idleAt=now;activeAt=-10;}
        float reveal=Reveal(now)*190*SpinK;
        float cx0=SpinX+138.5f*SpinK;
        RicoUI.ClipTop(spinEdge,sideTop);
        RicoUI.Show(sideWashMask.gameObject,reveal>0);RicoUI.Show(spinWashMask.gameObject,reveal>0);RicoUI.Show(litMask.gameObject,reveal>0);
        if(reveal>0){
            Circle(sideWashMask,cx0,edgeTop+71.5f*SpinK,reveal);
            At(sideWash,sideWashSpot,0);
            RicoUI.ClipTop(sideWash,sideTop);
            Circle(spinWashMask,cx0,edgeTop+face+53.5f*SpinK,reveal);
            At(spinWash,spinWashSpot,face);
            Circle(litMask,cx0,edgeTop+face+49.5f*SpinK,reveal);
            lit.sprite=lits[stake];At(lit,litSpots[stake],face);
            lit.color=new Color(1,1,1,rolling?.6f:1);
        }
        At(spinFace,spinFaceSpot,face);
        label.sprite=labels[stake];At(label,labelSpots[stake],face);
        label.color=new Color(1,1,1,rolling?.6f:1);
        // Rim flash when a spin starts: full for 48 ms, gone at 100 ms.
        float flash=(now-game.started)/.1f;
        RicoUI.Show(rim,flash>=0&&flash<1);
        if(flash>=0&&flash<1){At(rim,rimSpot,face);rim.color=new Color(1,1,1,flash<.48f?1:1-(flash-.48f)/.52f);}
        float fill=Mathf.Clamp01(game.meter/20f);
        RicoUI.Show(luckFill,fill>0);
        luckFill.fillAmount=Mathf.Clamp01((SpinX+(28+221*fill+4)*SpinK-luckFillSpot.x)/luckFillSpot.width);
        // Bet keys: the cap sinks 12 px and the side keeps only its last 13 px.
        for(int s=0;s<2;s++){
            float push=Pushed(s==0?2:3,now,.045f,.13f);
            RicoUI.ClipTop(betEdges[s],631.1f+88*BetK*push);
            At(betFaces[s],betFaceSpots[s],12*BetK*push);
            betFaces[s].color=new Color(1,1,1,game.free?.45f:1);
        }
        // Shield and wheel counts.
        int key=game.shields*8+game.wheels;
        if(key!=shownCounts){
            shownCounts=key;
            for(int d=0;d<2;d++){string n=(d==0?game.shields:game.wheels)+"/5";counts[d].text=n;countShadows[d].text=n;}
        }
    }
    // A circular mask of radius r centered on (x, y).
    static void Circle(RectTransform mask,float x,float y,float r){RicoUI.Frame(mask,x-r,y-r,2*r,2*r);}
}
