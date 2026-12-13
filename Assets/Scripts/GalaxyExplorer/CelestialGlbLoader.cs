using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using GLTFast;
using UnityEngine;

namespace GalaxyExplorer
{
    /// <summary>
    /// Loads a scientific GLB body into this transform.
    /// The URI can be an HTTPS URL or a file:// URI pointing to a cached local GLB.
    /// New content is staged before replacing the currently visible body.
    /// </summary>
    public sealed class CelestialGlbLoader : MonoBehaviour
    {
        [SerializeField] private string sourceUri;
        [SerializeField] private bool loadOnStart = true;

        private GltfImport activeImport;
        private GltfImport pendingImport;
        private bool isLoading;
        private bool destroyed;

        private async void Start()
        {
            if (loadOnStart && !string.IsNullOrWhiteSpace(sourceUri))
                await LoadAsync(sourceUri);
        }

        public async Task<bool> LoadAsync(string uri)
        {
            if (isLoading || string.IsNullOrWhiteSpace(uri) || destroyed)
                return false;

            isLoading = true;
            GltfImport nextImport = null;
            GameObject stagingRoot = null;

            try
            {
                nextImport = new GltfImport();
                pendingImport = nextImport;

                var loaded = await nextImport.Load(uri);
                if (destroyed || this == null)
                {
                    nextImport.Dispose();
                    return false;
                }

                if (!loaded)
                {
                    Debug.LogError($"[JASSIM SPACE] GLB load failed: {uri}", this);
                    nextImport.Dispose();
                    pendingImport = null;
                    return false;
                }

                stagingRoot = new GameObject("GLB Staging");
                stagingRoot.transform.SetParent(transform, false);

                var instantiated = await nextImport.InstantiateMainSceneAsync(stagingRoot.transform);
                if (destroyed || this == null)
                {
                    nextImport.Dispose();
                    return false;
                }

                if (!instantiated)
                {
                    Debug.LogError($"[JASSIM SPACE] GLB scene instantiation failed: {uri}", this);
                    Destroy(stagingRoot);
                    stagingRoot = null;
                    nextImport.Dispose();
                    pendingImport = null;
                    return false;
                }

                // Keep the old body visible until the new GLB has loaded successfully.
                var previousChildren = new List<GameObject>();
                for (var i = 0; i < transform.childCount; i++)
                {
                    var child = transform.GetChild(i).gameObject;
                    if (child != stagingRoot)
                        previousChildren.Add(child);
                }

                while (stagingRoot.transform.childCount > 0)
                    stagingRoot.transform.GetChild(0).SetParent(transform, false);

                Destroy(stagingRoot);
                stagingRoot = null;

                foreach (var child in previousChildren)
                    Destroy(child);

                var previousImport = activeImport;
                activeImport = nextImport;
                nextImport = null;
                pendingImport = null;
                previousImport?.Dispose();

                return true;
            }
            catch (Exception exception)
            {
                if (this != null)
                    Debug.LogException(exception, this);

                if (stagingRoot != null)
                    Destroy(stagingRoot);

                nextImport?.Dispose();
                if (pendingImport == nextImport)
                    pendingImport = null;

                return false;
            }
            finally
            {
                if (this != null && !destroyed)
                    isLoading = false;
            }
        }

        public void ClearBody()
        {
            for (var i = transform.childCount - 1; i >= 0; i--)
                Destroy(transform.GetChild(i).gameObject);

            activeImport?.Dispose();
            activeImport = null;
        }

        private void OnDestroy()
        {
            destroyed = true;
            activeImport?.Dispose();
            activeImport = null;
            // A pending import is disposed by LoadAsync when its awaited operation returns.
        }
    }
}
