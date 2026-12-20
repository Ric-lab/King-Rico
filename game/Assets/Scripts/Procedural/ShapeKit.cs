using System.Collections.Generic;
using UnityEngine;

namespace KingRico.Procedural {
    // Meshes made in code: lathes (coins, bands, bulbs, drums), extrusions (emblems), a brilliant-cut gem,
    // rounded boxes (cabinets, buttons) and tubes swept along a path (trims). Every surface faces outward
    // and carries the normals its shape needs: sharp where the profile turns, smooth around the axis.
    public static class ShapeKit {
        // A profile (x = radius, y = height) turned around the Y axis. Consecutive profile points make
        // separate bands, so each band keeps its own normal across the profile (crisp rims) while staying
        // smooth around the axis. The profile runs from the top center outward, down and back in.
        public static Mesh Lathe(IList<Vector2> profile,int segments=64,string name="Lathe",bool smooth=false){
            var v=new List<Vector3>();var n=new List<Vector3>();var uv=new List<Vector2>();var t=new List<int>();
            int count=profile.Count;
            var seg=new Vector2[count];
            for(int i=0;i+1<count;i++){var d=profile[i+1]-profile[i];seg[i]=d.sqrMagnitude<1e-12f?Vector2.zero:new Vector2(-d.y,d.x).normalized;}
            // With smooth, a point between two segments takes the average of both normals.
            var pn=new Vector2[count];
            for(int i=0;i<count;i++){
                var a=i>0?seg[i-1]:Vector2.zero;var b=i+1<count?seg[i]:Vector2.zero;
                var m=a+b;pn[i]=m.sqrMagnitude<1e-12f?(a+b).normalized:m.normalized;
            }
            float length=0;for(int i=0;i+1<count;i++)length+=Vector2.Distance(profile[i],profile[i+1]);
            float run=0;
            for(int i=0;i+1<count;i++){
                Vector2 a=profile[i],b=profile[i+1];if(seg[i]==Vector2.zero)continue;
                Vector2 na=smooth?pn[i]:seg[i],nb=smooth?pn[i+1]:seg[i];
                float u0=run/length;run+=Vector2.Distance(a,b);float u1=run/length;
                int start=v.Count;
                for(int s=0;s<=segments;s++){
                    float ang=s*Mathf.PI*2/segments,c=Mathf.Cos(ang),sn=Mathf.Sin(ang);
                    v.Add(new Vector3(a.x*c,a.y,a.x*sn));n.Add(new Vector3(na.x*c,na.y,na.x*sn).normalized);uv.Add(new Vector2((float)s/segments,u0));
                    v.Add(new Vector3(b.x*c,b.y,b.x*sn));n.Add(new Vector3(nb.x*c,nb.y,nb.x*sn).normalized);uv.Add(new Vector2((float)s/segments,u1));
                }
                for(int s=0;s<segments;s++){
                    int i0=start+s*2,i1=i0+1,i2=i0+2,i3=i0+3;
                    Quad(t,v,n,i0,i2,i3,i1);
                }
            }
            return Build(name,v,n,uv,t);
        }
        // A sphere of radius r (smooth lathe of a half circle).
        public static Mesh Sphere(float r,int segments=32,string name="Sphere"){
            var p=new List<Vector2>();Arc(p,Vector2.zero,r,90,-90,segments/2);p[0]=new Vector2(0,r);p[p.Count-1]=new Vector2(0,-r);
            return Lathe(p,segments,name,true);
        }

        // Adds the quad a b c d as two triangles wound so they face along their vertices' normals.
        static void Quad(List<int> t,List<Vector3> v,List<Vector3> n,int a,int b,int c,int d){Tri(t,v,n,a,b,c);Tri(t,v,n,a,c,d);}
        static void Tri(List<int> t,List<Vector3> v,List<Vector3> n,int a,int b,int c){
            var face=Vector3.Cross(v[b]-v[a],v[c]-v[a]);
            if(face.sqrMagnitude<1e-14)return;
            if(Vector3.Dot(face,n[a]+n[b]+n[c])<0){t.Add(a);t.Add(c);t.Add(b);}else{t.Add(a);t.Add(b);t.Add(c);}
        }

        // A rounded-corner arc for profiles: from angle a0 to a1 (degrees) around center c with radius r.
        public static void Arc(List<Vector2> p,Vector2 c,float r,float a0,float a1,int steps){
            for(int i=0;i<=steps;i++){float a=Mathf.Lerp(a0,a1,(float)i/steps)*Mathf.Deg2Rad;p.Add(c+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*r);}
        }

        // A flat polygon (XY, counter-clockwise) extruded toward -Z by depth, with a bevel of size bevel on
        // the front edge. Front and back are ear-clipped; the walls keep flat normals.
        public static Mesh Extrude(IList<Vector2> poly,float depth,float bevel=0,string name="Extrude"){
            var v=new List<Vector3>();var n=new List<Vector3>();var uv=new List<Vector2>();var t=new List<int>();
            var ring=new List<Vector2>(poly);if(Area(ring)<0)ring.Reverse();
            var inner=bevel>0?Offset(ring,-bevel):ring;
            // Front (z = -depth) and back (z = 0).
            var tris=EarClip(inner);
            int f=v.Count;foreach(var p in inner){v.Add(new Vector3(p.x,p.y,-depth));n.Add(Vector3.back);uv.Add(p);}
            for(int i=0;i<tris.Count;i+=3)Tri(t,v,n,f+tris[i],f+tris[i+1],f+tris[i+2]);
            var backTris=EarClip(ring);
            int bk=v.Count;foreach(var p in ring){v.Add(new Vector3(p.x,p.y,0));n.Add(Vector3.forward);uv.Add(p);}
            for(int i=0;i<backTris.Count;i+=3)Tri(t,v,n,bk+backTris[i],bk+backTris[i+1],bk+backTris[i+2]);
            float bz=bevel>0?-depth+bevel:-depth;
            for(int i=0;i<ring.Count;i++){
                Vector2 a=ring[i],b=ring[(i+1)%ring.Count];var d=(b-a).normalized;var side=new Vector3(d.y,-d.x,0);
                int s=v.Count;
                v.Add(new Vector3(a.x,a.y,0));v.Add(new Vector3(b.x,b.y,0));v.Add(new Vector3(b.x,b.y,bz));v.Add(new Vector3(a.x,a.y,bz));
                for(int k=0;k<4;k++){n.Add(side);uv.Add(Vector2.zero);}
                Quad(t,v,n,s,s+1,s+2,s+3);
                if(bevel>0){
                    Vector2 ia=inner[i],ib=inner[(i+1)%inner.Count];var bn=(side+Vector3.back).normalized;
                    int q=v.Count;
                    v.Add(new Vector3(a.x,a.y,bz));v.Add(new Vector3(b.x,b.y,bz));v.Add(new Vector3(ib.x,ib.y,-depth));v.Add(new Vector3(ia.x,ia.y,-depth));
                    for(int k=0;k<4;k++){n.Add(bn);uv.Add(Vector2.zero);}
                    Quad(t,v,n,q,q+1,q+2,q+3);
                }
            }
            return Build(name,v,n,uv,t);
        }
        static float Area(IList<Vector2> p){float a=0;for(int i=0;i<p.Count;i++){var q=p[(i+1)%p.Count];a+=p[i].x*q.y-q.x*p[i].y;}return a/2;}
        // Moves each edge of a counter-clockwise polygon outward by d (inward when negative), mitering corners.
        static List<Vector2> Offset(IList<Vector2> p,float d){
            var o=new List<Vector2>();
            for(int i=0;i<p.Count;i++){
                Vector2 a=p[(i+p.Count-1)%p.Count],b=p[i],c=p[(i+1)%p.Count];
                var n0=Perp((b-a).normalized);var n1=Perp((c-b).normalized);var m=(n0+n1).normalized;
                float k=Mathf.Max(.3f,Vector2.Dot(m,n0));o.Add(b+m*d/k);
            }
            return o;
        }
        static Vector2 Perp(Vector2 d)=>new Vector2(d.y,-d.x);
        // Ear clipping of a simple counter-clockwise polygon.
        static List<int> EarClip(IList<Vector2> p){
            var idx=new List<int>();for(int i=0;i<p.Count;i++)idx.Add(i);
            var tris=new List<int>();int guard=0;
            while(idx.Count>3&&guard++<10000){
                bool cut=false;
                for(int i=0;i<idx.Count;i++){
                    int a=idx[(i+idx.Count-1)%idx.Count],b=idx[i],c=idx[(i+1)%idx.Count];
                    if(Cross(p[a],p[b],p[c])<=1e-9f)continue;
                    bool inside=false;
                    foreach(int k in idx){if(k==a||k==b||k==c)continue;if(InTri(p[k],p[a],p[b],p[c])){inside=true;break;}}
                    if(inside)continue;
                    tris.Add(a);tris.Add(b);tris.Add(c);idx.RemoveAt(i);cut=true;break;
                }
                if(!cut)break;
            }
            if(idx.Count==3){tris.Add(idx[0]);tris.Add(idx[1]);tris.Add(idx[2]);}
            return tris;
        }
        static float Cross(Vector2 a,Vector2 b,Vector2 c)=>(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
        static bool InTri(Vector2 p,Vector2 a,Vector2 b,Vector2 c)=>Cross(a,b,p)>=0&&Cross(b,c,p)>=0&&Cross(c,a,p)>=0;

        // A round brilliant: octagonal table, crown of bezel and star facets down to a 16-point girdle,
        // pavilion to the culet. Every facet keeps its own flat normal, so each catches the light alone.
        // Submeshes group the facets by tone: 0 table and stars (light), 1 crown (mid), 2 pavilion (dark),
        // with neighbours alternating so the stone reads as cut.
        public static Mesh Brilliant(float table=.56f,float crown=.34f,float pavilion=.86f,float girdle=.05f){
            var v=new List<Vector3>();var n=new List<Vector3>();var uv=new List<Vector2>();
            var groups=new[]{new List<int>(),new List<int>(),new List<int>()};
            Vector3 T(int k)=>Polar(table,k*45+22.5f,crown);
            Vector3 G(int k,float y)=>Polar(1,k*22.5f,y);
            void Facet(int g,params Vector3[] p){
                var c=Vector3.zero;foreach(var q in p)c+=q;c/=p.Length;
                var nn=Vector3.Cross(p[1]-p[0],p[2]-p[0]).normalized;if(Vector3.Dot(nn,c-new Vector3(0,c.y*.3f,0))<0)nn=-nn;
                int s=v.Count;foreach(var q in p){v.Add(q);n.Add(nn);uv.Add(new Vector2(q.x,q.z));}
                for(int i=1;i+1<p.Length;i++)Tri(groups[g],v,n,s,s+i,s+i+1);
            }
            var top=new Vector3[8];for(int k=0;k<8;k++)top[k]=T(k);Facet(0,top);
            for(int k=0;k<8;k++){
                Facet(k%2==0?0:1,T(k),T(k+1),G(2*k+2,girdle/2));
                Facet(1,T(k),G(2*k+1,girdle/2),G(2*k+2,girdle/2));
                Facet(k%2==0?0:1,T(k),G(2*k,girdle/2),G(2*k+1,girdle/2));
            }
            for(int k=0;k<16;k++){
                Facet(1,G(k,girdle/2),G(k+1,girdle/2),G(k+1,-girdle/2),G(k,-girdle/2));
                Facet(k%3==0?1:2,G(k,-girdle/2),G(k+1,-girdle/2),new Vector3(0,-pavilion,0));
            }
            var m=new Mesh{name="Brilliant"};
            m.SetVertices(v);m.SetNormals(n);m.SetUVs(0,uv);m.subMeshCount=3;
            for(int g=0;g<3;g++)m.SetTriangles(groups[g],g);
            m.RecalculateBounds();return m;
        }
        static Vector3 Polar(float r,float deg,float y){float a=deg*Mathf.Deg2Rad;return new Vector3(Mathf.Cos(a)*r,y,Mathf.Sin(a)*r);}

        // A box with rounded edges and corners of radius r (size is the full outer size). Each face is a grid
        // whose rows sit at even angles inside the rounding, so the curve is as smooth as steps allows.
        public static Mesh RoundedBox(Vector3 size,float r,int steps=8,string name="Rounded Box"){
            var v=new List<Vector3>();var n=new List<Vector3>();var uv=new List<Vector2>();var t=new List<int>();
            var half=size/2;r=Mathf.Min(r,Mathf.Min(half.x,Mathf.Min(half.y,half.z)));
            var core=half-Vector3.one*r;
            Vector3[] faces={Vector3.right,Vector3.left,Vector3.up,Vector3.down,Vector3.forward,Vector3.back};
            foreach(var f in faces){
                var a=new Vector3(f.y!=0?1:0,f.y!=0?0:1,0);if(f.z!=0)a=Vector3.right;
                if(f.x!=0)a=Vector3.up;
                var b=Vector3.Cross(f,a);
                var ca=Coords(Ax(a,half),Ax(a,core),steps);var cb=Coords(Ax(b,half),Ax(b,core),steps);
                float hf=Ax(f,half);
                int s=v.Count;
                for(int i=0;i<ca.Count;i++)for(int j=0;j<cb.Count;j++){
                    var p=f*hf+a*ca[i]+b*cb[j];
                    var inner=new Vector3(Mathf.Clamp(p.x,-core.x,core.x),Mathf.Clamp(p.y,-core.y,core.y),Mathf.Clamp(p.z,-core.z,core.z));
                    var d=p-inner;var nn=d.sqrMagnitude>1e-12f?d.normalized:f;
                    v.Add(inner+nn*r);n.Add(nn);uv.Add(new Vector2((ca[i]/Ax(a,half)+1)/2,(cb[j]/Ax(b,half)+1)/2));
                }
                int w=cb.Count;
                for(int i=0;i+1<ca.Count;i++)for(int j=0;j+1<cb.Count;j++){
                    int i0=s+i*w+j;Quad(t,v,n,i0,i0+w,i0+w+1,i0+1);
                }
            }
            return Build(name,v,n,uv,t);
        }
        static float Ax(Vector3 axis,Vector3 v)=>Mathf.Abs(axis.x)*v.x+Mathf.Abs(axis.y)*v.y+Mathf.Abs(axis.z)*v.z;
        static List<float> Coords(float half,float core,int steps){
            var c=new List<float>();
            for(int k=0;k<=steps;k++)c.Add(-core-(half-core)*Mathf.Cos(k*Mathf.PI/2/steps));
            if(core>1e-5f)for(int k=0;k<=steps;k++)c.Add(core+(half-core)*Mathf.Sin(k*Mathf.PI/2/steps));
            else for(int k=1;k<=steps;k++)c.Add((half-core)*Mathf.Sin(k*Mathf.PI/2/steps));
            return c;
        }

        // A tube of radius r swept along a closed path (points in order), smooth all around.
        public static Mesh Tube(IList<Vector3> path,float r,int sides=16,string name="Tube",Vector3? up=null){
            var v=new List<Vector3>();var n=new List<Vector3>();var uv=new List<Vector2>();var t=new List<int>();
            int count=path.Count;var axis=up??Vector3.forward;
            for(int i=0;i<=count;i++){
                var p=path[i%count];var prev=path[(i-1+count)%count];var next=path[(i+1)%count];
                var tan=(next-prev).normalized;var side=Vector3.Cross(axis,tan).normalized;var lift=Vector3.Cross(tan,side).normalized;
                for(int s=0;s<=sides;s++){
                    float a=s*Mathf.PI*2/sides;var nn=side*Mathf.Cos(a)+lift*Mathf.Sin(a);
                    v.Add(p+nn*r);n.Add(nn);uv.Add(new Vector2((float)i/count,(float)s/sides));
                }
            }
            for(int i=0;i<count;i++)for(int s=0;s<sides;s++){
                int a=i*(sides+1)+s,b=a+sides+1;Quad(t,v,n,a,b,b+1,a+1);
            }
            return Build(name,v,n,uv,t);
        }
        // A rounded rectangle path (XY plane) of the given size and corner radius.
        public static List<Vector3> RoundedRect(Vector2 size,float r,int steps=10){
            var p=new List<Vector3>();var h=size/2-Vector2.one*r;
            Vector2[] c={new Vector2(h.x,h.y),new Vector2(-h.x,h.y),new Vector2(-h.x,-h.y),new Vector2(h.x,-h.y)};
            for(int k=0;k<4;k++)for(int i=0;i<=steps;i++){
                float a=(k*90+90f*i/steps)*Mathf.Deg2Rad;p.Add(new Vector3(c[k].x+Mathf.Cos(a)*r,c[k].y+Mathf.Sin(a)*r,0));
            }
            return p;
        }

        static Mesh Build(string name,List<Vector3> v,List<Vector3> n,List<Vector2> uv,List<int> t){
            var m=new Mesh{name=name};
            if(v.Count>65000)m.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
            m.SetVertices(v);m.SetNormals(n);m.SetUVs(0,uv);m.SetTriangles(t,0);
            m.RecalculateBounds();m.RecalculateTangents();
            return m;
        }
    }
}
