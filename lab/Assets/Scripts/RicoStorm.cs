using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// The Good Luck charge's lightning (ui/park/goodluck-energy.js strike, park.css .park-gl-*): over the whole
// view, a storm in the color the charge pours out of the bar (motion.js colorAt) with eight clouds dropping
// in, a bolt flickering down from the top onto the SPIN cap (three sprites swapped every 48 ms), and at the
// strike a white flash, fourteen sparks, lit clouds and the stage shaking. The page also adds a colored glow
// around SPIN, but its gradient reads `rgb(...)cc`, which CSS rejects, so it never shows: it is left out.
public sealed class RicoStorm : RicoPart {
    [SerializeField] CanvasGroup storm;
    [SerializeField] Image back,bolt,flash;
    [SerializeField] Image[] clouds,sparks,sparkGlows;
    [SerializeField] Sprite[] bolts;

    // The bolt strikes 640 ms after the charge; the storm lasts 520 ms more, the last spark 640 ms.
    const float Flight=640,Storm=Flight+520,End=Flight+640;
    // The center of the SPIN cap at rest (cabinet.css .park-spin-face: 277 x 107 at the key's origin, 6 px up).
    public static readonly Vector2 Target=new Vector2(SpinX+138.5f*SpinK,SpinY+47.5f*SpinK);

    Material backMat,cloudMat;
    Vector2 home;
    float at=-10,swapAt;
    int frame;
    Color color;
    readonly float[] cloudSize=new float[8],cloudLeft=new float[8],cloudTop=new float[8];
    readonly float[] sparkTurn=new float[14],sparkReach=new float[14],sparkTime=new float[14];

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        back.material=backMat=new Material(back.material);
        cloudMat=new Material(clouds[0].material);foreach(var c in clouds)c.material=cloudMat;
        home=((RectTransform)transform).anchoredPosition;
        Show(false);
    }
    void Show(bool on){
        RicoUI.Show(storm.gameObject,on);
        foreach(var g in new Graphic[]{bolt,flash})RicoUI.Show(g,on);
        foreach(var g in sparks)RicoUI.Show(g,on);foreach(var g in sparkGlows)RicoUI.Show(g,on);
    }

    // motion.js colorAt: the bar's liquid color at a level 0..1.
    static readonly float[] Stops={0,.13f,.27f,.40f,.54f,.70f,.86f,1};
    static readonly int[,] Rgb={{142,36,255},{104,48,255},{23,79,255},{0,207,255},{0,242,123},{255,218,36},{255,148,0},{255,21,94}};
    public static Color ColorAt(float v){
        int i=1;while(i<Stops.Length-1&&Stops[i]<v)i++;
        float t=Mathf.Clamp01((v-Stops[i-1])/(Stops[i]-Stops[i-1]));
        float C(int j)=>Mathf.Round(Rgb[i-1,j]+(Rgb[i,j]-Rgb[i-1,j])*t)/255f;
        return new Color(C(0),C(1),C(2));
    }
    // CSS color-mix(in srgb, a p, b), premultiplied (as the gradients interpolate it).
    static Vector4 Mix(Color a,float p,Color b)=>new Vector4(a.r*a.a*p+b.r*b.a*(1-p),a.g*a.a*p+b.g*b.a*(1-p),a.b*a.a*p+b.b*b.a*(1-p),a.a*p+b.a*(1-p));
    static Color Rgba(int r,int g,int b,float a)=>new Color(r/255f,g/255f,b/255f,a);

    // peachPress: a charge from `level` (0..1 of the bar) starts the storm now.
    public void Strike(float now,float level){
        at=now;swapAt=-10;color=ColorAt(level);
        frame=(int)(game.Looks()*bolts.Length);
        for(int i=0;i<8;i++){
            float s=150+(float)game.Looks()*170;
            cloudSize[i]=s;cloudLeft[i]=(float)game.Looks()-.5f;cloudTop[i]=(float)game.Looks();
        }
        for(int i=0;i<14;i++){sparkTurn[i]=(float)game.Looks()*2*Mathf.PI;sparkReach[i]=70+(float)game.Looks()*110;sparkTime[i]=420+(float)game.Looks()*220;}
        // .park-gl-storm: radial-gradient(ellipse 170px 115% at x 0, mix(c 20%, rgba(62,28,150,.14)),
        // mix(c 34%, rgba(44,18,108,.62)) 76%).
        var edge=Mix(color,.34f,Rgba(44,18,108,.62f));
        backMat.SetVector("_C0",Mix(color,.2f,Rgba(62,28,150,.14f)));backMat.SetVector("_C1",edge);backMat.SetVector("_C2",edge);
        backMat.SetVector("_Stops",new Vector4(.76f,1,0,0));
        // .park-gl-cloud: radial-gradient(closest-side, mix(c 44%, #5e28b8), mix(c 24%, rgba(64,24,136,.88)) 58%, clear).
        cloudMat.SetVector("_C0",Mix(color,.44f,Hex("5e28b8")));cloudMat.SetVector("_C1",Mix(color,.24f,Rgba(64,24,136,.88f)));
        cloudMat.SetVector("_C2",Vector4.zero);cloudMat.SetVector("_Stops",new Vector4(.58f,1,0,0));cloudMat.SetVector("_Shape",new Vector4(.5f,.5f,.5f,.5f));
    }
    public void Clear(){at=-10;}
    public bool Busy(float now)=>at>=0&&(now-at)*1000<End;

    // The stage's shake at the strike (translate -3 2, 3 -2, -2 1 over 260 ms), in design px with y down.
    public Vector2 StageOffset(float now){
        float u=((now-at)*1000-Flight)/260;
        if(at<0||u<0||u>=1)return Vector2.zero;
        Vector2[] k={Vector2.zero,new Vector2(-3,2),new Vector2(3,-2),new Vector2(-2,1),Vector2.zero};
        int i=Mathf.Min(3,(int)(u*4));return Vector2.Lerp(k[i],k[i+1],u*4-i);
    }

    // The bolt's brightness (env): a faint flicker 210 ms before the strike, a stutter, then full until
    // 70 ms after it and a 260 ms fade.
    static float Envelope(float t){
        const float s0=Flight-210;
        if(t<s0-150)return 0;if(t<s0-120)return .4f;if(t<s0-90)return 0;
        if(t<s0)return (t-s0+90)/90;if(t<s0+60)return 1-.6f*(t-s0)/60;if(t<s0+110)return .4f+.6f*(t-s0-60)/50;
        if(t<Flight+70)return 1;return Mathf.Max(0,1-(t-Flight-70)/260);
    }

    public void Paint(float now,float viewW,float viewH){
        float t=(now-at)*1000;
        bool on=at>=0&&t<End;
        Show(on);
        if(!on)return;
        // The page stays put while the stage shakes: the layer moves back by the stage's offset.
        var shake=StageOffset(now);
        ((RectTransform)transform).anchoredPosition=home-new Vector2(shake.x,-shake.y);
        float W=viewW,H=viewH,left=195-W/2,top=422-H/2,cx=Target.x-left,cy=Target.y-top;
        // Storm: opacity 0, 1 at 45%, 1 at (flight + 120) / T, 0, ease-out over the whole.
        float p=Bezier(0,0,.58f,1,Mathf.Clamp01(t/Storm)),hold=(Flight+120)/Storm;
        storm.alpha=p<.45f?p/.45f:p<hold?1:1-(p-hold)/(1-hold);
        RicoUI.Place(back,195,422,W,H);
        backMat.SetVector("_Shape",new Vector4(cx/W,0,170/W,1.15f));
        bool lit=t>=Flight&&t<Flight+110;
        cloudMat.SetVector("_Light",lit?new Vector4(2.4f,1.35f,0,0):new Vector4(1,1,0,0));
        for(int i=0;i<8;i++){
            // Drops in from 70% of its height above at .8, 340 ms from i x 22 ms, cubic-bezier(.2,.8,.3,1).
            float s=cloudSize[i],e=Bezier(.2f,.8f,.3f,1,Mathf.Clamp01((t-i*22)/340)),k=.8f+.2f*e;
            float x=left+i/7f*W-s/2+cloudLeft[i]*40+s/2,y=top-s*.5f+cloudTop[i]*40+.3f*s-.42f*s*(1-e);
            RicoUI.Place(clouds[i],x,y,s*k,.6f*s*k);clouds[i].color=new Color(1,1,1,e);
        }
        float a=Envelope(t);
        RicoUI.Show(bolt,a>0);
        if(a>0){
            if(now-swapAt>.048f){swapAt=now;frame=(frame+1)%bolts.Length;}
            float dh=(cy+2)/.914f,dw=Mathf.Min(W*.96f,Mathf.Max(240,dh*9/16*.84f));
            bolt.sprite=bolts[frame];RicoUI.Place(bolt,Target.x,top+dh/2,dw,dh);
            bolt.color=new Color(color.r,color.g,color.b,a);
        }
        // Flash: white to .85 at 8% and out, 240 ms from 10 ms before the strike.
        float f=(t-Flight+10)/240;
        RicoUI.Show(flash,f>0&&f<1);
        if(f>0&&f<1){RicoUI.Place(flash,195,422,W,H);flash.color=new Color(1,1,1,f<.08f?.85f*f/.08f:.85f*(1-(f-.08f)/.92f));}
        // Sparks: 8 px white dots with a 10 px glow in the color, thrown 70-180 px (70% as high), shrinking.
        for(int i=0;i<14;i++){
            float u=(t-Flight)/sparkTime[i];bool show=u>=0&&u<1;
            RicoUI.Show(sparks[i],show);RicoUI.Show(sparkGlows[i],show);
            if(!show)continue;
            float e=Bezier(.15f,.8f,.3f,1,u),k=1-.8f*e;
            float x=Target.x+Mathf.Cos(sparkTurn[i])*sparkReach[i]*e,y=Target.y+Mathf.Sin(sparkTurn[i])*sparkReach[i]*.7f*e;
            RicoUI.Place(sparks[i],x,y,8*k,8*k);sparks[i].color=new Color(1,1,1,1-e);
            RicoUI.Place(sparkGlows[i],x,y,(12+2*RicoLuck.BlurPad(5))*k,(12+2*RicoLuck.BlurPad(5))*k);
            sparkGlows[i].color=new Color(color.r,color.g,color.b,1-e);
        }
    }
}
