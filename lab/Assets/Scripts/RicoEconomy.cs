using System;
using System.Collections.Generic;

// The Circus v9 economy, ported number for number from the web engine (preview V-26):
// cloud/engine.cjs (slot, evaluate, feature), cloud/park.cjs (spinV6, spinCost, bonus),
// cloud/circus-control-v6.cjs (villains, defense, return control), cloud/villain-dice.cjs and
// cloud/circus-profile.cjs. Same draws in the same order: with a shared random source it produces the
// same rounds as park.cjs (checked by lab/Tools/economy and the probe). Test coins only, never real accounts.
// Amounts are in units (1/100 coin).
public sealed class RicoEconomy {
    // Symbol ids (atlas): cash 10 capa, 2 moeda, 0 diamante, 6 coroa, 8 baú; 5 shield (clover), 11 wheel,
    // 12 Tony, 13 Tucker, 14 Ray.
    public const int Capa=10,Moeda=2,Diamante=0,Coroa=6,Bau=8,Shield=5,Wheel=11,Tony=12,Tucker=13,Ray=14;
    public static readonly int[] Cash={0,2,6,8,10};
    static readonly double[] Pays={.7,0,.5,0,0,0,1,0,1.5,0,.3,0,0,0,0,0};
    static readonly double[] Weights={20,0,25,0,0,0,15,0,10,0,30,0,0,0,0,0};
    static readonly double[] Inner={1,0,1.1,0,0,0,1,0,1,0,1.25,0,0,0,0,0};
    // Rows x2, diagonals x3, columns x1; a full grid x10.
    public static readonly int[][] Lines={new[]{0,1,2},new[]{3,4,5},new[]{6,7,8},new[]{0,4,8},new[]{2,4,6},new[]{0,3,6},new[]{1,4,7},new[]{2,5,8}};
    public static readonly int[] LineMults={2,2,2,3,3,1,1,1};
    const double CedarP=.12,PeachP=.015,WheelShare=.2,BarP1=.12,BarP2=0,FeatureHit=.29,SuspenseP=.15,ResP=.008;
    const int SetSize=3,PeachGoal=5,FeatSpins=5,TargetMille=980;
    public static readonly int[] Pockets={10,2,4,2,6,4,2,8,4,2,6,4,2};
    static readonly double[] WheelOdds={.34,.34,.20,.10,.02};
    static readonly int[] WheelMults={2,4,6,8,10};

    // ---- player and park state (park.fresh plus the player's balance and wheel bank) ----
    public long Balance;
    public int Peaches;
    public int BankCount;public long BankUnits;bool bank;
    public int Spins,Shields;
    public long CloverFreeBet;
    long cycleWager;int? barSpins;
    long rounds,wagered,paid,tiger;
    public long RoundsPlayed=>rounds;
    // Home recharges taken (cloud/store.mjs rechargeCount): unlimited, each one +1.000 coins.
    public int Recharges;
    public const long RechargeUnits=100000;

    // The 30-second test ad paid off (Cloud.recharge('home')): the credit is saved before the receipt opens.
    public long Recharge(){Balance+=RechargeUnits;Recharges++;return RechargeUnits;}

    // ---- saved state: the player's balance and park, so a reload continues where it stopped ----
    const string SaveTag="rico1";
    public string Save()=>string.Join(";",new[]{SaveTag,Balance.ToString(),Peaches.ToString(),BankCount.ToString(),BankUnits.ToString(),bank?"1":"0",
        Spins.ToString(),Shields.ToString(),CloverFreeBet.ToString(),cycleWager.ToString(),(barSpins??-1).ToString(),
        rounds.ToString(),wagered.ToString(),paid.ToString(),tiger.ToString(),wheelBase.ToString(),Recharges.ToString()});
    // Restores a Save(); anything unreadable leaves the state untouched and returns false.
    public bool Restore(string saved){
        var f=saved?.Split(';');
        if(f==null||f.Length!=17||f[0]!=SaveTag)return false;
        var n=new long[16];
        for(int i=0;i<16;i++)if(!long.TryParse(f[i+1],System.Globalization.NumberStyles.AllowLeadingSign,System.Globalization.CultureInfo.InvariantCulture,out n[i]))return false;
        if(n[0]<0||n[1]<0||n[1]>=PeachGoal||n[5]<0||n[5]>10||n[6]<0||n[6]>5)return false;
        Balance=n[0];Peaches=(int)n[1];BankCount=(int)n[2];BankUnits=n[3];bank=n[4]==1;Spins=(int)n[5];Shields=(int)n[6];CloverFreeBet=n[7];
        cycleWager=n[8];barSpins=n[9]<0?(int?)null:(int)n[9];rounds=n[10];wagered=n[11];paid=n[12];tiger=n[13];wheelBase=n[14];Recharges=(int)n[15];
        return true;
    }
    readonly Func<double> rng;

    public RicoEconomy(long balance,Func<double> random){Balance=balance;rng=random;}
    // JS Math.round: halves up.
    static long Round(double x)=>(long)Math.Floor(x+.5);
    static int Floor(double x)=>(int)Math.Floor(x);
    int Pick(int n)=>Math.Min(n-1,Floor(rng()*n));

    public sealed class Result{
        public long WinUnits;public bool Full;
        public readonly List<int> Cells=new List<int>(),Lines=new List<int>(),Peach=new List<int>();
    }
    public sealed class Die{public int Value,Index;public int[] Faces;}
    public sealed class Defense{public int Against,Cell,Replacement,Line;public int[] Before;}
    public sealed class Feature{public int Sym;public long BetUnits;public int[] Grid;public Result Res;public readonly List<List<(int cell,int sym)>> Rounds=new List<List<(int,int)>>();}
    public sealed class WheelSpin{public long BaseUnits,WinUnits;public int Index,Multiplier;}
    // One committed round: everything the presentation needs, nothing decided later.
    public sealed class Receipt{
        public int[] Grid;public Result Res;
        public long Stake,Cost,WinUnits,Net;
        public bool FreeSpin,FreeSpinAward;
        public readonly List<int> WheelLines=new List<int>(),CedarLines=new List<int>();
        public int CedarAward;
        public Feature Feature;
        // An attack: Tony's coins (units, in three claw hits), Tucker's wheel credits or Ray's shields.
        public int Villain=-1;public Die Dice;public long Stolen;public long[] Hits;public int ResourceBefore;
        public Defense Defense;
        public WheelSpin Wheel;
        // After the round.
        public int Peaches,Shields,Spins;public long CloverFreeBet,Balance;
    }

    public long Cost(long stake){
        if(CloverFreeBet!=0){if(CloverFreeBet!=stake)throw new InvalidOperationException("O giro grátis mantém a aposta que o gerou.");return 0;}
        return stake;
    }

    // ricoRound: debit, spin, open the wheel at once (the roulette screen comes later), credit.
    public Receipt Round(long stake){
        long cost=Cost(stake);
        if(cost>Balance)return null;
        var x=SpinV6(stake);
        Peaches=x.Peaches;if(x.bankSet){bank=true;BankCount=x.bankCount;BankUnits=x.bankUnits;}
        long bonus=0;
        if(wheelBase>0){x.r.Wheel=Bonus();bonus=x.r.Wheel.WinUnits;wheelBase=0;}
        var r=x.r;
        r.Stake=stake;r.Cost=cost;r.Net=r.WinUnits+bonus-(r.Villain==Tony?r.Stolen:0);
        Balance+=r.Net-cost;
        r.Peaches=Peaches;r.Shields=Shields;r.Spins=Spins;r.CloverFreeBet=CloverFreeBet;r.Balance=Balance;
        return r;
    }

    // engine.pick (version 6+): a symbol drawn alone, for the looks only (Good Luck fills its blanks with it).
    public static int Pick(Func<double> r){
        double v=r();if(v<PeachP)return Wheel;if(v<PeachP+CedarP)return Shield;
        double sum=0;foreach(int c in Cash)sum+=Weights[c];
        double x=r()*sum;foreach(int c in Cash){x-=Weights[c];if(x<=0)return c;}
        return Cash[Cash.Length-1];
    }

    // ---- engine.evaluate (version 9) ----
    public static Result Evaluate(int[] grid,long stake){
        var res=new Result();long tenths=0;var cells=new SortedSet<int>();
        for(int li=0;li<8;li++){
            var line=Lines[li];int s=grid[line[0]];
            if(Array.IndexOf(Cash,s)<0||grid[line[1]]!=s||grid[line[2]]!=s||Pays[s]<=0)continue;
            tenths+=Round(Pays[s]*10)*LineMults[li];res.Lines.Add(li);
            foreach(var c in line)cells.Add(c);
        }
        bool full=Array.IndexOf(Cash,grid[0])>=0&&Array.TrueForAll(grid,v=>v==grid[0])&&tenths>0;
        res.WinUnits=Round(stake*(double)tenths*(full?10:1)/10);res.Full=full;
        res.Cells.AddRange(cells);
        foreach(var line in Lines)if(grid[line[0]]==Wheel&&grid[line[1]]==Wheel&&grid[line[2]]==Wheel)res.Peach.Add(line[1]);
        return res;
    }

    // ---- engine.slot (version 9) ----
    double Sum(List<double> w){double s=0;foreach(var v in w)s+=v;return s;}
    List<int> Trio(){
        var pool=new List<int>(Cash);var w=pool.ConvertAll(i=>Weights[i]);var trio=new List<int>();
        for(int k=0;k<SetSize;k++){
            double r=rng()*Sum(w);int j=0;
            for(;j<pool.Count-1;j++){r-=w[j];if(r<=0)break;}
            trio.Add(pool[j]);pool.RemoveAt(j);w.RemoveAt(j);
        }
        return trio;
    }
    int FromTrio(List<int> trio){
        var w=trio.ConvertAll(i=>Inner[i]);double r=rng()*Sum(w);
        for(int j=0;j<trio.Count;j++){r-=w[j];if(r<=0)return trio[j];}
        return trio[trio.Count-1];
    }
    int PickV9(List<int> trio){double r=rng();return r<PeachP?Wheel:r<PeachP+CedarP?Shield:FromTrio(trio);}

    sealed class Slot{public int[] grid;public Result res;public Feature feature;public int peaches,bankCount;public long bankUnits,wheelUnits,winUnits;public readonly List<int> wheelLines=new List<int>();}
    Slot SlotV9(long stake,Func<bool,long> onGrid){
        var trio=Trio();var grid=new int[9];
        for(int i=0;i<9;i++)grid[i]=PickV9(trio);
        // One wheel trio at most: every wheel becomes cash, then a random line becomes the trio.
        if(Array.IndexOf(grid,Wheel)>=0){
            for(int i=0;i<9;i++)if(grid[i]==Wheel)grid[i]=FromTrio(trio);
            foreach(var c in Lines[Math.Min(7,Floor(rng()*8))])grid[c]=Wheel;
        }
        var res=Evaluate(grid,stake);
        int total=Peaches+res.Peach.Count;
        long saved=bank&&BankCount==Peaches?BankUnits:Peaches*stake;
        bool trigger=total>=PeachGoal;int remaining=trigger?total-PeachGoal:total;
        var x=new Slot{wheelUnits=trigger?saved+(PeachGoal-Peaches)*stake:0,peaches=remaining,bankCount=remaining,
            bankUnits=trigger?remaining*stake:saved+res.Peach.Count*stake};
        long barUnits=onGrid(trigger);
        if((trigger||barUnits>0)&&res.WinUnits<=0){
            // Bonus-opening spins also pay a visible capa line, never over a wheel trio.
            var free=new List<int[]>();
            foreach(var line in Lines)if(Array.TrueForAll(line,i=>grid[i]!=Wheel))free.Add(line);
            if(free.Count>0)foreach(var c in free[Math.Min(free.Count-1,Floor(rng()*free.Count))])grid[c]=Capa;
            res=Evaluate(grid,stake);
        }
        // Suspense-only villains on losing cash cells (decoration, never an attack).
        var available=new List<int>();
        for(int i=0;i<9;i++)if(!res.Cells.Contains(i)&&Array.IndexOf(Cash,grid[i])>=0)available.Add(i);
        if(available.Count>0&&rng()<SuspenseP){
            int villain=12+Math.Min(2,Floor(rng()*3)),count=Math.Min(available.Count,rng()<.3?2:1);
            for(int n=0;n<count;n++){int at=Math.Min(available.Count-1,Floor(rng()*available.Count));grid[available[at]]=villain;available.RemoveAt(at);}
            res=Evaluate(grid,stake);
        }
        if(barUnits>0){long featureBet=Math.Max(1,(long)Math.Floor(barUnits/10.0));x.feature=FeatureRound(featureBet);x.feature.BetUnits=featureBet;}
        x.grid=grid;x.res=res;
        for(int li=0;li<8;li++)if(Array.TrueForAll(Lines[li],c=>grid[c]==Wheel))x.wheelLines.Add(li);
        x.winUnits=res.WinUnits+(x.feature!=null?x.feature.Res.WinUnits:0);
        return x;
    }

    // ---- engine.feature (Good Luck round, version 9) ----
    static readonly int[] FeatureOrder={6,3,0,7,4,1,8,5,2};
    Feature FeatureRound(long stake){
        double r0=rng()*SumFirst(11),acc=r0;int sym=0;
        for(int i=0;i<11;i++){acc-=Weights[i];if(acc<=0){sym=i;break;}}
        var f=new Feature{Sym=sym,Grid=new int[9]};
        for(int i=0;i<9;i++)f.Grid[i]=-1;
        for(int round=0;round<FeatSpins&&Array.Exists(f.Grid,v=>v<0);round++){
            var result=new List<(int cell,int sym)>();
            foreach(int i in FeatureOrder)if(f.Grid[i]<0){int v=rng()<FeatureHit?sym:-1;f.Grid[i]=v;result.Add((i,v));}
            if(round==0&&Array.TrueForAll(f.Grid,v=>v<0)){
                f.Grid[4]=sym;int k=result.FindIndex(o=>o.cell==4);if(k>=0)result[k]=(4,sym);
            }
            if(round==FeatSpins-1&&!Array.Exists(Lines,l=>Array.TrueForAll(l,i=>f.Grid[i]==sym))){
                foreach(int i in Lines[1]){f.Grid[i]=sym;int k=result.FindIndex(o=>o.cell==i);if(k>=0)result[k]=(i,sym);else result.Add((i,sym));}
            }
            f.Rounds.Add(result);
        }
        f.Res=Evaluate(f.Grid,stake);
        return f;
    }
    static double SumFirst(int n){double s=0;for(int i=0;i<n;i++)s+=Weights[i];return s;}

    // ---- villain-dice.resourceDie ----
    Die ResourceDie(int stock){
        int n=Math.Min(5,Math.Max(0,stock));if(n==0)return null;
        int offset=Math.Min(n,Floor(rng()*(n+1)));var faces=new int[6];
        for(int i=0;i<6;i++)faces[i]=(i+offset)%(n+1);
        for(int i=5;i>0;i--){int j=Math.Min(i,Floor(rng()*(i+1)));(faces[i],faces[j])=(faces[j],faces[i]);}
        int index=Math.Min(5,Floor(rng()*6));
        return new Die{Value=faces[index],Faces=faces,Index=index};
    }

    // ---- circus-control-v6 (version 9) ----
    sealed class Spun{public Receipt r;public int Peaches,bankCount;public long bankUnits;public bool bankSet;}
    Spun Candidate(long stake){
        long charged=CloverFreeBet!=0?0:stake;
        long target=(long)Math.Floor(((wagered+charged)*(double)TargetMille+999)/1000);
        long budget=Math.Max(0,paid-tiger-target);
        long maxTiger=Math.Min(stake*5,Math.Min(Math.Max(0,Balance-charged),budget));
        double draw=rng();
        double tigerChance=maxTiger>=stake?.012+.07*Math.Min(1,budget/(double)(stake*40))+.22*Math.Min(1,Math.Max(0,budget-stake*60)/(double)(stake*120)):0;
        int kind=draw<tigerChance?Tony:draw<tigerChance+ResP?Tucker:draw<tigerChance+2*ResP?Ray:-1;
        if(kind<0)return null;
        int lineIndex=Math.Min(7,Floor(rng()*8));var cells=Lines[lineIndex];
        var grid=new[]{10,2,0,6,8,10,2,0,6};foreach(var c in cells)grid[c]=kind;
        int bankCount=bank?BankCount:Peaches;long bankUnits=bank?BankUnits:Peaches*stake;
        int before=Shields;
        // The shield defends against Tony and Tucker (never Ray: he steals shields).
        bool protect=before>0&&(kind==Tony||kind==Tucker&&Peaches>0);
        var res=new Result();res.Cells.AddRange(cells);res.Lines.Add(lineIndex);
        var r=new Receipt{Grid=grid,Res=res,Villain=kind};
        var x=new Spun{r=r,Peaches=Peaches,bankCount=bankCount,bankUnits=bankUnits,bankSet=true};
        if(protect){
            Shields=before-1;
            int cell=cells[1],pair=Cash5[Math.Min(2,Floor(rng()*3))];
            var crossing=Array.Find(Lines,l=>Array.IndexOf(l,cell)>=0&&Array.TrueForAll(l,i=>i==cell||Array.IndexOf(cells,i)<0));
            var spare=new List<int>();foreach(var v in Cash5)if(v!=pair)spare.Add(v);
            int next=0;var shown=new int[9];
            for(int i=0;i<9;i++)shown[i]=Array.IndexOf(cells,i)>=0?kind:Array.IndexOf(crossing,i)>=0?pair:spare[next++];
            int replacement=Cash5[Math.Min(Cash5.Length-1,Floor(rng()*Cash5.Length))];
            r.Grid=(int[])shown.Clone();r.Grid[cell]=replacement;r.Res=Evaluate(r.Grid,stake);r.WinUnits=r.Res.WinUnits;
            r.Defense=new Defense{Against=kind,Before=shown,Cell=cell,Replacement=replacement,Line=lineIndex};
        }
        if(kind==Tony){
            int ceiling=(int)Math.Min(5,maxTiger/stake);
            r.Dice=protect?null:ResourceDie(ceiling);
            long amount=(r.Dice?.Value??0)*stake;
            r.Stolen=amount;r.Hits=new[]{amount/3,amount/3,amount-2*(amount/3)};
        }else if(kind==Tucker){
            int count=Peaches;r.Dice=protect?null:ResourceDie(count);
            int stolen=r.Dice?.Value??0,remaining=count-stolen;
            r.ResourceBefore=count;r.Stolen=stolen;
            x.Peaches=remaining;x.bankCount=remaining;x.bankUnits=count>0?bankUnits-Round(bankUnits*(double)stolen/count):0;
        }else{
            r.Dice=ResourceDie(before);int stolen=r.Dice?.Value??0;
            Shields=before-stolen;r.ResourceBefore=before;r.Stolen=stolen;
        }
        return x;
    }
    // Cash in the order of the v7+ defense table: capa, moeda, diamante, coroa, baú.
    static readonly int[] Cash5={10,2,0,6,8};

    // ---- park.spinV6 (version 9) ----
    long wheelBase;
    Spun SpinV6(long stake){
        bool freeSpin=Cost(stake)==0;
        if(Spins>=10){Spins=0;cycleWager=0;barSpins=0;}
        if(barSpins==null||(Spins==9&&barSpins<22))barSpins=Spins>=9?24:Spins*3;
        var x=Spins<=9?Candidate(stake):null;
        if(x==null){
            barSpins++;
            var s=SlotV9(stake,trigger=>{
                double r=rng();int step=r>=1-BarP1?1:r>=1-BarP1-BarP2?2:0;
                int barCap=barSpins<25?Math.Min(9,(int)Math.Ceiling(barSpins.Value*9/24.0)):10;
                int cap=Math.Min(trigger?9:10,barCap);
                int next=Math.Max(Spins,Math.Min(cap,Spins+step)),delta=next-Spins;
                Spins=next;cycleWager+=delta*stake;
                return Spins==10?cycleWager:0;
            });
            var r=new Receipt{Grid=s.grid,Res=s.res,Feature=s.feature,WinUnits=s.winUnits};
            r.WheelLines.AddRange(s.wheelLines);
            for(int li=0;li<8;li++)if(Array.TrueForAll(Lines[li],c=>s.grid[c]==Shield))r.CedarLines.Add(li);
            int award=Math.Min(5-Shields,r.CedarLines.Count);
            if(Shields==5&&r.CedarLines.Count>0){CloverFreeBet=stake;r.FreeSpinAward=true;}
            Shields+=award;r.CedarAward=award;
            if(s.wheelUnits>0)wheelBase=Math.Max(1,Round(s.wheelUnits*WheelShare));
            x=new Spun{r=r,Peaches=s.peaches,bankCount=s.bankCount,bankUnits=s.bankUnits,bankSet=true};
        }
        if(freeSpin)x.r.FreeSpin=true;
        if(!x.r.FreeSpinAward)CloverFreeBet=0;
        rounds++;wagered+=x.r.FreeSpin?0:stake;paid+=x.r.WinUnits;tiger+=x.r.Villain==Tony?x.r.Stolen:0;
        return x;
    }

    // ---- park.bonus: the wheel (×2..×10 on the saved base) ----
    WheelSpin Bonus(){
        double v=rng();int i=0;
        while(i<4&&v>=WheelOdds[i])v-=WheelOdds[i++];
        int mult=WheelMults[i];var matches=new List<int>();
        for(int j=0;j<Pockets.Length;j++)if(Pockets[j]==mult)matches.Add(j);
        var w=new WheelSpin{BaseUnits=wheelBase,Multiplier=mult,Index=matches[Math.Min(matches.Count-1,Floor(rng()*matches.Count))]};
        w.WinUnits=wheelBase*mult;paid+=w.WinUnits;
        return w;
    }
}
