using UnityEngine;

// King Rico V2 in Unity, laid out exactly as the web preview V-23 at 390 x 844 design pixels.
// This component sits on the root of the Slot prefab (the 390 x 844 stage inside the canvas).
// It owns the round (bet, balance, spin, payout) and the keys, and animates the parts each frame
// in the web stacking order: sky, HUD top, reels, keys, prize effects.
[RequireComponent(typeof(RicoSound))]
public sealed class RicoGame : MonoBehaviour {
    [SerializeField] RicoSky sky;
    [SerializeField] RicoHud hud;
    [SerializeField] RicoReels reels;
    [SerializeField] RicoWinFx winFx;

    [SerializeField] RicoKing king;
    [SerializeField] RicoSpecials specials;
    [SerializeField] RicoDice dice;
    [SerializeField] RicoMenu menu;
    [SerializeField] RicoPulse pulse;
    [SerializeField] RicoVillain villainFx;
    [SerializeField] RicoReward reward;
    [SerializeField] RicoClover clover;
    [SerializeField] RicoLuck luck;
    [SerializeField] RicoStorm storm;
    [SerializeField] RicoFlight flight;

    // Round state read by the parts.
    internal readonly int[] board={10,2,0,6,8,5,11,12,14};
    internal readonly int[] next=new int[9];
    internal int stake=3,coins=505000,win,lines,shields,wheels,meter;
    internal bool free,turbo,fast,auto,teased;
    internal float started=-10,finished=-10;
    // Spin feel: third reel anticipation (villain = red crosses), stopped columns, reel camera zoom.
    internal bool antic,villain;
    internal int lands,zoom;
    bool anticipate,bigWin;
    // The Circus v9 economy in C# (RicoEconomy): it settles every round before the reels move.
    RicoEconomy economy;
    RicoEconomy.Receipt receipt;
    static int? economySeed;
    // The player's balance and park, kept on this device (PlayerPrefs, IndexedDB in the browser) after
    // every round and recharge; the probe's seeded economy never touches it.
    public const string SaveKey="rico.player";
    public static void SeedEconomy(int seed)=>economySeed=seed;
    int impacts,shown;
    float queuedAt=-10,holdAt=-10,autoAt=-10;
    bool queued,holdFired,stopKey,pulsed;
    float last=-1;
    int counted;
    RicoSound sound;
    // Looks only (camera zoom): never the draw of the round.
    static System.Random looks=new System.Random();
    public static void SeedLooks(int seed)=>looks=new System.Random(seed);
    // Looks-only randomness (Math.random in the web): clouds, sparks, the first bolt sprite.
    internal double Looks()=>looks.NextDouble();

    // Fortune Circus timings: the queued press (280 ms), the hold for auto (650 ms), the prize
    // presentation (250 + 1620 ms) and the pause before the next auto spin (600 ms, 480 ms after a loss).
    const float QueueTime=.28f,HoldTime=.65f,PrizeTime=1.87f,AutoGap=.6f,LossGap=.48f;
    public const float PrizeSeconds=PrizeTime;

    public bool Rolling{get;private set;}
    internal int HudHeld=>hud.Held;
    public bool Wired=>sky&&hud&&reels&&winFx&&king&&specials&&dice&&menu&&pulse&&villainFx&&reward&&clover&&luck&&storm&&flight;
    internal RicoSound Sound=>sound;
    internal RicoReels Reels=>reels;
    public RicoSpecials Specials=>specials;
    // Reel cells the specials draw over (a mask of the 9 cells).
    internal int hidden;
    public bool Queued=>queued;
    public bool Antic=>antic;
    public bool Villain=>villain;
    public bool Auto=>auto;
    public int KingMood=>king.Mood;
    // Seconds of the game clock when the last reel rests and when the round pays.
    public float LandTime(int col)=>started+reels.LandAt(col)/1000;
    public float PayTime=>LandTime(2)+.065f;
    public float ImpactTime(int col)=>started+reels.ImpactAt(col)/1000;
    // The sound track of the current spin, rendered again (the probe checks it).
    public float[] SpinTrack()=>sound.Track(reels.Tape,anticipate);
    bool Celebrating(float now)=>Flying||!Rolling&&(win>0&&now-finished<PrizeTime||specials.Busy(now)||defending||villainOn)||villainFx.Busy(now)||reward.Busy||clover.Flying||luck.Active;
    // A shield is stopping the attack: the payout waits (defense.js).
    internal bool defending;
    // Tony, Tucker or Ray took the line: the red line, then the die (tony.js / tucker.js / ray.js).
    internal bool villainOn;float villainAt;
    public RicoDice Dice=>dice;
    public RicoMenu Menu=>menu;
    public RicoPulse Pulse=>pulse;
    public RicoVillain VillainFx=>villainFx;
    public RicoReward Reward=>reward;
    public RicoClover Clover=>clover;
    public RicoLuck Luck=>luck;
    public RicoStorm Storm=>storm;
    public RicoFlight Flight=>flight;
    internal RicoKing King=>king;
    // The flight's sound track as rendered (the probe checks its level).
    public float[] FlightTrack=>sound.FlightTrack;
    // The big win flight (bigwin-flight.js): a prize of twenty bets or more leaves in the plane instead of
    // the prize modal, 570 ms after the payout (after the wheel dance and the shield line when they play,
    // 950 ms into a Good Luck payout). The prize's pop and spray wait for it to land, then show the whole
    // amount (the balloon after dismissWin); auto and the Good Luck fill go on from there.
    float flightAt=-10,landedAt=-10;long flightPrize,flightBet;
    internal bool Flown{get;private set;}
    internal float LandedAt=>landedAt;
    public bool Flying=>flightAt>0||flight.Active;
    void PlanFlight(float now,float delay,long amount,long bet){
        Flown=true;landedAt=-10;flightAt=now+delay;flightPrize=amount;flightBet=bet;autoAt=-10;
        sound.PrepareFlight(RicoFlight.ClimbFor(amount,bet)/1000,(RicoFlight.LengthFor(amount,bet)-2600)/1000);
    }
    public bool Free=>free;
    // The clover free spin waits for its shield to reach SPIN; the cell it flies from.
    bool cloverOk;int cloverCell=-1;float cloverUp=-1;
    // Centre of the wallet plate, where the reward coins land.
    internal Vector2 WalletCenter=>hud.WalletCenter;
    internal float WalletGlow(float now)=>reward.Glow(now);
    // Tony's strikes paint the wallet red until the result opens.
    public bool WalletHit(float now)=>villainFx.WalletHit(now);
    public string LastBuzz=>sound.LastBuzz;
    public bool Turbo=>turbo;
    public bool VillainScene=>villainOn;
    public int Lines=>lines;
    public int Credits=>coins;
    public int Cell(int i)=>board[i];
    public string Cameo=>sky.Cameo;
    public float CameoAge=>sky.CameoAge;

    public RicoEconomy Economy=>economy;
    [System.Runtime.InteropServices.DllImport("__Internal")]
    static extern void RicoReady();

    void Start(){Setup();}
    public void Setup(){
        sound=GetComponent<RicoSound>();
        var random=new System.Random(economySeed??System.Guid.NewGuid().GetHashCode());
        economy=new RicoEconomy(coins,random.NextDouble);
        if(economySeed==null&&economy.Restore(PlayerPrefs.GetString(SaveKey,""))){
            coins=(int)economy.Balance;shields=economy.Shields;wheels=economy.Peaches;meter=economy.Spins;free=economy.CloverFreeBet>0;
            if(free)stake=System.Array.IndexOf(RicoRules.Stakes,(int)economy.CloverFreeBet);
        }
        sky.Bind(this);hud.Bind(this);reels.Bind(this);winFx.Bind(this);king.Bind(this);specials.Bind(this);dice.Bind(this);menu.Bind(this);pulse.Bind(this);villainFx.Bind(this);reward.Bind(this);clover.Bind(this);luck.Bind(this);storm.Bind(this);flight.Bind(this);specials.Clear();
        reels.Plan(false,RicoReels.Quick);
    }

    void Save(){if(economySeed!=null)return;PlayerPrefs.SetString(SaveKey,economy.Save());PlayerPrefs.Save();}
    // The test ad ran its 30 seconds: the 1.000 coins are saved before the receipt shows them.
    internal void RewardPaid(){economy.Recharge();Save();}

    // ---- keys (RicoKey forwards the touches): 0 menu gear, 1 SPIN, 2 minus, 3 plus, 4 the +1.000 ----
    // SPIN spins on release (the web onClick), 280 ms after it; held 650 ms it starts auto; a touch
    // during auto stops it. Nothing starts while the reels run or a prize is shown.
    public void KeyDown(int key,float now){
        if(flight.Active)return;
        // The gear opens the Menu at any time; the game waits paused behind it (toggleMenu).
        if(key==RicoKey.Menu){menu.Show();return;}
        // The +1.000 waits for the round and its prize, and stops auto (KingRicoCircusRecharge).
        if(key==RicoKey.Reward){
            if(Rolling||queued||Celebrating(now))return;
            sound.Tap();auto=false;autoAt=-10;
            reward.Begin(now);
            return;
        }
        if(key==RicoKey.Spin){
            // The Good Luck round plays itself: SPIN neither spins nor stops auto (featLock).
            if(luck.Active)return;
            if(auto){StopAuto();stopKey=true;return;}
            if(Rolling||queued||Celebrating(now))return;
            hud.Press(1,now);holdAt=now;holdFired=false;sound.Click(true);sound.Hap(RicoSound.SpinPress);
            return;
        }
        if(Rolling||queued||villainOn||villainFx.Busy(now)||reward.Busy||luck.Active||now-finished<.32f)return;
        if(free||auto)return;
        hud.Press(key,now);
        stake=Mathf.Clamp(stake+(key==RicoKey.Minus?-1:1),0,RicoRules.Stakes.Length-1);
        sound.Bet();sound.Hap(RicoSound.Press);
    }
    public void KeyUp(float now){
        bool spin=hud.Held==1;
        hud.Release(now);
        if(spin){sound.Click(false);sound.Hap(RicoSound.SpinRelease);}
        if(stopKey){stopKey=false;return;}
        if(!spin)return;
        holdAt=-10;
        if(holdFired){holdFired=false;return;}
        Queue(now,true);
    }
    // The SPIN outline: fraction drawn while held, full in auto, hidden (-1) otherwise.
    public float HoldLine(float now)=>auto?1:hud.Held==1&&holdAt>=0?Mathf.Clamp01((now-holdAt)/HoldTime):-1;
    // A pressed spin starts the golden pulse 280 ms ahead of the reels; auto gets the late one.
    void Queue(float now,bool press=false){
        // A pending clover free spin is played by its flying shield, never by the key itself.
        if(free&&!cloverOk){RequestClover(now);return;}
        if(!free&&coins<RicoRules.Stakes[stake]){auto=false;sound.Hap(RicoSound.Error);return;}
        queued=true;queuedAt=now;
        if(press){pulse.Fire(now,false);pulsed=true;}
    }
    // clover-free-spin.js requestFlight: only with the game at rest (no round, prize, scene or Menu).
    void RequestClover(float now){
        if(Rolling||queued||Celebrating(now)||menu.Open||menu.PaysOpen||hud.Held!=0)return;
        clover.Request(now,cloverCell);
    }
    void StopAuto(){auto=false;autoAt=-10;sound.Click(true);sound.Hap(RicoSound.SpinPress);}

    // Settles the round with the v9 economy, then spins to its grid. A clover free spin keeps its bet.
    void Round(float now){
        cloverOk=false;
        if(economy.CloverFreeBet>0)stake=System.Array.IndexOf(RicoRules.Stakes,(int)economy.CloverFreeBet);
        var settled=economy.Round(RicoRules.Stakes[stake]);
        if(settled==null){auto=false;return;}
        receipt=settled;
        Save();
        if(!pulsed)pulse.Fire(now,true);
        pulsed=false;
        Start(settled,now);
    }
    // Spins to a receipt settled elsewhere (the probe shows specials with it).
    public void Settle(RicoEconomy.Receipt settled,float now){if(Rolling||luck.Active)return;receipt=settled;Start(settled,now);}
    // A Good Luck receipt opens its round with the base grid at once (_parkBeginGoodLuck: no reel run);
    // a defended attack lands on the villains first (defense.beforeGrid).
    void Start(RicoEconomy.Receipt settled,float now){
        if(settled.Feature==null){Spin(settled.Defense?.Before??settled.Grid,now);return;}
        specials.Clear();
        coins-=(int)settled.Cost;win=lines=lands=impacts=0;antic=villain=false;Flown=false;
        System.Array.Copy(settled.Grid,board,9);
        shields=settled.Shields;wheels=settled.Peaches;free=settled.CloverFreeBet>0;cloverCell=-1;
        receipt=null;
        luck.Begin(settled,now);
    }

    // ---- the Good Luck round (RicoLuck drives it) ----
    float shakeAt=-10;
    // fcShake .5s ease-in-out on .kr-cabinet-impact (the reels): stage px offsets at 20% steps.
    static readonly Vector2[] Jolt={Vector2.zero,new Vector2(-3,2),new Vector2(3,-2),new Vector2(-2,-2),new Vector2(2,2),Vector2.zero};
    internal void Shake(float now)=>shakeAt=now;
    internal Vector2 ShakeOffset(float now){
        float u=(now-shakeAt)/.5f;if(u<0||u>=1)return Vector2.zero;
        int k=Mathf.Min(4,Mathf.FloorToInt(u*5));float e=RicoLayout.EaseInOut(u*5-k);
        return Vector2.Lerp(Jolt[k],Jolt[k+1],e)*RicoLayout.Sk;
    }
    internal void ShowLuckGrid(int[] grid)=>System.Array.Copy(grid,board,9);
    // The charge's bolt presses SPIN (hap 'impact'); 220 ms later it lets go with the release click.
    internal void LuckPress(float now,bool down){
        if(down){hud.Press(1,now);sound.Hap(RicoSound.Impact);}
        else{hud.Release(now);sound.Click(false);sound.Hap(RicoSound.SpinRelease);}
    }
    // A respin of the open cells: the reels run the feature plan to `target` (locked cells keep theirs).
    internal void LuckRespin(int[] target,int columns,int round,float now){
        System.Array.Copy(target,next,9);
        lands=impacts=0;antic=false;fast=turbo;started=now;Rolling=true;
        reels.Tape.PlanFeature(turbo,columns);
        sound.Luck(round);
    }
    internal void LuckRolled(int[] grid){Rolling=false;System.Array.Copy(grid,board,9);}
    // endFeature: the whole receipt pays (the opening grid's prize included) on the Good Luck grid, its
    // blanks still empty; a big prize is twenty Good Luck bets.
    internal void LuckPay(RicoEconomy.Receipt r,int[] grid,float now){
        Rolling=false;finished=now;System.Array.Copy(grid,board,9);
        win=(int)r.Net;lines=0;foreach(int c in r.Feature.Res.Cells)lines|=1<<c;
        meter=0;coins+=win;counted=0;
        long bet=System.Math.Max(1,r.Feature.BetUnits);bigWin=win>=bet*20;
        if(win>0)sound.Win(bigWin,r.Feature.Res.Full?RicoSound.Jackpot:bigWin?RicoSound.WinBig:win>=bet?RicoSound.WinMid:RicoSound.Win1);
        king.Play(bigWin?RicoKing.Cheer:RicoKing.Happy,now);
        if(RicoFlight.Tier(win,bet)>=0)PlanFlight(now,.95f,win,bet);
    }
    // after(): the blanks get random symbols (looks only), the King rests and auto goes on 600 ms later.
    internal void LuckFilled(float now){
        for(int i=0;i<9;i++)if(board[i]<0)board[i]=RicoEconomy.Pick(()=>looks.NextDouble());
        king.Play(RicoKing.Idle,now);
        if(auto)autoAt=now+AutoGap;
    }
    // The Good Luck bar under SPIN (10 spins fill it).
    internal float MeterFill(float now)=>luck.Active?luck.Meter(now):Mathf.Clamp01(meter/10f);
    // Starts a spin that stops on `target` (9 cells). Without a receipt (the probe) it charges the bet
    // and pays the base lines.
    public void Spin(int[] target,float now){
        if(Rolling)return;
        specials.Clear();
        coins-=receipt==null?RicoRules.Stakes[stake]:(int)receipt.Cost;win=lines=lands=impacts=0;teased=false;
        System.Array.Copy(target,next,9);
        // The anticipation is known from the first two columns: the third one waits for it.
        anticipate=RicoRules.Anticipates(next,out villain);antic=false;bigWin=false;Flown=false;
        int sample=looks.Next(256);zoom=sample<51?0:sample<128?1:sample<205?2:3;
        fast=turbo;started=now;Rolling=true;
        reels.Plan(fast,anticipate?(auto?RicoReels.Big:RicoReels.Soft):RicoReels.Quick);
        sound.Spin(reels.Tape);
        king.Play(RicoKing.Root,now);
    }
    void Pay(float now){
        if(receipt?.Defense!=null&&!defending){
            Rolling=false;defending=true;finished=now;next.CopyTo(board,0);win=lines=0;
            specials.Defend(receipt,now);
            return;
        }
        defending=false;
        // A villain line stops auto, surprises the King and draws the line in red; the die decides what
        // he takes, then the round pays (RicoVillain: Tony's strikes first) and the result holds the game
        // until CONTINUAR, when the King rests (never sad after a villain).
        if(receipt!=null&&receipt.Villain>=0&&receipt.Defense==null&&!villainOn){
            Rolling=false;villainOn=true;villainAt=now;finished=now;auto=false;autoAt=-10;
            System.Array.Copy(receipt.Grid,board,9);win=lines=0;
            king.Play(RicoKing.Surprise,now);
            sound.Villain(receipt.Villain==RicoEconomy.Tucker?1:receipt.Villain==RicoEconomy.Ray?2:0);
            specials.Mark(receipt.Res.Cells,receipt.Villain);
            if(receipt.Dice!=null)dice.Begin(receipt,now);
            return;
        }
        bool villainRound=villainOn;villainOn=false;
        Rolling=false;finished=now;
        if(receipt!=null)System.Array.Copy(receipt.Grid,board,9);else next.CopyTo(board,0);
        // Tony's strikes already took their coins from the shown balance.
        if(villainRound)coins+=(int)villainFx.Taken;
        int cost=RicoRules.Stakes[stake];
        win=RicoRules.Evaluate(board,cost,out lines);
        bool special=false;var settled=receipt;bool full=receipt!=null&&receipt.Res.Full;
        if(receipt!=null){
            // The specials play from the counts before this round; the receipt holds the ones after.
            specials.Begin(receipt,now,now+.25f+28*.046f,receipt.Shields-receipt.CedarAward,wheels);
            special=receipt.WheelLines.Count>0||receipt.CedarLines.Count>0;
            cost=(int)receipt.Stake;
            cloverCell=receipt.FreeSpinAward&&receipt.CedarLines.Count>0?RicoEconomy.Lines[receipt.CedarLines[0]][1]:-1;
            win=(int)receipt.Net;shields=receipt.Shields;wheels=receipt.Peaches;free=receipt.CloverFreeBet>0;meter=receipt.Spins;receipt=null;
        }
        // The villain line is drawn in red only, never as a prize line.
        if(villainRound)lines=0;
        coins+=win;counted=0;
        // The emotion shows only after the last reel: a big prize is twenty bets.
        bigWin=win>=cost*20;
        if(win>0)sound.Win(bigWin,full?RicoSound.Jackpot:bigWin?RicoSound.WinBig:win>=cost*4?RicoSound.WinMid:RicoSound.Win1);
        if(!villainRound)king.Play(bigWin?RicoKing.Cheer:win>0||special?RicoKing.Happy:RicoKing.Sad,now);
        // The flight starts when the modal would: after the wheel trio's dance (3.3 s more per extra
        // trio) and the shield line's hold.
        if(!villainRound&&RicoFlight.Tier(win,cost)>=0){
            int got=settled!=null?settled.Res.Peach.Count:0;
            float delay=(got>0?.25f+3.21f+3.3f*(got-1)+.45f:.57f)+(settled!=null&&settled.CedarLines.Count>0?1.35f:0);
            PlanFlight(now,delay,win,cost);
        }
        // Auto waits for the specials: the wheel dance holds the next round 3.91 s (+1.35 s with a
        // shield line, +.2 s without a prize), and the shield flights hold it until they land.
        if(auto&&!Flying){
            autoAt=now+(win>0?PrizeTime:LossGap)+AutoGap;
            if(settled!=null&&settled.WheelLines.Count>0)autoAt=Mathf.Max(autoAt,now+3.91f+(settled.CedarLines.Count>0?1.35f:0)+(win>0?0:.2f)+AutoGap);
            autoAt=Mathf.Max(autoAt,specials.Until);
        }
    }
    void Update(){
        Frame(Time.time);
#if UNITY_WEBGL && !UNITY_EDITOR
        // The second update follows the first rendered frame with input already polled.
        if(shown<2&&++shown==2)RicoReady();
#endif
    }

    public void Frame(float now){
        float dt=last<0?0:Mathf.Clamp(now-last,0,.08f);last=now;
        // The canvas scaler (Expand) shows at least the 390 x 844 stage; the extra room goes to the
        // sides or above and below, where the garden, sky band, paper and bars extend.
        var view=((RectTransform)transform.parent).rect;
        float viewW=view.width,viewH=view.height;
        // Holding SPIN starts auto; the queued press and the auto chain start the next round.
        if(hud.Held==1&&holdAt>=0&&!holdFired&&now-holdAt>=HoldTime){holdFired=true;holdAt=-10;if(!auto){auto=true;sound.Hap(RicoSound.WinMid);Queue(now);}}
        if(queued&&now-queuedAt>=QueueTime){queued=false;Round(now);}
        // A pending free spin starts with its shield's flight (tried every frame, 3 s apart); on contact
        // the shield presses SPIN like a finger (press, release 100 ms later), or joins the auto chain.
        if(free&&!cloverOk)RequestClover(now);
        if(clover.Impact(now)){
            cloverOk=true;
            if(auto){autoAt=-10;Queue(now);}
            else{hud.Press(1,now);sound.Click(true);sound.Hap(RicoSound.SpinPress);cloverUp=now+.1f;Queue(now,true);}
        }
        if(cloverUp>0&&now>=cloverUp){cloverUp=-1;hud.Release(now);sound.Click(false);sound.Hap(RicoSound.SpinRelease);}
        if(auto&&autoAt>0&&now>=autoAt&&!Rolling&&!queued&&!(free&&!cloverOk)&&!luck.Active){autoAt=-10;Round(now);}
        if(flightAt>0&&now>=flightAt){flightAt=-10;flight.Begin(now,flightPrize,flightBet,king.Current);}
        if(flight.Done(now)){
            flight.End();landedAt=now;
            if(auto)autoAt=Mathf.Max(now+AutoGap,specials.Until);
            luck.AfterFlight(now);
        }
        luck.Step(now);
        bool reeling=Rolling&&!luck.Active;
        float elapsed=now-started,ms=elapsed*1000;
        // Reel events: contact (King nod, latch tone), rest (anticipation from the second to the third),
        // payout 65 ms after the last one rests.
        // A pulse per column contact, firmer on the last (none in auto or a free spin); the big
        // suspense tease beats like a heart.
        while(reeling&&impacts<3&&ms>=reels.ImpactAt(impacts)){
            king.ReelStop(impacts,now);
            if(!auto&&!free)sound.Hap(impacts==2?RicoSound.LastStop:RicoSound.ReelStop);
            impacts++;
        }
        if(reeling&&!teased&&reels.Tape.Suspense==RicoReels.Big&&reels.Tape.TeaseAt>=0&&ms>=reels.Tape.TeaseAt){teased=true;sound.Hap(RicoSound.Tease);}
        while(reeling&&lands<3&&ms>=reels.LandAt(lands)){lands++;antic=lands==2&&anticipate;}
        if(reeling&&lands==3&&ms>=reels.LandAt(2)+65)Pay(now);
        if(defending){
            if(specials.Struck(now))board[receipt.Defense.Cell]=receipt.Defense.Replacement;
            if(!specials.Defending(now))Pay(now);
        }
        // The die done (or none: nothing to take), the villain plays out: Tucker and Ray settle the counts
        // at once and show the result 250 ms later; Tony strikes, and the round pays when his result opens.
        if(villainOn&&!villainFx.Active&&now>=(dice.Active?dice.DoneAt:villainAt)){dice.End();villainFx.Begin(receipt,now);}
        if(villainFx.Active){
            coins-=(int)villainFx.Strike(now);
            if(villainOn&&(receipt.Villain!=RicoEconomy.Tony||now>=villainFx.OpenAt))Pay(now);
            if(villainFx.Done(now)){villainFx.End();specials.Unmark();king.Play(RicoKing.Idle,now);}
        }
        sound.Rolling(Rolling&&lands<3);
        float age=now-finished;
        // countUp: a count bell on each odd step of the 28 (46 ms apart, from 250 ms after the stop).
        if(!Rolling&&win>0&&counted<28&&!Flown){
            int step=Mathf.Clamp(Mathf.FloorToInt((age-.25f)/.046f),0,28),bell=0;
            while(counted<step){counted++;if(counted%2==1)bell=counted;}
            if(bell>0)sound.Count(bell);
        }
        bool showWin=win>0&&age<2.4f;
        // Web prize state: lines, halos and beat last until winCalm (250 + 1620 ms).
        bool prize=!Rolling&&win>0&&(age<PrizeTime||Flying);
        if((king.Mood==RicoKing.Happy||king.Mood==RicoKing.Cheer)&&!Rolling&&age>=PrizeTime)king.Play(RicoKing.Idle,now);
        // Reel camera: roll until the second reel rests, prize push while the prize shows.
        int camera=Rolling?(lands<2?1:0):prize&&!queued?2:0;
        int level=camera==2&&bigWin?4:zoom;

        sky.Paint(now,dt,Rolling||prize,viewW,viewH);
        hud.PaintTop(now,age,showWin);
        king.Paint(now,Rolling?9-3*lands:0);
        hidden=specials.Hidden(now)|(luck.Showing?luck.Locked:0);
        reels.Paint(now,elapsed,age,prize,viewW,camera,level);
        hud.PaintKeys(now);
        pulse.Paint(now);
        winFx.Paint(now,age,dt);
        specials.Paint(now);
        clover.Paint(now);
        luck.Paint(now);
        storm.Paint(now,viewW,viewH);
        // The Good Luck strike shakes the whole stage (.park-circus-stage).
        var jolt=storm.StageOffset(now);((RectTransform)transform).anchoredPosition=new Vector2(jolt.x,-jolt.y);
        dice.Paint(now,viewW,viewH);
        villainFx.Paint(now,viewW,viewH);
        reward.Paint(now,viewW,viewH);
        menu.Paint(viewW,viewH);
        flight.Paint(now,viewW,viewH);
    }
}
