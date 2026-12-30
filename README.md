# Data Centers Next Door

Where data centers have opened in the Chicago metro area, and what home values and household utility bills
look like in the ZIP codes around them. A course project for CAPP 30122 at the University of Chicago,
Winter 2026, by Logan Burton, Rodrigo França Chaves, Sinan Grehan and Carlos Eduardo Vargas.

**Dashboard: [rodrigofch7.github.io/data-centers](https://rodrigofch7.github.io/data-centers/)**

[![The dashboard's map: ZIP codes shaded by the share of households with electricity bills of $150 or more a month, with data center markers and an aerial view of one facility](images/dashboard.jpg)](https://rodrigofch7.github.io/data-centers/)

The dashboard is a static page that rebuilds its measures from the raw sources (see
[Known data issues](#known-data-issues)). The original Shiny dashboard in `shiny_app/` still runs at
[rodrigofrancac.shinyapps.io/project-datacenter-urban-effects](https://rodrigofrancac.shinyapps.io/project-datacenter-urban-effects/).

**The analysis is descriptive.** It compares the ZIP codes where data centers opened with the rest of the metro
area. It has no design that would separate an effect of a data center from what was already happening in those
ZIP codes, so none of its comparisons should be read as causal.

## What is in the data

- **Facilities.** We scraped Data Center Map's Chicago listings: 186 distinct listings at 123 street addresses.
  The team then matched facilities by hand to the first operation permit for their backup generators, from
  Business Insider's permit-based map, and found a permit for **45 facilities**, issued between 2000 and 2024.
  44 of the 45 come from the scrape; DC26 does not (see below).
- **Where they are.** The 45 sit at 44 addresses in 22 ZIP codes. Only 9 are in City of Chicago ZIP codes; 14 are
  in a single suburban ZIP code, 60007 (Elk Grove Village). By county: Cook 32, DuPage 10, Lake 2, DeKalb 1.
  Facilities are placed by ZIP code, not by street address.
- **Study area.** 660 ZIP codes in and around the metro area. Zillow assigns 380 of them to the
  Chicago-Naperville-Elgin metro area, and those 380 are the benchmark for every metro comparison. Zillow's
  metro field is not a Census metropolitan area definition.

## Data sources

| Source | What it provides | In this repository |
|---|---|---|
| [Data Center Map](https://www.datacentermap.com/usa/illinois/chicago/) | Facility listings, scraped | Yes, the scraped CSVs |
| [Business Insider data center map](https://www.businessinsider.com/data-center-locations-us-map-ai-boom-2025-9) | Air permits for backup generators, used for each facility's first operation permit year | Yes, the hand-made match file |
| [Zillow Research](https://www.zillow.com/research/data/) | Zillow Home Value Index by ZIP code, monthly from January 2000 to January 2026, averaged by calendar year | Yes |
| [IPUMS NHGIS](https://www.nhgis.org/) | ACS 5-year ZCTA tables: B25132 (monthly electricity costs) and B25134 (annual water and sewer costs) for 2017–2021 to 2020–2024; B25104 (monthly housing costs) for 2007–2011 to 2020–2024 | **No.** The NHGIS terms do not allow redistribution; see below |
| [Census Bureau API](https://www.census.gov/data/developers.html) | ACS 2018–2022 5-year estimates for the Shiny dashboard: population, income, tenure, broadband, poverty, unemployment | Fetched at run time |
| [Census TIGER/Line](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html) | 2020 ZCTA polygons and land areas for the study area | Yes, `data/spatial_data/cities/ChicagoMetroArea.parquet` |

Three inputs were prepared outside the repository's Python code: the ZIP code list
(`data/chicago_metro_zips.csv`), the study area polygons (`ChicagoMetroArea.parquet`) and the Zillow extract
joined to them (`zillow_chicago_metro_region.csv`).

### Getting the NHGIS extracts

Create a free account at [nhgis.org](https://www.nhgis.org/) and request two extracts at the
5-digit ZIP Code Tabulation Area level:

1. **Utility bills**, into `data/energy and water data/`: tables B25132 and B25134 from the ACS 5-year datasets
   2017–2021, 2018–2022, 2019–2023 and 2020–2024.
2. **Housing costs**, into `data/hhc/`: table B25104 from every ACS 5-year dataset from 2007–2011 to 2020–2024
   (14 datasets).

NHGIS numbers extracts per account, so rename the files to the names the scripts read (listed in
`processing_water_energy.py` and `cleaning_utilities.py`, for example `nhgis0003_ds273_20245_zcta.csv`).

Cite NHGIS as: Jonathan Schroeder, David Van Riper, Steven Manson, Katherine Knowles, Tracy Kugler, Finn Roberts,
and Steven Ruggles. *IPUMS National Historical Geographic Information System: Version 20.0* [dataset].
Minneapolis, MN: IPUMS. 2025. [doi.org/10.18128/D050.V20.0](http://doi.org/10.18128/D050.V20.0)

## Setup

Requires Python 3.13 and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/Rodrigofch7/data-centers-urban-effects.git
cd data-centers-urban-effects
uv sync                     # add --extra geocode to rerun the geocoders
```

`preparing_data_for_dashboard.py` needs a Census API key
([free sign-up](https://api.census.gov/data/key_signup.html)) in a `.env` file at the repository root:

```
CENSUS_API_KEY=your_key_here
```

Run every script from the repository root, since several use paths relative to it, as
`uv run python -m data_centers_next_door.<folder>.<script>`.

## Pipeline

Steps marked *manual* have no script.

| Step | Script or file | Writes |
|---|---|---|
| 1. Scrape listings | `webscrapping/webscrapping_data_centers.py`, `webscrapping_data_centers_chicago_metro_region.py` | `top_us_cities_datacenters.csv`, `il_in_wi_datacenters.csv` |
| 2. Geocode (optional) | `geocoding/geocoding.py`, `geocoding_chicago_metro_area.py` | shapefiles in `data/spatial_data/centers/` |
| 3. Deduplicate Chicago listings by street address | `data_preparation/chicago_dc_clean_merge.py` | `data/chicago_data_centers.csv` (124 rows) |
| 4. *Manual:* match facilities to first operation permits | | `chicago_data_centers_match (first_permit).csv` |
| 5. Yearly home values | `data_preparation/zillow_data.py` | `zillow_yearly_estimates_chicago_metro.csv` |
| 6. Join facilities to home values | `data_preparation/datacenters_housing_merge.py` | `datacenters_housing_merged.csv` |
| 7. Utility bill counts, wide by ZIP code | `data_preparation/processing_water_energy.py` | `nhgis_energy_water_wide.csv` |
| 8. Utility and housing cost scores | `hc_and_utility_scores/cleaning_utilities.py` | files in `data/clean_elecwater_hc_scores/` |
| 9. Facility table with before and after values | `data_preparation/chicago_dc_clean_merge.py` | `data/chicago_data_centers_final.csv` |
| 10. *Manual:* changes before and after | | `data/chicago_data_centers_final_w_changes.csv` |
| 11. Impact index | `data_analysis/index_creation.py` | `data/chicago_data_centers_impact_scores.csv` |
| 12. Shiny dashboard data | `data_preparation/preparing_data_for_dashboard.py` | `shiny_app/Data/Chicago.gpkg`, `ChicagoDataCenters.gpkg` |
| 13. Charts | `data_visualizations/*.py` | `data/Visualizations/` |

The impact index ranks each facility's change in home value and in housing cost score into deciles and averages
the two with equal weights; `data_analysis/DataMethodology.md` gives the formula and a z-score alternative. The
index inherits the housing cost score problems described below.

To run the Shiny dashboard locally:

```bash
uv run shiny run shiny_app/app.py
```

## Tests

```bash
uv run pytest
```

Tests that read the cleaned NHGIS files skip when those files have not been built.

## Known data issues

**Fixed (30 December 2026).** `zillow_data.py` dropped every ZIP code whose City or Metro field is blank in the
Zillow file, so 43 ZIP codes had no yearly values and four were missing from the metro benchmark (376 instead of
380). None of the 45 facility ZIP codes was affected.

**Open, documented here and not fixed:**

- **Housing cost score** (`cleaning_utilities.py`). The denominator counts the total column, every bucket, the
  "No cash rent" column and the merged "$2,000 or more" column on top of its parts, so it is about 2.1 times the
  household count, and a higher share paying $2,000 or more can lower the score. In the 2007–2011 to 2010–2014
  tables, which have 15 columns instead of 17, "No cash rent" is folded into "$2,000 or more". B25104 covers owners
  and renters; an earlier version of this README quoted the definition of selected monthly owner costs, which
  covers owners only. This affects `HC_Score_Before`, `HC_Score_After` and the impact index. The static dashboard
  does not use the score.
- **Manual changes file.** `chicago_data_centers_final_w_changes.csv` treats missing values as zero. DC03, DC04 and
  DC43 have no score before the permit, yet their score change equals the score after it; DC35 has no home value
  before, yet its home value change equals the value after it. `index_creation.py` reproduces the impact scores
  from this file, so the Shiny dashboard's impact charts carry these errors.
- **Shiny dashboard values.** `Chicago.gpkg` fills missing values by KNN imputation (five neighbors) and clips
  them to the observed range. Its poverty rate divides people below the poverty line by total population rather
  than by the population whose poverty status is determined (the B17001 universe).
- **Utility bill shares** are shares of households billed directly for electricity or water, not of all
  households.
- **Facility records.** DC26 (Amazon, listed as Portage, Indiana) sits in ZIP code 60148 (Lombard, Illinois) and is
  not in the scrape. DC17 matched a scraped row that names a different operator (KARIS Critical). The geocoded point
  for 8080 S DuSable Lake Shore Dr falls outside its ZIP code.

## Repository layout

```
data_centers_next_door/   the pipeline, by stage (see Pipeline)
data/                     scraped, matched and derived data; NHGIS extracts are not committed
shiny_app/                the original Shiny dashboard and its data
tests/                    pytest suite
milestones/               course milestone submissions
images/                   README image
```

## Team

Main contributions, from the commit history:

- **Logan Burton** ([@StLaurentMTL](https://github.com/StLaurentMTL)): the impact index and its methodology, the
  openings-over-time chart, index tests. lburton12@uchicago.edu
- **Rodrigo França Chaves** ([@Rodrigofch7](https://github.com/Rodrigofch7)): scraping, geocoding, Zillow and
  ACS utility bill processing, dashboard data and the Shiny dashboard. rchaves@uchicago.edu
- **Sinan Grehan** ([@sinangrehan](https://github.com/sinangrehan)): utility and housing cost scores, the join of
  facilities to home values, the study area ZIP list. sinangrehan@uchicago.edu
- **Carlos Eduardo Vargas** ([@cev2030](https://github.com/cev2030)): the permit match, the facility cleaning and
  merge, the before and after charts. cev@uchicago.edu

There is no license file, so reuse of the code needs the authors' permission.
