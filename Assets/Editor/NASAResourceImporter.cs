#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEngine;

/// <summary>
/// Imports bundled NASA gallery images and the licensed Solar System Scope
/// planetary/satellite maps into Resources for offline runtime use.
/// </summary>
[InitializeOnLoad]
public static class NASAResourceImporter
{
    private const string GallerySource = "Assets/Art/NASA";
    private const string GalleryDestination = "Assets/Resources/NASA";
    private const string TextureSource = "browser-explorer/assets/textures";
    private const string TextureDestination = "Assets/Resources/PlanetTextures";

    static NASAResourceImporter()
    {
        EditorApplication.delayCall += EnsureResources;
    }

    [MenuItem("Galaxy Explorer/Import NASA and Planet Texture Assets")]
    public static void EnsureResources()
    {
        bool changed = CopyImages(GallerySource, GalleryDestination, false);
        changed |= CopyImages(TextureSource, TextureDestination, true);

        if (changed)
            AssetDatabase.Refresh();

        ConfigureTextureImporters(GalleryDestination, 1024, false);
        ConfigureTextureImporters(TextureDestination, 2048, true);
    }

    private static bool CopyImages(string source, string destination, bool jpgOnly)
    {
        if (!Directory.Exists(source))
        {
            Debug.LogWarning("Galaxy Explorer asset source folder not found: " + source);
            return false;
        }

        Directory.CreateDirectory(destination);
        bool changed = false;
        foreach (string sourcePath in Directory.GetFiles(source))
        {
            string extension = Path.GetExtension(sourcePath).ToLowerInvariant();
            bool supported = jpgOnly
                ? extension == ".jpg" || extension == ".jpeg"
                : extension == ".jpg" || extension == ".jpeg" || extension == ".png" || extension == ".json";
            if (!supported)
                continue;

            string destinationPath = Path.Combine(destination, Path.GetFileName(sourcePath)).Replace("\\", "/");
            var sourceInfo = new FileInfo(sourcePath);
            var destinationInfo = File.Exists(destinationPath) ? new FileInfo(destinationPath) : null;
            if (destinationInfo == null || destinationInfo.Length != sourceInfo.Length ||
                destinationInfo.LastWriteTimeUtc < sourceInfo.LastWriteTimeUtc)
            {
                File.Copy(sourcePath, destinationPath, true);
                changed = true;
            }
        }

        return changed;
    }

    private static void ConfigureTextureImporters(string folder, int maximumSize, bool mipmaps)
    {
        if (!Directory.Exists(folder))
            return;

        foreach (string guid in AssetDatabase.FindAssets("t:Texture2D", new[] { folder }))
        {
            string path = AssetDatabase.GUIDToAssetPath(guid);
            var importer = AssetImporter.GetAtPath(path) as TextureImporter;
            if (importer == null)
                continue;

            bool needsUpdate = importer.maxTextureSize != maximumSize ||
                               importer.mipmapEnabled != mipmaps ||
                               importer.textureCompression != TextureImporterCompression.Compressed ||
                               importer.sRGBTexture != true ||
                               importer.wrapMode != TextureWrapMode.Repeat;
            if (!needsUpdate)
                continue;

            importer.maxTextureSize = maximumSize;
            importer.mipmapEnabled = mipmaps;
            importer.textureCompression = TextureImporterCompression.Compressed;
            importer.sRGBTexture = true;
            importer.wrapMode = TextureWrapMode.Repeat;
            importer.filterMode = FilterMode.Trilinear;
            importer.anisoLevel = 4;
            importer.SaveAndReimport();
        }
    }
}
#endif
