# Wind Flow Behavior Around St. Louis Highways

A GIS and data analysis project that explains how wind speed and direction behave along the major highway corridors of the St. Louis metro area, and what drives those patterns. It pairs NOAA station observations with high-resolution HRRR model data, using **QGIS** for spatial analysis and **Python** for cleaning, comparison, and trend analysis.

**Tech stack:** QGIS 3.44 · Python (pandas, numpy, matplotlib) · NOAA GHCN-D · NOAA HRRR (GRIB2) · OpenStreetMap

---

## Problem

Wind is usually reported as a single number for a whole city, but along a highway network it behaves very differently from one corridor to the next. A stretch that runs through open terrain and lines up with the prevailing wind sees strong, sustained flow, while a stretch cutting diagonally through dense downtown blocks sees turbulence and inconsistency. Those differences matter for real decisions: infrastructure and signage design, utility grid resilience, transportation safety, and where renewable energy might make sense.

The challenge was that no single dataset captures this well. Three airport weather stations give reliable ground-truth observations but only at three points, far too coarse to describe wind along dozens of miles of highway. A model surface fills in the gaps but needs to be tied back to observations and to the physical landscape to be trustworthy.

**The question this project set out to answer:** how does wind actually behave along each St. Louis highway corridor (I-70, I-64, I-270, I-44, I-55), and *why* does each corridor behave the way it does?

---

## Approach

The strategy was to combine observed and modeled data, then interpret the result against the physical landscape, using each tool for what it does best.

**Data**
- **NOAA daily wind observations** (January 1, 2025 to April 10, 2026) from three stations, St. Louis Lambert International (MO), Cahokia / St. Louis Downtown (IL), and Spirit of St. Louis (MO). Fields used: `AWND` (average daily wind speed) and `WDF2` (direction of fastest 2-minute wind), stored in `merged_wind_data.csv`.
- **NOAA HRRR (High-Resolution Rapid Refresh)** surface output in GRIB2 format, for the high-resolution wind intensity that three point stations cannot provide.
- **OpenStreetMap** extracts for physical context: the highway network, building footprints (urban density), and water bodies (rivers).

**Python for the analytical side** (`STL Wind data-Highways.py`)
1. Load and clean `merged_wind_data.csv`: keep relevant columns, parse dates, coerce `AWND` and `WDF2` to numeric, drop missing values, and keep only valid directions (0 to 360 degrees).
2. Build a per-station summary: average, max, min, and standard deviation of wind speed, plus average direction and record counts.
3. Compare average versus maximum wind speed across the three stations.
4. Chart the monthly trend of average wind speed per station.
5. Bin directions into the eight compass sectors and compare their frequency across stations.

**QGIS for the spatial side** (`STL_highways_wind_speed.qgz`)

Built in QGIS 3.44 using the projected CRS **NAD 1983 StatePlane Missouri East (US Feet), ESRI:102696**, so overlays and distances render accurately for the region. The layers, from analysis surface down to basemap:

| Layer | Type | Source | Role |
|-------|------|--------|------|
| `wind speed` | Point | `merged_wind_data.csv` (EPSG:4326) | NOAA station wind-speed observations |
| `wind direction` | Point | `merged_wind_data.csv` (EPSG:4326) | Directional markers (based on `WDF2`) |
| `Reprojected` | Raster | Interpolated surface (reprojected to project CRS) | Wind-speed heatmap |
| `hrrr.t00z.wrfsfcf00` | Raster | NOAA HRRR GRIB2 | High-resolution model wind intensity |
| `Highways` | Line | OSM `Streets_1.2K.shp`, filtered `SPEED >= 50` | Major highway corridors |
| `Buildings` | Polygon | OSM `gis_osm_buildings_a_free_1` | Urban density context |
| `water bodies` | Polygon | OSM water, filtered `fclass = 'riverbank'` | River proximity context |
| `OSM` | Raster (XYZ) | OpenStreetMap tiles | Basemap |

The heatmap and HRRR rasters carry the wind signal; the highway, building, and water layers provide the physical context needed to interpret it. Connecting the two sides, quantitative comparison in Python and spatial pattern in QGIS, is what makes the corridor-level conclusions defensible rather than anecdotal.

---

## Solution

The analysis showed that dominant winds across the metro come from the **northwest and west**, and each corridor's behavior follows from how its alignment, surroundings, and river proximity interact with that flow.

**Corridor findings**
- **I-70 (Lambert region):** Highest and most consistent exposure. Alignment with the dominant NW winds (roughly 290 to 320 degrees) plus open terrain produce strong, sustained flow, matching the high-intensity zones in HRRR.
- **I-64 (west-central):** Moderate to high exposure. Partial alignment with W to NW winds gives steady but slightly lower speeds than I-70.
- **I-270 (loop):** Variable, because its circular alignment intersects multiple wind directions across segments.
- **I-44 and I-55 (dense urban):** Lower and more variable. Building-induced turbulence and directional misalignment fragment the flow, though HRRR still shows localized higher-intensity pockets.

**The two drivers behind the differences**
- **Water bodies:** River-adjacent corridors near the Mississippi show smoother, stronger flow due to lower surface friction.
- **Urban density:** Dense built-up areas introduce obstruction and turbulence, producing the fragmented patterns seen along I-44 and I-55.

**What the result enables**
- Identifying high wind-exposure zones for **infrastructure planning and safety**.
- **Grid resilience and risk assessment** for utility networks (for example, an Ameren use case).
- **Transportation safety** planning and flagging candidate zones for **renewable energy** siting.

**Deliverables**
- An interactive QGIS project with the full layered analysis (`STL_highways_wind_speed.qgz`).
- A reproducible Python analysis producing the station summary and charts.
- A written report and a summary map of HRRR wind intensity and direction across the corridors.

---

## Repository structure

```
.
├── STL_highways_wind_speed.qgz                            # QGIS project (all layers + styling)
├── STL Wind data-Highways.py                              # Python cleaning + analysis script
├── merged_wind_data.csv                                   # NOAA station data (input; not versioned)
├── Wind_flow_behavior_around_STL_highways_-_Report.docx   # Full written report + findings
├── Wind_flow_behavior_around_STL_highways_image.png       # HRRR wind intensity + direction map
└── README.md
```

Large source datasets (the HRRR GRIB2 file and the OSM shapefile extracts) are treated as external inputs and are not stored in the repo. See **Reproducing the project** for where they belong.

---

## Reproducing the project

**Requirements**
- QGIS 3.44 or newer
- Python 3.9+ with `pandas`, `numpy`, and `matplotlib`

**Steps**
1. Place `merged_wind_data.csv` and the OSM / HRRR source files in a local data folder.
2. Run the Python script to generate the summary tables and charts:
   ```bash
   pip install pandas numpy matplotlib
   python "STL Wind data-Highways.py"
   ```
   Update the `pd.read_csv(...)` path near the top of the script to point at your copy of `merged_wind_data.csv`.
3. Open `STL_highways_wind_speed.qgz` in QGIS. Because the project stores data-source paths from the original machine, QGIS may prompt to relink missing layers, point each one at your local copy of its source (CSV, GRIB2, and the OSM shapefiles).

---

## Assumptions and limitations

- Only stations reporting both wind speed and direction were used, so directional analysis stays reliable; stations without direction data were excluded.
- Daily aggregated data was used to capture stable, interpretable patterns rather than noisy sub-daily readings.
- The heatmaps are interpolation-based and the HRRR layer is model output. They support decision-making but do not represent a full physical wind simulation.

---

## Author

**Sathwika Rupireddy** · [github.com/Sathwika0526](https://github.com/Sathwika0526)

A St. Louis focused geospatial analysis that integrates GIS, Python, and HRRR data to turn raw wind observations into interpretable, decision-ready insight.
