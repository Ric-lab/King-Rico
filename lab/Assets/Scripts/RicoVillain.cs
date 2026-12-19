using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using static RicoLayout;

// What a villain takes once the die has spoken (ui/park/tony.js, tucker.js, ray.js and the park
// modal of index.js, with the park.css result polish), as in the web preview V-26 at 390 x 844.
// Tony strikes once per pip of the die, 0.7 s after it and 1.55 s apart: a red blurred veil over
// the view, three black claw marks torn from the left, the stage shaken, the wallet in red and the
// balance down by one bet each time; the result opens 1.6 s after the last one (0.3 s with none).
// Tucker and Ray open theirs 0.25 s after the die. The result holds the game until CONTINUAR.
public sealed class RicoVillain : RicoPart, IPointerClickHandler {
    [SerializeField] Image veil,shade,ring,panel,portrait,portraitShadow,button;
    [SerializeField] Image[] marks=new Image[6],markShadows=new Image[6];
    [SerializeField] TMP_Text total,label,labelShadow;
    [SerializeField] Sprite[] heads=new Sprite[3],headShadows=new Sprite[3];
    [SerializeField] RectTransform layer;

    public const float FirstStrike=.7f,StrikeGap=1.55f,ResultAfter=1.6f;
    // tony.js: the veil lifts 1.25 s after each strike (.16 s CSS transition both ways), a claw mark
    // lives 1.15 s, the shake 330 ms.
    const float VeilFor=1.25f,Fade=.16f,MarkFor=1.15f,ShakeFor=.33f;
    // .park-tony-claws boxes (left, top, width, height in % of the view, turn): strike 1 and 2 have
    // their own, the others the base one.
    static readonly Vector4[] Boxes={new Vector4(10,40,-24,0),new Vector4(6,44,20,0),new Vector4(13,41,-16,0)};
    static readonly Vector2[] Shake={Vector2.zero,new Vector2(-5,3),new Vector2(5,-2),new Vector2(-3,1),Vector2.zero};

    int kind=-1;float clock,begun,openAt=-1,closedAt=-1,doneAt=-1;
    long[] strikes=System.Array.Empty<long>();int struck;
    long taken,stolen;
    Material veilMat,shadeMat,ringMat,panelMat,buttonMat;
    Vector2 stageBase,layerBase,sized;
    public bool Active=>kind>=0;
    public bool Open=>openAt>=0&&closedAt<0&&clock>=openAt;
    public int Struck=>struck;
    public int Strikes=>strikes.Length;
    // Coins clawed from the shown balance so far (the round pays the rest when the result opens).
    public long Taken=>taken;
    public float OpenAt=>openAt;

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        veilMat=veil.material=new Material(veil.material);shadeMat=shade.material=new Material(shade.material);
        veilMat.SetColor("_Tint",Hex("ff4518",.478f));shadeMat.SetColor("_Tint",new Color(16/255f,3/255f,25/255f,.855f));
        ringMat=ring.material=RicoHud.PlateMaterial(ring.material,new Look{top=Hex("8a4a05"),mid=Hex("8a4a05"),bot=Hex("8a4a05"),stop=.5f,edge=Hex("8a4a05"),lip=new Color(0,0,0,0),radius=30,shade=.72f},362,323);
        panelMat=panel.material=RicoHud.PlateMaterial(panel.material,new Look{top=Hex("fffaf0"),mid=Hex("fff3de"),bot=Hex("ffeccc"),stop=.5f,edge=Hex("f0b41f"),lip=new Color(0,0,0,0),radius=28,border=3,shine=.88f},358,319);
        buttonMat=button.material=RicoHud.PlateMaterial(button.material,new Look{top=Hex("4a8ed3"),mid=Hex("3676bf"),bot=Hex("225eaa"),stop=.5f,edge=Hex("edc764"),lip=Hex("14488a"),radius=99,border=2,lipH=5,shine=.45f,shade=.38f},308,56);
        stageBase=((RectTransform)game.transform).anchoredPosition;layerBase=layer.anchoredPosition;
        Hide();
    }
    void Hide(){
        foreach(var g in new Graphic[]{veil,shade,ring,panel,portrait,portraitShadow,button,total,label,labelShadow})RicoUI.Show(g,false);
        for(int i=0;i<marks.Length;i++){RicoUI.Show(marks[i],false);RicoUI.Show(markShadows[i],false);}
    }

    // The die is done (or there was none): the strikes start, or the result is on its way.
    public void Begin(RicoEconomy.Receipt r,float now){
        kind=r.Villain==RicoEconomy.Tucker?1:r.Villain==RicoEconomy.Ray?2:0;begun=clock=now;struck=0;taken=0;closedAt=doneAt=-1;
        stolen=r.Stolen;strikes=System.Array.Empty<long>();
        if(kind==0){
            // The die number is the number of claws, each taking an even share (the last the rest).
            int n=r.Dice?.Value??0;
            if(r.Dice!=null&&stolen>0&&n>0){strikes=new long[n];for(int i=0;i<n;i++)strikes[i]=i<n-1?stolen/n:stolen-stolen/n*(n-1);}
            else if(r.Dice==null&&r.Hits!=null)strikes=r.Hits;
        }
        openAt=kind!=0?now+.25f:strikes.Length==0?now+.3f:now+FirstStrike+StrikeGap*(strikes.Length-1)+ResultAfter;
        portrait.sprite=heads[kind];portraitShadow.sprite=headShadows[kind];
        string text=kind==0?(stolen>0?"−"+Money((int)stolen,true):"0"):stolen>0?"−"+stolen:"0";
        total.text=text;
    }
    float StrikeAt(int n)=>begun+FirstStrike+StrikeGap*n;
    // The coins of the strike due now (0 when none): the balance falls by them.
    public long Strike(float now){
        if(!Active||struck>=strikes.Length||now<StrikeAt(struck))return 0;
        long hit=strikes[struck];game.Sound.Claw(struck);struck++;taken+=hit;
        return hit;
    }
    // Wallet in red from the first strike until the result.
    public bool WalletHit(float now)=>Active&&struck>0&&now<openAt;
    // The game waits for the result and, after CONTINUAR, for Tucker's (0.7 s) or Ray's (0.2 s) exit.
    public bool Busy(float now)=>Active&&(closedAt<0||now<doneAt);
    public bool Done(float now)=>Active&&closedAt>=0&&now>=doneAt;
    public void End(){kind=-1;openAt=closedAt=doneAt=-1;strikes=System.Array.Empty<long>();Hide();Settle(Vector2.zero);}

    public void OnPointerClick(PointerEventData e){
        if(e.pointerCurrentRaycast.gameObject==button.gameObject)Continue(clock);
    }
    // CONTINUAR: Tony's coins leave with a click; the others go after a short beat.
    public void Continue(float now){
        if(!Open)return;
        closedAt=now;doneAt=now+(kind==1?.7f:kind==2?.2f:0);
        if(kind==0){game.Sound.Tap();game.Sound.CoinsLose();}
    }

    static float Out(float t)=>Bezier(0,0,.58f,1,Mathf.Clamp01(t));
    void Settle(Vector2 shake){
        // The stage moves; the villain layer stays fixed to the view (the web shakes the scene only).
        ((RectTransform)game.transform).anchoredPosition=stageBase+new Vector2(shake.x,-shake.y);
        layer.anchoredPosition=layerBase-new Vector2(shake.x,-shake.y);
    }

    public void Paint(float now,float viewW,float viewH){
        clock=now;
        if(!Active)return;
        float left=195-viewW/2,top=422-viewH/2;
        // Veil: on at each strike, off 1.25 s later, gone with the result.
        float veilA=0;Vector2 shake=Vector2.zero;
        for(int n=0;n<struck;n++){
            float t=now-StrikeAt(n);
            if(t<0)continue;
            veilA=t<VeilFor?Out(t/Fade):1-Out((t-VeilFor)/Fade);
            if(t<ShakeFor){
                float p=Out(t/ShakeFor)*4;int i=Mathf.Min(3,Mathf.FloorToInt(p));
                shake=Vector2.Lerp(Shake[i],Shake[i+1],p-i);
            }
        }
        if(now>=openAt)veilA=0;
        Settle(shake);
        RicoUI.Show(veil,veilA>0);
        if(veilA>0){RicoUI.Place(veil,195,422,viewW+2,viewH+2);veil.color=new Color(1,1,1,veilA);veilMat.SetFloat("_Blur",4*Scale());}
        for(int n=0;n<marks.Length;n++){
            float t=n<struck?(now-StrikeAt(n))/MarkFor:-1;
            bool on=t>=0&&t<1&&now<openAt;
            RicoUI.Show(marks[n],on);RicoUI.Show(markShadows[n],on);
            if(!on)continue;
            // One ease-out over the whole mark: torn in from the left (20%), held to 62%, then fading.
            float p=Out(t),a=p<.2f?p/.2f:p<.62f?1:1-(p-.62f)/.38f,reveal=Mathf.Clamp01(p/.2f);
            var b=Boxes[n<Boxes.Length?n:0];
            float w=.8f*viewW,h=.3f*viewH,cx=left+b.x/100*viewW+w/2,cy=top+b.y/100*viewH+h/2;
            RicoUI.Place(markShadows[n],cx-Mathf.Sin(b.z*Mathf.Deg2Rad),cy+Mathf.Cos(b.z*Mathf.Deg2Rad),w,h,b.z);
            RicoUI.Place(marks[n],cx,cy,w,h,b.z);
            marks[n].fillAmount=markShadows[n].fillAmount=reveal;
            marks[n].color=new Color(16/255f,16/255f,24/255f,a);markShadows[n].color=new Color(1,1,1,.53f*a);
        }
        bool open=Open;
        foreach(var g in new Graphic[]{shade,ring,panel,portrait,portraitShadow,button,total,label,labelShadow})RicoUI.Show(g,open);
        if(!open)return;
        // .park-modal (padding 24 16) centers a .park-panel up to 390 px wide: 3 px border, 26 / 22 / 23 px
        // padding, the 125 px portrait, 12 px, the total (clamp(36px, 11vw, 60px), line 1.1), 24 px and the
        // 56 px CONTINUAR.
        float pw=Mathf.Min(390,viewW-32),size=Mathf.Clamp(.11f*viewW,36,60),line=1.1f*size;
        float ph=3+26+125+12+line+24+56+23+3,py=422-ph/2;
        RicoUI.Place(shade,195,422,viewW+2,viewH+2);shadeMat.SetFloat("_Blur",5*Scale());
        if(sized!=new Vector2(pw,ph)){
            sized=new Vector2(pw,ph);
            RicoUI.Place(ring,195,422,pw+4+48,ph+4+48);ringMat.SetVector("_Size",new Vector4(pw+4,ph+4,0,0));
            RicoUI.Place(panel,195,422,pw+48,ph+48);panelMat.SetVector("_Size",new Vector4(pw,ph,0,0));
            float bw=pw-50,by=py+3+26+125+12+line+24+28;
            RicoUI.Place(button,195,by,bw+48,56+48);buttonMat.SetVector("_Size",new Vector4(bw,56,0,0));
            RicoUI.Place(label,195,by+.0265f*18,bw,30);RicoUI.Place(labelShadow,195,by+2+.0265f*18,bw,30);
            float cy=py+3+26+62.5f;
            RicoUI.Place(portrait,195,cy,125,125);
            // drop-shadow(0 8px 14px rgba(42, 10, 8, .35)): a blurred silhouette with 24 px of room.
            RicoUI.Place(portraitShadow,195,cy+8,173,173);
            RicoUI.Place(total,195,py+3+26+125+12+line/2+.0265f*size,pw,line*2);total.fontSize=size;
        }
    }
    float Scale(){var cv=GetComponentInParent<Canvas>();return cv&&cv.scaleFactor>0?cv.scaleFactor:1;}
}
