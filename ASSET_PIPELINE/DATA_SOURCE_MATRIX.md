# Scientific data-source matrix

This matrix controls what each GLB is allowed to claim. A visual texture is not automatically a DEM, and a shaded-relief image is not a measured height field.

| Body / group | Primary source family | Geometry evidence | Asset policy |
|---|---|---|---|
| Earth | NOAA ETOPO 2022; NASA Blue Marble Next Generation | Global elevation/bathymetry raster and global surface imagery | DEM-driven ellipsoid mesh; atmosphere, clouds, night lights remain separate layers |
| Mercury | MESSENGER MDIS DEM V1.0, NASA PDS DOI 10.17189/1520282 | Derived global/regional DEM products | Use DEM where coverage and product metadata support it; preserve gaps |
| Venus | Magellan Global Topographic Data Record, NASA PDS DOI 10.17189/1522522 | Radar-altimetry topography, approximately 5 km grid | DEM geometry with radar mosaic material; do not use optical Earth-like albedo |
| Moon | LRO LOLA data, NASA PDS Geosciences / LOLA Data Node | Global laser-altimeter topography | DEM geometry and separately sourced optical mosaic |
| Mars | MGS MOLA and MOLA/HRSC products via USGS Astrogeology | Global topography, with higher-resolution regional DEM products | Global base mesh plus local high-detail terrain patches |
| Phobos, Deimos | NASA PDS Small Body Optical Shape Models Bundle V1.0 / PDS3 V2.1 | Published spacecraft-imaging shape models and image mosaics | Use measured irregular shape mesh; texture coverage is documented separately |
| Titan | Cassini RADAR, VIMS, ISS and derived shape/topography products | Sparse direct altimetry/SARtopo coverage with global interpolated products | Preserve coverage/uncertainty masks; distinguish measured strips from interpolated terrain |
| Enceladus | Cassini imaging; published global stereo-photoclinometry shape model | Published global shape model at ~500 m resolution | Use archived model if redistribution and file provenance are confirmed; otherwise ellipsoid plus cited imagery |
| Jupiter, Saturn, Uranus, Neptune | NASA/JPL/USGS spacecraft and telescope map products | No solid surface; atmospheric cloud-top appearance | GLB atmospheric globe, not a rocky terrain body |
| Io, Europa, Ganymede, Callisto | Voyager/Galileo/Juno imagery and USGS/JPL map products | Image mosaics; topographic coverage varies by body | Use measured shape/DEM only where published; otherwise ellipsoid + texture, explicitly labelled |
| Pluto | New Horizons LORRI/MVIC map and shape products | Regional-to-global image coverage; DEM coverage limited | Preserve unmapped regions; do not invent global relief |
| Ceres | Dawn Framing Camera and laser-altimetry/shape products | Shape and topography products from Dawn | Use source shape/DEM products after product-level provenance check |
| Eris, Haumea, Makemake | Ground/space telescope photometry and occultation constraints | No resolved global terrain map | Reference ellipsoid only; no fabricated craters or surface details |

## Authoritative starting references

- NOAA ETOPO 2022 product and downloads: https://www.ncei.noaa.gov/products/etopo-global-relief-model
- NASA Blue Marble Next Generation: https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/
- Mercury MESSENGER MDIS DEM V1.0 (PDS): https://pds.nasa.gov/ds-view/pds/viewDataset.jsp?dsid=MESS-H-MDIS-5-DEM-ELEVATION-V1.0
- Venus Magellan GTDR (PDS): https://pds.nasa.gov/ds-view/pds/viewDataset.jsp?dsid=MGN-V-RDRS-5-GDR-TOPOGRAPHIC-V1.0
- Lunar LOLA archive and current-release guidance: https://pds-geosciences.wustl.edu/missions/lro/lola.htm
- Mars MOLA global map product (USGS Astrogeology): https://astrogeology.usgs.gov/search/map/mars_global_surveyor_mola_globe
- Small Body Optical Shape Models (NASA PDS SBN): https://sbn.psi.edu/pds/resource/oshape.html
- Titan RADAR-derived products and shape/DEM resources: https://pds-atmospheres.nmsu.edu/data_and_services/atmospheres_data/Cassini/inst-radar.html
- Titan global topography context: https://science.nasa.gov/missions/cassini/cassini-shapes-first-global-topographic-map-of-titan/
- JPL/USGS legacy global image maps for the Galilean satellites: https://maps.jpl.nasa.gov/tmaps/jupiter.html

## Data integrity rules

1. Record exact dataset ID, version, product URL, access date, projection, coordinate frame, vertical datum, units, no-data values, and redistribution terms.
2. Keep measured, interpolated, inferred, and purely visual data in distinct layers and metadata fields.
3. A global map with gaps must retain a coverage mask; do not silently fill gaps with invented detail.
4. A global interpolation is not equivalent to global direct measurement. Record the interpolation method and uncertainty where published.
5. Do not infer a terrain height map from a color image or shaded-relief picture.
6. If the data product cannot be obtained or its license cannot be confirmed, mark the asset as blocked rather than silently substituting a decorative model.
