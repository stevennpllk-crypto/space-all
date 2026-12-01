# JASSIM SPACE EXPLORER (Web)

An isolated browser-based 3D Solar System exploration prototype, developed on the `jassim-space-explorer-web` branch.

## Run locally
Open `index.html` through a local static server. The Three.js ES module is loaded from jsDelivr, so an internet connection is required.

## Controls
- Drag on the scene to rotate the view; click/tap a planet or the Sun to select and focus it.
- Mouse wheel to zoom.
- Desktop: WASD to fly, Q/E for vertical movement, Shift to move faster.
- Mobile: use the on-screen directional and vertical movement buttons; drag the scene to rotate the view.
- Pause or accelerate orbital animation.
- Cycle rendering quality between economical, balanced, and high settings to trade visual sharpness for device performance.

## Scene elements
- Sun and eight planets with illustrative orbital paths.
- Procedurally generated canvas surface maps: terrestrial mottling, Earth-like ocean/land patches, and atmospheric banding for giant planets.
- Saturn's ring and a simplified Earth-Moon system; the Moon moves around Earth.
- An instanced asteroid belt between Mars and Jupiter.
- Procedural star field and selectable celestial bodies.

## Deployment

Latest deployment trigger: after enabling GitHub Actions as the Pages source, this commit triggers a fresh deployment from the `jassim-space-explorer-web` branch. The expected project URL is `https://stevennpllk-crypto.github.io/space-all/`.
The GitHub Actions workflow is configured to deploy the `browser-explorer/` folder to GitHub Pages when changes are pushed to this branch. Enable Pages with **Build and deployment → GitHub Actions** if it is not already enabled. A configured workflow does not by itself confirm that a Pages deployment has succeeded.

## Current limitations
This is an interactive educational prototype, not a scientific ephemeris or a 1:1 scale model. Planet sizes and distances are compressed for navigation. Surface maps are procedural visual approximations, not NASA imagery or geologically accurate global maps. Orbital paths and the asteroid belt are illustrative, and the Moon's orbit is simplified. There is no surface landing, and physical-device or cross-browser testing has not yet been verified.
