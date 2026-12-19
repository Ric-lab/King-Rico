using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// The specials of a settled round, timed as the web preview after the last reel rests:
// the wheel trio dance (Fortune Circus dance: each wheel spins in its cell, the center one flies to
// the wheel counter), a shield line celebrating (motion.js celebrateClover) and each shield won
// flying to the shield counter (motion.js flyTickets). Positions in stage units of the fx host
// (453 wide, as RicoWinFx), placed in design pixels through Sx, Sy and Sk.
public sealed class RicoSpecials : RicoPart {
    [SerializeField] Image[] glows=new Image[9],copies=new Image[9],stars=new Image[7];
    [SerializeField] Image pop,flyer;
    [SerializeField] Sprite[] twinkles=new Sprite[5];
    [SerializeField] Sprite wheelGlow,cloverGlow,wheel,shield;

    // dance(): starts 250 ms after the payout, spins 2.3 s, flies 520 ms from 2.25 s, cleans up 360 ms
    // after the landing. celebrateClover waits for the wheel audio (250 + 3210 ms) and lasts 1.2 s.
    // flyTickets: 520 ms per shield, then the 420 ms glow on the counter.
    const float DanceAt=.25f,Spin=2.3f,FlyAt=2.25f,Fly=.52f,Cleanup=.36f,WheelAudio=3.21f,Clover=1.2f,Pop=.42f,Bump=.23f;
    // Counter icons (park-key-count img) in design pixels: shields left, wheels right.
    static readonly Vector2[] Counter={new Vector2(16.55f+29.24f,754.12f),new Vector2(315f+29.24f,754.12f)};

    float paid=-100,last=-100;
    int[] trio;
    readonly List<int> clover=new List<int>(),flights=new List<int>();
    int shieldsFrom,shieldsTo,wheelsFrom,wheelsTo;
    float cloverAt,flightsAt;
    struct Star{public float a,rad,size;}
    readonly Star[] starSet=new Star[7];

    // When everything of the round has played (game clock).
    public float Until{get;private set;}=-100;
    public bool Busy(float now)=>now<Until;

    // Settled round, the payout time and when the count-up of the prize ends (a prize keeps the
    // shields waiting, as the web waits for the balance counter).
    public void Begin(RicoEconomy.Receipt r,float now,float countEnd,int shieldsBefore,int wheelsBefore){
        paid=now;last=now-.001f;active=true;clover.Clear();flights.Clear();trio=null;
        shieldsFrom=shieldsBefore;shieldsTo=r.Shields;wheelsFrom=wheelsBefore;wheelsTo=r.Peaches;
        float end=0;
        if(r.WheelLines.Count>0){
            trio=RicoEconomy.Lines[r.WheelLines[0]];
            for(int i=0;i<starSet.Length;i++)starSet[i]=new Star{a=i/7f*Mathf.PI*2+Random.value*.3f,rad=45+Random.value*35,size=12+Random.value*6};
            end=DanceAt+FlyAt+Fly+Cleanup;
        }
        foreach(int li in r.CedarLines)foreach(int c in RicoEconomy.Lines[li])if(!clover.Contains(c))clover.Add(c);
        cloverAt=trio!=null?DanceAt+WheelAudio:0;
        if(clover.Count>0)end=Mathf.Max(end,cloverAt+Clover);
        for(int i=0;i<r.CedarAward&&i<r.CedarLines.Count;i++)flights.Add(RicoEconomy.Lines[r.CedarLines[i]][1]);
        flightsAt=Mathf.Max(clover.Count>0?cloverAt+Clover:0,r.WinUnits>0?countEnd-now:0);
        if(flights.Count>0)end=Mathf.Max(end,flightsAt+flights.Count*(Fly+Pop));
        Until=end>0?now+end:-100;
    }
    bool active;
    public void Clear(){active=false;paid=-100;trio=null;clover.Clear();flights.Clear();Until=-100;}

    // Counts shown on the medallions: 0 shields, 1 wheels.
    public int Shown(int d,float now){
        if(!active)return d==0?game.shields:game.wheels;
        float t=now-paid;
        if(d==1){
            if(trio==null)return wheelsTo;
            float land=DanceAt+FlyAt+Fly;
            return t<land?wheelsFrom:t<land+Cleanup?wheelsFrom+1:wheelsTo;
        }
        if(flights.Count==0)return shieldsTo;
        int landed=0;for(int i=0;i<flights.Count;i++)if(t>=flightsAt+i*(Fly+Pop)+Fly)landed++;
        return landed==flights.Count?shieldsTo:shieldsFrom+landed;
    }
    // Counter bump: 1 -> 1.22 -> 1 in 230 ms (ease-out) on each arrival.
    public float Scale(int d,float now){
        float t=now-paid,since=-1;
        if(d==1&&trio!=null)since=t-(DanceAt+FlyAt+Fly);
        if(d==0)for(int i=0;i<flights.Count;i++){float s=t-(flightsAt+i*(Fly+Pop)+Fly);if(s>=0&&s<Bump)since=s;}
        if(since<0||since>=Bump)return 1;
        float p=Ease(since/Bump);return 1+.22f*(p<.5f?p*2:2-p*2);
    }
    // Reel cells drawn here instead of on the reels.
    public int Hidden(float now){
        float t=now-paid;int mask=0;
        if(trio!=null&&t>=DanceAt&&t<DanceAt+FlyAt+Fly+Cleanup)foreach(int c in trio)mask|=1<<c;
        if(t>=cloverAt&&t<cloverAt+Clover)foreach(int c in clover)mask|=1<<c;
        return mask;
    }

    static float Ease(float t)=>Bezier(0,0,.58f,1,t);
    // Piecewise linear keyframes at offsets `at` of values `v`.
    static float Key(float p,float[] at,float[] v){
        if(p<=at[0])return v[0];
        for(int i=1;i<at.Length;i++)if(p<=at[i])return Mathf.Lerp(v[i-1],v[i],(p-at[i-1])/(at[i]-at[i-1]));
        return v[v.Length-1];
    }
    static Vector2 Design(Vector2 stage)=>new Vector2(Sx+stage.x*Sk,Sy+stage.y*Sk);
    static Vector2 Stage(Vector2 design)=>new Vector2((design.x-Sx)/Sk,(design.y-Sy)/Sk);
    // Center of the symbol resting in cell c (the web measures the [data-sym] box), in stage units.
    Vector2 Sym(int c,int symbol){var sp=game.Reels.Spot(symbol);return Stage(CellDesign(c)+new Vector2(sp.x+sp.width/2-CellW/2,sp.y+sp.height/2-CellH/2));}
    static Vector2 CellDesign(int c)=>new Vector2(CellX[c%3]+CellW/2,CellY0+CellH/2+RowPitch*(c/3));

    int glowsUsed,copiesUsed,starsUsed;
    void Glow(Sprite sprite,Vector2 at,float w,float h,float scale,float turn,float alpha){
        if(alpha<=0||glowsUsed==glows.Length)return;
        var img=glows[glowsUsed++];img.sprite=sprite;img.color=new Color(1,1,1,alpha);
        RicoUI.Place(img,at.x,at.y,w*scale,h*scale,turn);RicoUI.Show(img,true);
    }
    void Copy(Sprite sprite,Vector2 at,float w,float h,float scale,float turn,float alpha){
        if(alpha<=0||copiesUsed==copies.Length)return;
        var img=copies[copiesUsed++];img.sprite=sprite;img.color=new Color(1,1,1,alpha);
        RicoUI.Place(img,at.x,at.y,w*scale,h*scale,turn);RicoUI.Show(img,true);
    }
    // The flight of fc.dance and flyTickets: lifts 65, turns 360 degrees, shrinks 1.15 -> .6 in 520 ms.
    void Flight(Sprite sprite,Vector2 from,Vector2 to,float local){
        if(local<0)return;
        if(local>1){RicoUI.Show(flyer,false);return;}
        float p=Bezier(.5f,0,.6f,1,local),e=Smooth(p),lift=-65*Mathf.Sin(Mathf.PI*p);
        Vector2 at=Design(new Vector2(from.x+(to.x-from.x)*e,from.y+(to.y-from.y)*e+lift));
        flyer.sprite=sprite;flyer.color=new Color(1,1,1,p<.05f?p*20:1);
        RicoUI.Place(flyer,at.x,at.y,64*Sk*(1.15f-.55f*e),64*Sk*(1.15f-.55f*e),360*e);RicoUI.Show(flyer,true);
    }
    void PopAt(Vector2 stageAt,float local){
        if(local<0||local>=1)return;
        float s=Key(local,new[]{0,.3f,1},new[]{.3f,1.2f,1.8f}),a=Key(local,new[]{0,.3f,1},new[]{0,1f,0});
        var at=Design(stageAt);pop.color=new Color(1,1,1,a);
        RicoUI.Place(pop,at.x,at.y,64*Sk*s,64*Sk*s);RicoUI.Show(pop,true);
    }

    public void Paint(float now){
        float t=now-paid,before=last-paid;last=now;
        glowsUsed=copiesUsed=starsUsed=0;
        RicoUI.Show(flyer,false);RicoUI.Show(pop,false);
        bool flying=false;
        if(trio!=null&&t>=DanceAt&&t<DanceAt+FlyAt+Fly+Cleanup){
            float u=t-DanceAt;
            if(before<DanceAt)game.Sound.Dance();
            Vector2 center=Sym(trio[1],RicoEconomy.Wheel);
            // Glow behind each wheel: 190 at the center, 160 on the other two (ease-out over 2.3 s).
            float g=Ease(Mathf.Min(1,u/Spin));
            foreach(int c in trio){
                bool mid=c==trio[1];
                float sc=Key(g,new[]{0,.28f,1},mid?new[]{.2f,1.1f,1.3f}:new[]{.2f,1.05f,1.2f}),a=Key(g,new[]{0,.28f,1},new[]{0,1f,0});
                Glow(wheelGlow,Design(Sym(c,RicoEconomy.Wheel)),(mid?190:160)*Sk,(mid?190:160)*Sk,sc,0,a);
            }
            // Each wheel spins in its cell: .85 -> 1.22 (260 deg) -> 1.14 (570) -> 1 (720).
            float q=Bezier(.25f,.8f,.3f,1,Mathf.Min(1,u/Spin));
            float scale=Key(q,new[]{0,.35f,.75f,1},new[]{.85f,1.22f,1.14f,1}),turn=Key(q,new[]{0,.35f,.75f,1},new[]{0,260f,570f,720f});
            foreach(int c in trio){
                float a=c==trio[1]?1-Mathf.Clamp01((u-FlyAt)/.1f):1;
                Copy(wheel,Design(Sym(c,RicoEconomy.Wheel)),108*Sk,108*Sk,scale,turn,a);
            }
            // Seven stars burst from the center (540 ms, 15 ms apart from 80 ms).
            for(int i=0;i<starSet.Length&&starsUsed<stars.Length;i++){
                float l=(u-(.08f+i*.015f))/.54f;
                var img=stars[starsUsed++];
                if(l<0||l>=1){RicoUI.Show(img,false);continue;}
                float p=Bezier(.2f,.7f,.3f,1,l);var st=starSet[i];
                float k=Key(p,new[]{0,.35f,1},new[]{0,.55f,1}),dy=Key(p,new[]{0,.35f,1},new[]{0,0,10f});
                float s=Key(p,new[]{0,.35f,1},new[]{.2f,1.15f,0}),rot=Key(p,new[]{0,.35f,1},new[]{0,90f,180f}),a=Key(p,new[]{0,.35f,1},new[]{0,1f,0});
                var at=Design(center+new Vector2(Mathf.Cos(st.a)*st.rad*k,Mathf.Sin(st.a)*st.rad*k+dy));
                img.sprite=twinkles[i%twinkles.Length];img.color=new Color(1,1,1,a);
                RicoUI.Place(img,at.x,at.y,st.size*Sk*s,st.size*Sk*s,rot);RicoUI.Show(img,true);
            }
            // The center wheel flies to the wheel counter, which glows and bumps on arrival.
            Vector2 target=Stage(Counter[1]);
            float fl=(u-FlyAt)/Fly;
            if(fl>=0){Flight(wheel,center,target,Mathf.Min(1,fl));flying=true;}
            PopAt(target,(u-FlyAt-Fly)/Pop);
            float land=DanceAt+FlyAt+Fly;
            if(before<land&&t>=land)game.Sound.Land();
        }
        if(clover.Count>0&&t>=cloverAt&&t<cloverAt+Clover){
            float l=(t-cloverAt)/Clover;
            if(before<cloverAt)game.Sound.Clover();
            // .park-clover-burst: CSS keyframes with ease-out in each segment.
            float seg=l<.35f?Ease(l/.35f)*.35f:.35f+Ease((l-.35f)/.65f)*.65f;
            float bs=Key(seg,new[]{0,.35f,1},new[]{.5f,1.15f,1.45f}),br=Key(seg,new[]{0,.35f,1},new[]{0,20f,45f}),ba=Key(seg,new[]{0,.35f,1},new[]{0,1f,0});
            float q=Bezier(.2f,.7f,.3f,1,l);
            float cs=Key(q,new[]{0,.4f,.82f,1},new[]{1,1.2f,1.06f,1}),cr=Key(q,new[]{0,.4f,.82f,1},new[]{0,160f,360f,360f});
            var spot=game.Reels.Spot(RicoEconomy.Shield);
            foreach(int c in clover){
                var at=CellDesign(c);
                Copy(game.Reels.Sharp(RicoEconomy.Shield),at+new Vector2(spot.x+spot.width/2-CellW/2,spot.y+spot.height/2-CellH/2),spot.width,spot.height,cs,cr,1);
                Glow(cloverGlow,at,CellW+20,CellH+20,bs,br,ba);
            }
        }
        // Shields won fly one after the other to the shield counter.
        Vector2 shieldAt=Stage(Counter[0]);
        for(int i=0;i<flights.Count;i++){
            float start=flightsAt+i*(Fly+Pop),l=(t-start)/Fly;
            if(l>=0&&l<1+.1f/Fly&&!flying){
                Flight(shield,Sym(flights[i],RicoEconomy.Shield),shieldAt,Mathf.Min(1,l));
                if(l>1)flyer.color=new Color(1,1,1,1-(l-1)*Fly/.1f);
                flying=true;
            }
            PopAt(shieldAt,(t-start-Fly)/Pop);
            if(before<start+Fly&&t>=start+Fly)game.Sound.Land();
        }
        for(int i=glowsUsed;i<glows.Length;i++)RicoUI.Show(glows[i],false);
        for(int i=copiesUsed;i<copies.Length;i++)RicoUI.Show(copies[i],false);
        for(int i=starsUsed;i<stars.Length;i++)RicoUI.Show(stars[i],false);
    }
}
