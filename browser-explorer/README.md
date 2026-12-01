# JASSIM SPACE EXPLORER (Web)

An isolated browser-based 3D Solar System exploration prototype, developed on the `jassim-space-explorer-web` branch.

## Run locally
Open `index.html` through a local static server. The Three.js ES module is loaded from jsDelivr, so an internet connection is required.

## Controls
- Drag on the scene to rotate the view.
- Mouse wheel to zoom.
- Desktop: WASD to fly, Q/E for vertical movement, Shift to move faster.
- Mobile: use the on-screen directional and vertical movement buttons; drag the scene to rotate the view.
- Select a celestial body to focus the camera.
- Pause or accelerate orbital animation.
- Cycle rendering quality between economical, balanced, and high settings to trade visual sharpness for device performance.

## Deployment
The GitHub Actions workflow is configured to deploy the `browser-explorer/` folder to GitHub Pages when changes are pushed to this branch. Enable Pages with **Build and deployment → GitHub Actions** if it is not already enabled. A configured workflow does not by itself confirm that a Pages deployment has succeeded.

## Current limitations
This is an interactive educational prototype, not a scientific ephemeris or a 1:1 scale model. Planet sizes and distances are compressed for navigation. Planet surfaces currently use procedural flat colors rather than detailed image textures; orbital paths are illustrative. The prototype has only a simplified Earth-Moon representation, no surface landing, and no verified physical-device or cross-browser test yet.
