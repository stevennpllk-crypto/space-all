# JASSIM SPACE EXPLORER (Web)

An isolated browser-based 3D Solar System exploration prototype, developed on the `jassim-space-explorer-web` branch.

## Run locally
Open `index.html` through a local static server. The Three.js ES module is loaded from jsDelivr, so an internet connection is required.

## Controls
- Drag to rotate the view.
- Mouse wheel / trackpad to zoom.
- Desktop: WASD to fly, Q/E for vertical movement, Shift to move faster.
- Select a celestial body to focus the camera.
- Pause or accelerate orbital animation.

## Deployment
The GitHub Actions workflow deploys the `browser-explorer/` folder to GitHub Pages when changes are pushed to this branch. Enable Pages with **Build and deployment → GitHub Actions** if it is not already enabled.

## Current limitations
This is an initial interactive prototype, not a scientific ephemeris or a 1:1 scale model. Planet sizes and distances are compressed for navigation. Textures, precise orbital data, moons, surface landing, and mobile joystick controls are future work. It has not yet been verified on a physical phone or across browsers.
