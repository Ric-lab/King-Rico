using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

// A stroked SVG path as a Unity UI graphic: the outline of the SPIN cap that fills while SPIN is held
// (.park-spin-hold-line, stroke-dasharray 100 with pathLength 100). The rect is the SVG viewBox. The
// mesh is a strip along the path, `pad` SVG units to each side, built once; Rico/UIStroke draws the
// line up to `Fraction` of the length with round caps and its glow.
[RequireComponent(typeof(CanvasRenderer))]
public sealed class RicoStroke : MaskableGraphic {
    // Absolute M, L, Q and Z commands only, as in Fortune Circus.dc.html.
    [SerializeField] string path="M138 3 Q177 3 205 8 Q223 10 229 27 L248 83 Q251 92 237 95 Q139 111 40 96 Q26 94 28 84 L48 26 Q53 10 72 8 Q107 3 138 3Z";
    [SerializeField] Vector2 viewBox=new Vector2(277,107);
    [SerializeField] float pad=6;
    readonly List<Vector2> points=new List<Vector2>();
    readonly List<float> lengths=new List<float>();
    Material own;float fraction=-1;

    public float Length{get{Points();return lengths[lengths.Count-1];}}

    // Shows the line drawn up to f (0..1) of the path; a negative f hides it.
    public float Fraction{
        set{
            if(value==fraction)return;fraction=value;
            enabled=value>0;
            if(value>0)Own().SetFloat("_Len",value*Length);
        }
    }
    Material Own(){
        if(own==null){own=new Material(material);own.SetFloat("_Total",Length);material=own;}
        return own;
    }

    void Points(){
        if(points.Count>0)return;
        var tok=System.Text.RegularExpressions.Regex.Replace(path,"([A-Za-z])"," $1 ").Replace(","," ")
            .Split(new[]{' '},System.StringSplitOptions.RemoveEmptyEntries);
        Vector2 at=Vector2.zero,start=Vector2.zero;char cmd='M';
        float N(ref int k)=>float.Parse(tok[k++],System.Globalization.CultureInfo.InvariantCulture);
        for(int k=0;k<tok.Length;){
            string t=tok[k];
            if(char.IsLetter(t[0])){cmd=t[0];k++;}
            if(cmd=='Z'){Add(start);at=start;continue;}
            if(cmd=='M'){at=start=new Vector2(N(ref k),N(ref k));Add(at);cmd='L';continue;}
            if(cmd=='L'){at=new Vector2(N(ref k),N(ref k));Add(at);continue;}
            if(cmd=='Q'){
                var c=new Vector2(N(ref k),N(ref k));var end=new Vector2(N(ref k),N(ref k));
                for(int i=1;i<=32;i++){float u=i/32f;Add((1-u)*(1-u)*at+2*(1-u)*u*c+u*u*end);}
                at=end;continue;
            }
            throw new System.Exception("RicoStroke: unsupported path command "+cmd);
        }
    }
    void Add(Vector2 p){
        if(points.Count>0&&(p-points[points.Count-1]).sqrMagnitude<1e-6f)return;
        lengths.Add(points.Count==0?0:lengths[lengths.Count-1]+(p-points[points.Count-1]).magnitude);
        points.Add(p);
    }

    protected override void OnPopulateMesh(VertexHelper vh){
        vh.Clear();Points();
        var r=rectTransform.rect;
        Vector2 Map(Vector2 p)=>new Vector2(r.xMin+p.x/viewBox.x*r.width,r.yMax-p.y/viewBox.y*r.height);
        int n=points.Count;float total=lengths[n-1];
        void Pair(Vector2 p,Vector2 normal,float s){
            var v=UIVertex.simpleVert;v.color=color;
            v.position=Map(p+normal*pad);v.uv0=new Vector4(s,pad,0,0);vh.AddVert(v);
            v.position=Map(p-normal*pad);v.uv0=new Vector4(s,-pad,0,0);vh.AddVert(v);
        }
        Vector2 Dir(int i)=>(points[Mathf.Min(i+1,n-1)]-points[Mathf.Max(i-1,0)]).normalized;
        Vector2 Normal(Vector2 d)=>new Vector2(-d.y,d.x);
        // Round cap room before the start and after the end.
        Vector2 d0=Dir(0),d1=Dir(n-1);
        Pair(points[0]-d0*pad,Normal(d0),-pad);
        for(int i=0;i<n;i++)Pair(points[i],Normal(Dir(i)),lengths[i]);
        Pair(points[n-1]+d1*pad,Normal(d1),total+pad);
        for(int i=0;i<n+1;i++){int a=i*2;vh.AddTriangle(a,a+1,a+3);vh.AddTriangle(a,a+3,a+2);}
    }
}
