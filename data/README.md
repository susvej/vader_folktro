# Weather data

Raw series files and the tables the pipeline derives from them (story 5.1). The raw
files stay files: they are described in the graph with DCAT (`graph/datasets/`) but
never turned into triples (spike 2.1, A-05).

| Path | What it holds |
|---|---|
| `raw/` | The raw series, byte for byte as downloaded (the Stockholm minimum and maximum zip is ours, around four such files): three on 2026-12-24, the climate history database and five more SMHI series on 2026-12-28, four for the January tests (story 4.7) on 2026-12-29 |
| `derived/` | One CSV per series written by `uv run vaderlore-pipeline`: the mean per calendar day for every variable, 366 rows (spike 2.1, R1). Do not edit by hand |

Line endings are never converted in either folder (`.gitattributes`): the pipeline
checks each raw file against the SHA-256 in its DCAT description and records the
SHA-256 of each derived file.

## The raw files

| File | Series | Dataset description | Download URL |
|---|---|---|---|
| `raw/uppsala_tm_1722_2025.zip` | Uppsala daily mean temperature 1722–2025, observed and urban-corrected (data sheet A) | `graph/datasets/uppsala-temperature.ttl` | https://www.smhi.se/download/18.78f4b4b41a0f1235dbe61df/1794929147282/uppsala_tm_1722_2025.zip (changes with each yearly reissue; start from the [landing page](https://www.smhi.se/data/temperatur-och-vind/temperatur/uppsalas-temperaturserie)) |
| `raw/stockholm_daily_mean_temperature.csv` | Stockholm daily mean temperature from 1756: raw, homo, adjust (data sheet B) | `graph/datasets/stockholm-temperature.ttl` | https://bolin.su.se/data/data/stockholm_daily_mean_temperature.csv |
| `raw/smhi-p5-97520-corrected-archive.csv` | Uppsala daily precipitation from 1836, SMHI station 97520 (data sheet D) | `graph/datasets/uppsala-precipitation-97520.ttl` | https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/5/station/97520/period/corrected-archive/data.csv |
| `raw/smhi-stockholm-minmax.zip` | Stockholm daily minimum and maximum from 1941: four SMHI CSVs (parameters 19, 20; stations 98210, 98230), zipped by us, each member unchanged. The files' metadata says 1859, but their first row is 1941-01-01 | `graph/datasets/stockholm-temperature-minmax.ttl` | https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/{19,20}/station/{98210,98230}/period/corrected-archive/data.csv |
| `raw/dwd-tageswerte_KL_03987_18930101_20251231_hist.zip` | DWD daily values, Potsdam 1893–2025 | `graph/datasets/dwd-potsdam-daily.ttl` | https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/historical/ |
| `raw/hadcet-meantemp_daily_totals.txt` | HadCET daily mean temperature from 1772 | `graph/datasets/hadcet-daily-mean.ttl` | https://hadleyserver.metoffice.gov.uk/hadobs/hadcet/data/meantemp_daily_totals.txt |
| `raw/hadcet-mintemp_daily_totals.txt` | HadCET daily minimum temperature from 1878 (story 4.8) | `graph/datasets/hadcet-daily-min.ttl` | https://hadleyserver.metoffice.gov.uk/hadobs/hadcet/data/mintemp_daily_totals.txt |
| `raw/HadEWP_daily_totals.txt` | HadEWP daily precipitation from 1931 | `graph/datasets/hadewp-daily.ttl` | https://www.metoffice.gov.uk/hadobs/hadukp/data/daily/HadEWP_daily_totals.txt |
| `raw/klimathistorisk-databas-1500-1870.zip` | Climate history database for Sweden 1500–1870; the start page quotes Årstafrun's weather notes from it (story 7.9). Not read by the pipeline | `graph/datasets/klimathistorisk-databas.ttl` | https://api.researchdata.se/dataset/snd1216-1/1/file/data/klimathistorisk-databas-for-sverige-1500-1870.zip ([landing page](https://researchdata.se/en/catalogue/dataset/snd1216-1)) |
| `raw/smhi-p5-98210-…csv`, `raw/smhi-p5-98230-…csv` | Stockholm daily precipitation, 1859–2024 and from 1996 (story 7.6) | `graph/datasets/stockholm-precipitation-*.ttl` | SMHI metobs, parameter 5, `corrected-archive` |
| `raw/smhi-p8-98210-…csv`, `raw/smhi-p8-98230-…csv` | Stockholm snow depth, 1947–2024 and from 2025 (story 7.6) | `graph/datasets/stockholm-snow-depth-*.ttl` | SMHI metobs, parameter 8, `corrected-archive` |
| `raw/smhi-p8-97520-…csv` | Uppsala snow depth from 1947 (story 7.6) | `graph/datasets/uppsala-snow-depth-97520.ttl` | SMHI metobs, parameter 8, `corrected-archive` |

The data sheets are in
`_bmad-output/initiative-vaderlore-och-historia/research/smhi-series/smhi-series.md`.

## Credits

Show these with anything built from the data, together with the statement that the data
has been processed (NFR-LIC-03). The same wording is in each dataset's `:creditText` and
`:processingNote`.

- **Uppsala temperature:** Källa: SMHI, Uppsalas temperaturserie (bearbetad av
  H. Bergström, Uppsala universitet; Bergström & Moberg 2002, Climatic Change
  53:213–252). Licens CC BY 4.0. The file asks users to cite Bergström, H., Moberg, A.:
  Daily air temperature and pressure series for Uppsala (1722-1998), Climatic Change
  53:213-252. The zip states no licence; by owner decision (2026-12-23) it is treated as
  covered by SMHI's CC BY 4.0.
- **Stockholm temperature:** Anders Moberg (2020) Stockholm Historical Weather
  Observations — Daily mean air temperatures since 1756. Dataset version 2. Bolin
  Centre Database. https://doi.org/10.17043/stockholm-historical-daily-temperature-2.
  Licence ODC-By. From 2013 the raw values are SMHI open data, station 98230, CC BY 4.0.
- **Climate history database:** Söderberg, J., Leijonhufvud, L., Retsö, D.,
  Söderlind, U. & Moberg, A. (2021), Climate history database for Sweden 1500–1870,
  Stockholm University. https://doi.org/10.5878/a731-9n75. Licence CC BY 4.0.
- **Uppsala precipitation:** Källa: SMHI öppna data, station 97520 Uppsala, nederbörd.
  Licens CC BY 4.0.

SMHI's terms: "Du ska ange SMHI som källa och även ange om du har ändrat i
licensmaterialet."

Credits for the January series: **Stockholm minimum and maximum** SMHI, CC BY 4.0.
**Potsdam** Deutscher Wetterdienst, CC BY 4.0. **HadCET and HadEWP** Met Office Hadley
Centre, Open Government Licence v3.0.

## Today's weather (story 7.6)

The site build writes `vader/MM-DD.json`, one per date, from the temperature, precipitation
and snow series above (`weather_history.py`; observed temperatures, not the
urban-corrected ones). `uv run vaderlore-weather` writes `vader/idag.json` from SMHI's
forecast and latest observations, with the endpoints and stations in `weather.toml`; the
workflow runs it every hour. Neither file is committed. SMHI data is CC BY 4.0 ("Källa:
SMHI", and say that it has been processed).

## Refreshing a raw file

SMHI's service rules ask users to cache downloads and not to fetch the same data
repeatedly, so refresh only when a new version is needed (the Uppsala zip is reissued
around January each year; the Stockholm file and the precipitation archive grow).

1. Download the file from the URL above and replace the file in `raw/` (keep the name,
   or change `:localPath` to match).
2. In its dataset description in `graph/datasets/`, update the distribution: the
   distribution IRI and title (they carry the version date), `dcat:downloadURL` if it
   changed, `dct:issued` (the publisher's file date, where there is one),
   `dcat:version`, `:downloadedOn` and the SHA-256 in `spdx:checksumValue`
   (`sha256sum data/raw/<file>`). Update the title and description if the years covered
   changed.
3. Commit the code you run with, then run `uv run vaderlore-pipeline` and
   `uv run vaderlore-check`, and commit `data/raw/`, `graph/datasets/`,
   `data/derived/` and `graph/results/` together.
