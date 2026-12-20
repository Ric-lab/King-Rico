using System;
using System.Collections.Generic;

// The Fortune Circus sounds (Fortune Circus.dc.html audio section and ui/park/circus-music.js, preview V-26)
// rebuilt sample by sample: the same oscillators, noise buffers, biquads (Web Audio formulas), envelopes
// (AudioParam automation) and master compressor, rendered into PCM that RicoSound turns into AudioClips.
// Plain C# with no engine types, so the same code runs in the player and in a .NET check against
// Chromium renders of the web voices.
public sealed class RicoSynth {
    public readonly int Rate;
    public float[] Buf;
    readonly Random rnd;
    // fc.noise (1.5 s brown noise), click() white burst (60 ms, decaying), the music hi-hat noise (200 ms).
    readonly float[] brown,snap,hiss;

    public RicoSynth(int rate,int seed){
        Rate=rate;rnd=new Random(seed);
        brown=new float[(int)(rate*1.5)];float last=0;
        for(int i=0;i<brown.Length;i++){float w=R()*2-1;last=(last+.03f*w)/1.03f;brown[i]=last*3;}
        snap=new float[(int)(rate*.06)];
        for(int i=0;i<snap.Length;i++)snap[i]=(R()*2-1)*(float)Math.Pow(1-(double)i/snap.Length,4);
        hiss=new float[(int)(rate*.2)];
        for(int i=0;i<hiss.Length;i++)hiss[i]=R()*2-1;
    }
    public float R()=>(float)rnd.NextDouble();
    public void Begin(double seconds){Buf=new float[(int)Math.Ceiling(seconds*Rate)];}
    int Index(double t)=>(int)Math.Round(t*Rate);

    // ---- AudioParam: setValueAtTime, linear/exponential ramps, setTargetAtTime, cancelScheduledValues ----
    public sealed class Param{
        struct Ev{public int kind;public double t,v,tau;}
        readonly List<Ev> evs=new List<Ev>();
        readonly double initial;
        public Param(double value){initial=value;}
        public Param Set(double v,double t){evs.Add(new Ev{kind=0,t=t,v=v});return this;}
        public Param Lin(double v,double t){evs.Add(new Ev{kind=1,t=t,v=v});return this;}
        public Param Exp(double v,double t){evs.Add(new Ev{kind=2,t=t,v=v});return this;}
        public Param Target(double v,double t,double tau){evs.Add(new Ev{kind=3,t=t,v=v,tau=tau});return this;}
        public void Cancel(double t){evs.RemoveAll(e=>e.t>=t);}
        public double At(double t){
            double pt=0,pv=initial,gv=0,gt=0,g0=0,gtau=1;bool target=false;
            for(int i=0;i<evs.Count;i++){
                var e=evs[i];
                if(e.t>t){
                    if(e.kind==1)return pv+(e.v-pv)*(t-pt)/(e.t-pt);
                    if(e.kind==2)return pv*Math.Pow(e.v/pv,(t-pt)/(e.t-pt));
                    break;
                }
                if(e.kind==3){
                    double v0=target?gv+(g0-gv)*Math.Exp(-(e.t-gt)/gtau):pv;
                    target=true;gv=e.v;gt=e.t;g0=v0;gtau=e.tau;pt=e.t;pv=v0;
                }else{target=false;pt=e.t;pv=e.v;}
            }
            return target?gv+(g0-gv)*Math.Exp(-(t-gt)/gtau):pv;
        }
    }

    // ---- BiquadFilterNode (Audio EQ Cookbook as the Web Audio spec states it: Q in dB for low/high pass) ----
    public const int Lowpass=0,Highpass=1,Bandpass=2,Peaking=3;
    public struct Biquad{
        public int type;public double q,gain;
        double b0,b1,b2,a1,a2,x1,x2,y1,y2,f;
        public Biquad(int type,double q,double gain=0){this.type=type;this.q=q;this.gain=gain;b0=b1=b2=a1=a2=x1=x2=y1=y2=0;f=-1;}
        public float Run(float x,double freq,int rate){
            if(freq!=f){f=freq;Coefficients(rate);}
            double y=b0*x+b1*x1+b2*x2-a1*y1-a2*y2;
            x2=x1;x1=x;y2=y1;y1=y;
            return (float)y;
        }
        void Coefficients(int rate){
            double w=2*Math.PI*Math.Min(f,rate*.4999)/rate,c=Math.Cos(w),s=Math.Sin(w),a0;
            if(type==Lowpass||type==Highpass){
                double al=s/(2*Math.Pow(10,q/20));
                if(type==Lowpass){b0=(1-c)/2;b1=1-c;}else{b0=(1+c)/2;b1=-(1+c);}
                b2=b0;a0=1+al;a1=-2*c;a2=1-al;
            }else if(type==Bandpass){
                double al=s/(2*q);b0=al;b1=0;b2=-al;a0=1+al;a1=-2*c;a2=1-al;
            }else{
                double A=Math.Pow(10,gain/40),al=s/(2*q);
                b0=1+al*A;b1=-2*c;b2=1-al*A;a0=1+al/A;a1=-2*c;a2=1-al/A;
            }
            b0/=a0;b1/=a0;b2/=a0;a1/=a0;a2/=a0;
        }
    }

    // OscillatorNode shapes, phase 0..1 (Web Audio starts both rising from zero).
    public const int Sine=0,Triangle=1,Saw=2;
    static double Wave(int type,double ph){
        if(type==Sine)return Math.Sin(2*Math.PI*ph);
        if(type==Saw)return 2*Frac(ph+.5)-1;
        return ph<.25?4*ph:ph<.75?2-4*ph:4*ph-4;
    }
    static double Frac(double x)=>x-Math.Floor(x);

    // ---- the Fortune Circus voices ----
    public void Tone(double freq,double dur,int type,double vol,double when){
        var g=new Param(1).Set(.0001,when).Exp(vol,when+.012).Exp(.0001,when+dur);
        int i0=Index(when),i1=Math.Min(Buf.Length,Index(when+dur+.05));double ph=0,inc=freq/Rate;
        for(int i=Math.Max(0,i0);i<i1;i++){Buf[i]+=(float)(Wave(type,ph)*g.At((double)i/Rate));ph=Frac(ph+inc);}
    }
    // FM bell: a sine carrier, a 2.74x modulator whose depth falls from 1.5x to .04x of the pitch.
    public void Bell(double freq,double dur,double vol,double when){
        var depth=new Param(1).Set(freq*1.5,when).Exp(freq*.04,when+dur*.55);
        var g=new Param(1).Set(.0001,when).Exp(vol,when+.01).Exp(.0001,when+dur);
        int i0=Index(when),i1=Math.Min(Buf.Length,Index(when+dur+.05));double pc=0,pm=0,fm=freq*2.74/Rate;
        for(int i=Math.Max(0,i0);i<i1;i++){
            double t=(double)i/Rate;
            Buf[i]+=(float)(Math.Sin(2*Math.PI*pc)*g.At(t));
            double f=freq+depth.At(t)*Math.Sin(2*Math.PI*pm);
            pc=Frac(pc+f/Rate);pm=Frac(pm+fm);
        }
    }
    // Brown noise through a band-pass, at a random playback rate (.8 to 1.2), decaying from `vol`.
    public void Burst(double freq,double q,double vol,double dur,double when){
        double rate=.8+R()*.4,pos=0;var bp=new Biquad(Bandpass,q);
        var g=new Param(1).Set(vol,when).Exp(.0001,when+dur);
        int i0=Index(when),i1=Math.Min(Buf.Length,Index(when+dur+.05));
        for(int i=Math.Max(0,i0);i<i1&&pos<brown.Length-1;i++){
            int k=(int)pos;float x=(float)(brown[k]+(brown[k+1]-brown[k])*(pos-k));
            Buf[i]+=(float)(bp.Run(x,freq,Rate)*g.At((double)i/Rate));pos+=rate;
        }
    }
    // Sine with its octave at .28, enveloped, through a low-pass that closes from 6x to 1.6x the pitch.
    public void Pluck(double freq,double vol,double dur,double when){
        var g=new Param(1).Set(.0001,when).Exp(vol,when+.012).Exp(.0001,when+dur);
        var cut=new Param(350).Set(freq*6,when).Exp(freq*1.6,when+dur*.7);
        var lp=new Biquad(Lowpass,1);
        int i0=Index(when),i1=Math.Min(Buf.Length,Index(when+dur+.05));double ph=0,inc=freq/Rate;
        for(int i=Math.Max(0,i0);i<i1;i++){
            double t=(double)i/Rate,x=(Math.Sin(2*Math.PI*ph)+.28*Math.Sin(4*Math.PI*ph))*g.At(t);
            Buf[i]+=lp.Run((float)x,cut.At(t),Rate);ph=Frac(ph+inc);
        }
    }
    // A key press (down) or release: plastic snap, resonant knock and, on press, a low thump. `r` is the
    // web's random pitch (.96 to 1.04).
    public void Click(bool down,double r){
        double t=.001,v=(down?1:.55)*.35;
        var bp=new Biquad(Bandpass,.9);var pk=new Biquad(Peaking,3,9);
        var ng=new Param(1).Set(1.1*v,t).Exp(.0001,t+(down?.03:.02));
        double rate=(down?1:1.3)*r,pos=0;
        for(int i=Index(t);i<Math.Min(Buf.Length,Index(t+.06))&&pos<snap.Length-1;i++){
            int k=(int)pos;float x=(float)(snap[k]+(snap[k+1]-snap[k])*(pos-k));
            x=pk.Run(bp.Run(x,down?2600:3800,Rate),down?1500:2200,Rate);
            Buf[i]+=(float)(x*ng.At((double)i/Rate));pos+=rate;
        }
        Sweep(Triangle,(down?420:560)*r,down?120:180,.035,new Param(1).Set(.0001,t).Exp(.5*v,t+.0015).Exp(.0001,t+(down?.07:.045)),t,t+.09);
        if(down)Sweep(Sine,150,55,.06,new Param(1).Set(.0001,t).Exp(.16,t+.003).Exp(.0001,t+.09),t,t+.12);
    }
    void Sweep(int type,double f0,double f1,double over,Param g,double start,double stop){
        var f=new Param(f0).Set(f0,start).Exp(f1,start+over);double ph=0;
        for(int i=Math.Max(0,Index(start));i<Math.Min(Buf.Length,Index(stop));i++){
            double t=(double)i/Rate;Buf[i]+=(float)(Wave(type,ph)*g.At(t));ph=Frac(ph+f.At(t)/Rate);
        }
    }

    // circus-sfx.js hiss(): fc.noise through a filter (frequency ramping to f2 when given), .008 s attack.
    public void Hiss(double freq,double q,double vol,double dur,double when,int type,double f2=0){
        var g=new Param(1).Set(.0001,when).Exp(vol,when+.008).Exp(.0001,when+dur);
        var f=new Param(freq).Set(freq,when);if(f2>0)f.Exp(f2,when+dur);
        var bq=new Biquad(type,q);int i0=Index(when),i1=Math.Min(Buf.Length,Index(when+dur+.05));
        for(int i=Math.Max(0,i0),k=0;i<i1&&k<brown.Length;i++,k++){double t=(double)i/Rate;Buf[i]+=(float)(bq.Run(brown[k],f.At(t),Rate)*g.At(t));}
    }
    // circus-sfx.js sweep(): an oscillator gliding exponentially from f1 to f2 over `dur`.
    public void Glide(int type,double f1,double f2,double dur,double vol,double when){
        Sweep(type,f1,f2,dur,new Param(1).Set(.0001,when).Exp(vol,when+.012).Exp(.0001,when+dur),when,when+dur+.05);
    }
    // sfxVillain (x1.4): the circus "uh-oh" (G -> C#) and a low puff, then each villain's signature: Tony's
    // growl, Tucker's two chirps, Ray's three falling notes.
    public void Villain(int kind){
        const double K=1.4;
        Pluck(392,.1*K,.32,0);Pluck(277.18,.1*K,.5,.16);Hiss(160,.8,.08*K,.25,0,Lowpass);
        if(kind==0)Glide(Saw,110,70,.55,.03*K,.05);
        else if(kind==1){Glide(Sine,1600,2600,.07,.05*K,.36);Glide(Sine,1700,2900,.07,.05*K,.47);}
        else{double[] f={523.25,466.16,392};for(int i=0;i<3;i++)Pluck(f[i],.06*K,.12,.36+i*.09);}
    }

    // sfxClaw (x3.4): one swipe, a band of noise falling from 3200 to 260 Hz and a sine falling from
    // 220 Hz (10 Hz lower each claw) to 50 Hz under the same swell (peak at 55% of the 0.3 s).
    public void Claw(int n){
        const double K=3.4,d=.3;
        var noise=new Param(1).Set(.0001,0).Exp(.55*K,d*.55).Exp(.0001,d);
        var tone=new Param(1).Set(.0001,0).Exp(.4*K,d*.55).Exp(.0001,d);
        var band=new Param(3200).Set(3200,0).Exp(260,d);var pitch=new Param(220-n*10).Set(220-n*10,0).Exp(50,d);
        var bq=new Biquad(Bandpass,1.1);double ph=0;
        for(int i=0,end=Math.Min(Buf.Length,Index(d+.02));i<end&&i<brown.Length;i++){
            double t=(double)i/Rate;
            Buf[i]+=(float)(bq.Run(brown[i],band.At(t),Rate)*noise.At(t)+Math.Sin(2*Math.PI*ph)*tone.At(t));
            ph=Frac(ph+pitch.At(t)/Rate);
        }
    }
    // sfxCoinsLose (x2.2): seven falling bells, each 120 Hz lower (60 Hz lower per n), and a soft hiss.
    public void CoinsLose(int n){
        const double K=2.2;
        for(int i=0;i<7;i++)Bell(1400-i*120-n*60,.16,.04*K,.14+i*.06+R()*.03);
        Hiss(900,.6,.035*K,.35,.2,Lowpass);
    }

    // ---- the big win flight (ui/park/bigwin-flight.js, circus-sfx.js) ----
    // The jump into the plane: two triangle notes and two bells.
    public void Jump(){Tone(330,.12,Triangle,.13,0);Tone(494,.14,Triangle,.11,.07);Bell(1318.5,.26,.07,.13);Bell(1760,.18,.04,.19);}
    // Everything the flight plays from the takeoff (time 0), `climb` and `end` in seconds after it: the
    // takeoff thump and sfxTakeoff (x1.7), the engine (sfxEngine, its pitch following the altitude), the
    // rank ticks (16 steps of the climb), the slam at the top (sfxWin(true), a chord, two low tones) and
    // sfxBank (x1.4) when the scene closes. The engine runs on the master bus with the rest, as on the page.
    // Rendered a slice at a time (a step per half second of engine) so a frame never waits for all of it.
    public IEnumerable<bool> Flight(double climb,double end){
        foreach(var step in Engine(climb,end,.5))yield return step;
        Tone(98,.26,Sine,.3,0);Tone(147,.2,Triangle,.14,.02);Bell(392,.22,.07,.05);
        Hiss(500,.8,.06*1.7,.7,0,Bandpass,2400);
        double[] up={523.25,659.25,783.99,1046.5};
        for(int i=0;i<4;i++)Bell(up[i],.35,.07*1.7,.08+i*.09);
        double[][] ch={new[]{261.63,329.63,392,523.25},new[]{349.23,440,523.25,698.46},new[]{392,493.88,587.33,783.99},new[]{523.25,659.25,783.99,1046.5}};
        double[] bass={130.81,174.61,196,261.63};
        for(int n=0;n<16;n++){
            double w=climb*n/16,f=ch[n/4][n%4];
            Pluck(f,.12,.38,w);Bell(f*2,.1,.01,w+.01);
            if(n%4==0){Tone(bass[n/4],.6,Triangle,.09,w);for(int k=0;k<3;k++)Tone(ch[n/4][k]/2,.75,Sine,.03,w);}
        }
        Win(true,climb);
        for(int i=0;i<4;i++)Bell(up[i],.7,.07,climb+i*.04);
        Tone(130.81,.8,Triangle,.12,climb);Tone(65.41,.8,Sine,.12,climb);
        for(int i=0;i<12;i++)Bell(1300+i*90,.18,.045*1.4,end+i*.07);
        double[] bank={1046.5,1318.5,1568,2093};
        for(int i=0;i<4;i++)Bell(bank[i],.6,.1*1.4,end+.9+i*.06);
        yield return true;
    }
    public static double FlightLength(double climb,double end)=>end+1.75;
    // sfxEngine: looped fc.noise through a band-pass (Q 1.6) chopped by a sine LFO (gain .3 + .35 LFO), a
    // triangle (x.5) and a sine (x.18); the master gain rises to .05 over .6 s. set(p) retargets every
    // frame with a .15 s time constant: LFO 14 + 16p Hz, band 520 + 500p, 140 + 90p and 210 + 135p, p the
    // climb. At `end` it fades out over .5 s and stops 50 ms later.
    IEnumerable<bool> Engine(double climb,double end,double slice){
        var g=new Param(1).Set(.0001,0).Exp(.05,.6);
        double held=Math.Max(g.At(end),.0002);g.Set(held,end).Exp(.0001,end+.5);
        var bp=new Biquad(Bandpass,1.6);
        double lfo=14,band=520,h=140,h2=210,pl=0,ph=0,ph2=0,k=1-Math.Exp(-1.0/(.15*Rate));
        int stop=Math.Min(Buf.Length,Index(end+.55)),each=Math.Max(1,Index(slice));
        for(int i=0;i<stop;i++){
            if(i>0&&i%each==0)yield return false;
            double t=(double)i/Rate,p=Math.Min(1,t/climb);
            lfo+=(14+16*p-lfo)*k;band+=(520+500*p-band)*k;h+=(140+90*p-h)*k;h2+=(210+135*p-h2)*k;
            double chop=.3+.35*Math.Sin(2*Math.PI*pl);
            double x=bp.Run(brown[i%brown.Length],band,Rate)*chop+Wave(Triangle,ph)*.5+Math.Sin(2*Math.PI*ph2)*.18;
            Buf[i]+=(float)(x*g.At(t));
            pl=Frac(pl+lfo/Rate);ph=Frac(ph+h/Rate);ph2=Frac(ph2+h2/Rate);
        }
    }

    // ---- the slot sounds ----
    public static readonly double[] Notes={261.63,293.66,329.63,392,440,523.25,587.33,659.25,784};
    public static double ColumnNote(int col)=>Notes[col*3+2];
    public void Bet(){Pluck(1046.5,.05,.16,0);Burst(2600,6,.016,.02,0);}
    // Third reel anticipation: a quickening run up the scale and a bell.
    public void Antic(double when){
        double[] notes={523.25,587.33,659.25,784,880,1046.5,1174.7,1318.5};
        double d=when,gap=.16;
        for(int i=0;i<notes.Length;i++){Pluck(notes[i],.05+i*.006,.28,d);d+=gap;gap*=.88;}
        Bell(1568,.7,.05,d);
    }
    public const double AnticLength=1.62;
    public void Win(bool big,double at=0){
        if(big){
            Tone(84,.5,Sine,.1,at);
            double[] f={523,659,784,1047,1319,1568,2093};
            for(int i=0;i<f.Length;i++){Bell(f[i],.75,.13,at+i*.085);Burst(5200,3,.012,.09,at+i*.085);}
        }else{
            Pluck(330,.048,.26,at);
            double[] f={659,880,1319};
            for(int i=0;i<f.Length;i++)Bell(f[i],.39,.094,at+i*.085);
        }
    }
    public void Roll(int i){Bell(1046+(i%6)*55,.1,.035,0);}
    // sfxDance: the wheel trio spins (plucked arpeggio, shimmer, landing thump, hi-hat and bass, fanfare).
    public void Dance(){
        double[] up={523,659,784,1047};for(int i=0;i<4;i++)Pluck(up[i],.05,.2,.1+i*.045);
        Burst(2600,2,.02,.18,.12);
        Bell(1568,.3,.05,.5);Bell(2093,.3,.05,.57);
        Burst(260,1.2,.05,.12,.89);Pluck(196,.08,.3,.89);
        for(int i=0;i<16;i++)Burst(i%2==1?7400:5600,4,i%4==0?.016:.008,.035,1.0+i*.066);
        double[] bass={196,0,262,196,0,262,196,294};for(int i=0;i<8;i++)if(bass[i]>0)Pluck(bass[i],.06,.18,1.0+i*.132);
        double[] lead={784,988,1175,988};for(int i=0;i<4;i++)Pluck(lead[i],.045,.16,1.07+i*.264);
        double[] fan={1047,1319,1568,2093};for(int i=0;i<4;i++)Bell(fan[i],.5,.07,2.12+i*.05);
    }
    public const double DanceLength=3.0;
    // A wheel credit or a shield reaching its counter.
    public void Land(){Bell(1760,.4,.07,.04);Pluck(880,.06,.25,0);}
    // celebrateClover: three bells over a shield line.
    // defense.js: the warning thump and the shield's strike.
    public void Warn()=>Pluck(196,.13,.35,0);
    public void Ward()=>Bell(1046.5,.4,.09,0);
    // sfxFeature: the Good Luck round opens (a low sine and five rising bells).
    public void Feature(){Tone(70,.6,Sine,.09,0);double[] f={392,523,659,784,1047};for(int i=0;i<5;i++)Bell(f[i],.55,.11,i*.1);}
    // A Good Luck column at contact (respin onImpact): its pluck, and a bell above it when a cell matched.
    public void Respin(int col,bool good,double at){double note=ColumnNote(col);Pluck(note,good?.09:.05,.45,at);if(good)Bell(note*4,.3,.05,at+.04);}
    // sfxLightning (x1.5, ui/park/circus-sfx.js): six rising bells charging up to the strike at d, a crack of
    // noise and a rising triangle at d, four bright bells on it and three faint sparkles after.
    public void Lightning(double d){
        const double K=1.5;
        double[] up={784,880,988,1175,1319,1568};for(int i=0;i<6;i++)Bell(up[i],.18,(.035+i*.006)*K,d*(.12+i*.14));
        Hiss(5200,3,.09*K,.05,d-.005,Bandpass);Glide(Triangle,2400,4200,.08,.12*K,d);
        double[] hit={1047,1319,1568,2093};for(int i=0;i<4;i++)Bell(hit[i],.9,(.1-i*.012)*K,d+i*.035);
        double[] after={2637,3136,3520};for(int i=0;i<3;i++)Bell(after[i],.35,.03*K,d+.18+i*.08);
    }
    public void Clover(){double[] f={523.25,659.25,783.99};for(int i=0;i<3;i++)Bell(f[i],.5,.07,i*.16);}
    public void Coins(){
        for(int i=0;i<11;i++){double d=.06+i*.055+R()*.04;Bell(1500+R()*1100,.2,.045,d);Burst(4200,4,.012,.05,d);}
    }
    // A reel latching: body, metal contact, a quiet return click and the column's note.
    public void Latch(int col,double at){
        bool last=col==2;double gain=last?1.12:1,note=ColumnNote(col);
        Tone(last?132:171,.115,Triangle,.056*gain,at);
        Burst(2720,2.1,.026*gain,.043,at+.092);
        Burst(1850,1.4,.058*gain,.042,at);
        Burst(360,1.1,.095*gain,.105,at+.006);
        Pluck(note/2,.074*gain,.15,at);
        Pluck(note,.035*gain,.2,at+.012);
    }
    // The tape whirr of one spin (startWhirr, a band-passed air that brightens with the spool, falls at each
    // latch and fades when the last column rests), with its start knock and the ratchet ticks.
    public void Whirr(double[] latches,double stop,List<double> teeth,List<bool> odd){
        const double roll=.085;
        var g=new Param(1).Set(.0001,0).Lin(roll,.12);
        var f=new Param(520).Set(270,0).Exp(810,.29);
        // A Good Luck respin has no latches: the air holds until stopWhirr.
        for(int k=0;latches!=null&&k<3;k++){
            bool last=k==2;double at=latches[k];
            f.Target(last?210:k==0?610:405,at,.044);
            g.Target(last?.0001:roll*(1-(k+1)*.25),at,.036);
        }
        double held=g.At(stop);g.Cancel(stop);g.Set(Math.Max(held,.0002),stop).Exp(.0001,stop+.14);
        var bp=new Biquad(Bandpass,.9);var lp=new Biquad(Lowpass,1);
        for(int i=0;i<Math.Min(Buf.Length,Index(stop+.18));i++){
            double t=(double)i/Rate;
            Buf[i]+=(float)(lp.Run(bp.Run(brown[i%brown.Length],f.At(t),Rate),1600,Rate)*g.At(t));
        }
        Tone(148,.105,Triangle,.044,0);Burst(1240,1.3,.048,.06,0);
        for(int i=0;i<teeth.Count;i++)Burst(odd[i]?1080:860,1.6,.021,.057,teeth[i]);
    }

    // The master bus: DynamicsCompressor (-16 dB, knee 24, ratio 4, 4 ms attack, 180 ms release, Chromium's
    // makeup gain and 6 ms look-ahead), then the .9 effects gain.
    public void Master(double level=.9){
        const double threshold=-16,knee=24,ratio=4;
        double lt=Math.Pow(10,threshold/20),kt=Math.Pow(10,(threshold+knee)/20);
        double k=KneeK(lt,threshold+knee,1/ratio),ykt=Db(KneeCurve(kt,lt,k));
        Func<double,double> sat=x=>x<kt?KneeCurve(x,lt,k):Math.Pow(10,(ykt+(Db(x)-Db(kt))/ratio)/20);
        double makeup=Math.Pow(1/sat(1),.6);
        double att=1-Math.Exp(-1/(.004*Rate)),rel=1-Math.Exp(-1/(.18*Rate)),env=0;
        int ahead=(int)(.006*Rate),n=Buf.Length;
        var gain=new float[n];
        for(int i=0;i<n;i++){
            double x=Math.Abs(Buf[Math.Min(n-1,i+ahead)]);
            env+=(x-env)*(x>env?att:rel);
            gain[i]=(float)(makeup*(env>lt?sat(env)/env:1)*level);
        }
        for(int i=0;i<n;i++)Buf[i]*=gain[i];
    }
    static double Db(double x)=>20*Math.Log10(Math.Max(x,1e-9));
    static double KneeCurve(double x,double lt,double k)=>x<lt?x:lt+(1-Math.Exp(-k*(x-lt)))/k;
    // WebKit kAtSlope: the knee sharpness whose dB slope at the knee end equals 1/ratio.
    static double KneeK(double lt,double kneeDb,double slope){
        double x=Math.Pow(10,kneeDb/20),lo=.1,hi=10000,k=5;
        for(int i=0;i<15;i++){
            double x2=x*1.001,m=(Db(KneeCurve(x2,lt,k))-Db(KneeCurve(x,lt,k)))/(Db(x2)-Db(x));
            if(m<slope)hi=k;else lo=k;
            k=Math.Sqrt(lo*hi);
        }
        return k;
    }

    // ---- circus-music.js: 16 bars in C major at 128 BPM with a light swing, played twice (the second
    // pass adds the chimes), rendered as one 60 s loop. Notes that ring past the end wrap to the start. ----
    public const double Bpm=128,Step=60/Bpm/2,Swing=.07,BarTime=Step*8;
    public const int Bars=32;
    static readonly int[][] Chords={
        new[]{60,64,67},new[]{62,67,71},new[]{60,64,69},new[]{60,65,69},
        new[]{60,64,67},new[]{62,67,71},new[]{60,65,69},new[]{62,65,67},
        new[]{60,65,69},new[]{62,67,71},new[]{64,67,71},new[]{60,64,69},
        new[]{62,65,69},new[]{62,67,71},new[]{60,64,67},new[]{62,65,67}};
    static readonly int[][] Bass={
        new[]{48,55,52},new[]{43,50,47},new[]{45,52,48},new[]{41,48,45},
        new[]{48,55,52},new[]{43,50,47},new[]{41,48,43},new[]{43,50,55},
        new[]{41,48,45},new[]{43,50,47},new[]{40,47,43},new[]{45,52,48},
        new[]{50,45,48},new[]{43,50,47},new[]{48,55,52},new[]{43,50,55}};
    // Melody: [step 0..7, MIDI note, length in steps x2].
    static readonly int[][] Melody={
        new[]{0,72,2,1,76,2,2,79,3,4,81,2,5,79,2,6,76,3},
        new[]{0,74,2,1,79,2,2,83,3,4,79,3,6,74,3},
        new[]{0,76,2,1,79,2,2,81,3,4,84,2,5,81,2,6,79,3},
        new[]{0,77,3,2,76,2,3,74,2,4,72,4,6,74,3},
        new[]{0,76,2,1,79,2,2,84,3,4,83,2,5,81,2,6,79,3},
        new[]{0,74,2,1,77,2,2,79,3,4,83,3,6,79,3},
        new[]{0,77,2,1,81,2,2,84,3,4,81,2,5,79,2,6,77,3},
        new[]{0,79,4,3,76,2,4,74,4,6,79,3},
        new[]{0,81,2,1,84,2,2,86,3,4,84,2,5,81,2,6,77,3},
        new[]{0,79,2,1,83,2,2,86,3,4,83,3,6,79,3},
        new[]{0,79,2,1,83,2,2,88,3,4,86,2,5,83,2,6,79,3},
        new[]{0,81,3,2,79,2,3,76,2,4,72,4,6,76,3},
        new[]{0,74,2,1,77,2,2,81,3,4,79,2,5,77,2,6,74,3},
        new[]{0,79,2,1,83,2,2,86,3,4,88,3,6,86,3},
        new[]{0,84,4,2,79,2,3,81,2,4,84,4,6,79,3},
        new[]{0,83,3,2,79,2,3,74,2,4,79,3,6,79,2}};
    static double Hz(int m)=>440*Math.Pow(2,(m-69)/12.0);
    static double StepAt(double t,int s)=>t+s*Step+(s%2==1?Step*Swing:0);
    float[] hat;
    Biquad bus;

    public void BeginMusic(){Begin(Bars*BarTime);bus=new Biquad(Lowpass,.4);}
    // Mixes one bar (0..31) into the loop.
    public void MusicBar(int bar){
        double t=bar*BarTime;int i=bar%16;bool bright=bar/16==1;
        Kick(StepAt(t,0),.34);Kick(StepAt(t,4),.30);
        if(i%2==1)Kick(StepAt(t,7),.16);
        Rim(StepAt(t,2),.14);Rim(StepAt(t,6),.14);
        if(i%8==7){Rim(StepAt(t,5),.1);Rim(StepAt(t,7),.15);}
        for(int s=0;s<8;s++)Hat(StepAt(t,s),s%2==0?.045:.075);
        var b=Bass[i];
        BassNote(b[0],StepAt(t,0),.38,.24);BassNote(b[1],StepAt(t,4),.34,.22);BassNote(b[2],StepAt(t,7),.24,.15);
        Strum(Chords[i],StepAt(t,2),.095);Strum(Chords[i],StepAt(t,6),.095);
        var mel=Melody[i];
        for(int n=0;n<mel.Length;n+=3){
            int s=mel[n],m=mel[n+1];double at=StepAt(t,s),len=mel[n+2]*.5*Step;
            Marimba(m-12,at,.29,len);
            if((bright||i>=8)&&s==0)Voice(Sine,Hz(m),at,.042,.006,Math.Min(.5,len*1.2),at+Math.Min(.55,len*1.3));
        }
    }
    // The music bus low-pass (3200 Hz), run over the whole loop after the bars; primed with its tail.
    public void MusicBus(){
        int n=Buf.Length,warm=Math.Min(n,Rate/2);
        for(int i=n-warm;i<n;i++)bus.Run(Buf[i],3200,Rate);
        for(int i=0;i<n;i++)Buf[i]=bus.Run(Buf[i],3200,Rate);
    }
    // env(): from silence up to `peak` in `att`, back down in `dec`; added with wrap-around.
    void Voice(int type,double freq,double t,double peak,double att,double dec,double stop,double octave=0){
        var g=new Param(1).Set(.0001,t).Exp(peak,t+att).Exp(.0001,t+att+dec);
        int n=Buf.Length,i0=Index(t),i1=Index(stop);double ph=0,inc=freq/Rate;
        for(int i=i0;i<i1;i++){
            double x=Wave(type,ph);if(octave>0)x+=octave*Math.Sin(4*Math.PI*ph);
            Buf[i%n]+=(float)(x*g.At((double)i/Rate));ph=Frac(ph+inc);
        }
    }
    void Marimba(int m,double t,double v,double len){
        double f=Hz(m),d1=Math.Min(.42,len*1.1),d2=Math.Min(.14,len*.45);
        Voice(Triangle,f,t,v,.009,d1,t+d1+.04);
        Voice(Sine,f*2,t,v*.13,.009,d2,t+d2+.04);
    }
    void Strum(int[] notes,double t,double v){
        for(int k=0;k<notes.Length;k++){double at=t+k*.011;Voice(Triangle,Hz(notes[k]),at,v,.005,.15,at+.19);}
    }
    void BassNote(int m,double t,double v,double d){Voice(Triangle,Hz(m),t,v,.006,d,t+d+.04,.25);}
    void Kick(double t,double v){Drum(Sine,125,48,.085,t,v,.003,.11,t+.14);}
    void Rim(double t,double v){Drum(Triangle,840,520,.025,t,v,.002,.04,t+.06);}
    void Drum(int type,double f0,double f1,double over,double t,double v,double att,double dec,double stop){
        var f=new Param(f0).Set(f0,t).Exp(f1,t+over);
        var g=new Param(1).Set(.0001,t).Exp(v,t+att).Exp(.0001,t+att+dec);
        int n=Buf.Length;double ph=0;
        for(int i=Index(t);i<Index(stop);i++){double s=(double)i/Rate;Buf[i%n]+=(float)(Wave(type,ph)*g.At(s));ph=Frac(ph+f.At(s)/Rate);}
    }
    // Every hat is the same 60 ms of high-passed noise: rendered once at full level, then scaled.
    void Hat(double t,double v){
        if(hat==null){
            hat=new float[(int)(.06*Rate)];var hp=new Biquad(Highpass,1);
            var g=new Param(1).Set(.0001,0).Exp(1,.003).Exp(.0001,.041);
            for(int i=0;i<hat.Length;i++)hat[i]=(float)(hp.Run(hiss[i%hiss.Length],7200,Rate)*g.At((double)i/Rate));
        }
        int n=Buf.Length,i0=Index(t);
        for(int i=0;i<hat.Length;i++)Buf[(i0+i)%n]+=(float)(hat[i]*v);
    }
}
