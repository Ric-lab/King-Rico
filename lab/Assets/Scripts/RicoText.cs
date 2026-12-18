using TMPro;
using UnityEngine;

// TextMeshPro helpers for the CSS text effects of the web preview.
public static class RicoText {
    // -webkit-text-stroke painted under the fill: `px` design px of `color` outside the glyph edge,
    // the face unchanged. TMP centers its outline on the (dilated) edge, in screen px of
    // OutlineWidth * ScaleRatioA * scale, where scale = px per SDF unit = GradientScale texels.
    public static void Stroke(TMP_Text t,float px,Color color){
        var m=t.fontMaterial;
        float texel=t.fontSize/t.font.faceInfo.pointSize;   // design px per atlas texel
        float scale=m.GetFloat(ShaderUtilities.ID_GradientScale)*texel;
        float ratio=m.HasProperty(ShaderUtilities.ID_ScaleRatio_A)?Mathf.Max(.01f,m.GetFloat(ShaderUtilities.ID_ScaleRatio_A)):1;
        float w=px/(ratio*scale);
        if(Mathf.Approximately(m.GetFloat(ShaderUtilities.ID_OutlineWidth),w)&&m.GetColor(ShaderUtilities.ID_OutlineColor)==color)return;
        m.EnableKeyword(ShaderUtilities.Keyword_Outline);
        m.SetFloat(ShaderUtilities.ID_OutlineWidth,w);
        m.SetFloat(ShaderUtilities.ID_FaceDilate,w);
        m.SetColor(ShaderUtilities.ID_OutlineColor,color);
        t.UpdateMeshPadding();
    }
}
