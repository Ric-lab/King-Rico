using UnityEngine;
using System.Collections.Generic;

// Cross sections in local space. Front faces point toward -Z, backs toward the table.
public sealed class Keys {
    readonly Transform[] caps=new Transform[3], bases=new Transform[3];
    readonly Material[] finishes=new Material[4];
    readonly Material gold;
    static Color Hex(string s){ColorUtility.TryParseHtmlString("#"+s,out var c);return c;}
    Material Finish(string name,string color,float metal){
        var mat=new Material(Resources.Load<Shader>("Enamel"));
        mat.name=name;mat.SetColor("_Tint",Hex(color));mat.SetFloat("_Metal",metal);return mat;
    }
    static Mesh Cast(float width,float height,float depth,int side){
        var v=new List<Vector3>();var tris=new List<int>();
        const int n=80;
        void Ring(float scale,float z){
            int at=v.Count;
            for(int j=0;j<n;j++){
                float t=j*(2*Mathf.PI/n),a=Mathf.Cos(t),b=Mathf.Sin(t);
                float x=Mathf.Sign(a)*Mathf.Pow(Mathf.Abs(a),.32f);
                float y=Mathf.Sign(b)*Mathf.Pow(Mathf.Abs(b),.32f);
                float taper=side==0?.112f:-.10f;
                float px=x*width*.5f*scale*(1-y*taper)-side*y*width*.056f;
                float py=y*height*.5f*scale;
                v.Add(new Vector3(px,py,z));
                if(at==0)continue;
                int l=at+j,r=at+(j+1)%n;
                tris.Add(l-n);tris.Add(r-n);tris.Add(r);
                tris.Add(l-n);tris.Add(r);tris.Add(l);
            }
        }
        Ring(0,-2);Ring(.52f,-1.55f);Ring(.87f,-.7f);Ring(.94f,0);Ring(.978f,1.35f);
        Ring(.996f,3);Ring(1,5);Ring(1,depth-3);Ring(.982f,depth-1);Ring(.95f,depth);Ring(0,depth);
        var m=new Mesh{name="Bevelled casting"};m.SetVertices(v);m.SetTriangles(tris,0);m.RecalculateNormals();return m;
    }
    static Transform Part(string name,Mesh shape,Material finish){
        var go=new GameObject(name);go.AddComponent<MeshFilter>().sharedMesh=shape;
        go.AddComponent<MeshRenderer>().sharedMaterial=finish;return go.transform;
    }
    public Keys(){
        gold=Finish("Polished gold","FFB631",1);
        finishes[0]=Finish("Spin","943DEF",0);
        finishes[1]=finishes[2]=Finish("Bet","36BCFF",0);
        finishes[3]=Finish("Inlay","084B8D",.2f);
        for(int i=0;i<3;i++){
            int dir=i==0?0:i==1?-1:1;
            bases[i]=Part("Gold plinth "+i,Cast(i==0?219:72,i==0?137:85,19,dir),gold);
            caps[i]=Part("Key "+i,Cast(i==0?203:66,i==0?116:75,i==0?54:28,dir),finishes[i]);
            if(i==0)continue;
            for(int j=0;j<i;j++){
                var mark=Part("Inlay",Cast(j==0?22:5,j==0?6:25,9,0),finishes[3]);
                mark.SetParent(caps[i],false);mark.localPosition=new Vector3(dir*3,0,-3);
            }
        }
    }
    public void Pose(float y,float s,float push,float minus,float plus,float pulse){
        gold.SetFloat("_Pulse",pulse);
        for(int i=0;i<3;i++){
            float x=195+(i==0?0:i==1?-149:149)*s, depth=i==0?54:28;
            float p=i==0?push:i==1?minus:plus;
            var rot=Quaternion.Euler(29,0,0);
            var center=new Vector3(x,-y+(i==0?22:4)*s,-118);
            bases[i].SetPositionAndRotation(center+rot*Vector3.forward*(s*depth),rot);
            caps[i].SetPositionAndRotation(center+rot*Vector3.forward*(s*depth*.48f*p),rot);
            bases[i].localScale=Vector3.one*s;
            caps[i].localScale=new Vector3(s,s,s*(1-.48f*p));
        }
    }
}
