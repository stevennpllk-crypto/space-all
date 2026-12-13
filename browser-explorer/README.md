# JASSIM SPACE EXPLORER (Web)

An isolated browser-based 3D Solar System exploration prototype, developed on the `jassim-space-explorer-web` branch.

## Run locally
Open `index.html` through a local static server. The app imports the pinned Three.js module from `vendor/three.module.js`. The deployment and Android build workflows download that module before packaging; core scene rendering and bundled textures then work offline.

## Controls
- Use the Arabic search field above the celestial-body list to filter planets and moons by name; selecting a result focuses the corresponding body.
- Drag on the scene to rotate the view; click/tap a planet or the Sun to select and focus it.
- Mouse wheel or the on-screen + / − buttons to zoom with bounded camera distance.
- Toggle orbital guide lines from the information panel; drag rotation starts from the current camera angle without a sudden jump.
- Desktop: WASD to fly, Q/E for vertical movement, Shift to move faster.
- Mobile: use the on-screen + / − zoom buttons and directional/vertical movement controls; drag the scene to rotate the view.
- Pause or accelerate orbital animation; toggle the visibility of all planetary orbit guides.
- Cycle rendering quality between economical, balanced, and high settings to trade visual sharpness for device performance.

## Scene elements
- Sun and eight planets with illustrative orbital paths.
- Real 2K equirectangular image maps from Solar System Scope are loaded for the Sun, eight planets, and Earth's Moon; procedural maps remain as a fallback if a texture request fails.
- Earth's cloud layer uses the source cloud-opacity map rather than generated cloud streaks.
- Planet textures load asynchronously so the scene can appear immediately while image maps download.
- Saturn's ring and a simplified Earth-Moon system; the Moon moves around Earth.
- An instanced asteroid belt between Mars and Jupiter.
- Procedural star field and selectable celestial bodies.
- Educational planet facts: mean Sun distance in astronomical units (AU), approximate diameter, and orbital period in Earth days.
- Clicks on nested visual layers (such as Earth's cloud shell) select the owning planet.

## Deployment

The GitHub Actions workflow deploys the `browser-explorer/` folder to GitHub Pages when changes are pushed to `main`. The repository's Pages source must be set to **GitHub Actions**. After the deployment workflow completes successfully, the expected project URL is:

https://stevennpllk-crypto.github.io/space-all/

A configured workflow does not by itself confirm that a Pages deployment has succeeded.

## Current limitations
This is an interactive educational prototype, not a scientific ephemeris or a 1:1 scale model. Planet sizes and distances are compressed for navigation. Most major-body color maps are Solar System Scope image maps based on NASA elevation and spacecraft imagery data (CC BY 4.0); some unmapped regions may be filled with representative terrain, and giant-planet maps are illustrative rather than live atmospheric observations. The app retains procedural fallbacks when remote images fail. Orbital paths and the asteroid belt are illustrative, and the Moon's orbit is simplified. There is no surface landing, and physical-device or cross-browser testing has not yet been verified.

### أسماء الأجرام
- إضافة تسميات عربية فوق الشمس والكواكب داخل المشهد ثلاثي الأبعاد.
- زر لإظهار أسماء الأجرام أو إخفائها لتقليل ازدحام المشهد عند الحاجة.
- التسميات جزء من المشهد وتتبع الأجرام أثناء الحركة والدوران.
- The Moon is independently selectable from the object list and scene; its panel shows its approximate diameter, orbital period, and mean distance from Earth.
- Seven independently selectable moons added around Jupiter and Saturn: Io, Europa, Ganymede, Callisto, Titan, Enceladus, and Rhea.
- Each added moon has an illustrative orbital guide, Arabic label, approximate diameter, orbital period, and mean distance from its parent planet.
- Seven additional selectable moons added for Uranus and Neptune: Miranda, Ariel, Umbriel, Titania, Oberon, Triton, and Proteus (five Uranian moons and two Neptunian moons).
- Added Arabic descriptions, approximate diameters, orbital periods, mean parent-planet distances, and orbital guide rings for each.
- Moon orbital animation now uses each moon's orbital period relative to Earth's Moon, and responds to the global orbit-speed control.
- Orbital guides and satellite paths support inclination; Triton's orbit is modeled as retrograde relative to Neptune's rotation direction.
- Rendering now detects low-memory / lower-core devices when browser hardware hints are available, reducing default pixel ratio, disabling antialiasing, and lowering star count to improve mobile performance.
- Close-up camera clipping and zoom limits are adjusted to allow closer inspection of small moons; selected moon details now show parent planet, modeled inclination, and retrograde direction when applicable.
- Added an interactive Earth–Moon eclipse teaching mode. It displays the Sun–Earth axis, illustrative lunar shadow geometry, and a live alignment status distinguishing a possible solar-eclipse alignment, possible lunar-eclipse alignment, and non-alignment.
- The eclipse visualization is an educational geometric indicator, not a precision eclipse predictor or a physically scaled shadow simulation.
- Added a live lunar-phase teaching panel with an estimated illuminated fraction and phase labels (new moon, waxing/waning crescent, first/last quarter, waxing/waning gibbous, and full moon), calculated from the current Sun–Earth–Moon geometry.
- Lunar phase readout is an educational visualization; orbital distances, inclinations, and time scaling in this scene are simplified and are not intended for precision ephemeris calculations.
- Added a surface-survey mode for rocky planets (Mercury, Venus, Earth, and Mars). It moves the camera to a close inspection view and reports approximate latitude/longitude based on the current viewing direction. Gas and ice giants are intentionally excluded from this landing-style surface mode.
- Surface coordinates are camera-direction estimates in the simplified scene, not geographic navigation or scientifically registered terrain coordinates.
- The surface survey readout also shows an estimated camera altitude above the simplified sphere surface, in scene units; it is not a real-world altitude measurement.

- Improved procedural surface rendering with deterministic multi-frequency patterns for Earth-like continents and oceans, polar regions, gas-giant bands, and rocky/icy terrain; refined Earth's cloud layer into softer elongated streaks. This adds visual texture without downloading large image assets. These maps remain illustrative and are not scientific basemaps.

- The Moon uses NASA's CGI Moon Kit LOLA global elevation JPEG as a displacement map on a denser sphere mesh. The height map loads asynchronously; if it fails, the Moon's existing base/bump texture remains available. This is a lightweight browser rendering of the LOLA elevation product, not a precision terrain model.
- Mars retains its Solar System Scope color map and illustrative bump shading; a separate raw MOLA elevation DEM has not yet been integrated. Do not interpret the Mars surface mesh as measured topography.

## Image-map attribution

- Planet and Sun maps, Earth day/cloud maps, and Moon map: Solar System Scope, https://www.solarsystemscope.com/textures/, licensed under Creative Commons Attribution 4.0 International (CC BY 4.0). The textures are based on NASA elevation and imagery data. Source notes that some unmapped regions are filled with representative terrain and giant-planet maps are representative. Attribution is also displayed in the app UI.


### Lunar elevation attribution

- Lunar global elevation/displacement map: NASA Scientific Visualization Studio, CGI Moon Kit, based on Lunar Reconnaissance Orbiter Laser Altimeter (LOLA) gridded elevation data. Source: https://svs.gsfc.nasa.gov/4720/ . NASA notes the map is a reduced-resolution global product; scientific applications should use the underlying source data.


## Multi-part update: Mars relief, adaptive geometry, and texture status

- Added an optional Mars MOLA topographic-relief toggle. It loads NASA's cylindrical MOLA elevation visualization (1024 × 512) and uses its image luminance as a subtle bump map. This is a visual relief approximation from a color-shaded elevation product, **not** a raw quantitative DEM or true geometric displacement. The original Mars surface texture remains the fallback and can be restored with the toggle.
- Planet mesh tessellation now adapts to device capability hints: low-power devices use fewer sphere segments; other devices use a denser Mars mesh to make the relief shading smoother.
- The Moon's high-detail sphere mesh also adapts to low-power device hints, reducing its segment count on constrained hardware.
- Added a live Arabic texture-download status showing progress and failed texture requests. The scene still starts without waiting for all remote textures, and fallback maps remain available.
- Mars MOLA source: NASA Scientific Visualization Studio, GMM-3 Mars Gravity Map, cylindrical MOLA elevation visualization: https://svs.gsfc.nasa.gov/4436/ . NASA credits the Scientific Visualization Studio and identifies the map as MOLA elevation with shaded relief. This project uses it only for illustrative bump shading.


### Natural satellite image maps

- Added on-demand NASA/JPL/USGS spacecraft-derived global map textures for Io, Europa, Ganymede, Callisto, Enceladus, Rhea, Ariel, Umbriel, Titania, Oberon, and Triton. These are loaded only when the corresponding moon is selected, reducing initial memory and network use on mobile devices.
- Sources: NASA/JPL Solar System Simulator texture maps (Voyager/Galileo mosaics): https://space.jpl.nasa.gov/tmaps/jupiter.html, https://space.jpl.nasa.gov/tmaps/saturn.html, https://space.jpl.nasa.gov/tmaps/uranus.html, and https://space.jpl.nasa.gov/tmaps/neptune.html. Some source maps are grayscale or have incomplete image coverage; they are mission imagery mosaics, not complete modern color photographs.
- Titan, Miranda, and Proteus retain the generated fallback surface for now because the linked JPL catalog does not provide a suitable complete global color image map for these entries (Titan's listed older simulator map is explicitly marked fictitious; Proteus has no close global map listed). No synthetic map is presented as an authentic photograph.
