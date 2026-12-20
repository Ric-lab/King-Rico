using System.Collections;
using UnityEngine;

// The slot's sound: the Fortune Circus effects and music, synthesized by RicoSynth into AudioClips.
// The fixed effects (keys, bet, prizes, coins, count) render once, one per frame, right after start.
// A spin plays one track built from the reel plan (whirr, ratchet, latches, tease, anticipation), so every
// event lands on its exact sample. The plan depends only on turbo and the third reel's suspense, so the six
// tracks render ahead (two takes of each plain spin, whose noise bursts differ) and a spin starts a clip. The music loop renders a few bars per frame and fades in
// when done; it dips while the reels roll (circus-music.js setRolling).
[DisallowMultipleComponent]
public sealed class RicoSound : MonoBehaviour {
    public const int Rate=32000,MusicRate=22050;
    // circus-music.js: level 50% (.12 of the bus), x.52 while rolling; setTargetAtTime with ramp/3:
    // .6 s to start, .14 s into a spin, .65 s back.
    const float RollingDip=.52f,DuckLevel=.28f;
    // Menu levels OFF / 50% / 100%: music bus 0, .12, .24 (circus-music.js LEVELS); effects master
    // .9 x (0, .35, 1) (setSfx); vibration pulses scaled like vib() (50% halves them, minimum 15 ms).
    static readonly float[] MusicLevels={0,.12f,.24f},EffectGains={0,.35f,1};
    int musicLevel=1,effectLevel=2,vibrationLevel=2;
    // The web's random key pitch (.96 to 1.04), in four steps.
    static readonly double[] Pitches={.96,.9867,1.0133,1.04};

    RicoSynth synth;
    RicoSynth Synth=>synth??=new RicoSynth(Rate,20261219);
    AudioSource effects,spin,music,ui;
    readonly AudioClip[] down=new AudioClip[4],up=new AudioClip[4],coins=new AudioClip[3],rolls=new AudioClip[6];
    readonly AudioClip[][] tracks={new AudioClip[2],new AudioClip[1],new AudioClip[1],new AudioClip[2],new AudioClip[1],new AudioClip[1]};
    AudioClip bet,winSmall,winBig,loop,dance,land,clover,warn,ward;
    readonly AudioClip[] villains=new AudioClip[3],claws=new AudioClip[6];
    AudioClip coinsLose,feature,lightning,jump,flight;
    float[] flightBuf;IEnumerator flightJob;
    // The Good Luck respins of the round in play, rendered one per frame while the round opens.
    readonly System.Collections.Generic.List<AudioClip> luck=new System.Collections.Generic.List<AudioClip>();
    readonly System.Collections.Generic.List<(RicoTape tape,int good)> luckPlans=new System.Collections.Generic.List<(RicoTape,int)>();
    // The nine wooden contacts of assets/sfx/dice-wood.wav (Tools/bake_dice.py), played at their own pitch.
    [SerializeField] AudioClip[] wood=new AudioClip[9];
    readonly AudioSource[] knocks=new AudioSource[4];int knock,lastWood=-1;
    float musicVolume,musicTau=.2f;bool rolling,ducked;

    public bool EffectsReady=>coins[2]!=null;
    public bool MusicReady=>loop!=null;

    void Awake(){
        effects=Source(false);spin=Source(false);music=Source(true);
        // Menu taps sound while the game (and every other source) is paused.
        ui=Source(false);ui.ignoreListenerPause=true;
        Levels(musicLevel,effectLevel,vibrationLevel);
        for(int i=0;i<knocks.Length;i++)knocks[i]=Source(false);
        StartCoroutine(Prepare());
    }
    AudioSource Source(bool loops){
        var s=gameObject.AddComponent<AudioSource>();
        s.playOnAwake=false;s.loop=loops;s.spatialBlend=0;s.volume=loops?0:1;
        return s;
    }

    IEnumerator Prepare(){
        yield return null;
        for(int i=0;i<4;i++){int k=i;down[i]=Effect("Press",.2,s=>s.Click(true,Pitches[k]));up[i]=Effect("Release",.2,s=>s.Click(false,Pitches[k]));}
        yield return null;
        // Plain spins first (normal, then turbo), then the suspense ones.
        foreach(var (fast,suspense) in new[]{(false,RicoTape.Quick),(true,RicoTape.Quick),(false,RicoTape.Soft),(false,RicoTape.Big),(true,RicoTape.Soft),(true,RicoTape.Big)}){
            var takes=tracks[Key(fast,suspense)];
            for(int i=0;i<takes.Length;i++){if(!takes[i])takes[i]=Render(fast,suspense);yield return null;}
        }
        bet=Effect("Bet",.3,s=>s.Bet());
        winSmall=Effect("Win",.7,s=>s.Win(false));
        yield return null;
        winBig=Effect("Big Win",1.4,s=>s.Win(true));
        for(int i=0;i<6;i++){int k=i;rolls[i]=Effect("Count",.25,s=>s.Roll(k));}
        yield return null;
        for(int i=0;i<3;i++){coins[i]=Effect("Coins",1.1,s=>s.Coins());yield return null;}
        dance=Effect("Wheel Trio",RicoSynth.DanceLength,s=>s.Dance());
        yield return null;
        land=Effect("Counter",.5,s=>s.Land());clover=Effect("Shield Line",.9,s=>s.Clover());
        warn=Effect("Warning",.45,s=>s.Warn());ward=Effect("Shield Strike",.5,s=>s.Ward());
        yield return null;
        for(int i=0;i<3;i++){int k=i;villains[i]=Effect("Villain",.75,s=>s.Villain(k));}
        yield return null;
        for(int i=0;i<claws.Length;i++){int k=i;claws[i]=Effect("Claw",.35,s=>s.Claw(k));}
        coinsLose=Effect("Coins Lose",.65,s=>s.CoinsLose(2));
        feature=Effect("Good Luck",1,s=>s.Feature());
        lightning=Effect("Lightning",1.8,s=>s.Lightning(.64));
        jump=Effect("Jump",.5,s=>s.Jump());
        yield return null;
        // The 60 s music loop, two bars a frame.
        var m=new RicoSynth(MusicRate,20261218);m.BeginMusic();
        for(int b=0;b<RicoSynth.Bars;b++){m.MusicBar(b);if(b%2==1)yield return null;}
        m.MusicBus();
        yield return null;
        loop=Clip("Circus Music",m.Buf,MusicRate);
        music.clip=loop;music.volume=musicVolume=0;musicTau=.2f;music.Play();
    }
    AudioClip Effect(string name,double seconds,System.Action<RicoSynth> voice){
        var s=Synth;s.Begin(seconds);voice(s);s.Master();
        return Clip(name,s.Buf,Rate);
    }
    static AudioClip Clip(string name,float[] data,int rate){
        var clip=AudioClip.Create(name,data.Length,1,rate,false);
        clip.SetData(data,0);
        return clip;
    }

    void One(AudioClip clip){if(clip&&effects)effects.PlayOneShot(clip);}
    // Its own draw, so the sound never moves the scene's random stream (sky visitors, coin spray).
    readonly System.Random variety=new System.Random(20261219);
    int Pick(int n)=>variety.Next(n);
    // click(): every key press and release; a touch that stops auto plays the press only.
    public void Click(bool press){One(press?down[Pick(4)]:up[Pick(4)]);}
    public void Bet()=>One(bet);
    // sfxWin, sfxCoins and the prize pulse: jackpot (full grid), winBig, winMid (four bets) or win.
    public void Win(bool big,int[] pulse){One(big?winBig:winSmall);if(big)One(coins[Pick(3)]);Hap(pulse);}
    public void Count(int step)=>One(rolls[step%6]);
    // sfxDance: the wheel trio, with the peachLand pulse now and danceLand 890 ms later.
    public void Dance(){One(dance);Hap(PeachLand);danceAt=Time.unscaledTime+.89f;}
    // A wheel or shield reaching its counter (_peachLand, tickets:arrived): basketIn.
    public void Land(){One(land);Hap(BasketIn);}
    public void Clover()=>One(clover);
    public void Warn()=>One(warn);
    public void Ward()=>One(ward);
    // 0 Tony, 1 Tucker, 2 Ray.
    public void Villain(int kind){if(!effects)return;if(!villains[kind])villains[kind]=Effect("Villain",.75,s=>s.Villain(kind));One(villains[kind]);}
    // Tony's claw n (sfxClaw, a lower thump each time) with its 70 ms buzz, and the coins leaving on
    // CONTINUAR (sfxCoinsLose(2)).
    public void Claw(int n){
        n=Mathf.Clamp(n,0,claws.Length-1);
        if(effects&&!claws[n])claws[n]=Effect("Claw",.35,s=>s.Claw(n));
        One(claws[n]);Buzz(70);
    }
    public void CoinsLose(){if(effects&&!coinsLose)coinsLose=Effect("Coins Lose",.65,s=>s.CoinsLose(2));One(coinsLose);}
    // sfxDiceThrow and sfxDiceHit: a cut of the wooden bank at a rate and level (the .9 effects gain).
    void Wood(int index,float level,float rate){
        if(!effects||index<0||index>=wood.Length||!wood[index])return;
        var s=knocks[knock=(knock+1)%knocks.Length];s.pitch=rate;s.volume=level*.9f*EffectGains[effectLevel];s.clip=wood[index];s.Play();
    }
    public void DiceThrow()=>Wood(8,.13f,1);
    // Felt knocks are cuts 0-3, rail knocks 4-7, never the same twice in a row; louder with the speed.
    public void DiceHit(float speed,bool wall){
        int first=wall?4:0,index=first+Pick(4);
        if(index==lastWood)index=first+(index-first+1)%4;
        lastWood=index;
        Wood(index,(wall?.53f:.42f)*Mathf.Pow(Mathf.Min(1,speed/8),.72f),.93f+(float)variety.NextDouble()*.11f);
    }
    // musicDuck: the music falls to .28 while the die is on the table (.22 s ramp in, .8 s out).
    public void Duck(bool on){if(on==ducked)return;ducked=on;musicTau=(on?.22f:.8f)/3;}
    // Menu levels (0 OFF, 1 50%, 2 100%).
    public void Levels(int musicLvl,int effectsLvl,int vibrationLvl){
        if(musicLvl!=musicLevel)musicTau=.25f/3;
        musicLevel=musicLvl;effectLevel=effectsLvl;vibrationLevel=vibrationLvl;
        float gain=EffectGains[effectLevel];
        if(effects){effects.volume=gain;spin.volume=gain;ui.volume=gain;}
        if(effectLevel==0&&spin)spin.Stop();
    }
    public int MusicLevel=>musicLevel;
    public int EffectLevel=>effectLevel;
    public int VibrationLevel=>vibrationLevel;
    // sfxClick() of a menu key: the bet pluck and the tap pulse (the gear presses), heard while the game is paused.
    public void Tap(int[] pulse=null){if(ui&&bet)ui.PlayOneShot(bet);Hap(pulse??Touch);}

    // ---- haptics: the web HAPTIC table (Fortune Circus hap()); a pulse length stands for intensity ----
    public static readonly int[] Touch={22},SpinPress={40},SpinRelease={16},Press={35},Preview={35},
        Win1={45},PeachLand={28},DanceLand={32},BasketIn={38},Lock={25};
    public static readonly int[] ReelStop={34,18,16},LastStop={48,22,28},Tease={25,70,25,70,35},WinMid={45,60,45},
        WinBig={70,70,70,70,130},Jackpot={90,50,90,50,90,50,220},Feature={70,70,70,70,130},Impact={55,40,35},Error={40,80,40};
    float hapAt=-10,danceAt=-1;
    // hap(name): single pulses closer than 35 ms to the last one are dropped; the touch pulses also
    // tick on iPhone (the switch toggle), where navigator.vibrate is absent.
    public void Hap(int[] pulse){
        if(vibrationLevel==0)return;
        bool single=pulse.Length==1;
        float now=Time.unscaledTime;
        if(single&&now-hapAt<.035f)return;
        hapAt=now;
        Vibrate(pulse,pulse==Touch||pulse==Press||pulse==SpinPress||pulse==SpinRelease||pulse==Preview);
    }
    // navigator.vibrate pattern (ms), scaled by the vibration level as vib() does (fc.buzz: no throttle).
    public void Buzz(params int[] pattern)=>Vibrate(pattern,false);
    void Vibrate(int[] pattern,bool touch){
        if(vibrationLevel==0||pattern.Length==0)return;
        float k=vibrationLevel==1?.5f:1;
        var ms=new string[pattern.Length];
        for(int i=0;i<pattern.Length;i++)ms[i]=(i%2==0?Mathf.Max(15,Mathf.RoundToInt(pattern[i]*k)):Mathf.RoundToInt(pattern[i]*(k<1?1.4f:1))).ToString();
        LastBuzz=string.Join(",",ms);
#if UNITY_WEBGL && !UNITY_EDITOR
        RicoVibrate(LastBuzz,touch?1:0);
#endif
    }
    public string LastBuzz{get;private set;}
#if UNITY_WEBGL && !UNITY_EDITOR
    [System.Runtime.InteropServices.DllImport("__Internal")]
    static extern void RicoVibrate(string pattern,int touch);
#endif

    static int Key(bool fast,int suspense)=>(fast?3:0)+suspense;
    AudioClip Render(bool fast,int suspense){
        var tape=new RicoTape();tape.Plan(fast,suspense);
        return Clip("Spin",Track(tape,suspense!=RicoTape.Quick),Rate);
    }
    // The whole spin, from the press to the last latch, as one track (rendered now if not ready yet).
    public void Spin(RicoTape tape){
        if(!effects)return;
        var takes=tracks[Key(tape.Fast,tape.Suspense)];
        int take=Pick(takes.Length);
        if(!takes[take])takes[take]=Render(tape.Fast,tape.Suspense);
        spin.Stop();spin.clip=takes[take];spin.Play();
    }
    // startWhirr at 0, a latch at each impact (reelLatch), the tape ratchet, stopWhirr when the last column
    // rests; the third column's tease (a low pluck, or the anticipation run in auto) and the anticipation
    // run 40 ms after the second column rests.
    public float[] Track(RicoTape tape,bool anticipate){
        var s=Synth;
        double stop=tape.LandAt(2)/1000.0,anticAt=tape.LandAt(1)/1000.0+.04,tease=tape.TeaseAt/1000.0;
        bool big=tape.Suspense==RicoTape.Big;
        double end=stop+.25;
        if(tease>=0)end=System.Math.Max(end,tease+(big?RicoSynth.AnticLength:.35));
        if(anticipate)end=System.Math.Max(end,anticAt+RicoSynth.AnticLength);
        s.Begin(end);
        var latches=new double[3];
        for(int c=0;c<3;c++)latches[c]=tape.ImpactAt(c)/1000.0;
        var teeth=new System.Collections.Generic.List<double>();
        foreach(var t in tape.Teeth)teeth.Add(t/1000.0);
        s.Whirr(latches,stop,teeth,tape.Odd);
        for(int c=0;c<3;c++)s.Latch(c,latches[c]);
        if(tease>=0){if(big)s.Antic(tease);else s.Pluck(RicoSynth.ColumnNote(2)*.75,.03,.3,tease);}
        if(anticipate)s.Antic(anticAt);
        s.Master();
        return s.Buf;
    }

    // sfxWin alone (the Good Luck opening and its banner), without the coins of a paid prize.
    public void Jingle(bool big)=>One(big?winBig:winSmall);
    public void FeatureSound()=>One(feature);
    // sfxLightning(.64): the bolt's crackle, timed to strike SPIN 640 ms after the charge.
    public void Lightning()=>One(lightning);
    // The big win flight: the jump into the plane, and the track from the takeoff (RicoSynth.Flight) on its
    // own synth, rendered a slice per frame from the payout; the takeoff waits for nothing (a late track is
    // finished on the spot).
    public void Jump()=>One(jump);
    public void PrepareFlight(float climb,float end){
        flight=null;var s=new RicoSynth(Rate,20261220);
        s.Begin(RicoSynth.FlightLength(climb,end));flightBuf=s.Buf;
        flightJob=FlightJob(s,climb,end);
        if(isActiveAndEnabled)StartCoroutine(flightJob);
    }
    IEnumerator FlightJob(RicoSynth s,float climb,float end){
        foreach(var _ in s.Flight(climb,end))yield return null;
        s.Master();flight=Clip("Flight",s.Buf,Rate);flightJob=null;
    }
    public void Takeoff(){
        if(flight==null&&flightJob!=null){StopCoroutine(flightJob);while(flightJob!=null&&flightJob.MoveNext()){}}
        One(flight);
    }
    // The flight track as rendered (the probe checks it).
    public float[] FlightTrack=>flightBuf;
    // The respins of a Good Luck round: each plan with the columns that lock a cell (bit per column).
    public void PrepareLuck(System.Collections.Generic.List<(RicoTape tape,int good)> plans){
        luckPlans.Clear();luckPlans.AddRange(plans);luck.Clear();
        foreach(var _ in plans)luck.Add(null);
        if(isActiveAndEnabled)StartCoroutine(RenderLuck());
    }
    IEnumerator RenderLuck(){
        for(int i=0;i<luck.Count;i++){if(!luck[i])luck[i]=LuckClip(i);yield return null;}
    }
    AudioClip LuckClip(int i)=>Clip("Respin",LuckTrack(luckPlans[i].tape,luckPlans[i].good),Rate);
    public void Luck(int round){
        if(!effects||round>=luck.Count)return;
        if(!luck[round])luck[round]=LuckClip(round);
        spin.Stop();spin.clip=luck[round];spin.Play();
    }
    // respin: startWhirr at 0, the ratchet, each moving column's pluck (and bell when it locks) at contact,
    // stopWhirr 260 ms after the last column rests.
    public float[] LuckTrack(RicoTape tape,int good){
        var s=Synth;
        double stop=(tape.End+260)/1000.0;
        s.Begin(stop+.25);
        var teeth=new System.Collections.Generic.List<double>();
        foreach(var t in tape.Teeth)teeth.Add(t/1000.0);
        s.Whirr(null,stop,teeth,tape.Odd);
        for(int c=0;c<3;c++)if(tape.Moves(c))s.Respin(c,(good&1<<c)!=0,tape.ImpactAt(c)/1000.0);
        s.Master();
        return s.Buf;
    }

    // True from the spin until the last column rests.
    public void Rolling(bool on){
        if(on==rolling)return;
        rolling=on;musicTau=(on?.14f:.65f)/3;
    }
    void Update(){
        if(danceAt>0&&Time.unscaledTime>=danceAt){danceAt=-1;Hap(DanceLand);}
        if(!loop)return;
        float target=MusicLevels[musicLevel]*(ducked?DuckLevel:rolling?RollingDip:1);
        musicVolume+=(target-musicVolume)*(1-Mathf.Exp(-Time.unscaledDeltaTime/musicTau));
        music.volume=musicVolume;
    }
}
