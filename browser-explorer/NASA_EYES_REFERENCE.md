# NASA Eyes on Exoplanets — interface reference

This note records what was actually present in the supplied `Eyes on Exoplanets – NASA_JPL.mht` capture and how its interface patterns are being applied to JASSIM SPACE EXPLORER.

## What the capture contains

- Saved page URL: `https://eyes.nasa.gov/apps/exo/#/system/Xi_Pegasi_A`
- Selected target in the saved page: Xi Pegasi A.
- Page metadata displayed in the capture: F-type star, approximately 53 light-years away, and zero listed planets for the selected system.
- The canvas reports `Three.js r186` through its `data-engine` attribute.
- The MHT archive contains 13 MIME parts: two HTML parts, two CSS parts, seven PNG images, and one SVG.
- The page HTML and CSS are present, but the operational JavaScript bundle, live exoplanet catalogue, orbital datasets, and 3D model assets are not included in the archive.

The Xi Pegasi A values above describe the saved page state; they are not a substitute for a current catalogue query.

## Interface patterns worth adopting

1. **Search-first discovery:** make celestial-object search immediately available and filter results as the user types.
2. **Destination browsing:** organize selectable targets into a clear catalogue rather than requiring the user to know where to click in the scene.
3. **Progressive information:** show a concise object summary first, with additional scientific details available on demand.
4. **Visibility controls:** let users hide interface panels and labels to regain an unobstructed view of the scene.
5. **Responsive controls:** preserve touch-friendly controls and adapt the layout to narrow and landscape screens.

## Applied in JASSIM SPACE EXPLORER

- The existing Arabic object search and selectable planet/moon catalogue are retained.
- The existing object information panel remains the place for selected-object details.
- A new **واجهة / إظهار** control hides or restores the information, catalogue, help, and hint panels without hiding the 3D scene or touch movement controls. This follows the saved NASA interface's general hide-interface pattern, implemented independently in this project.

## Boundaries and provenance

- This is a design-reference adaptation, not a copy or reconstruction of NASA's application.
- No NASA JavaScript, private application code, or unverified live exoplanet data was extracted from the MHT.
- The archive's embedded images are not being presented as JASSIM planetary surface textures.
- Future exoplanet catalogue entries must come from a separately verified scientific data source and retain source attribution.
