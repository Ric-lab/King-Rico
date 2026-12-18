using UnityEditor;

// Interface art is baked at 3x by lab/Tools/bake.py: keep it lossless, smooth when scaled down.
sealed class RicoTextures : AssetPostprocessor {
    void OnPreprocessTexture(){
        if(!assetPath.StartsWith("Assets/Art/"))return;
        var t=(TextureImporter)assetImporter;
        t.textureCompression=TextureImporterCompression.Uncompressed;
        t.mipmapEnabled=true;
        t.alphaIsTransparency=true;
        t.wrapMode=UnityEngine.TextureWrapMode.Clamp;
        t.npotScale=TextureImporterNPOTScale.None;
        t.maxTextureSize=4096;
        t.sRGBTexture=true;
    }
}
