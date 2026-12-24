# Source

- **Data:** ANSS Comprehensive Earthquake Catalog (ComCat), U.S. Geological Survey, 2016–2025. https://earthquake.usgs.gov/data/comcat/
- **Data licence:** Public domain, US government work (https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)
- **Method:** Aki, K. (1965), "Maximum likelihood estimate of b in the formula log N = a − bM and its confidence limits", Bulletin of the Earthquake Research Institute 43, 237–239.

## How the data file was made

Downloaded on 24 December 2026 from the USGS event service, one request per
year, changing the two dates each time:

```text
https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&eventtype=earthquake&minmagnitude=4&starttime=2016-01-01&endtime=2017-01-01&orderby=time-asc
```

The ten files hold 152,326 earthquakes. Magnitudes were rounded to the nearest
0.1 (halves up) and counted, which gives `data/magnitude_counts.csv`. The
location, depth and time of each event are not needed for this figure, so they
are left out. USGS revises its catalogue, so a new download can differ slightly.
