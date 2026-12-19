using UnityEngine;

// The reel timing of one spin (Fortune Circus reelStop / reelsFrame), separate from the drawing so the
// reels and the sound share it: the sound renders the track of each possible plan ahead of time.
public sealed class RicoTape {
    // ---- Fortune Circus reelStop / reelsFrame, one plan per column ----
    // A tape runs up to v0 px/ms in A ms, then brakes onto the target 128 px symbol step.
    // Quick stop (the base game): linear brake 10 px past the target and a 135 ms smoothstep back.
    // Soft suspense (third reel, manual spin): long gentle approach, one more symbol in 950 ms, bounce.
    // Big suspense (third reel, auto spin): ease-out-back brake, 420 ms creep, one more symbol in 700 ms.
    // Good Luck respin (respin, reelStop in a feature): every column starts at once, the ease-out-back brake
    // only (contact at 45.45% of it, rest at its end); a column with no open cell stays still.
    public const int Quick=0,Soft=1,Big=2,Feature=3,Still=4;
    public bool Fast{get;private set;}
    struct Course{public int mode,count;public float delay,s,D,ps,pe,pf,impact,land,tease;}
    readonly Course[] plans=new Course[3];
    float v0,A,spT;

    // Plans the three columns of a spin; `suspense` applies to the last one. Times in ms from the spin.
    public void Plan(bool fast,int suspense){
        Fast=fast;spT=fast?.6f:1;v0=3.35f*(fast?1.35f:1);A=fast?115:155;
        const float K=4.2f;float P0=-v0*A/2,Dmin=900*spT;
        for(int col=0;col<3;col++){
            int mode=col==2?suspense:Quick;
            float delay=col*85,T=(fast?1190:1810)+col*305-delay;
            float s0=Mathf.Max(A,T-Dmin),pe=Mathf.Floor((PAt(s0)+v0*(T-s0)/K)/128)*128;
            float s=(pe-P0-v0*T/K)/(v0*(1-1/K)),D=T-s;
            if(s<A){s=A;pe=Mathf.Max(128,Mathf.Ceil(PAt(A)/128)*128+128);D=K*(pe-PAt(A))/v0;}
            if(mode==Soft){
                const float r=.42f;float D1=1500*spT;
                pe=Mathf.Floor((PAt(T-D1)+r*v0*D1)/128)*128;
                s=Mathf.Max(A,(pe-P0-r*v0*T)/((1-r)*v0));D=T-s;
            }
            if(mode==Quick){
                float end=T-135;
                pe=Mathf.Floor((PAt(end-85)-10)/128)*128;D=2*(PAt(end)-pe-10)/v0;s=end-D;
            }
            // The tease (onTease): soft past 90% of the approach, big at 45.45% of the brake.
            var pl=new Course{mode=mode,delay=delay,s=s,D=D,ps=PAt(s),pe=pe,pf=pe+(mode==Quick?0:128),impact=-1,land=-1,
                tease=mode==Quick?-1:delay+s+(mode==Soft?.9f:.4545f)*D};
            pl.count=Mathf.RoundToInt(pl.pf/128);
            plans[col]=pl;
            // The web checks contact and rest once per frame; at 1 ms the events land on the same frame.
            for(float t=0;t<12000&&plans[col].land<0;t++){
                Motion(col,t,out _,out _,out bool hit,out bool rest);
                if(hit&&plans[col].impact<0)plans[col].impact=t+delay;
                if(rest)plans[col].land=t+delay;
            }
        }
        Ratchet();
    }
    // A Good Luck respin of the columns in `open` (bit per column): the k-th moving column rests at
    // spT x (1400 + 520 k) ms.
    public void PlanFeature(bool fast,int open){
        Fast=fast;spT=fast?.6f:1;v0=3.35f*(fast?1.35f:1);A=fast?115:155;
        const float K=4.2f;float P0=-v0*A/2,Dmin=900*spT;int k=0;
        for(int col=0;col<3;col++){
            if((open&1<<col)==0){plans[col]=new Course{mode=Still,impact=0,land=0,tease=-1};continue;}
            float T=spT*(1400+k++*520);
            float s0=Mathf.Max(A,T-Dmin),pe=Mathf.Floor((PAt(s0)+v0*(T-s0)/K)/128)*128;
            float s=(pe-P0-v0*T/K)/(v0*(1-1/K)),D=T-s;
            if(s<A){s=A;pe=Mathf.Max(128,Mathf.Ceil(PAt(A)/128)*128+128);D=K*(pe-PAt(A))/v0;}
            var pl=new Course{mode=Feature,s=s,D=D,ps=PAt(s),pe=pe,pf=pe,impact=-1,land=-1,tease=-1};
            pl.count=Mathf.RoundToInt(pl.pf/128);
            plans[col]=pl;
            for(float t=0;t<12000&&plans[col].land<0;t++){
                Motion(col,t,out _,out _,out bool hit,out bool rest);
                if(hit&&plans[col].impact<0)plans[col].impact=t;
                if(rest)plans[col].land=t;
            }
        }
        Ratchet();
    }
    // The last column to rest.
    public float End=>Mathf.Max(plans[0].land,Mathf.Max(plans[1].land,plans[2].land));
    public bool Moves(int col)=>plans[col].mode!=Still;
    void Ratchet(){
        // The whirr ratchet: a tick each time the leading tape passes another 384 px while it runs (v > 1).
        Teeth.Clear();Odd.Clear();int tooth=0;
        for(float t=0;t<=End;t++)for(int col=0;col<3;col++){
            if(plans[col].mode==Still)continue;
            float local=t-plans[col].delay;if(local<0||t>plans[col].land)continue;
            Motion(col,local,out float p,out float v,out _,out _);
            if(v>1&&Mathf.FloorToInt(p/384)>tooth){tooth=Mathf.FloorToInt(p/384);Teeth.Add(t);Odd.Add(tooth%2==1);}
        }
    }
    public readonly System.Collections.Generic.List<float> Teeth=new System.Collections.Generic.List<float>();
    public readonly System.Collections.Generic.List<bool> Odd=new System.Collections.Generic.List<bool>();
    public float TeaseAt=>plans[2].tease;
    public int Suspense=>plans[2].mode;
    public float ImpactAt(int col)=>plans[col].impact;
    public float LandAt(int col)=>plans[col].land;

    static float PAt(float t,float v0,float A)=>t<A?v0*t*t/(2*A):-v0*A/2+v0*t;
    float PAt(float t)=>PAt(t,v0,A);
    static float Herm(float u,float p0,float p1,float m0,float m1){float u2=u*u,u3=u2*u;return (2*u3-3*u2+1)*p0+(u3-2*u2+u)*m0+(-2*u3+3*u2)*p1+(u3-u2)*m1;}
    static float DHerm(float u,float p0,float p1,float m0,float m1){float u2=u*u;return (6*u2-6*u)*p0+(3*u2-4*u+1)*m0+(-6*u2+6*u)*p1+(3*u2-2*u)*m1;}
    static float Eob(float u){float x=u-1;return 1+2.2f*x*x*x+1.2f*x*x;}
    static float DEob(float u){float x=u-1;return 6.6f*x*x+2.4f*x;}

    // Travel p (px), speed v (px/ms), contact and rest of a column `t` ms after its own start.
    public void Motion(int col,float t,out float p,out float v,out bool hit,out bool rest){
        var c=plans[col];hit=rest=false;
        if(c.mode==Still){p=v=0;hit=rest=true;return;}
        if(t<c.s){p=PAt(t);v=t<A?v0*t/A:v0;return;}
        float e1=c.s+c.D;
        if(c.mode==Feature){
            if(t<e1){float u=(t-c.s)/c.D,d0=c.pe-c.ps;p=c.ps+d0*Eob(u);v=Mathf.Abs(d0*DEob(u)/c.D);hit=u>=.4545f;}
            else{p=c.pf;v=0;hit=rest=true;}
            return;
        }
        if(c.mode==Quick){
            if(t<e1){float u=(t-c.s)/c.D;p=c.ps+v0*c.D*u*(1-u/2);v=v0*(1-u);}
            else{float u=Mathf.Min(1,(t-e1)/135);p=c.pf+10*(1-u*u*(3-2*u));v=0;rest=u>=1;}
            hit=p>=c.pf;return;
        }
        if(c.mode==Soft){
            float m0=v0*c.D,m1=.25f*c.D,S2=950*spT,e2=e1+S2,B=240*spT;
            if(t<e1){float u=(t-c.s)/c.D;p=Herm(u,c.ps,c.pe,m0,m1);v=Mathf.Abs(DHerm(u,c.ps,c.pe,m0,m1)/c.D);}
            else if(t<e2){float u=(t-e1)/S2,n0=.25f*S2;p=Herm(u,c.pe,c.pf,n0,0);v=Mathf.Abs(DHerm(u,c.pe,c.pf,n0,0)/S2);hit=u>.985f;}
            else if(t<e2+B){float u=(t-e2)/B;p=c.pf+4*Mathf.Sin(Mathf.PI*u)*(1-u);v=0;hit=true;}
            else{p=c.pf;v=0;hit=rest=true;}
            return;
        }
        float H=420*spT,L=700*spT,d=c.pe-c.ps;
        if(t<e1){float u=(t-c.s)/c.D;p=c.ps+d*Eob(u);v=Mathf.Abs(d*DEob(u)/c.D);}
        else if(t<e1+H){float u=(t-e1)/H;p=c.pe+10*u*u;v=20*u/H;}
        else if(t<e1+H+L){float u=(t-e1-H)/L,w=u*u*(3-2*u);p=c.pe+10+118*Eob(w);v=Mathf.Abs(118*DEob(w)*6*u*(1-u)/L);hit=Eob(w)>=1;}
        else{p=c.pf;v=0;hit=rest=true;}
    }

    public int Count(int col)=>plans[col].count;
    public float Delay(int col)=>plans[col].delay;
}
