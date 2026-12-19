using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using static RicoLayout;

// The +1.000 of the HUD (ui/park/recharge.js with ui/reward-ad.js and ui/reward-receipt.js of the web
// preview V-26, home.css and controls.css), at 390 x 844. A 30-second test ad on a black screen that
// counts only while the game runs (✕ leaves without coins); when it ends the 1.000 coins are saved
// (Cloud.recharge('home')), then "Você ganhou!" waits for OK and 12 coins fly from its coin to the
// wallet, the balance growing with each one that lands, and the wallet flashes. The game waits meanwhile.
public sealed class RicoReward : RicoPart, IPointerClickHandler {
    [Header("Ad")]
    [SerializeField] Image adBack,close,track,progress,capStart,capEnd,prizeCoin;
    [SerializeField] TMP_Text adTitle,closeMark,digits,seconds,adHeading,prize,note0,note1,footer;
    [Header("Receipt")]
    [SerializeField] Image shade,panel,coin,coinShadow,ok;
    [SerializeField] TMP_Text heading,amount,unit,okLabel,okShadow;
    [Header("Flight")]
    [SerializeField] Image[] flying=new Image[12];

    public const float AdFor=30;
    // reward-receipt.js: each coin 720 ms, 34 ms after the one before; the wallet flashes 400 ms.
    const float Flight=.72f,Stagger=.034f,FlashFor=.4f;
    // The clock: r 82 of a 180 viewBox shown at 200 px, stroke 5.
    const float Ring=82*200/180f,Stroke=5*200/180f;

    enum Step{None,Ad,Receipt,Flying}
    Step step;
    float clock,last=-1,spent,flownAt=-10,flashAt=-10;
    long baseUnits;
    Vector2 from,to;
    Material closeMat,panelMat,okMat;
    float prizeW=-1;

    public bool Busy=>step!=Step.None;
    public bool AdOpen=>step==Step.Ad;
    public bool ReceiptOpen=>step==Step.Receipt;
    public bool Flying=>step==Step.Flying;
    public float Spent=>spent;
    // Wallet brightness: 1, up to 1.5 halfway through the 400 ms flash after the last coin lands.
    public float Glow(float now){float t=(now-flashAt)/FlashFor;return t<0||t>=1?1:1+.5f*(1-Mathf.Abs(2*t-1));}

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        closeMat=close.material=RicoHud.PlateMaterial(close.material,new Look{top=Hex("151515"),mid=Hex("151515"),bot=Hex("151515"),stop=.5f,edge=new Color(1,1,1,.333f),lip=new Color(0,0,0,0),radius=22,border=1},44,44);
        // .kr-home-gift: 0 0 0 3px #f0b41f outside a 26 px box, so the plate is 6 px larger with a 3 px border.
        panelMat=panel.material=RicoHud.PlateMaterial(panel.material,new Look{top=Hex("8a35c4"),mid=Color.Lerp(Hex("8a35c4"),Hex("3d105f"),.5f),bot=Hex("3d105f"),stop=.5f,edge=Hex("f0b41f"),lip=new Color(0,0,0,0),radius=29,border=3,shade=.6f},348,394.69f);
        // .kr-button: ring 3 px #147a36, lip 0 5px #4a1a00 (2 px under the ring), inset 0 2px #fff9.
        okMat=ok.material=RicoHud.PlateMaterial(ok.material,new Look{top=Hex("6cf096"),mid=Hex("2ec962"),bot=Hex("22a650"),stop=.55f,edge=Hex("147a36"),lip=Hex("4a1a00"),radius=29,border=3,lipH=2,shine=.6f},300,66);
        Hide();
    }
    void Hide(){
        foreach(var g in Ad())RicoUI.Show(g,false);
        foreach(var g in Receipt())RicoUI.Show(g,false);
        RicoUI.Show(shade,false);
        foreach(var f in flying)RicoUI.Show(f,false);
    }
    Graphic[] Ad()=>new Graphic[]{adBack,close,track,progress,capStart,capEnd,prizeCoin,adTitle,closeMark,digits,seconds,adHeading,prize,note0,note1,footer};
    Graphic[] Receipt()=>new Graphic[]{panel,coin,coinShadow,ok,heading,amount,unit,okLabel,okShadow};

    // The +1.000 key: the ad opens over everything with the balance as it is.
    public void Begin(float now){
        if(Busy)return;
        step=Step.Ad;spent=0;last=now;clock=now;baseUnits=game.coins;
    }
    public void OnPointerClick(PointerEventData e){
        var hit=e.pointerCurrentRaycast.gameObject;
        if(step==Step.Ad&&hit==close.gameObject)Cancel();
        else if(step==Step.Receipt&&hit==ok.gameObject)Collect(clock);
    }
    // ✕: back to the game without coins.
    public void Cancel(){if(step!=Step.Ad)return;step=Step.None;Hide();}
    // OK: the receipt closes and the coins take off from its coin.
    public void Collect(float now){
        if(step!=Step.Receipt)return;
        step=Step.Flying;flownAt=now;to=game.WalletCenter;
    }

    static float Fly(float t)=>Bezier(.45f,0,.7f,1,t);
    int Landed(float now){int n=0;for(int i=0;i<flying.Length;i++)if(now>=flownAt+Stagger*i+Flight)n++;return n;}

    public void Paint(float now,float viewW,float viewH){
        clock=now;
        if(step==Step.None)return;
        if(step==Step.Ad){
            // Only time the game runs counts (a hidden page stops the player loop; long gaps are dropped).
            spent+=Mathf.Clamp(now-last,0,.1f);
            if(spent>=AdFor){
                spent=AdFor;
                game.RewardPaid();
                step=Step.Receipt;
            }
        }
        last=now;
        float top=422-viewH/2,bottom=422+viewH/2,left=195-viewW/2,right=195+viewW/2;
        bool ad=step==Step.Ad;
        foreach(var g in Ad())RicoUI.Show(g,ad);
        if(ad){
            RicoUI.Place(adBack,195,422,viewW+2,viewH+2);
            // .kr-reward-ad-top: 16 px from the top, 20 px from the sides, 44 px tall.
            Label(adTitle,left+20+150,top+38,12,300);
            RicoUI.Place(close,right-42,top+38,44+48,44+48);
            RicoUI.Place(closeMark.rectTransform,right-42,top+38,44,44);
            // The content is centred between the top row and the footer (16.8 px line, 16 px padding).
            float c=(top+60+bottom-32.8f)/2,cy=c-83.79f;
            float p=spent/AdFor,arc=1-p;
            RicoUI.Place(track,195,cy,200,200);RicoUI.Place(progress,195,cy,200,200);
            progress.fillAmount=arc;
            RicoUI.Show(progress,arc>0);RicoUI.Show(capStart,arc>0);RicoUI.Show(capEnd,arc>0);
            float a=arc*2*Mathf.PI;
            RicoUI.Place(capStart,195,cy-Ring,Stroke,Stroke);
            RicoUI.Place(capEnd,195+Ring*Mathf.Sin(a),cy-Ring*Mathf.Cos(a),Stroke,Stroke);
            int left2=Mathf.Max(0,Mathf.CeilToInt(AdFor-spent-1e-4f));
            string d=left2.ToString("00");if(digits.text!=d)digits.text=d;
            Label(digits,195,c-97.29f,76,120);
            Label(seconds,195,c-41.79f,12,120);
            Label(adHeading,195,c+49.21f,25,360);
            // .kr-reward-ad-prize: the 36 px coin, 8 px, the words, centred together.
            if(prizeW<0)prizeW=prize.GetPreferredValues(prize.text,1000,100).x;
            float row=36+8+prizeW,x0=195-row/2;
            RicoUI.Place(prizeCoin,x0+18,c+100.21f,36,36);
            Label(prize,x0+44+prizeW/2,c+100.21f,25,prizeW+4);
            Label(note0,195,c+148.11f,17,300);Label(note1,195,c+171.91f,17,300);
            Label(footer,195,bottom-24.4f,12,360);
            return;
        }
        // Receipt and flight share the backdrop: rgba(20, 4, 40, .82), clear while the coins fly.
        RicoUI.Show(shade,true);
        RicoUI.Place(shade,195,422,viewW+2,viewH+2);
        shade.color=step==Step.Flying?new Color(0,0,0,0):new Color(20/255f,4/255f,40/255f,.82f);
        float pw=Mathf.Min(350,viewW-48),ph=388.69f,py=422-ph/2;
        from=new Vector2(195,py+130.7f);
        bool receipt=step==Step.Receipt;
        foreach(var g in Receipt())RicoUI.Show(g,receipt);
        if(receipt){
            RicoUI.Place(panel,195,422,pw+6+48,ph+6+48);panelMat.SetVector("_Size",new Vector4(pw+6,ph+6,0,0));
            Label(heading,195,py+42.85f,27,pw);
            RicoUI.Place(coinShadow,195,from.y+8,152.24f,152.24f);
            RicoUI.Place(coin,195,from.y,110,110);
            Label(amount,195,py+227.7f,48,pw);
            Label(unit,195,py+270.2f,25,pw);
            float bw=pw-48;
            RicoUI.Place(ok,195,py+330.7f,bw+6+48,66+48);okMat.SetVector("_Size",new Vector4(bw+6,66,0,0));
            Label(okShadow,195,py+332.7f,22,bw);Label(okLabel,195,py+330.7f,22,bw);
            return;
        }
        // Each coin: from the receipt coin, up and out (22%), then to the wallet centre, turning and shrinking.
        int landed=0;
        for(int i=0;i<flying.Length;i++){
            float t=(now-flownAt-Stagger*i)/Flight;
            bool on=t<1;
            if(t>=1)landed++;
            RicoUI.Show(flying[i],on);
            if(!on)continue;
            float e=Fly(Mathf.Clamp01(t));
            Vector2 mid=from+new Vector2((i%4-1.5f)*23,-45-(i%3)*12);
            Vector2 at;float s,turn,alpha;
            if(e<.22f){float k=e/.22f;at=Vector2.Lerp(from,mid,k);s=Mathf.Lerp(1,1.08f,k);turn=k*(i%2==1?30:-30);alpha=k;}
            else{float k=(e-.22f)/.78f;float r0=i%2==1?30:-30;at=Vector2.Lerp(mid,to,k);s=Mathf.Lerp(1.08f,.42f,k);turn=Mathf.Lerp(r0,180+i*17,k);alpha=1;}
            RicoUI.Place(flying[i],at.x,at.y,48*s,48*s,turn);
            flying[i].color=new Color(1,1,1,alpha);
        }
        // The balance grows by Math.round(1000 * landed / 12) coins as they land.
        game.coins=(int)System.Math.Min(game.Economy.Balance,baseUnits+Mathf.RoundToInt(1000f*landed/flying.Length)*100L);
        if(landed==flying.Length){
            flashAt=now;step=Step.None;Hide();
            game.coins=(int)game.Economy.Balance;
        }
    }
    // Baloo 2 sits .0265 em below the middle of its line box.
    static void Label(TMP_Text t,float x,float y,float size,float w){RicoUI.Place(t.rectTransform,x,y+.0265f*size,w,size*2);}
}
