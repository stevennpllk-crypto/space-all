# Solar System Scope — Simulation clock

The Scope prototype advances at **12 simulated Earth days per real second** when its speed control is set to 1. Both orbital motion and axial rotation now use the same simulated-day step.

For a body with an orbital period of P Earth days, the orbit advances by:

`360 × simulatedDays / P` degrees per frame.

For a body with a signed rotation period of H hours, axial spin advances by:

`sign(H) × 360 × simulatedDays × 24 / abs(H)` degrees per frame.

A negative rotation period represents retrograde rotation (currently Venus and Uranus in the catalog). The simulation speed control scales planetary orbits, axial rotation, and natural-satellite orbits together. Pause and the global animation toggle also stop the moon orbits, preventing satellites from continuing to move while the main system is frozen.

The displayed planet sizes and orbital distances remain compressed for readability. This is an educational real-time visualization, not a high-precision ephemeris. The GitHub validation workflow checks source consistency and a numerical Earth-spin sanity range; it does not replace Unity compilation, device profiling, or an Android build.
