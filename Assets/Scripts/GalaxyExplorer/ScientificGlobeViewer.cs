using System;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;

namespace GalaxyExplorer
{
    /// <summary>
    /// Minimal touch-first viewer for a locally bundled scientific GLB.
    /// GLB coordinates remain in metres; display scaling is a separate transform.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class ScientificGlobeViewer : MonoBehaviour
    {
        [SerializeField] private CelestialGlbLoader bodyLoader;
        [SerializeField] private Camera viewerCamera;
        [SerializeField] private string bodyFile = "ScientificBodies/earth.glb";
        [SerializeField] private float displayScale = 0.000001f;
        [SerializeField] private float initialCameraDistance = 15f;
        [SerializeField] private float minimumCameraDistance = 7f;
        [SerializeField] private float maximumCameraDistance = 80f;
        [SerializeField] private float rotationSensitivity = 0.22f;
        [SerializeField] private float zoomSensitivity = 0.012f;

        private float yaw = 25f;
        private float pitch = 12f;
        private float cameraDistance;
        private string status = "Preparing scientific Earth model...";
        private bool isReady;
        private Vector2 previousTouch;
        private float previousPinchDistance;

        private async void Start()
        {
            cameraDistance = initialCameraDistance;
            if (bodyLoader == null)
                bodyLoader = GetComponent<CelestialGlbLoader>();

            if (bodyLoader == null)
            {
                status = "GLB loader component is missing.";
                return;
            }

            transform.localScale = Vector3.one * displayScale;
            PositionCamera();

            var uri = BuildStreamingAssetsUri(bodyFile);
            status = "Loading scientific GLB: " + bodyFile;
            isReady = await LoadBodyAsync(uri);
            status = isReady
                ? "Earth GLB loaded. Drag to rotate; pinch to zoom."
                : "GLB load failed. Check StreamingAssets/ScientificBodies/earth.glb and Logcat.";
        }

        private async Task<bool> LoadBodyAsync(string uri)
        {
            try
            {
                return await bodyLoader.LoadAsync(uri);
            }
            catch (Exception exception)
            {
                Debug.LogException(exception, this);
                return false;
            }
        }

        private static string BuildStreamingAssetsUri(string relativePath)
        {
            var normalized = (relativePath ?? string.Empty).Replace('\\\\', '/').TrimStart('/');
            return Application.streamingAssetsPath.TrimEnd('/') + "/" + normalized;
        }

        private void Update()
        {
            ReadTouchInput();
#if UNITY_EDITOR || UNITY_STANDALONE
            ReadMouseInput();
#endif
            PositionCamera();
        }

        private void ReadTouchInput()
        {
            if (Input.touchCount == 1)
            {
                var touch = Input.GetTouch(0);
                if (touch.phase == TouchPhase.Moved)
                {
                    yaw += touch.deltaPosition.x * rotationSensitivity;
                    pitch = Mathf.Clamp(pitch - touch.deltaPosition.y * rotationSensitivity, -80f, 80f);
                }
                previousPinchDistance = 0f;
            }
            else if (Input.touchCount >= 2)
            {
                var a = Input.GetTouch(0);
                var b = Input.GetTouch(1);
                var distance = Vector2.Distance(a.position, b.position);
                if (previousPinchDistance > 0f)
                {
                    var delta = distance - previousPinchDistance;
                    cameraDistance = Mathf.Clamp(
                        cameraDistance - delta * zoomSensitivity,
                        minimumCameraDistance,
                        maximumCameraDistance);
                }
                previousPinchDistance = distance;
            }
            else
            {
                previousPinchDistance = 0f;
            }
        }

#if UNITY_EDITOR || UNITY_STANDALONE
        private void ReadMouseInput()
        {
            if (Input.GetMouseButton(0))
            {
                yaw += Input.GetAxis("Mouse X") * rotationSensitivity * 3f;
                pitch = Mathf.Clamp(pitch - Input.GetAxis("Mouse Y") * rotationSensitivity * 3f, -80f, 80f);
            }

            var scroll = Input.mouseScrollDelta.y;
            if (Mathf.Abs(scroll) > 0.001f)
                cameraDistance = Mathf.Clamp(cameraDistance - scroll, minimumCameraDistance, maximumCameraDistance);
        }
#endif

        private void PositionCamera()
        {
            if (viewerCamera == null)
                return;

            var rotation = Quaternion.Euler(pitch, yaw, 0f);
            viewerCamera.transform.position = transform.position + rotation * (Vector3.back * cameraDistance);
            viewerCamera.transform.rotation = rotation;
        }

        private void OnGUI()
        {
            var width = Mathf.Min(Screen.width - 32f, 620f);
            GUI.Box(new Rect(16f, 16f, width, 74f), GUIContent.none);
            GUI.Label(new Rect(28f, 24f, width - 24f, 26f), "JASSIM SPACE  |  SCIENTIFIC EARTH VIEWER");
            GUI.Label(new Rect(28f, 50f, width - 24f, 30f), status);
        }
    }
}
