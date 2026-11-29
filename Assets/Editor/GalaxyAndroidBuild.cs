#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

/// <summary>
/// Reproducible Android APK entry point for Unity Build Automation or a
/// Unity Editor batch-mode build. The project must include Android Build Support.
/// </summary>
public static class GalaxyAndroidBuild
{
    public static void Build()
    {
        const string scenePath = "Assets/Scenes/GalaxyExplorer.unity";
        const string outputPath = "Build/Android/GalaxyExplorer.apk";

        if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android, BuildTarget.Android))
            throw new System.Exception("Android Build Support is not installed in this Unity build agent.");

        GalaxyProjectSetup.ApplyAndroidDefaults();

        // BuildPlayer must run with Android selected as the active target.
        if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.Android)
        {
            bool switched = EditorUserBuildSettings.SwitchActiveBuildTarget(
                BuildTargetGroup.Android, BuildTarget.Android);
            if (!switched || EditorUserBuildSettings.activeBuildTarget != BuildTarget.Android)
                throw new System.Exception("Could not switch the active Unity build target to Android.");
        }

        GalaxySceneInstaller.EnsureStarterScene();

        if (!File.Exists(scenePath))
            throw new FileNotFoundException("Starter scene was not generated.", scenePath);

        Directory.CreateDirectory(Path.GetDirectoryName(outputPath));
        EditorBuildSettings.scenes = new[]
        {
            new EditorBuildSettingsScene(scenePath, true)
        };

        EditorUserBuildSettings.buildAppBundle = false;
        EditorUserBuildSettings.androidBuildSystem = AndroidBuildSystem.Gradle;
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
        PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel26;
        PlayerSettings.SetScriptingBackend(BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);
        PlayerSettings.activeInputHandler = PlayerSettings.ActiveInputHandler.Both;
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
        PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.Android, "com.galaxyexplorer.mobile");

        var options = new BuildPlayerOptions
        {
            scenes = new[] { scenePath },
            locationPathName = outputPath,
            target = BuildTarget.Android,
            options = BuildOptions.None
        };

        Debug.Log("Galaxy Explorer Android ARM64 APK build started.");
        BuildReport report = BuildPipeline.BuildPlayer(options);
        Debug.Log("Galaxy Explorer build result: " + report.summary.result
            + "; errors=" + report.summary.totalErrors
            + "; warnings=" + report.summary.totalWarnings
            + "; size=" + report.summary.totalSize + " bytes");

        if (report.summary.result != BuildResult.Succeeded)
            throw new System.Exception("Android APK build failed: " + report.summary.result);

        if (!File.Exists(outputPath) || new FileInfo(outputPath).Length == 0)
            throw new System.Exception("Build reported success but the APK is missing or empty.");

        Debug.Log("APK_READY: " + Path.GetFullPath(outputPath));
    }
}
#endif
