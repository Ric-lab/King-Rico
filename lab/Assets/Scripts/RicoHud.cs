using TMPro;
using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// The HUD row above the reels (wallet, gear, Park, reward, x2); SPIN with its hold line, the bet
// keys and the counters below them.
// Keys press in and out like the CSS transitions of the web preview; touches arrive through
// RicoKey (EventSystem) and RicoGame.
public sealed class RicoHud : RicoPart {
    [Header("HUD row")]
    [SerializeField] Image wallet;
    [SerializeField] TMP_Text walletText;
    [SerializeField] Rect walletSpot;
    // Tony's strike (.kr-hud-balance.is-tony-hit): a 3 px #ec3046 outline, the plate in #ffcfcc, the value in #ac1128.
    [SerializeField] Image walletRing;
    // The wallet plate and its coin draw with Rico/UIFilter: brightness() flashes them when reward coins land.
    [SerializeField] Image walletCoin;
    [SerializeField] GameObject turbo;
    [SerializeField] Image turboPill;
    [Header("SPIN key")]
    [SerializeField] Image spinEdge,spinFace,label,rim,luckFill;
    [SerializeField] RectTransform sideWashMask,spinWashMask,litMask;
    [SerializeField] Image sideWash,spinWash,lit;
    [SerializeField] Rect spinFaceSpot,spinWashSpot,sideWashSpot,rimSpot,luckFillSpot;
    [SerializeField] Sprite[] labels,lits;
    [SerializeField] Rect[] labelSpots,litSpots;
    [SerializeField] RicoStroke holdLine;
    [Header("Bet keys and counters")]
    [SerializeField] Image[] betEdges=new Image[2],betFaces=new Image[2];
    [SerializeField] CanvasGroup[] betKeys=new CanvasGroup[2];
    [SerializeField] Rect[] betFaceSpots=new Rect[2];
    [SerializeField] TMP_Text[] counts=new TMP_Text[2],countShadows=new TMP_Text[2];

    // Keys: 1 spin, 2 minus, 3 plus.
    int held,releasedKey;float pressAt=-10,releaseAt=-10,releaseFrom;
    float activeAt=-10,idleAt=-10,idleFrom;
    string shownWallet;int shownCounts=-1;bool shownHit;float plateW,shownGlow=1;
    Material walletMat,coinMat;
    const float Hud=1.25f*.8609f;
    public Vector2 WalletCenter=>new Vector2(6.89f+plateW/2,25.78f+16.25f*Hud);

    public int Held=>held;
    Vector2[] countBase,countPivot;

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        // The x2 pill is a CSS plate drawn by Rico/UIPlate; its rect has 24 px of room on each side.
        turboPill.material=PlateMaterial(turboPill.material,PillLook,24,15);
        walletRing.material=PlateMaterial(walletRing.material,new Look{top=Clear,mid=Clear,bot=Clear,stop=.5f,edge=Hex("ec3046"),lip=Clear,radius=99,border=3,ring=1},136,41);
        walletRing.enabled=false;
        walletMat=wallet.material=new Material(wallet.material);coinMat=walletCoin.material=new Material(walletCoin.material);
        walletMat.SetVector("_Filter",new Vector4(1,1,0,0));coinMat.SetVector("_Filter",new Vector4(1,1,0,0));
    }
    static readonly Color Clear=new Color(0,0,0,0);
    // A plate material for one image (sizes in design px).
    public static Material PlateMaterial(Material shared,in Look l,float w,float h){
        var m=new Material(shared);
        m.SetVector("_Size",new Vector4(w,h,0,0));m.SetFloat("_Radius",l.radius);m.SetFloat("_Border",l.border);m.SetFloat("_Lip",l.lipH);
        m.SetColor("_Top",l.top);m.SetColor("_Mid",l.mid);m.SetColor("_Bot",l.bot);m.SetFloat("_MidStop",l.stop);
        m.SetColor("_Edge",l.edge);m.SetColor("_LipColor",l.lip);m.SetFloat("_Shine",l.shine);m.SetFloat("_Shade",l.shade);
        m.SetFloat("_Mode",l.mode);m.SetFloat("_Radial",l.radial);m.SetFloat("_Ring",l.ring);m.SetVector("_Ellipse",l.ellipse);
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
        // Wallet grows with its value (min 130 CSS px); gear, Park and reward buttons are fixed.
        string value=Money(game.coins,false);
        const float hud=1.25f*.8609f;
        bool hit=game.WalletHit(now);
        if(value!=shownWallet||hit!=shownHit){
            shownWallet=value;shownHit=hit;
            walletText.text=value;
            float textW=walletText.GetPreferredValues(value,1000,100).x;
            plateW=Mathf.Max(130*hud,(2+33+8+2)*hud+textW);
            float pad=(walletSpot.width-130*hud)/2;
            RicoUI.Place(wallet,6.89f-pad+(plateW+2*pad)/2,walletSpot.y+walletSpot.height/2,plateW+2*pad,walletSpot.height);
            Label(walletText,6.89f+(2+33)*hud+(plateW-(2+33+8+2)*hud)/2,25.78f+16.25f*hud,19*hud);
            wallet.color=hit?new Color(1,207/243f,204/209f):Color.white;
            walletText.color=Hex(hit?"ac1128":"662c2c");
            RicoUI.Show(walletRing,hit);
            if(hit){
                // outline: 3 px outside the plate (6.89, 25.78, plateW x 32.5 CSS px).
                float w=plateW+6,h=32.5f*hud+6;
                RicoUI.Place(walletRing,6.89f+plateW/2,25.78f+16.25f*hud,w+48,h+48);
                walletRing.material.SetVector("_Size",new Vector4(w,h,0,0));
            }
        }
        // filter: brightness(1 → 1.5 → 1) over the whole wallet (plate, coin and value).
        float glow=game.WalletGlow(now);
        if(glow!=shownGlow){
            shownGlow=glow;var f=new Vector4(glow,1,0,0);
            walletMat.SetVector("_Filter",f);coinMat.SetVector("_Filter",f);
            var c=Hex(hit?"ac1128":"662c2c");walletText.color=new Color(Mathf.Min(1,c.r*glow),Mathf.Min(1,c.g*glow),Mathf.Min(1,c.b*glow));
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
        // Hold line on the cap: fills its outline in 650 ms while SPIN is held, stays full in auto.
        float hold=game.HoldLine(now);
        holdLine.Fraction=hold;
        if(hold>0)RicoUI.Place(holdLine.rectTransform,SpinX+277*SpinK/2,SpinY-6*SpinK+face+107*SpinK/2,277*SpinK,107*SpinK);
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
            // Free spins dim the caps; auto dims the whole key (.park-bet-step opacity .45).
            betFaces[s].color=new Color(1,1,1,game.free?.45f:1);
            betKeys[s].alpha=game.auto?.45f:1;
        }
        // Shield and wheel counts, as the specials reveal them, bumping on each arrival (around the medallion).
        int sh=game.Specials.Shown(0,now),wh=game.Specials.Shown(1,now),key=sh*8+wh;
        if(key!=shownCounts){
            shownCounts=key;
            for(int d=0;d<2;d++){string n=(d==0?sh:wh)+"/5";counts[d].text=n;countShadows[d].text=n;}
        }
        for(int d=0;d<2;d++){
            var g=(RectTransform)counts[d].transform.parent;
            if(countBase==null){countBase=new Vector2[2];countPivot=new Vector2[2];}
            if(countPivot[d]==Vector2.zero){countBase[d]=g.anchoredPosition;countPivot[d]=((RectTransform)g.GetChild(0)).anchoredPosition;}
            float k=game.Specials.Scale(d,now);
            g.localScale=new Vector3(k,k,1);g.anchoredPosition=countBase[d]+(1-k)*countPivot[d];
        }
    }
    // A circular mask of radius r centered on (x, y).
    static void Circle(RectTransform mask,float x,float y,float r){RicoUI.Frame(mask,x-r,y-r,2*r,2*r);}
}
