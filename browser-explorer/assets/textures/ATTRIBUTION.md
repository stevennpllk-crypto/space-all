# Texture attribution

## Planet and Sun maps

The 2K equirectangular maps for the Sun, Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune, and Earth's Moon are by Solar System Scope.

- Source: https://www.solarsystemscope.com/textures/
- License: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Attribution: Solar System Scope

Solar System Scope notes that its planetary maps are based on NASA elevation and imaging data, with tuned colors; some unmapped areas are filled with illustrative terrain. These are visual maps, not scientific measurement products.

## Selected natural satellite maps

The maps for Io, Europa, Ganymede, Callisto, Titan, and Triton are attributed by the upstream texture package to the USGS Astrogeology Science Center and NASA mission imagery (Galileo SSI, Voyager, and Cassini). NASA/USGS imagery is public domain; credit is retained here.

- Source package: https://github.com/Sanghel/solar-system-3d
- USGS Astrogeology: https://astrogeology.usgs.gov/

The remaining moons continue to use their existing mission-map sources when available. No NASA endorsement is implied.


## Additional Uranian and Saturnian moon maps

Bundled 1024×512 mission-map derivatives for Enceladus, Rhea, Miranda, Ariel, Umbriel, Titania, and Oberon were prepared from NASA/JPL public-domain mission imagery (Voyager and Cassini) by the Solar_System_3D texture preparation pipeline. The pipeline records the source image identifiers, map-gap handling, colour adjustments, and longitude alignment:

- Preparation script: https://github.com/Local-Equinox/Solar_System_3D/blob/f64f507af0c97d339fa859e3e2fea3ddda80ab6b/tools/prepare_moon_textures.py
- Source maps: NASA/JPL-Caltech, Voyager and Cassini mission imagery (public domain)
- Derivative source package: https://github.com/Local-Equinox/Solar_System_3D

Some Voyager coverage gaps are filled with a flat mean colour rather than invented surface detail. No NASA endorsement is implied.


## Lunar elevation data

`lunar_elevation.jpg` is the Lunar Orbiter Laser Altimeter (LOLA) global elevation map distributed by NASA Goddard Space Flight Center Scientific Visualization Studio. It is used as a non-colour displacement/height texture for lunar relief.

- Source: https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/ldem_3_8bit.jpg
- Mission/instrument: Lunar Reconnaissance Orbiter · LOLA
- Credit: NASA/GSFC/LOLA
- License: NASA public domain
