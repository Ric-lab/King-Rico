using System;
using System.Collections.Generic;
using UnityEngine;

namespace KingRico.Procedural {
    // Solid 3D lettering straight from a TrueType font: reads the glyph outlines (quadratic contours),
    // flattens the curves, joins holes to their outer contour, triangulates the caps and extrudes the walls
    // with a front bevel. Submeshes: 0 front face, 1 bevel, 2 walls and back.
    public class FontMesh {
        readonly byte[] f;
        readonly Dictionary<string,int> tables=new();
        readonly int unitsPerEm,locFormat,numGlyphs,numHMetrics;
        readonly Dictionary<int,int> cmap=new();

        public FontMesh(byte[] ttf){
            f=ttf;
            int n=U16(4);
            for(int i=0;i<n;i++){int r=12+16*i;tables[System.Text.Encoding.ASCII.GetString(f,r,4)]=(int)U32(r+8);}
            unitsPerEm=U16(tables["head"]+18);locFormat=S16(tables["head"]+50);
            numGlyphs=U16(tables["maxp"]+4);numHMetrics=U16(tables["hhea"]+34);
            ReadCmap();
        }
        int U16(int o)=>(f[o]<<8)|f[o+1];
        int S16(int o)=>(short)((f[o]<<8)|f[o+1]);
        uint U32(int o)=>(uint)((f[o]<<24)|(f[o+1]<<16)|(f[o+2]<<8)|f[o+3]);

        void ReadCmap(){
            int c=tables["cmap"],count=U16(c+2),best=-1;
            for(int i=0;i<count;i++){
                int pid=U16(c+4+8*i),eid=U16(c+6+8*i);int off=(int)U32(c+8+8*i);
                if(U16(c+off)==4&&(pid==3&&eid==1||pid==0))best=c+off;
            }
            if(best<0)throw new Exception("FontMesh: no format 4 cmap");
            int seg=U16(best+6)/2;
            int ends=best+14,starts=ends+seg*2+2,deltas=starts+seg*2,ranges=deltas+seg*2;
            for(int s=0;s<seg;s++){
                int end=U16(ends+s*2),start=U16(starts+s*2),delta=S16(deltas+s*2),ro=U16(ranges+s*2);
                for(int ch=start;ch<=end&&ch!=0xFFFF;ch++){
                    int g;
                    if(ro==0)g=(ch+delta)&0xFFFF;
                    else{int a=ranges+s*2+ro+(ch-start)*2;g=U16(a);if(g!=0)g=(g+delta)&0xFFFF;}
                    cmap[ch]=g;
                }
            }
        }
        int Advance(int g)=>U16(tables["hmtx"]+4*Math.Min(g,numHMetrics-1));
        int GlyphOffset(int g,out int length){
            int l=tables["loca"];int a,b;
            if(locFormat==0){a=U16(l+g*2)*2;b=U16(l+g*2+2)*2;}else{a=(int)U32(l+g*4);b=(int)U32(l+g*4+4);}
            length=b-a;return tables["glyf"]+a;
        }

        // Outline of one glyph as closed polylines in font units.
        List<List<Vector2>> Outline(int g,int steps,Vector2 shift){
            var result=new List<List<Vector2>>();
            int o=GlyphOffset(g,out int len);if(len==0)return result;
            int contours=S16(o);
            if(contours<0){
                // Composite: components placed by x/y offsets (scales are not used by this font's Latin set).
                int p=o+10;bool more=true;
                while(more){
                    int flags=U16(p),glyph=U16(p+2);p+=4;
                    int dx,dy;
                    if((flags&1)!=0){dx=S16(p);dy=S16(p+2);p+=4;}else{dx=(sbyte)f[p];dy=(sbyte)f[p+1];p+=2;}
                    if((flags&8)!=0)p+=2;else if((flags&0x40)!=0)p+=4;else if((flags&0x80)!=0)p+=8;
                    result.AddRange(Outline(glyph,steps,shift+new Vector2(dx,dy)));
                    more=(flags&0x20)!=0;
                }
                return result;
            }
            int q=o+10;var endPts=new int[contours];
            for(int i=0;i<contours;i++){endPts[i]=U16(q);q+=2;}
            int pts=contours>0?endPts[contours-1]+1:0;
            int ins=U16(q);q+=2+ins;
            var fl=new byte[pts];
            for(int i=0;i<pts;i++){byte b=f[q++];fl[i]=b;if((b&8)!=0){int rep=f[q++];for(int k=0;k<rep&&i+1<pts;k++)fl[++i]=b;}}
            var xs=new int[pts];var ys=new int[pts];int x=0,y=0;
            for(int i=0;i<pts;i++){
                byte b=fl[i];
                if((b&2)!=0){int d=f[q++];x+=(b&16)!=0?d:-d;}else if((b&16)==0){x+=S16(q);q+=2;}
                xs[i]=x;
            }
            for(int i=0;i<pts;i++){
                byte b=fl[i];
                if((b&4)!=0){int d=f[q++];y+=(b&32)!=0?d:-d;}else if((b&32)==0){y+=S16(q);q+=2;}
                ys[i]=y;
            }
            int s0=0;
            for(int c=0;c<contours;c++){
                int e=endPts[c];int count=e-s0+1;
                var on=new List<(Vector2 p,bool on)>();
                for(int i=0;i<count;i++)on.Add((new Vector2(xs[s0+i],ys[s0+i])+shift,(fl[s0+i]&1)!=0));
                // Expand implied on-curve points between two off-curve points.
                var full=new List<(Vector2 p,bool on)>();
                for(int i=0;i<count;i++){
                    var a=on[i];var b=on[(i+1)%count];full.Add(a);
                    if(!a.on&&!b.on)full.Add(((a.p+b.p)/2,true));
                }
                int startIdx=full.FindIndex(v=>v.on);if(startIdx<0){s0=e+1;continue;}
                var poly=new List<Vector2>();int m=full.Count;
                for(int i=0;i<m;i++){
                    var a=full[(startIdx+i)%m];
                    if(!a.on)continue;
                    poly.Add(a.p);
                    var b=full[(startIdx+i+1)%m];
                    if(!b.on){
                        var c2=full[(startIdx+i+2)%m];
                        for(int k=1;k<steps;k++){float t=k/(float)steps;poly.Add((1-t)*(1-t)*a.p+2*(1-t)*t*b.p+t*t*c2.p);}
                    }
                }
                // Drop duplicates and collinear points.
                var clean=new List<Vector2>();
                foreach(var p in poly)if(clean.Count==0||(p-clean[clean.Count-1]).sqrMagnitude>.25f)clean.Add(p);
                if(clean.Count>2&&(clean[0]-clean[clean.Count-1]).sqrMagnitude<=.25f)clean.RemoveAt(clean.Count-1);
                if(clean.Count>2)result.Add(clean);
                s0=e+1;
            }
            return result;
        }

        // Contours of a whole line of text, scaled so the cap height is height and centered at the origin.
        public List<List<Vector2>> Line(string text,float height,float tracking,int steps=8){
            var all=new List<List<Vector2>>();float pen=0;
            int capG=cmap.TryGetValue('H',out var hg)?hg:0;
            float cap=0;foreach(var c in Outline(capG,2,Vector2.zero))foreach(var p in c)cap=Mathf.Max(cap,p.y);
            if(cap<=0)cap=unitsPerEm*.7f;
            float k=height/cap;
            foreach(char ch in text){
                int g=cmap.TryGetValue(ch,out var gi)?gi:0;
                foreach(var c in Outline(g,steps,new Vector2(pen,0))){var s=new List<Vector2>();foreach(var p in c)s.Add(p*k);all.Add(s);}
                pen+=Advance(g)+tracking*unitsPerEm;
            }
            // Center.
            var min=new Vector2(float.MaxValue,float.MaxValue);var max=-min;
            foreach(var c in all)foreach(var p in c){min=Vector2.Min(min,p);max=Vector2.Max(max,p);}
            var mid=(min+max)/2;
            foreach(var c in all)for(int i=0;i<c.Count;i++)c[i]-=mid;
            return all;
        }

        // ---------- Solid ----------
        public static Mesh Extrude(List<List<Vector2>> contours,float depth,float bevel,string name="Lettering",float smoothDeg=32){
            // Orient: outer contours counter-clockwise, holes clockwise. A contour is a hole when it lies inside an odd number of others.
            var rings=new List<List<Vector2>>();var outer=new List<bool>();
            for(int i=0;i<contours.Count;i++){
                int inside=0;for(int j=0;j<contours.Count;j++)if(i!=j&&Inside(contours[i][0],contours[j]))inside++;
                bool isOuter=inside%2==0;var r=new List<Vector2>(contours[i]);
                if((Area(r)>0)!=isOuter)r.Reverse();
                rings.Add(r);outer.Add(isOuter);
            }
            var inset=new List<List<Vector2>>();foreach(var r in rings)inset.Add(bevel>0?Offset(r,-bevel):r);
            var v=new List<Vector3>();var n=new List<Vector3>();var uv=new List<Vector2>();
            var face=new List<int>();var bev=new List<int>();var wall=new List<int>();
            // Caps: each outer ring with the holes it contains.
            for(int i=0;i<rings.Count;i++){
                if(!outer[i])continue;
                var holes=new List<int>();
                for(int j=0;j<rings.Count;j++)if(!outer[j]&&Inside(rings[j][0],rings[i])&&Depth(j,rings)==Depth(i,rings)+1)holes.Add(j);
                Cap(inset[i],holes.ConvertAll(h=>inset[h]),-depth,Vector3.back,v,n,uv,face);
                Cap(rings[i],holes.ConvertAll(h=>rings[h]),0,Vector3.forward,v,n,uv,wall);
            }
            float bz=bevel>0?-depth+bevel:-depth;
            for(int i=0;i<rings.Count;i++){
                Band(rings[i],rings[i],0,bz,v,n,uv,wall,smoothDeg,0);
                if(bevel>0)Band(rings[i],inset[i],bz,-depth,v,n,uv,bev,smoothDeg,1);
            }
            var m=new Mesh{name=name,indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};
            m.SetVertices(v);m.SetNormals(n);m.SetUVs(0,uv);m.subMeshCount=3;
            m.SetTriangles(face,0);m.SetTriangles(bev,1);m.SetTriangles(wall,2);
            m.RecalculateBounds();m.RecalculateTangents();return m;
        }
        static int Depth(int i,List<List<Vector2>> rings){int d=0;for(int j=0;j<rings.Count;j++)if(j!=i&&Inside(rings[i][0],rings[j]))d++;return d;}

        // A strip from ring a at z0 to ring b at z1. Normals: for walls, the edge's outward normal (smoothed
        // across gentle corners); for the bevel, tilted halfway toward the viewer.
        static void Band(List<Vector2> a,List<Vector2> b,float z0,float z1,List<Vector3> v,List<Vector3> n,List<Vector2> uv,List<int> t,float smoothDeg,int kind){
            int c=a.Count;
            var en=new Vector2[c];for(int i=0;i<c;i++){var d=(a[(i+1)%c]-a[i]).normalized;en[i]=new Vector2(d.y,-d.x);}
            float cos=Mathf.Cos(smoothDeg*Mathf.Deg2Rad);
            for(int i=0;i<c;i++){
                int j=(i+1)%c;
                Vector2 n0=en[i],n1=en[i];
                var prev=en[(i-1+c)%c];var next=en[j];
                if(Vector2.Dot(prev,en[i])>cos)n0=(prev+en[i]).normalized;
                if(Vector2.Dot(next,en[i])>cos)n1=(next+en[i]).normalized;
                Vector3 N(Vector2 q)=>kind==0?new Vector3(q.x,q.y,0):new Vector3(q.x,q.y,-1.1f).normalized;
                int s=v.Count;
                v.Add(new Vector3(a[i].x,a[i].y,z0));v.Add(new Vector3(a[j].x,a[j].y,z0));v.Add(new Vector3(b[j].x,b[j].y,z1));v.Add(new Vector3(b[i].x,b[i].y,z1));
                n.Add(N(n0));n.Add(N(n1));n.Add(N(n1));n.Add(N(n0));
                for(int k=0;k<4;k++)uv.Add(new Vector2(v[s+k].x,v[s+k].y));
                Tri(t,v,n,s,s+1,s+2);Tri(t,v,n,s,s+2,s+3);
            }
        }
        static void Tri(List<int> t,List<Vector3> v,List<Vector3> n,int a,int b,int c){
            var face=Vector3.Cross(v[b]-v[a],v[c]-v[a]);if(face.sqrMagnitude<1e-16f)return;
            if(Vector3.Dot(face,n[a]+n[b]+n[c])<0){t.Add(a);t.Add(c);t.Add(b);}else{t.Add(a);t.Add(b);t.Add(c);}
        }
        static void Cap(List<Vector2> outerRing,List<List<Vector2>> holes,float z,Vector3 normal,List<Vector3> v,List<Vector3> n,List<Vector2> uv,List<int> t){
            var poly=Bridge(outerRing,holes);
            var tris=Triangulate(poly);
            int s=v.Count;foreach(var p in poly){v.Add(new Vector3(p.x,p.y,z));n.Add(normal);uv.Add(p);}
            for(int i=0;i+2<tris.Count;i+=3)Tri(t,v,n,s+tris[i],s+tris[i+1],s+tris[i+2]);
        }

        // Joins each hole to the outer ring with a two-way cut so the result is one simple polygon.
        static List<Vector2> Bridge(List<Vector2> outer,List<List<Vector2>> holes){
            var poly=new List<Vector2>(outer);
            var order=new List<List<Vector2>>(holes);
            order.Sort((x,y)=>MaxX(y).CompareTo(MaxX(x)));
            foreach(var h in order){
                int hi=0;for(int i=1;i<h.Count;i++)if(h[i].x>h[hi].x)hi=i;
                var hp=h[hi];
                // Closest polygon vertex the hole point can see without crossing any edge.
                int best=-1;float bd=float.MaxValue;
                for(int i=0;i<poly.Count;i++){
                    float d=(poly[i]-hp).sqrMagnitude;if(d>=bd)continue;
                    if(Crosses(hp,poly[i],poly)||Crosses(hp,poly[i],h))continue;
                    bool blocked=false;foreach(var o in order)if(o!=h&&Crosses(hp,poly[i],o)){blocked=true;break;}
                    if(blocked)continue;
                    best=i;bd=d;
                }
                if(best<0)continue;
                var merged=new List<Vector2>();
                for(int i=0;i<=best;i++)merged.Add(poly[i]);
                for(int k=0;k<=h.Count;k++)merged.Add(h[(hi+k)%h.Count]);
                for(int i=best;i<poly.Count;i++)merged.Add(poly[i]);
                poly=merged;
            }
            return poly;
        }
        static float MaxX(List<Vector2> p){float m=float.MinValue;foreach(var q in p)m=Mathf.Max(m,q.x);return m;}
        static bool Crosses(Vector2 a,Vector2 b,List<Vector2> ring){
            for(int i=0;i<ring.Count;i++){
                var c=ring[i];var d=ring[(i+1)%ring.Count];
                if((c-a).sqrMagnitude<1e-10f||(d-a).sqrMagnitude<1e-10f||(c-b).sqrMagnitude<1e-10f||(d-b).sqrMagnitude<1e-10f)continue;
                if(SegX(a,b,c,d))return true;
            }
            return false;
        }
        static float Cr(Vector2 a,Vector2 b,Vector2 c)=>(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
        static bool SegX(Vector2 a,Vector2 b,Vector2 c,Vector2 d){
            float d1=Cr(c,d,a),d2=Cr(c,d,b),d3=Cr(a,b,c),d4=Cr(a,b,d);
            return (d1>0&&d2<0||d1<0&&d2>0)&&(d3>0&&d4<0||d3<0&&d4>0);
        }
        // Ear clipping that tolerates the repeated vertices of bridge cuts.
        static List<int> Triangulate(List<Vector2> p){
            var idx=new List<int>();for(int i=0;i<p.Count;i++)idx.Add(i);
            var tris=new List<int>();int guard=0;
            while(idx.Count>3&&guard++<100000){
                bool cut=false;
                for(int i=0;i<idx.Count;i++){
                    int a=idx[(i+idx.Count-1)%idx.Count],b=idx[i],c=idx[(i+1)%idx.Count];
                    if(Cr(p[a],p[b],p[c])<=0)continue;
                    bool inside=false;
                    foreach(int k in idx){
                        if(k==a||k==b||k==c)continue;var q=p[k];
                        if((q-p[a]).sqrMagnitude<1e-10f||(q-p[b]).sqrMagnitude<1e-10f||(q-p[c]).sqrMagnitude<1e-10f)continue;
                        if(Cr(p[a],p[b],q)>=0&&Cr(p[b],p[c],q)>=0&&Cr(p[c],p[a],q)>=0){inside=true;break;}
                    }
                    if(inside)continue;
                    tris.Add(a);tris.Add(b);tris.Add(c);idx.RemoveAt(i);cut=true;break;
                }
                if(!cut){
                    // Degenerate remainder: drop the flattest vertex and go on.
                    int worst=0;float wv=float.MaxValue;
                    for(int i=0;i<idx.Count;i++){float c2=Mathf.Abs(Cr(p[idx[(i+idx.Count-1)%idx.Count]],p[idx[i]],p[idx[(i+1)%idx.Count]]));if(c2<wv){wv=c2;worst=i;}}
                    idx.RemoveAt(worst);
                }
            }
            if(idx.Count==3&&Cr(p[idx[0]],p[idx[1]],p[idx[2]])>0){tris.Add(idx[0]);tris.Add(idx[1]);tris.Add(idx[2]);}
            return tris;
        }
        public static float Area(List<Vector2> p){float a=0;for(int i=0;i<p.Count;i++){var q=p[(i+1)%p.Count];a+=p[i].x*q.y-q.x*p[i].y;}return a/2;}
        static bool Inside(Vector2 pt,List<Vector2> ring){
            bool c=false;
            for(int i=0,j=ring.Count-1;i<ring.Count;j=i++){
                var a=ring[i];var b=ring[j];
                if((a.y>pt.y)!=(b.y>pt.y)&&pt.x<(b.x-a.x)*(pt.y-a.y)/(b.y-a.y)+a.x)c=!c;
            }
            return c;
        }
        // Moves each edge sideways by d (to the right of travel when positive), mitered and clamped.
        public static List<Vector2> Offset(List<Vector2> p,float d){
            var o=new List<Vector2>();int c=p.Count;
            for(int i=0;i<c;i++){
                var a=p[(i-1+c)%c];var b=p[i];var e=p[(i+1)%c];
                var d0=(b-a).normalized;var d1=(e-b).normalized;
                var n0=new Vector2(d0.y,-d0.x);var n1=new Vector2(d1.y,-d1.x);
                var m=(n0+n1);m=m.sqrMagnitude<1e-8f?n0:m.normalized;
                float k=Mathf.Max(.45f,Vector2.Dot(m,n0));
                o.Add(b+m*(d/k));
            }
            return o;
        }
    }
}
