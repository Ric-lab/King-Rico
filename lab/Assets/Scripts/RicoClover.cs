using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// The clover free spin (ui/park/clover-free-spin.js of the web preview V-26): when a full shield
// counter meets a clover line the next spin is free at the same bet. With the game at rest, a shield
// flies from the middle cell of that line (or from the shield counter) to SPIN in 1.05 s, on a curve
// 55 px above the start, growing .75 -> 1 and turning -10 -> 10 degrees, with a #ffd85d glow
// (.park-free-clover-flight); on contact it presses SPIN, fades and shrinks to .35 in 180 ms.
// A try that cannot start waits 3 s before the next.
public sealed class RicoClover : RicoPart {
    [SerializeField] Image shield,glow;

    const float Flight=1.05f,Fade=.18f,Retry=3,Size=56;
    // [data-spin-btn] (75.89, 606.59, 238.22 x 141.9): its centre.
    static readonly Vector2 Target=new Vector2(195,677.54f);

    float flownAt=-10,nextTry=-10,impactAt=-10;
    Vector2 from;
    bool flying,due;

    // The shield is on its way (the game waits, isCeleb).
    public bool Flying=>flying;
    public float FlownAt=>flownAt;

    public override void Bind(RicoGame owner){base.Bind(owner);RicoUI.Show(shield,false);RicoUI.Show(glow,false);}

    // Starts a flight from the shield in `cell` (-1: the shield counter) unless one ran in the last 3 s.
    public bool Request(float now,int cell){
        if(flying||now<nextTry)return false;
        nextTry=now+Retry;flying=true;due=true;flownAt=now;impactAt=-10;
        from=game.Specials.ShieldAt(cell);
        return true;
    }
    // True once, when the shield touches SPIN.
    public bool Impact(float now){
        if(!due||now<flownAt+Flight)return false;
        due=false;flying=false;impactAt=flownAt+Flight;
        return true;
    }

    public void Paint(float now){
        float t=(now-flownAt)/Flight,k=(now-impactAt)/Fade;
        bool on=flying||impactAt>=0&&k<1;
        RicoUI.Show(shield,on);RicoUI.Show(glow,on);
        if(!on)return;
        // One cubic-bezier(.25, .1, .5, 1) over the whole flight; the keyframes follow a quadratic curve.
        float e=Bezier(.25f,.1f,.5f,1,Mathf.Clamp01(t)),v=1-e;
        Vector2 ctrl=new Vector2((from.x+Target.x)/2,from.y-55);
        Vector2 at=v*v*from+2*v*e*ctrl+e*e*Target;
        float scale=.75f+.25f*e,turn=-10+20*e,alpha=Mathf.Min(1,e*12);
        if(impactAt>=0){float f=Mathf.Clamp01(k);alpha=1-f;scale*=1-.65f*f;}
        float s=Size*scale;
        // drop-shadow(0 0 9px #ffd85d): the blurred silhouette, 24 px of room around the 56 px box.
        RicoUI.Place(glow,at.x,at.y,s*346/250f,s*346/250f,turn);glow.color=new Color(1,216/255f,93/255f,alpha);
        RicoUI.Place(shield,at.x,at.y,s,s,turn);shield.color=new Color(1,1,1,alpha);
    }
}
