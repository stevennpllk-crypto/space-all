#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

/// <summary>
/// Builds a separate x86_64, development APK intended for cloud-device
/// validation. This does not change the normal ARM64 phone build settings.
/// </summary>
public static class GalaxyRevylAndroidBuild
{
    public static void Build()
    {
        const string scenePath = "Assets/Scenes/GalaxyExplorer.unity";
        const string outputPath = "Build/Android/Revyl/GalaxyExplorer-Revyl.apk";

        if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android, BuildTarget.Android))
            throw new System.Exception("Android Build Support is not installed in this Unity build agent.");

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

        // Apply common Android identity/orientation settings explicitly. Do not
        // call GalaxyProjectSetup.ApplyAndroidDefaults(), because it selects ARM64.
        PlayerSettings.companyName = "Galaxy Explorer Studio";
        PlayerSettings.productName = "Galaxy Explorer";
        PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.Android, "com.galaxyexplorer.mobile");
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
        PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel26;
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.X86_64;
        PlayerSettings.SetScriptingBackend(BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);
        PlayerSettings.activeInputHandler = PlayerSettings.ActiveInputHandler.Both;

        Directory.CreateDirectory(Path.GetDirectoryName(outputPath));
        EditorBuildSettings.scenes = new[]
        {
            new EditorBuildSettingsScene(scenePath, true)
        };
        EditorUserBuildSettings.buildAppBundle = false;
        EditorUserBuildSettings.androidBuildSystem = AndroidBuildSystem.Gradle;

        var options = new BuildPlayerOptions
        {
            scenes = new[] { scenePath },
            locationPathName = outputPath,
            target = BuildTarget.Android,
            options = BuildOptions.Development | BuildOptions.AllowDebugging
        };

        Debug.Log("Galaxy Explorer Revyl x86_64 development APK build started.");
        BuildReport report = BuildPipeline.BuildPlayer(options);
        Debug.Log("Revyl build result: " + report.summary.result
            + "; errors=" + report.summary.totalErrors
            + "; warnings=" + report.summary.totalWarnings
            + "; size=" + report.summary.totalSize + " bytes");

        if (report.summary.result != BuildResult.Succeeded)
            throw new System.Exception("Revyl Android APK build failed: " + report.summary.result);

        var apk = new FileInfo(outputPath);
        if (!apk.Exists || apk.Length == 0)
            throw new System.Exception("Build reported success but the Revyl APK is missing or empty.");

        Debug.Log("REVYL_APK_READY: " + apk.FullName);
    }
}
#endif
