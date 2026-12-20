using UnityEditor;
using UnityEngine;

// Import settings of the interface art in Assets/Art: UI sprites without mipmaps (the page caps the
// pixel ratio at 2, so the art drawn at 3 texture px per design px shows at about 2/3 of its size).
// The editor keeps them lossless; the WebGL player gets ASTC 4x4 (8 bits per pixel, the compressed
// format of phones; browsers without it get them decompressed by Unity at load), and the three
// large painted backdrops, the villain portraits and the dice textures ASTC 6x6 (3.6 bits per pixel), where the loss does not show.
sealed class RicoTextures : AssetPostprocessor {
    // Raise it when these settings change: Unity then reimports the art.
    public override uint GetVersion()=>8;
    void OnPreprocessTexture(){
        if(assetPath.StartsWith("Assets/Dice/")){Dice((TextureImporter)assetImporter);return;}
        if(assetPath.StartsWith("Assets/Originals/")){Original((TextureImporter)assetImporter);return;}
        if(!assetPath.StartsWith("Assets/Art/"))return;
        var t=(TextureImporter)assetImporter;
        t.textureType=TextureImporterType.Sprite;
        t.spriteImportMode=SpriteImportMode.Single;
        t.spritePixelsPerUnit=100;
        t.textureCompression=TextureImporterCompression.Uncompressed;
        t.mipmapEnabled=false;
        t.alphaIsTransparency=true;
        t.wrapMode=TextureWrapMode.Clamp;
        t.npotScale=TextureImporterNPOTScale.None;
        t.maxTextureSize=4096;
        t.sRGBTexture=true;
        var s=new TextureImporterSettings();t.ReadTextureSettings(s);
        s.spriteMeshType=SpriteMeshType.FullRect;s.spriteAlignment=(int)SpriteAlignment.Center;
        // Wallet plate, 9-sliced: 12 px padding, 17 px radius and the 2 px border, at 1.076 design px
        // per CSS px, baked at 3x (the Image draws it with pixelsPerUnitMultiplier 3).
        float edge=assetPath.EndsWith("/wallet.png")?(12+17+2)*1.25f*.8609f*3:0;
        s.spriteBorder=new Vector4(edge,0,edge,0);
        // The dice table vignette (RicoBuilder.Inset): 180 px corners around a stretched center.
        if(assetPath.EndsWith("/inset_shadow.png"))s.spriteBorder=new Vector4(180,180,180,180);
        // The spinFx frame halo (RicoBuilder.FrameGlow): 148 px corners, drawn at 2 px per design px.
        if(assetPath.EndsWith("/pulse_halo.png"))s.spriteBorder=new Vector4(148,148,148,148);
        t.SetTextureSettings(s);
        string file=System.IO.Path.GetFileNameWithoutExtension(assetPath);
        // The villain portraits only show zoomed past the screen or at 30% on the dice felt; the Good Luck bolts
        // are soft glows that flash for a quarter of a second.
        bool backdrop=file=="garden"||file=="sky"||file=="skyline"||file.EndsWith("_head")||file.StartsWith("bolt");
        t.SetPlatformTextureSettings(new TextureImporterPlatformSettings{name="WebGL",overridden=true,maxTextureSize=4096,
            format=backdrop?TextureImporterFormat.ASTC_6x6:TextureImporterFormat.ASTC_4x4,compressionQuality=100});
    }
    // The repository's own art, unchanged (Tools/originals.py): textures without mipmaps that RawImages
    // show whole or in part (uvRect) and Unity's shaders mask, blur and fade at run time. The player
    // gets the plane at 512 px (it shows at most 260 design px, 2 device px each) and the three large
    // painted backdrops at their own size in ASTC 6x6, like the other backdrops.
    void Original(TextureImporter t){
        string file=System.IO.Path.GetFileNameWithoutExtension(assetPath);
        bool plane=file=="bonus-plane";
        t.textureType=TextureImporterType.Default;
        t.textureCompression=TextureImporterCompression.Uncompressed;
        t.mipmapEnabled=false;t.alphaIsTransparency=true;t.wrapMode=TextureWrapMode.Clamp;
        t.npotScale=TextureImporterNPOTScale.None;t.sRGBTexture=true;t.maxTextureSize=4096;
        t.SetPlatformTextureSettings(new TextureImporterPlatformSettings{name="WebGL",overridden=true,maxTextureSize=plane?512:2048,
            format=plane?TextureImporterFormat.ASTC_4x4:TextureImporterFormat.ASTC_6x6,compressionQuality=100});
    }
    // The 3D dice table (Tools/bake_dice.py): mipmapped textures; the felt repeats and its height map
    // becomes the normal map (three.js bumpMap).
    void Dice(TextureImporter t){
        string file=System.IO.Path.GetFileNameWithoutExtension(assetPath);
        bool felt=file.StartsWith("felt"),bump=file=="felt_bump";
        t.textureType=bump?TextureImporterType.NormalMap:TextureImporterType.Default;
        if(bump){t.convertToNormalmap=true;t.heightmapScale=.12f;t.normalmapFilter=TextureImporterNormalFilter.Standard;}
        t.textureCompression=TextureImporterCompression.Uncompressed;
        t.mipmapEnabled=true;t.alphaSource=TextureImporterAlphaSource.None;
        t.wrapMode=felt?TextureWrapMode.Repeat:TextureWrapMode.Clamp;
        t.anisoLevel=4;t.sRGBTexture=!bump;t.maxTextureSize=512;
        t.SetPlatformTextureSettings(new TextureImporterPlatformSettings{name="WebGL",overridden=true,maxTextureSize=512,
            format=TextureImporterFormat.ASTC_6x6,compressionQuality=100});
    }
}
