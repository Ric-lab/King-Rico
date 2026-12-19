using UnityEngine;
using UnityEngine.UI;

// Places UI elements in design pixels of the 390 x 844 stage (x right, y down from its top-left).
// Every element anchors at its parent's top-left corner with a centered pivot; every container
// (stage, masks, groups) anchors and pivots at its top-left, so its origin in stage space is the
// sum of its anchored positions. A container may move its pivot (the reel camera scales around it):
// its top-left is then its pivot position minus the pivot offset. The canvas scaler maps the
// stage onto the screen.
public static class RicoUI {
    // Top-left corner of a container in stage design pixels.
    public static Vector2 Origin(Transform container){
        Vector2 o=Vector2.zero;
        for(var t=container as RectTransform;t!=null&&t.GetComponent<RicoGame>()==null;t=t.parent as RectTransform)
            o+=new Vector2(t.anchoredPosition.x-t.pivot.x*t.sizeDelta.x,-t.anchoredPosition.y-(1-t.pivot.y)*t.sizeDelta.y);
        return o;
    }
    // Centers rt at (x, y) with size (w, h), turned clockwise by `turn` degrees, optionally mirrored.
    public static void Place(RectTransform rt,float x,float y,float w,float h,float turn=0,bool flipX=false,bool flipY=false){
        var o=Origin(rt.parent);
        rt.anchoredPosition=new Vector2(x-o.x,-(y-o.y));
        rt.sizeDelta=new Vector2(w,h);
        rt.localRotation=turn==0?Quaternion.identity:Quaternion.Euler(0,0,-turn);
        rt.localScale=new Vector3(flipX?-1:1,flipY?-1:1,1);
    }
    public static void Place(Graphic g,float x,float y,float w,float h,float turn=0,bool flipX=false,bool flipY=false)=>Place(g.rectTransform,x,y,w,h,turn,flipX,flipY);
    // Moves a container so its top-left corner sits at (x, y) with size (w, h).
    public static void Frame(RectTransform rt,float x,float y,float w,float h){
        var o=Origin(rt.parent);
        rt.anchoredPosition=new Vector2(x-o.x,-(y-o.y));
        rt.sizeDelta=new Vector2(w,h);
    }
    public static void Show(Behaviour b,bool on){if(b.enabled!=on)b.enabled=on;}
    public static void Show(GameObject g,bool on){if(g.activeSelf!=on)g.SetActive(on);}
    public static Color Alpha(Color c,float a){c.a=a;return c;}
    // Vertical fill from the bottom that hides everything above design y `clipTop`.
    public static void ClipTop(Image img,float clipTop){
        var r=img.rectTransform;float top=-(r.anchoredPosition.y+r.sizeDelta.y/2)+Origin(r.parent).y,h=r.sizeDelta.y;
        img.fillAmount=Mathf.Clamp01((top+h-clipTop)/h);
    }
}
