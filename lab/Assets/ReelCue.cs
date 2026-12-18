using UnityEngine;

public partial class RicoSlot {
    public enum Cue { None, Star, Danger }
    Cue cue;
    public static Cue PairCue(int[] grid){
        // Only compare visible pairs, including the two diagonals.
        Cue result=Cue.None;
        for(int i=0;i<5;i++){
            int a=grid[i==4?6:paths[i,0]], b=grid[paths[i,1]];
            if(a==11||b==11||(a!=b&&a!=9&&b!=9))continue;
            if(a==b&&a>=12&&a<=14)return Cue.Danger;
            result=Cue.Star;
        }
        return result;
    }
    // Generate the three reusable transparent layers once, without imported sprites.
    static Texture2D CueTexture(string key){
        const int n=96;
        var t=new Texture2D(n,n,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};
        var px=new Color32[n*n];
        bool red=key=="danger";
        Color edge=red?Hex("C0002B"):Hex("EA8100"), core=red?Hex("FF334B"):Hex("FFFEDA");
        for(int j=0;j<n;j++)for(int i=0;i<n;i++){
            float x=Mathf.Abs((2*i+1f)/n-1),y=Mathf.Abs((2*j+1f)/n-1);
            float r=Mathf.Sqrt(x*x+y*y);
            if(key=="glow"){
                float d=Mathf.Min(1-x,(1-y)*3);
                px[j*n+i]=new Color(1,1,1,.085f+.72f*Mathf.Exp(-d*8));
                continue;
            }
            float u=Mathf.Max(0,x+y-.76f);
            float dShape=red?Mathf.Sqrt((x-y)*(x-y)+u*u)-.205f:
                Mathf.Sqrt(x)+Mathf.Sqrt(y)-.94f;
            Color c=Color.Lerp(core,edge,Mathf.SmoothStep(0,1,(dShape+.18f)*5f));
            c.a=Mathf.Max(Mathf.Clamp01(-dShape*35),.67f*Mathf.Pow(Mathf.Clamp01(1-r),2));
            px[j*n+i]=c;
        }
        t.SetPixels32(px);t.Apply(false,true);return t;
    }
    void DrawCue(float age,float remaining,float width){
        float x=195+width;
        float a=Mathf.Clamp01(age*10)*Mathf.Clamp01(remaining*9);
        Color glow=cue==Cue.Danger?Hex("FF2542"):Hex("FFBD18");
        glow.a=a*(.85f+.12f*Mathf.Sin(age*9));
        Draw("glow",x,375,width,384,glow);
        for(int i=0;i<14;i++){
            float p=Mathf.Repeat(age/.68f+i*.381966f,1);
            float y=210+(i*97%310)+57*(.5f-p);
            float size=Mathf.Min(32,width*.25f)*(.78f+.22f*Mathf.Sin(Mathf.PI*p));
            float side=(i%2==0?-1:1)*(width*.5f-size*.49f+2*Mathf.Sin(i+5*p));
            Draw(cue==Cue.Danger?"danger":"spark",x+side,y,size,size,
                 new Color(1,1,1,a*Mathf.Sin(p*Mathf.PI)));
        }
    }
}
