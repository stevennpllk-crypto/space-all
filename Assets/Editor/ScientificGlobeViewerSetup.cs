using System.IO;
using GalaxyExplorer;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace GalaxyExplorer.Editor
{
    public static class ScientificGlobeViewerSetup
    {
        private const string ScenePath = "Assets/Scenes/ScientificEarthViewer.unity";

        [MenuItem("JASSIM SPACE/Build Scientific Earth Viewer Scene")]
        public static void CreateScene()
        {
            Directory.CreateDirectory("Assets/Scenes");
            Directory.CreateDirectory("Assets/StreamingAssets/ScientificBodies");
            PlayerSettings.activeInputHandler = PlayerSettings.ActiveInputHandler.Both;

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var earthRoot = new GameObject("Earth - Scientific GLB");
            var loader = earthRoot.AddComponent<CelestialGlbLoader>();
            earthRoot.AddComponent<ScientificGlobeViewer>();

            var cameraObject = new GameObject("Scientific Viewer Camera");
            cameraObject.tag = "MainCamera";
            var camera = cameraObject.AddComponent<Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.003f, 0.006f, 0.02f, 1f);
            camera.fieldOfView = 42f;
            camera.nearClipPlane = 0.01f;
            camera.farClipPlane = 500f;
            cameraObject.AddComponent<AudioListener>();

            var viewer = earthRoot.GetComponent<ScientificGlobeViewer>();
            var serializedViewer = new SerializedObject(viewer);
            serializedViewer.FindProperty("bodyLoader").objectReferenceValue = loader;
            serializedViewer.FindProperty("viewerCamera").objectReferenceValue = camera;
            serializedViewer.ApplyModifiedPropertiesWithoutUndo();

            var lightObject = new GameObject("Sun Key Light");
            lightObject.transform.rotation = Quaternion.Euler(28f, -35f, 0f);
            var light = lightObject.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.25f;
            light.color = new Color(1f, 0.94f, 0.82f);

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene, ScenePath);

            var scenes = EditorBuildSettings.scenes;
            var alreadyAdded = false;
            foreach (var buildScene in scenes)
            {
                if (buildScene.path == ScenePath && buildScene.enabled)
                    alreadyAdded = true;
            }

            if (!alreadyAdded)
            {
                var updated = new EditorBuildSettingsScene[scenes.Length + 1];
                for (var i = 0; i < scenes.Length; i++)
                    updated[i] = scenes[i];
                updated[scenes.Length] = new EditorBuildSettingsScene(ScenePath, true);
                EditorBuildSettings.scenes = updated;
            }

            Selection.activeGameObject = earthRoot;
            Debug.Log("[JASSIM SPACE] Scientific Earth viewer scene created. Place the generated Earth GLB at Assets/StreamingAssets/ScientificBodies/earth.glb.");
        }
    }
}
