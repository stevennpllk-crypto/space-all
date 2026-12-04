using UnityEngine;

namespace GalaxyExplorer.Scope
{
    /// <summary>
    /// Runtime quality presets for the Solar System Scope.
    /// Presets are intentionally conservative for Android devices with limited RAM/GPU.
    /// </summary>
    public sealed class ScopeMobileQuality : MonoBehaviour
    {
        public enum Preset { Low, Medium, High }

        [SerializeField] private Preset startupPreset = Preset.Low;
        public string CurrentPresetLabel { get; private set; } = "Low";

        private void Awake()
        {
            ApplyPreset(startupPreset);
        }

        public void ApplyRecommendedPreset()
        {
            ApplyPreset(Application.isMobilePlatform ? Preset.Low : Preset.Medium);
        }

        public void ApplyPreset(Preset preset)
        {
            switch (preset)
            {
                case Preset.Low:
                    QualitySettings.SetQualityLevel(0, true);
                    QualitySettings.shadows = ShadowQuality.Disable;
                    QualitySettings.antiAliasing = 0;
                    QualitySettings.globalTextureMipmapLimit = 2;
                    QualitySettings.pixelLightCount = 1;
                    Application.targetFrameRate = 30;
                    CurrentPresetLabel = "Low • 30 FPS cap";
                    break;

                case Preset.Medium:
                    QualitySettings.SetQualityLevel(
                        Mathf.Min(1, QualitySettings.names.Length - 1), true);
                    QualitySettings.shadows = ShadowQuality.HardOnly;
                    QualitySettings.shadowResolution = ShadowResolution.Low;
                    QualitySettings.antiAliasing = 0;
                    QualitySettings.globalTextureMipmapLimit = 1;
                    QualitySettings.pixelLightCount = 2;
                    Application.targetFrameRate = 45;
                    CurrentPresetLabel = "Medium • 45 FPS cap";
                    break;

                default:
                    QualitySettings.SetQualityLevel(
                        Mathf.Max(0, QualitySettings.names.Length - 1), true);
                    QualitySettings.shadows = ShadowQuality.All;
                    QualitySettings.shadowResolution = ShadowResolution.Medium;
                    QualitySettings.antiAliasing = 2;
                    QualitySettings.globalTextureMipmapLimit = 0;
                    QualitySettings.pixelLightCount = 4;
                    Application.targetFrameRate = 60;
                    CurrentPresetLabel = "High • 60 FPS cap";
                    break;
            }
        }
    }
}
