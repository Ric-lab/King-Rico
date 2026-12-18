using System.Collections.Generic;
using UnityEngine;
using static RicoLayout;

// Prize pop and coin spray above the stage, as circus-aaa-fx.js (fxHost) draws them.
public sealed class RicoWinFx : RicoPart {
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
        float shownAt=.25f+.046f;
        if(!rolling&&win>0&&age>=shownAt&&sprayedFor!=game.finished){
            sprayedFor=game.finished;
            Vector2 sum=Vector2.zero;int n=0;var cells=new List<int>();
            for(int c=0;c<9;c++)if((lines&(1<<c))!=0){sum+=CellCenter(c);n++;cells.Add(c);}
            if(n==0){sum=CellCenter(4);n=1;}
            Vector2 mid=sum/n;
            Spray(mid.x,mid.y,big?32:18,big);
            if(big)for(int i=0;i<Mathf.Min(3,cells.Count);i++){var q=CellCenter(cells[i]);Spray(q.x,q.y,8,false);}
        }
        for(int i=rings.Count-1;i>=0;i--){
            var rg=rings[i];rg.life+=dt;rings[i]=rg;
            if(rg.life>=rg.dur){rings.RemoveAt(i);continue;}
            float p=rg.life/rg.dur,ease=1-Mathf.Pow(1-p,3),rad=Mathf.Max(.5f,rg.r+(rg.maxR-rg.r)*ease);
            float lw=Mathf.Max(1.5f,6.5f*(1-p)),outer=rad+lw/2;
            int q=Mathf.Clamp(Mathf.RoundToInt(lw/outer*64),1,64);
            var c=rg.color;c.a=(1-p)*.82f;
            paint.Draw("ring"+q,Sx+rg.x*Sk,Sy+rg.y*Sk,outer*2*Sk,outer*2*Sk,c);
        }
        for(int i=sparks.Count-1;i>=0;i--){
            var pt=sparks[i];pt.life+=dt;
            if(pt.life>=pt.dur){sparks.RemoveAt(i);continue;}
            pt.vy+=pt.g*dt;pt.x+=pt.vx*dt;pt.y+=pt.vy*dt;pt.rot+=pt.vrot*dt;sparks[i]=pt;
            float p=pt.life/pt.dur,alpha=p<.14f?p/.14f:1-(p-.14f)/.86f;
            if(pt.coin){
                float sx=Mathf.Max(.22f,Mathf.Abs(Mathf.Cos(pt.life*pt.spin))),s=Mathf.Max(8,pt.size);
                paint.Draw("coin",Sx+pt.x*Sk,Sy+pt.y*Sk,s*sx*Sk,s*Sk,new Color(1,1,1,alpha),null,pt.rot*.35f*Mathf.Rad2Deg);
            }else{
                float rad=Mathf.Max(1,pt.size*(1-p*.26f));
                paint.Draw("spark"+pt.tone,Sx+pt.x*Sk,Sy+pt.y*Sk,rad*2.4f*Sk,rad*2.4f*Sk,new Color(1,1,1,alpha),null,pt.rot*Mathf.Rad2Deg);
            }
        }
        // .park-aaa-win-pop: fades in 160 ms, holds 1550 ms (big 1800) after the last count, fades 340 ms.
        if(rolling||win<=0||age<shownAt)return;
        float fadeAt=.25f+28*.046f+(big?1.8f:1.55f);
        if(age>fadeAt+.34f)return;
        float op=1-Mathf.Pow(1-Mathf.Clamp01((age-shownAt)/.16f),2);
        if(age>fadeAt){float f=Mathf.Clamp01((age-fadeAt)/.34f);op*=1-f*f;}
        int step=Mathf.Min(28,Mathf.FloorToInt((age-.25f)/.046f));
        int value=Mathf.RoundToInt(win*(1-Mathf.Pow(1-step/28f,2.2f)));
        Vector2 at=Vector2.zero;int m=0;
        for(int c=0;c<9;c++)if((lines&(1<<c))!=0){at+=CellCenter(c);m++;}
        at=m>0?at/m:CellCenter(4);
        float px=Sx+Mathf.Clamp(at.x,92,453-92)*Sk,py=Sy+Mathf.Clamp(at.y-16,225,555)*Sk;
        string amount="+"+Money(value,true);
        float font=(big?38:32)*Sk,padX=(big?22:18)*Sk,border=(big?2.5f:2)*Sk;
        float pw=paint.TextWidth(amount,font)-.4f*Sk*amount.Length+2*padX+2*border;
        float ph=(big?38:32)*1.05f*Sk+(big?13:11)*Sk+2*border;
        var look=PillLook;look.border=border;look.lipH=4*Sk;
        paint.Plate(look,px,py,pw,ph,op);
        float ty=py+.5f*Sk;
        // text-shadow 0 2.5px #6b3404; -webkit-text-stroke 1.4px painted under the fill (half shows).
        paint.Styled(amount,px,ty,font,Hex(big?"fffbe0":"fff8c8",op),Hex("6b3404",op),.7f*Sk,Hex("6b3404",op),2.5f*Sk);
    }
}
