using TMPro;
using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// The Good Luck round (Fortune Circus startPeachFeature, startFeature, respin, endFeature, with the
// ui/park/goodluck-energy.js charges), played from the receipt the economy already settled: one bet, the
// base grid shown at once (no reel run before it), the pink GOOD LUCK! banner, a blank grid and up to five
// respins of the open cells, each started by a charge of the Good Luck bar pressing SPIN; matching cells
// lock (green ring) and the round pays when the five charges are spent or the grid is full.
public sealed class RicoLuck : RicoPart {
    [Header("GOOD LUCK! banner (featBanner)")]
    [SerializeField] Image plate,shadow,glow;
    [SerializeField] TMP_Text text,textShadow;

    // Timeline (s): banner 300 ms after the opening, blank grid 1.3 s later, the first charge 900 ms after;
    // a charge strikes SPIN 640 ms after it starts and releases it 220 ms later, when the respin starts.
    const float BannerAt=.3f,BlankAt=1.6f,FirstCharge=2.5f,Flight=.64f,Release=.22f,EndGap=.26f,Fill=1.8f;
    // Banner box in design px (stage 155 x 103.2 at Sk), centred at stage (226.5, 330).
    const float BannerW=133.4f,BannerH=88.85f,BannerX=195.2f,BannerY=291.8f;

    RicoEconomy.Receipt receipt;
    RicoEconomy.Feature feature;
    float openAt=-10,chargeAt=-10,hitAt=-10,releaseAt=-10,respinAt=-10,endAt=-10,paidAt=-10,fillAt=-10;
    bool bannered,blank,hit,released,rolling,paid;
    int round,left,landed;
    readonly int[] grid=new int[9];
    readonly float[] since=new float[9];
    // Cells locked by a respin, and blank cells at rest (bit per cell).
    public int Locked{get;private set;}
    public int Empty{get;private set;}
    int target;   // the cells of the respin in play (bit per cell)
    float fillFrom=10,fillTo=10,fillAt0=-10;

    // From the opening until the blanks are filled after the prize.
    public bool Active=>openAt>=0;
    // The cells show the Good Luck grid (blank and locked overlays) between the blank grid and the payout.
    public bool Showing=>Active&&blank&&!paid;
    public int Round=>round;
    public float Since(int cell)=>since[cell];
    public int Shown(int cell)=>grid[cell];
    public float PaidAt=>paidAt;

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        var look=new Look{top=Hex("ff6aa2"),mid=Color.Lerp(Hex("ff6aa2"),Hex("c2185b"),.5f),bot=Hex("c2185b"),stop=.5f,edge=Hex("ffd257"),
            lip=new Color(0,0,0,0),radius=20*Sk,border=4*Sk};
        plate.material=RicoHud.PlateMaterial(plate.material,look,BannerW,BannerH);
        Show(false);
    }
    void Show(bool on){foreach(var g in new Graphic[]{plate,shadow,glow,text,textShadow})RicoUI.Show(g,on);}

    // _parkBeginGoodLuck: the debit and the base grid are already on the board; the round opens now.
    public void Begin(RicoEconomy.Receipt r,float now){
        receipt=r;feature=r.Feature;openAt=now;bannered=blank=hit=released=rolling=paid=false;
        round=0;left=5;Locked=Empty=target=0;landed=0;
        chargeAt=now+FirstCharge;hitAt=releaseAt=respinAt=endAt=paidAt=fillAt=-10;
        fillFrom=fillTo=10;fillAt0=-10;
        System.Array.Copy(r.Grid,grid,9);
        game.Sound.Jingle(true);game.Sound.Hap(RicoSound.Feature);game.Shake(now);
        // The respins' sound renders while the round opens: open columns and the ones that lock a cell.
        var plans=new System.Collections.Generic.List<(RicoTape,int)>();
        foreach(var res in feature.Rounds){
            int cols=0,good=0;
            foreach(var (cell,sym) in res){cols|=1<<cell%3;if(sym>=0)good|=1<<cell%3;}
            var tape=new RicoTape();tape.PlanFeature(game.Turbo,cols);plans.Add((tape,good));
        }
        game.Sound.PrepareLuck(plans);
    }

    // The Good Luck bar: 10 at the opening, each charge pours 2 out in 650 ms ease-in-out, empty after.
    public float Meter(float now){
        float u=Mathf.Clamp01((now-fillAt0)/.65f);
        return Mathf.Lerp(fillFrom,fillTo,EaseInOut(u))/10;
    }

    // The round's clock: called by RicoGame each frame while Active.
    public void Step(float now){
        if(!Active)return;
        float t=now-openAt;
        if(!bannered&&t>=BannerAt){bannered=true;game.Sound.Jingle(false);}
        if(!blank&&t>=BlankAt){
            // startFeature: the blank grid and sfxFeature, with a shake.
            blank=true;for(int i=0;i<9;i++){grid[i]=-1;since[i]=now;}
            game.ShowLuckGrid(grid);
            game.Sound.FeatureSound();game.Shake(now);
        }
        // A charge (peachPress): the bar pours 2 out, the bolt strikes SPIN 640 ms later (RicoStorm), SPIN
        // is held 220 ms and the respin starts.
        if(chargeAt>0&&now>=chargeAt){
            chargeAt=-10;fillFrom=left*2;fillTo=Mathf.Max(0,left-1)*2;fillAt0=now;left--;
            hitAt=now+Flight;hit=released=false;
            // The lightning in the color leaving the bar (colorAt(from / 10)) and its crackle, timed to the strike.
            game.Storm.Strike(now,fillFrom/10);game.Sound.Lightning();
        }
        if(hitAt>0&&!hit&&now>=hitAt){hit=true;releaseAt=now+Release;game.LuckPress(now,true);}
        if(hit&&!released&&now>=releaseAt){released=true;hitAt=-10;game.LuckPress(now,false);StartRespin(now);}
        if(rolling){
            float ms=(now-respinAt)*1000;
            var tape=game.Reels.Tape;
            for(int col=0;col<3;col++){
                if((landed&1<<col)!=0||!tape.Moves(col)||ms<tape.LandAt(col))continue;
                landed|=1<<col;
                // onDone: the column's cells take their result; matches lock (hap 'lock').
                bool locked=false;
                foreach(var (cell,sym) in feature.Rounds[round-1]){
                    if(cell%3!=col)continue;
                    grid[cell]=sym;since[cell]=now;
                    if(sym>=0){Locked|=1<<cell;locked=true;}
                }
                if(locked)game.Sound.Hap(RicoSound.Lock);
            }
            if(ms>=tape.End+EndGap*1000){
                rolling=false;game.LuckRolled(grid);
                // _respinEnd: another charge 500 ms later (225 in turbo), or the payout 700 ms later.
                if(left>0&&Locked!=511)chargeAt=now+(game.Turbo?.225f:.5f);
                else endAt=now+.7f;
            }
        }
        Empty=0;
        int spinning=Spinning;
        if(blank&&!paid)for(int i=0;i<9;i++)if(grid[i]<0&&(spinning&1<<i)==0)Empty|=1<<i;
        if(endAt>0&&now>=endAt){
            endAt=-10;paid=true;paidAt=now;fillTo=fillFrom=0;fillAt0=now;
            game.LuckPay(receipt,grid,now);
            // A big prize flies first (RicoFlight): the fill waits for the plane (AfterFlight).
            fillAt=game.Flying?-10:now+RicoGame.PrizeSeconds+Fill;
        }
        if(fillAt>0&&now>=fillAt){
            // after(): the blanks get random symbols and the King rests; the next auto round may start.
            fillAt=-10;openAt=-10;Locked=Empty=0;
            game.LuckFilled(now);
        }
    }
    // dismissWin after the flight: after() runs, the blanks fill 1.8 s later.
    public void AfterFlight(float now){if(Active&&paid)fillAt=now+Fill;}
    void StartRespin(float now){
        var res=feature.Rounds[round];round++;
        int cols=0;target=0;
        var next=(int[])grid.Clone();
        foreach(var (cell,sym) in res){cols|=1<<cell%3;target|=1<<cell;next[cell]=sym;}
        respinAt=now;rolling=true;landed=0;
        game.LuckRespin(next,cols,round-1,now);
    }
    // The cells still spinning (bit per cell): the open cells of a column until it rests.
    public int Spinning{get{
        if(!rolling)return 0;
        int m=0;for(int i=0;i<9;i++)if((target&1<<i)!=0&&(landed&1<<i%3)==0)m|=1<<i;
        return m;
    }}

    // featBanner: 1600 ms, cubic-bezier(.3,.8,.3,1) over keyframes 0 (260% above, .6, clear), .28 (1.12),
    // .4 (1), .8 (1), 1 (1.4, clear).
    public void Paint(float now){
        float t=now-openAt-BannerAt;
        bool on=Active&&t>=0&&t<1.6f;
        Show(on);
        if(!on)return;
        float p=Bezier(.3f,.8f,.3f,1,t/1.6f),lift,scale,alpha;
        if(p<.28f){float u=p/.28f;lift=-2.1f*(1-u);scale=.6f+.52f*u;alpha=u;}
        else if(p<.4f){float u=(p-.28f)/.12f;lift=0;scale=1.12f-.12f*u;alpha=1;}
        else if(p<.8f){lift=0;scale=1;alpha=1;}
        else{float u=(p-.8f)/.2f;lift=0;scale=1+.4f*u;alpha=1-u;}
        float x=BannerX,y=BannerY+lift*BannerH;
        // box-shadow 0 10px 30px rgba(0,0,0,.55), 0 0 40px rgba(255,200,80,.6) (RicoBuilder.RectBlur sprites).
        Place(shadow,x,y+10*Sk*scale,BannerW+2*BlurPad(15*Sk),BannerH+2*BlurPad(15*Sk),scale,new Color(0,0,0,.55f*alpha));
        Place(glow,x,y,BannerW+2*BlurPad(20*Sk),BannerH+2*BlurPad(20*Sk),scale,new Color(1,200/255f,80/255f,.6f*alpha));
        Place(plate,x,y,BannerW+48,BannerH+48,scale,new Color(1,1,1,alpha));
        // text-shadow 0 3px 0 rgba(120,0,40,.6).
        Place(textShadow,x,y+3*Sk*scale,BannerW,BannerH,scale,new Color(120/255f,0,40/255f,.6f*alpha));
        Place(text,x,y,BannerW,BannerH,scale,new Color(1,1,1,alpha));
    }
    // The RectBlur sprites reach three sigmas (half the CSS blur) past the box.
    public static float BlurPad(float sigma)=>3*sigma;
    static void Place(Graphic g,float x,float y,float w,float h,float k,Color c){
        RicoUI.Place(g,x,y,w,h);g.rectTransform.localScale=new Vector3(k,k,1);g.color=c;
    }
}
