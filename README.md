# London Tube Flow Particles

Interactive GPU particle map of London Underground weekday origin–destination flows, 2000–2017, aggregated to MSOA, with wool-thread (force-directed) edge bundling.

It is a browser port of a Grasshopper particle system: OD lines are divided into points (`round(frequency / busiest line × trips)`), the points of each line form a chain with clamped ends, and every pair of points closer than the attraction distance pulls together while springs keep neighbouring points at the rest length. Attraction runs on the GPU (WebGL 2), one fragment per point.

Open `index.html` through any static web server (for example GitHub Pages). Opening the file directly from disk will not load the data files.

## Controls

- Time: year, period (Early, AM peak, Midday, PM peak, Evening, Late), timer, reset
- Edge bundling: attraction distance, attraction force, relative rest length, spring constant, iterations per frame
- Particles: frequency, flowing or static, speed, size, brightness
- Theme: Night (dark, additive glow) or Day (light grey ground, blue ramp)
- Spatial unit: MSOA (OD between MSOA centroids, counts by borough or MSOA) or Stations (OD station to station, counts in equal-area hexagons of adjustable size)
- Layers: particles, bundled polylines, stations, zone points, points by area (33 boroughs or 1,002 MSOAs)
- Tube network: Underground, DLR, the old East London line and the Elizabeth line (TfL Rail from 2015) in TfL colours, drawn under the particles, for any year 2000–2026, either following the OD year or set separately

Every slider has a number box for exact values.

## Data

- Transport for London, Rolling Origin and Destination Survey (RODS) OD matrices 2000–2017, released under freedom of information
- Station locations: NaPTAN, Department for Transport, Open Government Licence v3.0
- MSOA 2021 boundaries: Office for National Statistics, Open Government Licence v3.0. Contains OS data © Crown copyright and database right

`data/od_YEAR.json` holds one row per MSOA pair and period: origin zone index `o`, destination zone index `d`, period `p` (1–6) and typical weekday trips `t`. Coordinates are British National Grid metres minus (530000, 180000).

`data/ods_YEAR.json` has the same layout with `o` and `d` indexing `data/stations.json`: the RODS station-to-station matrices rounded to whole trips (Shoreditch, closed 2006, has no coordinates and is left out). `scripts/prep_stn.py` builds them.

`data/network.json` lists stations and, for each line, station-to-station sections with the first and last year they were open (a year includes sections that opened or closed during it). Sections are straight lines between stations, not track geometry. `scripts/network.py` builds it from the NaPTAN station list.
