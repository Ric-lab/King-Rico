using System.Collections.Generic;
using UnityEngine;

// Draws the frame in design pixels (390 x 844, y down) with pooled renderers. Every call takes the
// next sorting order, so the painting order of a frame is the stacking order of the web page.
// Sprites use Rico/Sprite (rectangle and ellipse clips, brightness/saturate filter); CSS plates use
// Rico/Plate; text is Baloo 2 ExtraBold in TextMesh.
public sealed class RicoPainter {
    const int FontPx=128;
    readonly RicoArt art;
    readonly Transform root;
    readonly Dictionary<string,Sprite> sprites=new Dictionary<string,Sprite>();
    readonly List<SpriteRenderer> pool=new List<SpriteRenderer>();
    readonly List<MeshRenderer> plates=new List<MeshRenderer>();
    readonly List<TextMesh> texts=new List<TextMesh>();
    readonly Mesh quad;
    readonly MaterialPropertyBlock block=new MaterialPropertyBlock(),clipBlock=new MaterialPropertyBlock();
    readonly float emScale,inkLift;
    int cursor,plateCursor,textCursor,order;

    public RicoPainter(RicoArt art,Transform root){
        this.art=art;this.root=root;
        if(!art||!art.font)throw new System.Exception("Missing Baloo");
        if(!art.sprite||!art.plate)throw new System.Exception("Missing Rico materials");
        quad=new Mesh{name="Plate quad",vertices=new[]{new Vector3(-.5f,-.5f),new Vector3(.5f,-.5f),new Vector3(.5f,.5f),new Vector3(-.5f,.5f)},
            uv=new[]{new Vector2(0,0),new Vector2(1,0),new Vector2(1,1),new Vector2(0,1)},triangles=new[]{0,2,1,0,3,2}};
        // Calibrate TextMesh so `size` equals the CSS font-size in design pixels and digits sit on y.
        var probe=new GameObject("Font probe").AddComponent<TextMesh>();
        probe.font=art.font;probe.fontSize=FontPx;probe.anchor=TextAnchor.MiddleCenter;probe.characterSize=1;probe.text="0";
        // TextMesh bounds cover the whole line box: Baloo 2 is 1.602 em tall (hhea 1078/-524 of 1000).
        var b=probe.GetComponent<MeshRenderer>().bounds;
        float worldPerEm=b.size.y>0?b.size.y/1.602f:FontPx*.1f;
        emScale=1/worldPerEm;inkLift=-.0265f;
        Debug.Log("RICO_FONT line="+b.size.y+" em="+emScale+" spots="+art.Spots);
        if(Application.isPlaying)Object.Destroy(probe.gameObject);else Object.DestroyImmediate(probe.gameObject);
    }

    public void Begin(){cursor=plateCursor=textCursor=order=0;}
    // Hides the renderers this frame did not use.
    public void End(){
        for(int i=cursor;i<pool.Count;i++)pool[i].enabled=false;
        for(int i=plateCursor;i<plates.Count;i++)plates[i].enabled=false;
        for(int i=textCursor;i<texts.Count;i++)texts[i].GetComponent<MeshRenderer>().enabled=false;
    }

    // Web rectangle of a baked piece (x, y down, w, h).
    public Rect Spot(string key){
        if(!art.TrySpot(key,out var r))throw new System.Exception("Missing spot "+key);
        return r;
    }

    Sprite Art(string key){
        if(sprites.TryGetValue(key,out var s))return s;
        Texture2D t;
        if(key=="solid")t=Texture2D.whiteTexture;
        else if(key=="dot")t=Dot();
        else if(key.StartsWith("ring"))t=RingTex(int.Parse(key.Substring(4)));
        else t=art.Texture(key);
        if(!t)throw new System.Exception("Missing "+key);
        if(key=="wallet"){
            // 9-slice: 12 px padding, 17 px radius and the 2 px border, at 1.076 design px per CSS px, baked at 3x.
            float edge=(12+17+2)*1.25f*.8609f*3;
            return sprites[key]=Sprite.Create(t,new Rect(0,0,t.width,t.height),Vector2.one*.5f,3,0,SpriteMeshType.FullRect,new Vector4(edge,0,edge,0));
        }
        return sprites[key]=Sprite.Create(t,new Rect(0,0,t.width,t.height),Vector2.one*.5f,1,0,SpriteMeshType.FullRect);
    }
    // Ring of outer radius 64 px and `q` px stroke, for canvas arc strokes.
    static Texture2D RingTex(int q){
        var t=new Texture2D(128,128,TextureFormat.RGBA32,true){wrapMode=TextureWrapMode.Clamp};
        var px=new Color[128*128];
        for(int y=0;y<128;y++)for(int x=0;x<128;x++){
            float d=Mathf.Sqrt((x-63.5f)*(x-63.5f)+(y-63.5f)*(y-63.5f));
            px[y*128+x]=new Color(1,1,1,Mathf.Clamp01(64-d)*Mathf.Clamp01(d-(64-q)+1));
        }
        t.SetPixels(px);t.Apply();return t;
    }
    static Texture2D Dot(){
        var t=new Texture2D(64,64,TextureFormat.RGBA32,true){wrapMode=TextureWrapMode.Clamp};
        var px=new Color[64*64];
        for(int y=0;y<64;y++)for(int x=0;x<64;x++){
            float d=Mathf.Sqrt((x-31.5f)*(x-31.5f)+(y-31.5f)*(y-31.5f));
            px[y*64+x]=new Color(1,1,1,Mathf.Clamp01(31.5f-d));
        }
        t.SetPixels(px);t.Apply();return t;
    }

    // Sprite centered at (x, y) design pixels; clip is (left, top, right, bottom) and circle (x, y, rx, ry), in design pixels.
    public void Draw(string key,float x,float y,float w,float h,Color? tint=null,Vector4? clip=null,float turn=0,bool flipX=false,bool flipY=false,Vector4? circle=null,Vector2? filter=null){
        if(pool.Count==cursor){
            var obj=new GameObject("Layer "+cursor);
            obj.transform.SetParent(root);
            var sr=obj.AddComponent<SpriteRenderer>();
            sr.sharedMaterial=art.sprite;
            pool.Add(sr);
        }
        var r=pool[cursor++];
        r.enabled=true;r.sortingOrder=order++;
        var s=Art(key);
        r.sprite=s;
        r.color=tint??Color.white;
        r.flipX=flipX;r.flipY=flipY;
        r.transform.position=new Vector3(x,-y,0);
        r.transform.rotation=turn==0?Quaternion.identity:Quaternion.Euler(0,0,-turn);
        if(key=="wallet"){r.drawMode=SpriteDrawMode.Sliced;r.size=new Vector2(w,h);r.transform.localScale=Vector3.one;}
        else{r.drawMode=SpriteDrawMode.Simple;r.transform.localScale=new Vector3(w/s.rect.width,h/s.rect.height,1);}
        var c=clip??new Vector4(-1e5f,-1e5f,1e5f,1e5f);
        r.GetPropertyBlock(clipBlock);
        clipBlock.SetVector("_Clip",new Vector4(c.x,-c.w,c.z,-c.y));
        var o=circle??new Vector4(0,0,1e6f,0);
        clipBlock.SetVector("_Circle",new Vector4(o.x,-o.y,o.z,o.w));
        var fl=filter??Vector2.one;
        clipBlock.SetVector("_Filter",new Vector4(fl.x,fl.y,0,0));
        r.SetPropertyBlock(clipBlock);
    }
    // A baked piece at its web rectangle, optionally moved, faded and clipped (circle is x, y, radius).
    public void Put(string key,float dx=0,float dy=0,float alpha=1,Vector4? clip=null,Vector3? circle=null){
        var p=Spot(key);
        Draw(key,p.x+p.width/2+dx,p.y+p.height/2+dy,p.width,p.height,new Color(1,1,1,alpha),clip,0,false,false,circle.HasValue?(Vector4?)new Vector4(circle.Value.x,circle.Value.y,circle.Value.z,0):null);
    }

    // Text in Baloo 2 ExtraBold; size is the CSS font-size of the web preview, in design pixels.
    public void Text(string str,float x,float y,float size,Color color){
        if(texts.Count==textCursor){
            var go=new GameObject("Text "+textCursor);go.transform.SetParent(root);
            var tm=go.AddComponent<TextMesh>();tm.font=art.font;tm.fontSize=FontPx;tm.anchor=TextAnchor.MiddleCenter;tm.alignment=TextAlignment.Center;
            go.GetComponent<MeshRenderer>().sharedMaterial=art.font.material;texts.Add(tm);
        }
        var t=texts[textCursor++];var mr=t.GetComponent<MeshRenderer>();
        mr.enabled=true;mr.sortingOrder=order++;
        if(t.text!=str)t.text=str;
        t.color=color;t.characterSize=size*emScale;
        t.transform.position=new Vector3(x,-y+size*inkLift,-195);
    }
    public float TextWidth(string str,float size){
        art.font.RequestCharactersInTexture(str,FontPx);float w=0;
        foreach(char c in str)if(art.font.GetCharacterInfo(c,out var info,FontPx))w+=info.advance;
        return w*size/FontPx;
    }
    // CSS-like text: drop shadow, then an outline ring, then the fill.
    public void Styled(string str,float x,float y,float size,Color fill,Color line,float stroke,Color shade,float drop){
        if(drop!=0)Text(str,x,y+drop,size,shade);
        if(stroke>0)for(int k=0;k<8;k++){float a=k*Mathf.PI/4;Text(str,x+Mathf.Cos(a)*stroke,y+Mathf.Sin(a)*stroke,size,line);}
        Text(str,x,y,size,fill);
    }

    public void Plate(in RicoLayout.Look l,float x,float y,float w,float h,float alpha=1,float z=-195){
        if(plates.Count==plateCursor){
            var go=new GameObject("Plate "+plateCursor);go.transform.SetParent(root);
            go.AddComponent<MeshFilter>().sharedMesh=quad;var mr=go.AddComponent<MeshRenderer>();mr.sharedMaterial=art.plate;plates.Add(mr);
        }
        var r=plates[plateCursor++];r.enabled=true;r.sortingOrder=order++;
        r.transform.position=new Vector3(x,-y,z);r.transform.localScale=new Vector3(w+48,h+48,1);
        block.Clear();
        block.SetVector("_Size",new Vector4(w,h,0,0));block.SetFloat("_Radius",l.radius);block.SetFloat("_Border",l.border);block.SetFloat("_Lip",l.lipH);
        block.SetColor("_Top",l.top);block.SetColor("_Mid",l.mid);block.SetColor("_Bot",l.bot);block.SetFloat("_MidStop",l.stop);
        block.SetColor("_Edge",l.edge);block.SetColor("_LipColor",l.lip);block.SetFloat("_Shine",l.shine);block.SetFloat("_Shade",l.shade);
        block.SetFloat("_Mode",l.mode);block.SetFloat("_Radial",l.radial);block.SetFloat("_Alpha",alpha);
        r.SetPropertyBlock(block);
    }
}
