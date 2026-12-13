using System;
using System.Threading.Tasks;
using GLTFast;
using UnityEngine;

namespace GalaxyExplorer
{
    /// <summary>
    /// Loads a scientific GLB body into this transform.
    /// The URI can be an HTTPS URL or a file:// URI pointing to a cached local GLB.
    /// </summary>
    public sealed class CelestialGlbLoader : MonoBehaviour
    {
        [SerializeField] private string sourceUri;
        [SerializeField] private bool loadOnStart = true;

        private GltfImport activeImport;
        private bool isLoading;

        private async void Start()
        {
            if (loadOnStart && !string.IsNullOrWhiteSpace(sourceUri))
                await LoadAsync(sourceUri);
        }

        public async Task<bool> LoadAsync(string uri)
        {
            if (isLoading || string.IsNullOrWhiteSpace(uri))
                return false;

            isLoading = true;
            try
            {
                if (activeImport != null)
                {
                    for (var i = transform.childCount - 1; i >= 0; i--)
                        Destroy(transform.GetChild(i).gameObject);

                    activeImport.Dispose();
                    activeImport = null;
                }

                var nextImport = new GltfImport();
                var loaded = await nextImport.Load(uri);
                if (!loaded)
                {
                    nextImport.Dispose();
                    Debug.LogError($"[JASSIM SPACE] GLB load failed: {uri}", this);
                    return false;
                }

                var instantiated = await nextImport.InstantiateMainSceneAsync(transform);
                if (!instantiated)
                {
                    nextImport.Dispose();
                    Debug.LogError($"[JASSIM SPACE] GLB scene instantiation failed: {uri}", this);
                    return false;
                }

                activeImport = nextImport;
                return true;
            }
            catch (Exception exception)
            {
                Debug.LogException(exception, this);
                return false;
            }
            finally
            {
                isLoading = false;
            }
        }

        public void ClearBody()
        {
            for (var i = transform.childCount - 1; i >= 0; i--)
                Destroy(transform.GetChild(i).gameObject);

            if (activeImport != null)
            {
                activeImport.Dispose();
                activeImport = null;
            }
        }

        private void OnDestroy()
        {
            if (activeImport != null)
                activeImport.Dispose();
        }
    }
}
