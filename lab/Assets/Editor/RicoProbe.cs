using UnityEngine;
using UnityEngine.UI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using System.IO;

// Batch check of the committed scene: v9 economy (base lines and 20 000 C# rounds against the web
// engine), then frames rendered through the canvas at
// 390 x 844 (idle, rolling, antic, win, win2, loss, villain, hold, auto, cameo, tucker), with the
// spin feel checked on the way (anticipation, King moods, hold to auto, touch to stop, the spin sound
// track and the music level), the specials (trinca, fly, clover, shield, warning, strike), the villain die (line, dice, roll, rolled), Tony's strike and result, Ray's result (claw, result, ray), the gear's menu and paytable (menu, pays), the golden pulse (pulse, pulse2), the +1.000 ad, receipt and coins (ad, receipt, coins), the clover free spin shield (free), then the
// WebGL player if RICO_WEB=1.
public static class RicoProbe {
    public static void Run(){
        V9.Verify();
        Economy();
        // Fixed seed: sky visitors, cameo timing and coin spray repeat on every run.
        Random.InitState(20261218);
        RicoGame.SeedLooks(20261218);
        RicoGame.SeedEconomy(20261218);
        // The committed scene is tested as shipped and reopened unchanged at the end.
        EditorSceneManager.OpenScene(RicoBuilder.ScenePath,OpenSceneMode.Single);
        var game=Object.FindAnyObjectByType<RicoGame>();
        if(!game||!game.Wired)throw new System.Exception("Main.unity: Slot missing or not wired");
        var cam=Camera.main;
        var rt=new RenderTexture(390,844,24);
        cam.targetTexture=rt;
        // No player loop runs here: at the reference size the scaler factor is 1.
        var scaler=Object.FindAnyObjectByType<CanvasScaler>();
        scaler.uiScaleMode=CanvasScaler.ScaleMode.ConstantPixelSize;scaler.scaleFactor=1;
        Canvas.ForceUpdateCanvases();
        game.Setup();
        void Capture(string name,float t){
            game.Frame(t);
            Canvas.ForceUpdateCanvases();
            cam.Render();
            RenderTexture.active=rt;
            var frame=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
            frame.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
            frame.Apply();
            File.WriteAllBytes("/output/"+name+".jpg",frame.EncodeToJPG(78));
            Debug.Log("RICO_SHOT "+name+" view="+((RectTransform)game.transform.parent).rect.size);
        }
        Capture("idle",1);
        // A prize with anticipation: the pair (3,4) holds the third reel (soft suspense) under gold stars.
        game.Spin(new[]{0,10,6,2,2,2,6,8,10},2);
        // The spin track: each latch rises well over the whirr before it, nothing clips, the anticipation run follows.
        var track=game.SpinTrack();
        float Rms(float from,float to){int lo=Mathf.Max(0,(int)(from*RicoSound.Rate)),hi=Mathf.Min(track.Length,(int)(to*RicoSound.Rate));double e=0;for(int i=lo;i<hi;i++)e+=track[i]*track[i];return Mathf.Sqrt((float)(e/Mathf.Max(1,hi-lo)));}
        float peak=0;foreach(var x in track)peak=Mathf.Max(peak,Mathf.Abs(x));
        string latchLog="";
        for(int c=0;c<3;c++){
            float at=game.ImpactTime(c)-2,before=Rms(at-.06f,at),after=Rms(at,at+.06f);
            latchLog+=" "+(after/before).ToString("0.0");
            if(after<before*1.6f)throw new System.Exception("latch "+c+" not heard over the whirr");
        }
        float tail=Rms(game.LandTime(1)-2+.1f,game.LandTime(1)-2+.9f);
        Debug.Log("RICO_SOUND track "+(track.Length/(float)RicoSound.Rate).ToString("0.00")+" s peak "+peak.ToString("0.000")+" latch x"+latchLog+" antic "+tail.ToString("0.0000"));
        if(peak<.05f||peak>.6f||tail<.004f||track.Length<(game.LandTime(2)-2)*RicoSound.Rate)throw new System.Exception("invalid spin track");
        // The music loop: 60 s at the web level (RMS .056 measured on the Chromium render).
        var music=new RicoSynth(RicoSound.MusicRate,20261218);music.BeginMusic();
        for(int bar=0;bar<RicoSynth.Bars;bar++)music.MusicBar(bar);
        music.MusicBus();
        double sum=0;foreach(var x in music.Buf)sum+=x*x;float musicRms=Mathf.Sqrt((float)(sum/music.Buf.Length));
        Debug.Log("RICO_SOUND music "+(music.Buf.Length/(float)RicoSound.MusicRate).ToString("0.0")+" s rms "+musicRms.ToString("0.0000"));
        if(Mathf.Abs(musicRms-.056f)>.008f)throw new System.Exception("music level off");
        Capture("rolling",2.37f);
        float settle=(game.LandTime(1)+game.LandTime(2))/2;
        for(float t=2.4f;t<settle;t+=.05f)game.Frame(t);
        Capture("antic",settle);
        if(!game.Antic||game.Villain)throw new System.Exception("no gold anticipation");
        float pay=game.PayTime;
        for(float t=settle;t<pay+.01f;t+=.05f)game.Frame(t);
        game.Frame(pay+.01f);
        if(game.Antic)throw new System.Exception("anticipation after the third reel");
        Capture("win",pay+.43f);
        Capture("win2",pay+.73f);
        if(game.Credits!=505000||game.Rolling||game.KingMood!=RicoKing.Happy)throw new System.Exception("invalid win");
        float clock=pay+2.2f;
        game.Frame(clock);
        if(game.KingMood!=RicoKing.Idle)throw new System.Exception("King not back to idle");
        game.KeyDown(RicoKey.Plus,clock);
        game.KeyUp(clock+.05f);
        clock+=.8f;
        // A loss without anticipation.
        game.Spin(new[]{0,2,6,8,10,0,2,6,8},clock);
        Capture("loss",clock+3);
        if(game.Credits!=502500||game.Rolling||game.KingMood!=RicoKing.Sad)throw new System.Exception("invalid loss");
        clock+=3.5f;
        // Two Tonys on the top line: red crosses on the third reel.
        game.Spin(new[]{12,12,0,2,5,6,8,10,2},clock);
        float hold=(game.LandTime(1)+game.LandTime(2))/2;
        for(float t=clock;t<hold;t+=.05f)game.Frame(t);
        Capture("villain",hold);
        if(!game.Antic||!game.Villain)throw new System.Exception("no villain anticipation");
        clock=game.PayTime+1;
        for(float t=hold;t<clock;t+=.05f)game.Frame(t);
        // Holding SPIN: the outline fills; at 650 ms auto starts and spins on its own.
        game.Frame(clock);
        game.KeyDown(RicoKey.Spin,clock);
        for(float t=clock;t<clock+.4f;t+=.05f)game.Frame(t);
        Capture("hold",clock+.4f);
        for(float t=clock+.4f;t<clock+.75f;t+=.05f)game.Frame(t);
        game.KeyUp(clock+.75f);
        if(!game.Auto)throw new System.Exception("hold did not start auto");
        for(float t=clock+.75f;t<clock+1.6f;t+=.05f)game.Frame(t);
        Capture("auto",clock+1.6f);
        if(!game.Rolling)throw new System.Exception("auto did not spin");
        // A touch stops auto; the running spin ends normally.
        game.KeyDown(RicoKey.Spin,clock+1.7f);
        game.KeyUp(clock+1.75f);
        if(game.Auto)throw new System.Exception("touch did not stop auto");
        clock+=1.75f;
        for(int i=0;i<200&&game.Rolling;i++){clock+=.05f;game.Frame(clock);}
        clock+=3;game.Frame(clock);
        if(game.Rolling||game.Auto)throw new System.Exception("auto kept spinning");
        // The auto spin was settled by the C# economy.
        if(game.Economy.RoundsPlayed!=1)throw new System.Exception("auto spin not settled by RicoEconomy");
        // Specials: a wheel trio on the middle row and a shield line below. The wheels spin in their
        // cells and the center one flies to the wheel counter; then the shields turn and one flies to
        // the shield counter.
        {
            var r=new RicoEconomy.Receipt{Grid=new[]{0,10,2,11,11,11,5,5,5},Res=RicoEconomy.Evaluate(new[]{0,10,2,11,11,11,5,5,5},2500),
                Stake=2500,Cost=2500,Net=0,CedarAward=1,Spins=0};
            r.WheelLines.Add(1);r.CedarLines.Add(2);
            clock+=1;game.Frame(clock);
            int w0=game.Specials.Shown(1,clock),s0=game.Specials.Shown(0,clock);
            r.Peaches=w0+1;r.Shields=s0+1;
            game.Settle(r,clock);
            for(int i=0;i<200&&game.Rolling;i++){clock+=.05f;game.Frame(clock);}
            float paid=clock;
            if(game.KingMood!=RicoKing.Happy)throw new System.Exception("King not happy with specials");
            if(game.Specials.Shown(1,paid)!=w0||game.Specials.Shown(0,paid)!=s0)throw new System.Exception("counters ahead of the specials");
            for(float t=paid;t<paid+1.25f;t+=.05f)game.Frame(t);
            Capture("trinca",paid+1.25f);
            for(float t=paid+1.25f;t<paid+2.8f;t+=.05f)game.Frame(t);
            Capture("fly",paid+2.8f);
            for(float t=paid+2.8f;t<paid+3.9f;t+=.05f)game.Frame(t);
            if(game.Specials.Shown(1,paid+3.9f)!=w0+1||game.Specials.Shown(0,paid+3.9f)!=s0)throw new System.Exception("wheel credit not counted");
            Capture("clover",paid+3.9f);
            for(float t=paid+3.9f;t<paid+4.95f;t+=.05f)game.Frame(t);
            Capture("shield",paid+4.95f);
            clock=game.Specials.Until+.5f;
            for(float t=paid+4.95f;t<clock;t+=.05f)game.Frame(t);
            game.Frame(clock);
            if(game.Specials.Busy(clock)||game.Specials.Shown(0,clock)!=s0+1||game.Specials.Shown(1,clock)!=w0+1)throw new System.Exception("shield not counted");
            Debug.Log("RICO_SPECIALS done at "+(game.Specials.Until-paid).ToString("0.00")+" s");
        }
        // Shield defense: Tony on the middle row; the saved shield flies onto the middle Tony and turns it
        // into a coin, then the round pays.
        {
            int s1=game.Specials.Shown(0,clock);
            var before=new[]{10,2,0,12,12,12,6,8,2};var grid=(int[])before.Clone();grid[4]=2;
            var r=new RicoEconomy.Receipt{Grid=grid,Res=RicoEconomy.Evaluate(grid,2500),Stake=2500,Cost=2500,Net=0,Villain=RicoEconomy.Tony,
                Shields=s1-1,Peaches=game.Specials.Shown(1,clock),Spins=0,
                Defense=new RicoEconomy.Defense{Against=RicoEconomy.Tony,Cell=4,Replacement=2,Line=1,Before=before}};
            clock+=.5f;game.Frame(clock);
            game.Settle(r,clock);
            for(int i=0;i<200&&game.Rolling;i++){clock+=.05f;game.Frame(clock);}
            float stop=clock;
            if(!game.Specials.Defending(stop)||game.Specials.Shown(0,stop)!=s1)throw new System.Exception("defense did not start");
            for(float t=stop;t<stop+1.05f;t+=.05f)game.Frame(t);
            Capture("warning",stop+1.05f);
            for(float t=stop+1.05f;t<stop+1.75f;t+=.05f)game.Frame(t);
            Capture("strike",stop+1.75f);
            if(game.Specials.Shown(0,stop+1.75f)!=s1-1)throw new System.Exception("shield not spent");
            clock=stop+2.6f;
            for(float t=stop+1.75f;t<clock;t+=.05f)game.Frame(t);
            game.Frame(clock);
            if(game.Specials.Defending(clock)||game.KingMood!=RicoKing.Sad)throw new System.Exception("defense did not pay");
        }
        // Tony takes the middle row: the red line, the table under his portrait, the throw (JOGAR DADO),
        // the receipt's face up (3 x 2.500 taken), the number, then the round pays and the King rests.
        {
            int s2=game.Specials.Shown(0,clock),p2=game.Specials.Shown(1,clock);
            var grid=new[]{10,2,0,12,12,12,2,0,6};
            var res=new RicoEconomy.Result();res.Cells.AddRange(new[]{3,4,5});res.Lines.Add(1);
            var r=new RicoEconomy.Receipt{Grid=grid,Res=res,Stake=2500,Cost=2500,Villain=RicoEconomy.Tony,Stolen=7500,Net=-7500,
                Hits=new long[]{2500,2500,2500},Shields=s2,Peaches=p2,Spins=0,
                Dice=new RicoEconomy.Die{Value=3,Index=3,Faces=new[]{0,1,2,3,4,5}}};
            clock+=.5f;game.Frame(clock);
            int coins=game.Credits;
            game.Settle(r,clock);
            for(int i=0;i<200&&game.Rolling;i++){clock+=.05f;game.Frame(clock);}
            float stop=clock;
            if(!game.VillainScene||!game.Dice.Active||game.KingMood!=RicoKing.Surprise||game.Auto)throw new System.Exception("villain did not start");
            for(float t=stop;t<stop+.3f;t+=.05f)game.Frame(t);
            Capture("line",stop+.3f);
            for(float t=stop+.3f;t<stop+1.45f;t+=.05f)game.Frame(t);
            Capture("dice",stop+1.45f);
            if(!game.Dice.Ready(stop+1.45f))throw new System.Exception("die not ready");
            float thrown=stop+1.5f;game.Frame(thrown);game.Dice.Launch(0,-150,240,thrown);
            for(float t=thrown;t<thrown+.4f;t+=1/60f)game.Frame(t);
            Capture("roll",thrown+.4f);
            float t2=thrown+.4f;
            while(!game.Dice.Landed&&t2<thrown+6){t2+=1/60f;game.Frame(t2);}
            if(!game.Dice.Landed||game.Dice.Face!=3)throw new System.Exception("die landed on "+game.Dice.Face);
            Debug.Log("RICO_DICE landed after "+(t2-thrown).ToString("0.00")+" s on face "+game.Dice.Face);
            for(float t=t2;t<t2+.5f;t+=.05f)game.Frame(t);
            Capture("rolled",t2+.5f);
            // The die rests: three strikes (0.7 s after it, 1.55 s apart) take a bet each from the shown
            // balance under the red veil, the result opens 1.6 s after the last and holds until CONTINUAR.
            float done=game.Dice.DoneAt;
            for(float t=t2+.5f;t<done+.05f;t+=.05f)game.Frame(t);
            var fx=game.VillainFx;
            if(game.Dice.Active||!fx.Active||fx.Strikes!=3)throw new System.Exception("villain strikes did not start");
            float first=done+RicoVillain.FirstStrike;
            for(float t=done+.05f;t<first+.3f;t+=.05f)game.Frame(t);
            Capture("claw",first+.3f);
            if(fx.Struck!=1||game.Credits!=coins-2500-2500||!game.WalletHit(first+.3f))throw new System.Exception("first strike: "+fx.Struck+" "+(game.Credits-coins));
            float open=fx.OpenAt;
            if(Mathf.Abs(open-(first+2*RicoVillain.StrikeGap+RicoVillain.ResultAfter))>.051f)throw new System.Exception("result at "+(open-done));
            for(float t=first+.3f;t<open+.3f;t+=.05f)game.Frame(t);
            Capture("result",open+.3f);
            if(!fx.Open||game.VillainScene||game.Credits!=coins-2500-7500||game.Lines!=0)throw new System.Exception("villain did not pay: "+(game.Credits-coins));
            // The game waits on the result: SPIN does nothing until CONTINUAR.
            clock=open+.5f;game.KeyDown(RicoKey.Spin,clock);game.KeyUp(clock);
            for(float t=clock;t<clock+1;t+=.05f)game.Frame(t);
            clock+=1;
            if(game.Rolling||game.Queued||!fx.Open)throw new System.Exception("the result did not hold the game");
            fx.Continue(clock);clock+=.05f;game.Frame(clock);
            if(fx.Active||game.KingMood!=RicoKing.Idle||game.Credits!=coins-2500-7500)throw new System.Exception("CONTINUAR did not release: mood "+game.KingMood);
            Debug.Log("RICO_VILLAIN tony 3 strikes, result after "+(open-done).ToString("0.00")+" s, -"+(coins-game.Credits));
            // Ray with 3 shields: the die says 2, he takes 2 (the counter falls to 1) and his result shows
            // -2 250 ms after the die; CONTINUAR lets go 200 ms later.
            clock+=.5f;game.Frame(clock);
            var ray=new RicoEconomy.Receipt{Grid=new[]{10,2,0,14,14,14,2,0,6},Res=res,Stake=2500,Cost=2500,Villain=RicoEconomy.Ray,Stolen=2,Net=0,
                ResourceBefore=3,Shields=1,Peaches=game.Specials.Shown(1,clock),Spins=0,
                Dice=new RicoEconomy.Die{Value=2,Index=2,Faces=new[]{0,1,2,3,4,5}}};
            game.Settle(ray,clock);
            for(int i=0;i<200&&game.Rolling;i++){clock+=.05f;game.Frame(clock);}
            for(float t=clock;t<clock+1.5f;t+=.05f)game.Frame(t);
            clock+=1.5f;
            if(!game.Dice.Ready(clock))throw new System.Exception("ray die not ready");
            game.Dice.Launch(0,-150,240,clock);
            float limit=clock+6;while(!game.Dice.Landed&&clock<limit){clock+=1/60f;game.Frame(clock);}
            if(!game.Dice.Landed||game.Dice.Face!=2)throw new System.Exception("ray die landed on "+game.Dice.Face);
            float rayDone=game.Dice.DoneAt;
            for(float t=clock;t<rayDone+.4f;t+=.05f)game.Frame(t);
            clock=rayDone+.4f;
            Capture("ray",clock);
            if(!fx.Open||game.Specials.Shown(0,clock)!=1)throw new System.Exception("ray result: open "+fx.Open+" shields "+game.Specials.Shown(0,clock));
            fx.Continue(clock);
            for(float t=clock;t<clock+.3f;t+=.05f)game.Frame(t);
            clock+=.3f;game.Frame(clock);
            if(fx.Active||game.KingMood!=RicoKing.Idle)throw new System.Exception("ray did not release");
            Debug.Log("RICO_VILLAIN ray -2, released");
        }
        // Forest cameos: run the clock until Tony is out, then until Tucker is perched.
        while(!(game.Cameo=="tony"&&game.CameoAge>1.6f)&&clock<160){clock+=.05f;game.Frame(clock);}
        Capture("cameo",clock+.05f);
        while(!(game.Cameo=="tucker"&&game.CameoAge>2.4f)&&clock<340){clock+=.05f;game.Frame(clock);}
        Capture("tucker",clock+.05f);
        if(game.Cameo!="tucker")throw new System.Exception("no cameo");
        // The gear opens the Menu (never turbo), the game pauses, the paytable opens from it and goes back.
        var menu=game.Menu;
        game.KeyDown(RicoKey.Menu,clock+.1f);
        if(!menu.Open||game.Turbo||Time.timeScale!=0||!AudioListener.pause)throw new System.Exception("the gear did not open the menu");
        if(menu.Levels(0)!=1||menu.Levels(1)!=2||menu.Levels(2)!=2)throw new System.Exception("menu levels are not the web defaults");
        Capture("menu",clock+.1f);
        menu.Tap(RicoMenu.Level+3+1);
        if(menu.Levels(1)!=1)throw new System.Exception("effects level did not change");
        menu.Tap(RicoMenu.Level+3+2);
        menu.Tap(RicoMenu.Pays);
        if(menu.Open||!menu.PaysOpen)throw new System.Exception("paytable did not open");
        Capture("pays",clock+.1f);
        menu.Tap(RicoMenu.ClosePays);
        if(!menu.Open||menu.PaysOpen)throw new System.Exception("paytable did not go back to the menu");
        menu.Tap(RicoMenu.Close);
        if(menu.Open||Time.timeScale!=1||AudioListener.pause)throw new System.Exception("menu did not close");
        Debug.Log("RICO_MENU opened, paytable, closed; turbo "+game.Turbo);
        // A pressed spin: the golden pulse (wave and sparks from the SPIN face, then the comets and the
        // frame halo) and the pulses of the reel contacts.
        clock+=1;game.Frame(clock);
        game.KeyDown(RicoKey.Spin,clock);game.Frame(clock+.06f);game.KeyUp(clock+.06f);
        if(!game.Pulse.Active(clock+.1f))throw new System.Exception("no golden pulse on the spin press");
        Capture("pulse",clock+.2f);
        Capture("pulse2",clock+.5f);
        for(int i=0;i<200&&(game.Rolling||game.Queued);i++){clock+=.05f;game.Frame(clock);}
        Debug.Log("RICO_HAPTIC last "+game.LastBuzz);
        // The +1.000: the test ad counts 30 s with SPIN blocked, the 1.000 coins are saved when it ends
        // while the shown balance waits, OK sends 12 coins to the wallet and the balance reaches the saved one;
        // ✕ leaves with nothing. The saved state reads back the same.
        {
            var reward=game.Reward;
            // After the pulse round's prize and specials.
            for(float end=clock+8;clock<end;){clock+=.05f;game.Frame(clock);}
            long before=game.Economy.Balance;int shown=game.Credits;
            game.KeyDown(RicoKey.Reward,clock);
            if(!reward.AdOpen)throw new System.Exception("the +1.000 did not open the ad");
            game.KeyDown(RicoKey.Spin,clock+.05f);game.KeyUp(clock+.05f);
            if(game.Queued||game.Rolling)throw new System.Exception("SPIN not blocked by the ad");
            float t0=clock;
            while(clock<t0+14.99f){clock+=.05f;game.Frame(clock);}
            Capture("ad",clock);
            while(!reward.ReceiptOpen&&clock<t0+32){clock+=.05f;game.Frame(clock);}
            if(!reward.ReceiptOpen||game.Economy.Balance!=before+RicoEconomy.RechargeUnits||game.Credits!=shown||game.Economy.Recharges!=1)
                throw new System.Exception("recharge not saved before the receipt: "+(game.Economy.Balance-before)+" shown "+(game.Credits-shown));
            float paidAfter=clock-t0;
            clock+=.05f;Capture("receipt",clock);
            reward.Collect(clock);
            Capture("coins",clock+.5f);
            // The first coin lands at 0.72 s, then one every 34 ms.
            game.Frame(clock+.9f);clock+=.9f;
            if(game.Credits<=shown||game.Credits>=before+RicoEconomy.RechargeUnits)throw new System.Exception("balance not counting up with the coins");
            while(reward.Busy&&clock<t0+40){clock+=.05f;game.Frame(clock);}
            if(reward.Busy||game.Credits!=game.Economy.Balance||reward.Glow(clock+.15f)<1.3f)throw new System.Exception("coins did not reach the wallet");
            game.KeyDown(RicoKey.Reward,clock+1);game.Frame(clock+1.05f);reward.Cancel();
            if(reward.Busy||game.Economy.Balance!=before+RicoEconomy.RechargeUnits)throw new System.Exception("✕ did not leave without coins");
            var copy=new RicoEconomy(0,()=>0);string saved=game.Economy.Save();
            if(!copy.Restore(saved)||copy.Save()!=saved||copy.Balance!=game.Economy.Balance||copy.Recharges!=1)throw new System.Exception("saved state does not read back");
            if(copy.Restore("rico1;x")||copy.Balance!=game.Economy.Balance)throw new System.Exception("bad save accepted");
            Debug.Log("RICO_REWARD paid after "+paidAfter.ToString("0.00")+" s, +"+RicoEconomy.RechargeUnits/100+", saved "+saved);
        }
        // The clover free spin: a shield line with the counter full leaves the next spin free; at rest, the
        // shield of the line's middle cell flies to SPIN in 1.05 s and presses it; the spin costs nothing.
        {
            for(float end=clock+3;clock<end;){clock+=.05f;game.Frame(clock);}
            int[] grid={10,2,0,5,5,5,6,8,2};
            var r=new RicoEconomy.Receipt{Grid=grid,Res=RicoEconomy.Evaluate(grid,2500),Stake=2500,Cost=2500,Net=0,FreeSpinAward=true,CloverFreeBet=2500,
                Shields=5,Peaches=game.Specials.Shown(1,clock),Spins=0};
            r.CedarLines.Add(1);
            game.Economy.Shields=5;game.Economy.CloverFreeBet=2500;
            game.Settle(r,clock);
            for(int i=0;i<200&&game.Rolling;i++){clock+=.05f;game.Frame(clock);}
            if(!game.Free)throw new System.Exception("free spin not pending");
            float limit=clock+8;
            while(!game.Clover.Flying&&clock<limit){clock+=.05f;game.Frame(clock);}
            if(!game.Clover.Flying)throw new System.Exception("the free spin shield did not fly");
            float flown=game.Clover.FlownAt,waited=flown-clock;
            int coins=game.Credits;long rounds=game.Economy.RoundsPlayed;
            while(clock<flown+.6f){clock+=.05f;game.Frame(clock);}
            Capture("free",clock);
            while(!game.Rolling&&clock<flown+2){clock+=.05f;game.Frame(clock);}
            if(!game.Rolling||clock<flown+1.05f+.28f-.06f||game.Economy.RoundsPlayed!=rounds+1||game.Credits!=coins)
                throw new System.Exception("free spin not played by the shield: "+(clock-flown)+" rounds "+(game.Economy.RoundsPlayed-rounds)+" coins "+(game.Credits-coins));
            float spun=clock-flown;
            for(int i=0;i<200&&game.Rolling;i++){clock+=.05f;game.Frame(clock);}
            Debug.Log("RICO_CLOVER shield from cell 4, spin "+spun.ToString("0.00")+" s after take-off, free "+game.Free);
        }
        // The Good Luck round: one bet, the base grid at once (no reel run), the banner, the blank grid, five
        // charges each pressing SPIN for a respin of the open cells, matches locked, and the whole receipt
        // (opening line included) paid on the Good Luck grid, its blank filled afterwards.
        {
            for(float end=clock+4;clock<end;){clock+=.05f;game.Frame(clock);}
            int[] grid={10,10,10,2,0,6,8,6,2};
            var f=new RicoEconomy.Feature{Sym=2,BetUnits=400,Grid=new[]{2,2,2,2,2,-1,2,2,2}};
            f.Rounds.Add(new System.Collections.Generic.List<(int,int)>{(6,-1),(3,2),(0,-1),(7,2),(4,2),(1,-1),(8,-1),(5,-1),(2,-1)});
            f.Rounds.Add(new System.Collections.Generic.List<(int,int)>{(6,2),(0,2),(1,-1),(8,-1),(5,-1),(2,-1)});
            f.Rounds.Add(new System.Collections.Generic.List<(int,int)>{(1,2),(8,2),(5,-1),(2,2)});
            f.Rounds.Add(new System.Collections.Generic.List<(int,int)>{(5,-1)});
            f.Rounds.Add(new System.Collections.Generic.List<(int,int)>{(5,-1)});
            f.Res=RicoEconomy.Evaluate(f.Grid,f.BetUnits);
            var opening=RicoEconomy.Evaluate(grid,2500);
            var r=new RicoEconomy.Receipt{Grid=grid,Res=opening,Feature=f,Stake=2500,Cost=2500,WinUnits=opening.WinUnits+f.Res.WinUnits,
                Shields=game.Specials.Shown(0,clock),Peaches=game.Specials.Shown(1,clock),Spins=10};
            r.Net=r.WinUnits;
            int before=game.Credits;float t0=clock;
            game.Settle(r,clock);
            if(!game.Luck.Active||game.Rolling||game.Credits!=before-2500||game.Cell(0)!=10)throw new System.Exception("Good Luck did not open on the base grid");
            void Run(float until){while(clock<until){clock+=.05f;game.Frame(clock);}}
            Run(t0+.75f);Capture("luck",clock);
            Run(t0+1.7f);
            for(int i=0;i<9;i++)if(game.Cell(i)>=0)throw new System.Exception("Good Luck grid not blank");
            game.KeyDown(RicoKey.Spin,clock);game.KeyUp(clock+.05f);
            // The first charge's lightning: the bolt flickering down at 450 ms, the strike's flash at 720 ms.
            Run(t0+2.95f);
            if(!game.Storm.Busy(clock))throw new System.Exception("no lightning on the first charge");
            Capture("bolt",clock);
            Run(t0+3.22f);Capture("flash",clock);
            Run(t0+3.3f);
            if(game.Rolling||game.Luck.Round!=0)throw new System.Exception("respin before its charge");
            Run(t0+3.45f);
            if(!game.Rolling||game.Luck.Round!=1)throw new System.Exception("first respin not started by its charge");
            Run(t0+4.1f);Capture("respin",clock);
            while(game.Luck.Round<3&&clock<t0+30){clock+=.05f;game.Frame(clock);}
            Run(clock+.5f);Capture("locked",clock);
            if(game.Luck.Locked!=(1<<3|1<<7|1<<4|1<<6|1<<0))throw new System.Exception("locks after two respins: "+game.Luck.Locked);
            while(game.Luck.PaidAt<0&&clock<t0+40){clock+=.05f;game.Frame(clock);}
            float paid=game.Luck.PaidAt-t0;
            if(game.Luck.Round!=5||game.Credits!=before-2500+(int)r.Net)throw new System.Exception("Good Luck paid wrong: round "+game.Luck.Round+" coins "+(game.Credits-before));
            Run(clock+.9f);Capture("luckwin",clock);
            while(game.Luck.Active&&clock<t0+50){clock+=.05f;game.Frame(clock);}
            for(int i=0;i<9;i++)if(game.Cell(i)<0)throw new System.Exception("blank left after the Good Luck");
            Debug.Log("RICO_LUCK paid "+r.Net+" at "+paid.ToString("0.00")+" s, 5 respins, grid "+string.Join(",",f.Grid));
        }
        // The big win flight: a prize of 24 bets (GRANDE PRÊMIO) leaves in the plane 570 ms after the payout.
        // Frames: the plane coming in while the King dances, the jump into the cockpit, the climb with the
        // count, the top (slam), and the prize's pop when the plane is gone.
        {
            void Run(float until){while(clock<until){clock+=.05f;game.Frame(clock);}}
            Run(clock+1);
            int[] grid={8,8,8,8,8,8,2,0,6};
            var r=new RicoEconomy.Receipt{Grid=grid,Res=RicoEconomy.Evaluate(grid,2500),Stake=2500,Cost=2500,Net=60000,
                Shields=game.Specials.Shown(0,clock),Peaches=game.Specials.Shown(1,clock),Spins=0};
            int before=game.Credits;
            game.Settle(r,clock);
            for(int i=0;i<200&&game.Rolling;i++){clock+=.05f;game.Frame(clock);}
            float paid=clock;
            if(!game.Flying||game.Flight.Active||game.Credits!=before+57500)throw new System.Exception("big win not waiting for its flight");
            Run(paid+.6f);
            if(!game.Flight.Active)throw new System.Exception("flight not started 570 ms after the payout");
            float t0=game.Flight.Started;
            game.KeyDown(RicoKey.Spin,clock);game.KeyUp(clock+.02f);
            Run(t0+.7f);Capture("flyin",clock);
            Run(t0+2.0f);Capture("board",clock);
            Run(t0+4.4f);Capture("climb",clock);
            if(game.Rolling||game.Queued)throw new System.Exception("SPIN worked under the flight");
            var flightTrack=game.FlightTrack;float flightPeak=0;foreach(var x in flightTrack)flightPeak=Mathf.Max(flightPeak,Mathf.Abs(x));
            float climb=RicoFlight.ClimbFor(60000,2500),length=RicoFlight.LengthFor(60000,2500)/1000;
            Run(t0+(2600+climb+300)/1000);Capture("top",clock);
            Run(t0+length+.1f);
            if(game.Flight.Active||game.Flying)throw new System.Exception("flight did not end at "+length.ToString("0.00")+" s");
            Run(clock+.3f);Capture("landed",clock);
            Debug.Log("RICO_FLIGHT GRANDE 24 bets, climb "+climb.ToString("0")+" ms, ends "+length.ToString("0.00")+" s, track "+(flightTrack.Length/(float)RicoSound.Rate).ToString("0.00")+" s peak "+flightPeak.ToString("0.000"));
            if(flightPeak>1||flightPeak<.05f)throw new System.Exception("flight track level "+flightPeak);
        }
        cam.targetTexture=null;
        RenderTexture.active=null;
        EditorSceneManager.OpenScene(RicoBuilder.ScenePath,OpenSceneMode.Single);
        if(System.Environment.GetEnvironmentVariable("RICO_WEB")!="1")return;
        // Player settings (name, 390x844, no compression) live in ProjectSettings.asset.
        var report=BuildPipeline.BuildPlayer(new[]{RicoBuilder.ScenePath},"/output/Web",BuildTarget.WebGL,BuildOptions.None);
        Debug.Log("RICO_BUILD "+report.summary.result);
        // The loader recognizes compressed files by their content (decompression fallback), not by the
        // .unityweb suffix: drop it so lab/index.html and the Pages pipeline keep the file names.
        foreach(var f in Directory.GetFiles("/output/Web/Build","*.unityweb"))File.Move(f,f.Substring(0,f.Length-".unityweb".Length));
        foreach(var f in Directory.GetFiles("/output/Web/Build"))Debug.Log("RICO_SIZE file "+Path.GetFileName(f)+" "+new FileInfo(f).Length);
        var assets=new System.Collections.Generic.List<PackedAssetInfo>();
        foreach(var p in report.packedAssets)assets.AddRange(p.contents);
        assets.Sort((a,b)=>b.packedSize.CompareTo(a.packedSize));
        for(int i=0;i<Mathf.Min(15,assets.Count);i++)Debug.Log("RICO_SIZE asset "+assets[i].sourceAssetPath+" "+assets[i].packedSize);
        if(report.summary.result!=BuildResult.Succeeded)throw new System.Exception("build failed");
    }

    // 20 000 rounds under the LCG of lab/verify.cjs (seed 912, bets 1, 2.50, 5, 10, 0.10 or the clover
    // bet): FNV-1a of grid, cost, net, shields, wheel credits, clover bet, meter and balance per round,
    // against the same lines written by cloud/park.cjs (lab/Tools/economy/ref.cjs). The full receipt
    // (villains, dice, defense, Good Luck, wheel) is compared over 200 000 rounds by check.sh.
    static void Economy(){
        uint seed=912,hash=2166136261;
        var e=new RicoEconomy(505000,()=>{seed=unchecked(seed*1664525u+1013904223u);return seed/4294967296.0;});
        long[] stakes={100,250,500,1000,10};
        for(int i=1;i<=20000;i++){
            long stake=e.CloverFreeBet!=0?e.CloverFreeBet:stakes[i%5];
            if(e.Cost(stake)>e.Balance)e.Balance+=500000;
            var r=e.Round(stake);
            string line=string.Join(" ",r.Grid)+","+r.Cost+","+r.Net+","+r.Shields+","+r.Peaches+","+r.CloverFreeBet+","+r.Spins+","+r.Balance+"\n";
            foreach(byte b in System.Text.Encoding.ASCII.GetBytes(line))hash=unchecked((hash^b)*16777619u);
        }
        Debug.Log("RICO_ECONOMY 20000 rounds hash "+hash+" balance "+e.Balance);
        if(hash!=2128745794u||e.Balance!=368120)throw new System.Exception("RicoEconomy differs from park.cjs");
    }
}
