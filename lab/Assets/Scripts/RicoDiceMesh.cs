using System.Collections.Generic;
using UnityEngine;

// Meshes of the villain dice table (games/villain-dice/scene.js and table.js), built in code as
// three.js builds them: RoundedBoxGeometry for the die and the table base, ExtrudeGeometry of a
// rounded frame with a rounded hole for the gold rail. Unity space is three.js space mirrored in z
// (the camera looks along +z instead of -z), so the picture is the same.
public static class RicoDiceMesh {
    // Face normals of the die, in the order of scene.js faceNormals (three +z, +x, -z, -x, +y, -y),
    // mirrored in z. Submesh k of RoundedBox(..., faces: true) is the face with normal Faces[k].
    public static readonly Vector3[] Faces={Vector3.back,Vector3.right,Vector3.forward,Vector3.left,Vector3.up,Vector3.down};

    // A box of `size` with edges rounded by `radius` (m segments per rounded edge). With faces, one
    // submesh per face (UV 0..1 across the face); otherwise one submesh.
    public static Mesh RoundedBox(Vector3 size,float radius,int m,bool faces){
        var h=size/2;var a=new Vector3(h.x-radius,h.y-radius,h.z-radius);
        var verts=new List<Vector3>();var normals=new List<Vector3>();var uvs=new List<Vector2>();
        var tris=new List<int>[6];
        for(int f=0;f<6;f++){
            tris[f]=new List<int>();
            var n=Faces[f];
            // Two in-plane axes, right and up as seen from outside the face (Unity is left-handed).
            bool flat=Mathf.Abs(n.y)>.5f;
            Vector3 u=flat?Vector3.right:Vector3.Cross(n,Vector3.up).normalized;
            Vector3 v=flat?(n.y>0?Vector3.forward:Vector3.back):Vector3.up;
            float hn=Mathf.Abs(Vector3.Dot(h,n)),hu=Mathf.Abs(Vector3.Dot(h,u)),hv=Mathf.Abs(Vector3.Dot(h,v));
            float au=Mathf.Abs(Vector3.Dot(a,u)),av=Mathf.Abs(Vector3.Dot(a,v));
            var cu=Coords(au,radius,m);var cv=Coords(av,radius,m);
            int start=verts.Count,w=cu.Count;
            foreach(float y in cv)foreach(float x in cu){
                var p=n*hn+u*x+v*y;
                var inner=new Vector3(Mathf.Clamp(p.x,-a.x,a.x),Mathf.Clamp(p.y,-a.y,a.y),Mathf.Clamp(p.z,-a.z,a.z));
                var d=p-inner;var dn=d.sqrMagnitude>1e-12f?d.normalized:n;
                verts.Add(inner+dn*radius);normals.Add(dn);
                uvs.Add(new Vector2((x+hu)/(2*hu),(y+hv)/(2*hv)));
            }
            for(int j=0;j<cv.Count-1;j++)for(int i=0;i<w-1;i++){
                int p0=start+j*w+i,p1=p0+1,p2=p0+w,p3=p2+1;
                Tri(tris[f],verts,n,p0,p2,p1);Tri(tris[f],verts,n,p1,p2,p3);
            }
        }
        var mesh=new Mesh{name="Rounded Box"};
        mesh.SetVertices(verts);mesh.SetNormals(normals);mesh.SetUVs(0,uvs);
        if(faces){mesh.subMeshCount=6;for(int f=0;f<6;f++)mesh.SetTriangles(tris[f],f);}
        else{var all=new List<int>();foreach(var t in tris)all.AddRange(t);mesh.SetTriangles(all,0);}
        mesh.RecalculateBounds();mesh.RecalculateTangents();
        return mesh;
    }
    // Plane coordinates of a rounded face: the quarter arcs at both ends, the flat middle in one span.
    static List<float> Coords(float a,float r,int m){
        var c=new List<float>();
        for(int j=0;j<=m;j++)c.Add(-(a+r*Mathf.Cos(j*Mathf.PI/2/m)));
        for(int j=0;j<=m;j++)c.Add(a+r*Mathf.Sin(j*Mathf.PI/2/m));
        return c;
    }
    // Adds a triangle facing `outward` (Unity: Cross(b - a, c - a) is the front normal).
    static void Tri(List<int> list,List<Vector3> v,Vector3 outward,int a,int b,int c){
        var cross=Vector3.Cross(v[b]-v[a],v[c]-v[a]);
        if(cross.sqrMagnitude<1e-14f)return;
        if(Vector3.Dot(cross,outward)>=0){list.Add(a);list.Add(b);list.Add(c);}else{list.Add(a);list.Add(c);list.Add(b);}
    }

    // table.js frame: Shape(rounded rect w x d, radius r, centered on z = cz) with a rounded hole,
    // extruded `depth` up from y0 with a bevel (thickness bt, size bs, 3 segments): the side walls
    // stand bs outside the outline (inside the hole), the caps keep the outline.
    public static Mesh Frame(float w,float d,float r,float cz,float hw,float hd,float hr,float hcz,float y0,float depth,float bt,float bs){
        const int curve=8,bevel=3;
        // Profile from the bottom cap to the top cap: (height, outward offset).
        var prof=new List<Vector2>();
        for(int b=0;b<bevel;b++){float t=(float)b/bevel;prof.Add(new Vector2(-bt*Mathf.Cos(t*Mathf.PI/2),bs*Mathf.Sin(t*Mathf.PI/2)));}
        prof.Add(new Vector2(0,bs));prof.Add(new Vector2(depth,bs));
        for(int b=bevel-1;b>=0;b--){float t=(float)b/bevel;prof.Add(new Vector2(depth+bt*Mathf.Cos(t*Mathf.PI/2),bs*Mathf.Sin(t*Mathf.PI/2)));}
        var verts=new List<Vector3>();var tris=new List<int>();
        int n=4*(curve+1);
        // Walls: outer facing out, hole facing in.
        for(int side=0;side<2;side++){
            bool hole=side==1;int start=verts.Count;
            foreach(var p in prof){
                float off=hole?-p.y:p.y;
                var loop=hole?Loop(hw+2*off,hd+2*off,Mathf.Max(.001f,hr+off),hcz,curve):Loop(w+2*off,d+2*off,r+off,cz,curve);
                foreach(var q in loop)verts.Add(new Vector3(q.x,y0+p.x,q.y));
            }
            for(int k=0;k<prof.Count-1;k++)for(int i=0;i<n;i++){
                int a=start+k*n+i,b=start+k*n+(i+1)%n,c=a+n,e=b+n;
                var mid=(verts[a]+verts[b])/2;var center=new Vector3(0,mid.y,hole?hcz:cz);
                var outward=(mid-center);outward.y=0;if(hole)outward=-outward;
                Tri(tris,verts,outward,a,b,c);Tri(tris,verts,outward,b,e,c);
            }
        }
        // Top cap: the ring between the outline and the hole.
        int top=verts.Count;float yTop=y0+depth+bt;
        var outer=Loop(w,d,r,cz,curve);var inner=Loop(hw,hd,hr,hcz,curve);
        foreach(var q in outer)verts.Add(new Vector3(q.x,yTop,q.y));
        foreach(var q in inner)verts.Add(new Vector3(q.x,yTop,q.y));
        for(int i=0;i<n;i++){int a=top+i,b=top+(i+1)%n,c=top+n+i,e=top+n+(i+1)%n;Tri(tris,verts,Vector3.up,a,b,c);Tri(tris,verts,Vector3.up,b,e,c);}
        var mesh=new Mesh{name="Gold Frame"};
        mesh.SetVertices(verts);mesh.SetTriangles(tris,0);
        mesh.RecalculateNormals();mesh.RecalculateBounds();
        return mesh;
    }
    // A rounded rectangle (x, z) centered on (0, cz): 4 quarter arcs of `curve` segments, counterclockwise
    // seen from above, starting at the +x +z corner; every loop has the same point count.
    static List<Vector2> Loop(float w,float d,float r,float cz,int curve){
        var l=new List<Vector2>();float x=w/2-r,z=d/2-r;
        var corners=new[]{new Vector2(x,z),new Vector2(-x,z),new Vector2(-x,-z),new Vector2(x,-z)};
        for(int c=0;c<4;c++)for(int i=0;i<=curve;i++){
            float ang=(c+(float)i/curve)*Mathf.PI/2;
            l.Add(corners[c]+new Vector2(Mathf.Cos(ang),Mathf.Sin(ang))*r+new Vector2(0,cz));
        }
        return l;
    }

    // A flat quad of w x d facing up, centered at (x, y, z), UV 0..1.
    public static Mesh Quad(float w,float d){
        var mesh=new Mesh{name="Quad"};
        mesh.SetVertices(new List<Vector3>{new Vector3(-w/2,0,-d/2),new Vector3(w/2,0,-d/2),new Vector3(-w/2,0,d/2),new Vector3(w/2,0,d/2)});
        mesh.SetUVs(0,new List<Vector2>{new Vector2(0,0),new Vector2(1,0),new Vector2(0,1),new Vector2(1,1)});
        mesh.SetNormals(new List<Vector3>{Vector3.up,Vector3.up,Vector3.up,Vector3.up});
        mesh.SetTriangles(new[]{0,2,1,1,2,3},0);
        mesh.RecalculateBounds();mesh.RecalculateTangents();
        return mesh;
    }
}
