# Scientific model — JASSIM SPACE EXPLORER

## Implemented in the browser build

The eight major planets use a Keplerian two-body orbit around the Sun. Each orbit uses:
- semi-major axis (a), represented in astronomical units (AU);
- eccentricity (e), which determines the elliptical shape;
- inclination (i), relative to the ecliptic;
- sidereal orbital period (T), in Earth days;
- sidereal rotation period, in hours. Negative values are retrograde.

For each animation step, mean anomaly advances according to the selected simulation-time multiplier. Eccentric anomaly is solved iteratively from Kepler's equation:

`M = E - e sin(E)`

The orbital position in the orbital plane is:

`x = a(cos(E) - e)`

`z = a sqrt(1 - e²) sin(E)`

The orbit plane is then tilted by its inclination. This replaces the former circular, arbitrary-speed paths.

The displayed AU scale is linear: 6.7 scene units per AU. The displayed planet radii are intentionally enlarged and are NOT to the same scale as the Sun or orbital distances, so planets remain visible and selectable on phones.

## Data provenance

The browser planetary values are rounded reference values compiled from:
- NASA/NSSDC Planetary Fact Sheet (diameters, rotation periods, orbital periods, distances, eccentricities and inclinations): https://nssdc.gsfc.nasa.gov/planetary/factsheet/
- NASA/JPL Solar System Dynamics — Planetary Physical Parameters: https://ssd.jpl.nasa.gov/planets/phys_par.html
- NASA/NSSDC Fact Sheet notes explaining orbital and rotation fields: https://nssdc.gsfc.nasa.gov/planetary/factsheet/planetfact_notes.html

The application should preserve these source links when values are revised. Values are rounded for display; they are not a substitute for high-precision ephemerides.

## Known limitations — do not describe this as a complete physical simulation

1. This is a Keplerian approximation, not an N-body integration. Mutual planetary perturbations, relativistic corrections, precession, and small-body gravitational effects are not included.
2. The initial mean anomalies are provisional visual starting phases, not a verified position solution for the current date. Therefore the displayed positions must not be presented as today's precise planetary ephemeris.
3. The Sun and planet radii are not shown at one common physical scale. The planetary orbit radii use a linear AU mapping, but body sizes are enlarged.
4. Natural satellite orbits are currently visual/educational approximations. Their orbital elements, inclinations, librations, and parent-body motion have not yet been replaced with a complete JPL satellite ephemeris.
5. The current scene does not yet calculate gravity-driven free-flight trajectories, spacecraft thrust, collision dynamics, atmosphere entry, or surface gravity. Those require a separate physical flight model and verified constants.
6. Procedural fallback textures are illustrative, not scientific imagery. A texture is only a verified data product when its source, projection, resolution, and licensing are recorded.

## Next scientific milestones

- Add JPL Horizons ephemerides for date-specific position and velocity vectors.
- Replace provisional initial phases with epoch-specific state vectors.
- Add validated axial tilts, pole directions, flattening and spin-axis orientation.
- Add satellite orbital elements and parent-relative Keplerian propagation.
- Implement SI-unit gravity and spacecraft motion with conservation checks.
- Replace fallback surfaces with attributed NASA/USGS/Solar System Scope maps and document each texture's provenance.
- Add automated numerical tests for Kepler's equation, period closure, perihelion/aphelion distances, and AU conversions.


## Live JPL Horizons position snapshot

The browser now offers a user-triggered **Update JPL positions** action. It requests one heliocentric Cartesian state vector for each of the eight planets from the official JPL Horizons API, using:
- `EPHEM_TYPE='VECTORS'`, `CENTER='@sun'`;
- `TLIST` at the current UTC date/time;
- `OUT_UNITS='AU-D'`, `VEC_TABLE='2'`;
- `REF_PLANE='ECLIPTIC'`, `REF_SYSTEM='ICRF'`, `VEC_CORR='NONE'`.

The returned XYZ position is converted from AU into scene units. The Ecliptic X/Y/Z axes are mapped to Three.js X/Z/Y because Three.js uses Y as its vertical axis. Once a JPL snapshot is applied, the approximate Kepler animation is paused for planet translation so it does not overwrite the authoritative snapshot. The user can refresh the snapshot to obtain a new epoch.

Official API documentation: https://ssd-api.jpl.nasa.gov/doc/horizons.html

Important: this is a date/time-specific heliocentric position snapshot, not continuous live integration. If the API is unreachable, blocked by browser cross-origin policy, or returns an error, the UI reports the failure and retains the existing approximate orbit display. No JPL response is treated as received until the request is parsed successfully. The snapshot currently updates the eight planets only; natural satellite positions remain approximate.
