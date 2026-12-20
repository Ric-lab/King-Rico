using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// Prize pop and coin spray above the stage, as circus-aaa-fx.js (fxHost) draws them.
// Rings and sparks are pooled images of the Slot prefab; the pop is a CSS plate (Rico/UIPlate)
// with its amount in TextMeshPro (outline in the material, drop shadow as a second text).
public sealed class RicoWinFx : RicoPart {
    [SerializeField] Image[] ringImages=new Image[6],sparkImages=new Image[64];
    [SerializeField] Sprite coin;
    [SerializeField] Sprite[] sparkSprites=new Sprite[3];
    [SerializeField] CanvasGroup pop;
    [SerializeField] Image popPlate;
    [SerializeField] TMP_Text popText,popShadow;
    Material[] ringMats;
    Material plate;

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        ringMats=new Material[ringImages.Length];
        for(int i=0;i<ringImages.Length;i++)ringImages[i].material=ringMats[i]=new Material(ringImages[i].material);
        var look=PillLook;look.lipH=4*Sk;
        popPlate.material=plate=RicoHud.PlateMaterial(popPlate.material,look,100,30);
    }
    struct Spark{public float x,y,vx,vy,g,size,rot,vrot,spin,life,dur;public bool coin;public int tone;}
    struct Ring{public float x,y,r,maxR,life,dur;public Color color;}
    readonly List<Spark> sparks=new List<Spark>();readonly List<Ring> rings=new List<Ring>();
    float sprayedFor=-1;

    void Spray(float x,float y,int count,bool big){
        rings.Add(new Ring{x=x,y=y,r=16,maxR=big?175:108,dur=big?.65f:.46f,color=Hex(big?"ffe878":"ffd85e")});
        for(int i=0;i<count;i++){
            float a=Mathf.PI*2*i/count+(Random.value-.5f)*.35f,sp=(big?145:105)+Random.value*(big?215:145);
            bool coin=i%2==0;
            sparks.Add(new Spark{x=x,y=y,vx=Mathf.Cos(a)*sp,vy=Mathf.Sin(a)*sp-(big?95:65),g=coin?420:280,
                size=coin?(big?26:20)+Random.value*8:(big?9.5f:7)+Random.value*5.5f,rot=Random.value*Mathf.PI*2,
                vrot=(Random.value-.5f)*(coin?7:2),spin=9+Random.value*6,dur=coin?.72f+Random.value*.38f:.52f+Random.value*.34f,coin=coin,tone=i%3});
        }
    }

    public void Paint(float now,float age,float dt){
        bool rolling=game.Rolling;int win=game.win,lines=game.lines;
        dt=Mathf.Min(dt,.05f);
        // countUp: 28 steps of 46 ms from 250 ms after the stop; the pop shows with the first step.
        bool big=win>=RicoRules.Stakes[game.stake]*3;
        float shownAt=.25f+.046f,key=game.finished;
        // A prize that flew (RicoFlight) pops whole when the plane is gone, with its spray (the balloon
        // that follows dismissWin, no count).
        bool flown=game.Flown;
        if(flown){key=game.LandedAt;age=key<0?-1:now-key+shownAt;}
        if(!rolling&&win>0&&age>=shownAt&&sprayedFor!=key){
            sprayedFor=key;
            Vector2 sum=Vector2.zero;int n=0;var cells=new List<int>();
            for(int c=0;c<9;c++)if((lines&(1<<c))!=0){sum+=CellCenter(c);n++;cells.Add(c);}
            if(n==0){sum=CellCenter(4);n=1;}
            Vector2 mid=sum/n;
            Spray(mid.x,mid.y,big?32:18,big);
            if(big)for(int i=0;i<Mathf.Min(3,cells.Count);i++){var q=CellCenter(cells[i]);Spray(q.x,q.y,8,false);}
        }
        int used=0;
        for(int i=rings.Count-1;i>=0;i--){
            var rg=rings[i];rg.life+=dt;rings[i]=rg;
            if(rg.life>=rg.dur){rings.RemoveAt(i);continue;}
            float p=rg.life/rg.dur,ease=1-Mathf.Pow(1-p,3),rad=Mathf.Max(.5f,rg.r+(rg.maxR-rg.r)*ease);
            float lw=Mathf.Max(1.5f,6.5f*(1-p)),outer=rad+lw/2;
            int q=Mathf.Clamp(Mathf.RoundToInt(lw/outer*64),1,64);
            var c=rg.color;c.a=(1-p)*.82f;
            if(used==ringImages.Length)continue;
            var img=ringImages[used];ringMats[used++].SetFloat("_Stroke",q/64f);
            RicoUI.Place(img,Sx+rg.x*Sk,Sy+rg.y*Sk,outer*2*Sk,outer*2*Sk);img.color=c;RicoUI.Show(img,true);
        }
        for(int i=used;i<ringImages.Length;i++)RicoUI.Show(ringImages[i],false);
        used=0;
        for(int i=sparks.Count-1;i>=0;i--){
            var pt=sparks[i];pt.life+=dt;
            if(pt.life>=pt.dur){sparks.RemoveAt(i);continue;}
            pt.vy+=pt.g*dt;pt.x+=pt.vx*dt;pt.y+=pt.vy*dt;pt.rot+=pt.vrot*dt;sparks[i]=pt;
            float p=pt.life/pt.dur,alpha=p<.14f?p/.14f:1-(p-.14f)/.86f;
            if(used==sparkImages.Length)continue;
            var img=sparkImages[used++];img.color=new Color(1,1,1,alpha);RicoUI.Show(img,true);
            if(pt.coin){
                float sx=Mathf.Max(.22f,Mathf.Abs(Mathf.Cos(pt.life*pt.spin))),s=Mathf.Max(8,pt.size);
                img.sprite=coin;RicoUI.Place(img,Sx+pt.x*Sk,Sy+pt.y*Sk,s*sx*Sk,s*Sk,pt.rot*.35f*Mathf.Rad2Deg);
            }else{
                float rad=Mathf.Max(1,pt.size*(1-p*.26f));
                img.sprite=sparkSprites[pt.tone];RicoUI.Place(img,Sx+pt.x*Sk,Sy+pt.y*Sk,rad*2.4f*Sk,rad*2.4f*Sk,pt.rot*Mathf.Rad2Deg);
            }
        }
        for(int i=used;i<sparkImages.Length;i++)RicoUI.Show(sparkImages[i],false);
        Pop(rolling,win,lines,age,big,shownAt,flown);
    }

    // .park-aaa-win-pop: fades in 160 ms, holds 1550 ms (big 1800) after the last count, fades 340 ms.
    void Pop(bool rolling,int win,int lines,float age,bool big,float shownAt,bool flown){
        float fadeAt=flown?shownAt+1.8f:.25f+28*.046f+(big?1.8f:1.55f);
        bool on=!rolling&&win>0&&age>=shownAt&&age<=fadeAt+.34f;
        RicoUI.Show(pop.gameObject,on);
        if(!on)return;
        float op=1-Mathf.Pow(1-Mathf.Clamp01((age-shownAt)/.16f),2);
        if(age>fadeAt){float f=Mathf.Clamp01((age-fadeAt)/.34f);op*=1-f*f;}
        pop.alpha=op;
        int step=flown?28:Mathf.Min(28,Mathf.FloorToInt((age-.25f)/.046f));
        int value=Mathf.RoundToInt(win*(1-Mathf.Pow(1-step/28f,2.2f)));
        Vector2 at=Vector2.zero;int m=0;
        for(int c=0;c<9;c++)if((lines&(1<<c))!=0){at+=CellCenter(c);m++;}
        at=m>0?at/m:CellCenter(4);
        float px=Sx+Mathf.Clamp(at.x,92,453-92)*Sk,py=Sy+Mathf.Clamp(at.y-16,225,555)*Sk;
        string amount="+"+Money(value,true);
        float font=(big?38:32)*Sk,padX=(big?22:18)*Sk,border=(big?2.5f:2)*Sk;
        popText.fontSize=popShadow.fontSize=font;
        if(popText.text!=amount){popText.text=amount;popShadow.text=amount;}
        float pw=popText.GetPreferredValues(amount,1000,100).x-.4f*Sk*amount.Length+2*padX+2*border;
        float ph=(big?38:32)*1.05f*Sk+(big?13:11)*Sk+2*border;
        plate.SetVector("_Size",new Vector4(pw,ph,0,0));plate.SetFloat("_Border",border);
        RicoUI.Place(popPlate,px,py,pw+48,ph+48);
        float ty=py+.5f*Sk;
        // text-shadow 0 2.5px #6b3404; -webkit-text-stroke 1.4px painted under the fill (half shows).
        popText.color=Hex(big?"fffbe0":"fff8c8");
        RicoUI.Place(popShadow.rectTransform,px,ty+2.5f*Sk+.0265f*font,popShadow.rectTransform.sizeDelta.x,popShadow.rectTransform.sizeDelta.y);
        RicoUI.Place(popText.rectTransform,px,ty+.0265f*font,popText.rectTransform.sizeDelta.x,popText.rectTransform.sizeDelta.y);
        RicoText.Stroke(popText,.7f*Sk,Hex("6b3404"));
    }
}
