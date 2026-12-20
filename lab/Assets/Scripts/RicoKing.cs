using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// King Rico above the reels, as KingRico.dc.html plays him in the slot (violet-v3 drawings):
// moods pick a full drawing and a body pose (lift, turn, squash) every frame; a new drawing
// dissolves over the old one (55 ms, 28 ms for the eyelids); the pose eases toward its target
// (exponential, 18 / s). The registration breathes (krKingBreathe, spin-v7.css).
public sealed class RicoKing : RicoPart {
    public const int Idle=0,Root=1,Happy=2,Sad=3,Surprise=4,Cheer=5;
    [SerializeField] Image body,fade;
    [SerializeField] Sprite master,blink,wink,look,happy,sad,surprised,cheerRise,cheer,cheerFall,land;
    int mood;float moodAt;
    int stopColumn=-1;float stopAt;
    Sprite current;float fadeAt=-10,fadeFor=.055f;
    float y,r,sx=1,sy=1,last=-1;

    public int Mood=>mood;
    // The big win flight takes him off the stage (bigwin-flight.js hides the mascot) and starts its jumper
    // from the drawing he shows.
    public bool Hidden;
    public Sprite Current=>current??master;
    // A new reaction restarts its clock, also for the same mood (kingKey).
    public void Play(int m,float now){mood=m;moodAt=now;stopColumn=-1;}
    // A reel locked while he watches: his gaze moves to the next column with a small nod.
    public void ReelStop(int column,float now){if(mood==Root){stopColumn=column;stopAt=now;}}

    struct Pose{public Sprite f;public float y,r,sx,sy;}
    static float Pulse(float u,float start,float duration)=>Mathf.Sin(Mathf.PI*Mathf.Min(1,Mathf.Max(0,(u-start)/duration)));

    // KingRico.dc.html pose(t, u, mood): u is the time in the mood, `remaining` the cells still moving.
    Pose At(float t,float u,int m,int remaining){
        var q=new Pose{f=master,sx=1,sy=1};
        if(m==Idle){
            // Two normal blinks, then a gentle one-eye wink.
            float p=u%4.8f;int cycle=Mathf.FloorToInt(u/4.8f);
            if(p>4.55f&&p<(cycle%3==2?4.75f:4.69f))q.f=cycle%3==2?wink:blink;
        }else if(m==Root){
            q.f=look;
            float lean=1-Mathf.Pow(1-Mathf.Min(1,u/.32f),3);
            int column=stopColumn>=0?Mathf.Min(2,stopColumn+1):remaining>6?0:remaining>3?1:2;
            float beat=stopColumn>=0?Mathf.Max(0,t-stopAt):1;
            float nod=Mathf.Sin(Mathf.Min(1,beat/.19f)*Mathf.PI),breath=Mathf.Sin(u*3.8f);
            q.y=lean*(5+breath*1.8f+nod*6);
            q.sx=1+lean*(.016f+.014f*nod);q.sy=1-lean*(.019f+.019f*nod);
            q.r=(column-1)*2.9f*lean;
        }else if(m==Happy){
            // Compress, raise the hand, then settle into the smile.
            float dip=Pulse(u,0,.1f),lift=Pulse(u,.1f,.43f),landing=Pulse(u,.53f,.16f),after=Pulse(u,.69f,.31f);
            q.f=u<.08f?happy:u<.19f?cheerRise:u<.40f?cheer:u<.54f?cheerFall:happy;
            q.y=6*dip-19*lift+5*landing-5*after;
            q.r=-3.1f*lift+1.4f*landing-.8f*after;
            q.sx=1+.038f*(dip+landing)-.024f*lift;q.sy=1-.04f*(dip+landing)+.032f*lift;
        }else if(m==Sad){
            if(u>=.56f)return At(t,u-.56f,Idle,remaining);
            q.f=sad;float h=Mathf.Sin(u/.56f*Mathf.PI);
            q.y=4.5f*h;q.sx=1+.026f*h;q.sy=1-.032f*h;q.r=1.2f*h;
        }else if(m==Surprise){
            q.f=surprised;float h=Mathf.Sin(Mathf.Min(1,u/.30f)*Mathf.PI);
            q.r=-2.2f*Mathf.Max(0,1-u/.32f);q.y=-8*h;q.sx=1-.035f*h;q.sy=1+.048f*h;
        }else if(m==Cheer){
            float p=u%1.25f/1.25f;
            if(p<.15f){q.f=land;float sq=Mathf.Sin(p/.15f*Mathf.PI);q.y=4*sq;q.sx=1+.04f*sq;q.sy=1-.045f*sq;}
            else if(p<.64f){
                float a=(p-.15f)/.49f;
                q.f=a<.22f?cheerRise:a<.7f?cheer:cheerFall;
                float arc=Mathf.Sin(a*Mathf.PI);
                q.y=-65*arc;q.sx=1-.03f*arc;q.sy=1+.04f*arc;
            }else{
                q.f=p<.78f?land:happy;
                if(p<.78f){float sq=Mathf.Sin((p-.64f)/.14f*Mathf.PI);q.y=4*sq;q.sx=1+.04f*sq;q.sy=1-.045f*sq;}
            }
        }
        return q;
    }

    public void Paint(float now,int remaining){
        var q=At(now,Mathf.Max(0,now-moodAt),mood,remaining);
        if(q.f!=current){
            if(current!=null){
                bool eyelid=q.f==blink||q.f==wink||current==blink||current==wink;
                fade.sprite=current;fadeAt=now;fadeFor=eyelid?.028f:.055f;
            }
            current=q.f;body.sprite=q.f;
        }
        float dt=last<0?0:Mathf.Min(.05f,Mathf.Max(0,now-last));last=now;
        float a=1-Mathf.Exp(-dt*18);
        y+=(q.y-y)*a;r+=(q.r-r)*a;sx+=(q.sx-sx)*a;sy+=(q.sy-sy)*a;
        // The old drawing above the new one, fading out ease-in-out.
        float f=(now-fadeAt)/fadeFor;
        RicoUI.Show(body,!Hidden);RicoUI.Show(fade,f<1&&!Hidden);
        if(f<1)fade.color=new Color(1,1,1,1-EaseInOut(f));
        // krKingBreathe: 3.4 s ease-in-out, translateY(-14 -> -16.5) scale(1.38 -> 1.392, 1.398) from the top.
        float phase=now%3.4f/3.4f,breathe=EaseInOut(phase<.5f?phase*2:2-phase*2);
        float kw=203.48f*(1+.0087f*breathe),kh=204.34f*(1+.013f*breathe),top=44.76f-2.15f*breathe;
        // The body turns and squashes around 50% 92% of the drawing; 512 drawing px span its height.
        Stand(body.rectTransform,top,kw,kh);Stand(fade.rectTransform,top,kw,kh);
    }
    void Stand(RectTransform rt,float top,float kw,float kh){
        RicoUI.Place(rt,193.71f,top+.92f*kh+y*kh/512,kw,kh,r);
        rt.localScale=new Vector3(sx,sy,1);
    }
}
