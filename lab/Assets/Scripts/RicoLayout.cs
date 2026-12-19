using UnityEngine;

// Geometry and styles of the web preview V-23, in design pixels of the 390 x 844 layout (y down).
public static class RicoLayout {
    public const int Width=390,Height=844;
    // Reels: cell size and pitch, the visible window and the payline centers.
    public const float CellW=103.01f,CellH=99.16f,RowPitch=127.945f,ColPitch=132.695f;
    public const float BlurPadX=6,BlurPadY=26;   // Tools/bake.py BLUR_PAD
    public const float ReelTop=183.31f,ReelBottom=567.15f;
    public static readonly float[] LineX={62.31f,195f,327.7f},LineY={247.04f,377.73f,504.68f};
    public static readonly float[] CellX={10.8f,143.5f,276.19f};
    public const float CellY0=197.71f;
    // Keys: SPIN at (SpinX, SpinY) scaled by SpinK; the bet keys are scaled by BetK.
    public const float SpinX=75.89f,SpinY=606.59f,SpinK=238.22f/277;
    public const float BetK=77.4f/90;
    // The counter icon and count sit 7 px higher than the web so they are centred in the medallion face.
    public const float CounterLift=7;
    // The sky canvases are 453 x 260 stage units shown at 0.86 from (0.21, 7.73).
    public const float Sk=389.58f/453,Sx=.21f,Sy=7.73f;
    public static Vector4 SkyClip=>new Vector4(Sx,Sy,Sx+453*Sk,Sy+260*Sk);

    // Center of grid cell c in stage units (fxHost of circus-aaa-fx.js).
    public static Vector2 CellCenter(int c)=>new Vector2(78+(c%3)*148,260+(c/3)*134);

    public static Color Hex(string s,float a=1){
        int v=System.Convert.ToInt32(s,16);
        return new Color((v>>16&255)/255f,(v>>8&255)/255f,(v&255)/255f,a);
    }
    // Brazilian money format of a value in cents: 5.050 or 5,23.
    public static string Money(int number,bool cents)=>(number/100m).ToString(cents?"#,0.00":"#,0.##",System.Globalization.CultureInfo.InvariantCulture).Replace(',','_').Replace('.',',').Replace('_','.');
    // CSS cubic-bezier(x1, y1, x2, y2) timing function at progress t.
    public static float Bezier(float x1,float y1,float x2,float y2,float t){
        t=Mathf.Clamp01(t);if(t==0||t==1)return t;
        float u=t;
        for(int i=0;i<8;i++){
            float x=Cubic(x1,x2,u)-t,dx=3*(1-u)*(1-u)*x1+6*(1-u)*u*(x2-x1)+3*u*u*(1-x2);
            if(Mathf.Abs(x)<1e-5f)break;
            if(Mathf.Abs(dx)<1e-6f)break;
            u=Mathf.Clamp01(u-x/dx);
        }
        // Bisection when Newton stalls on a flat part of the curve.
        if(Mathf.Abs(Cubic(x1,x2,u)-t)>1e-4f){float lo=0,hi=1;for(int i=0;i<30;i++){u=(lo+hi)/2;if(Cubic(x1,x2,u)<t)lo=u;else hi=u;}}
        return Cubic(y1,y2,u);
    }
    static float Cubic(float a,float b,float u)=>3*(1-u)*(1-u)*u*a+3*(1-u)*u*u*b+u*u*u;
    public static float EaseInOut(float t)=>Bezier(.42f,0,.58f,1,t);
    public static float Smooth(float t){t=Mathf.Clamp01(t);return t*t*(3-2*t);}
    public static Vector2 Rot(Vector2 v,float a){float c=Mathf.Cos(a),s=Mathf.Sin(a);return new Vector2(v.x*c-v.y*s,v.x*s+v.y*c);}

    // A CSS plate drawn by Plate.shader: gradient, gold edge, lip, shine and shade.
    public struct Look{public Color top,mid,bot,edge,lip;public float stop,radius,border,lipH,shine,shade,mode,radial,ring;public Vector4 ellipse;}
    public static readonly Look PillLook=new Look{top=new Color(.29f,.063f,.455f,.96f),mid=new Color(.2f,.04f,.33f,.97f),bot=new Color(.125f,.024f,.22f,.98f),stop=.5f,edge=Hex("ffe074"),lip=Hex("7a3e06"),radius=99,border=2,lipH=4,shine=.48f,shade=.62f};
}
