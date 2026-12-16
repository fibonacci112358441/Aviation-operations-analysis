# Flight Tracking Continuity Analysis

**航空轨迹观测连续性分析 | Python · Pandas · SQLite · SQL · Tableau**

An independent portfolio project exploring the completeness and temporal continuity of real-world aircraft trajectory observations. It combines reproducible sampling, data quality assessment, SQL analytics and interactive business intelligence reporting.

## Interactive Dashboard

[**Open the Tableau Public dashboard →**](https://public.tableau.com/views/FlightTrackingContinuityDashboard/Dashboard1?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

The dashboard contains three KPI cards, an aircraft-level scatter plot, a continuity segmentation chart and a Top 10 long-gap ranking. Select a continuity category to explore the corresponding observations in the scatter plot.

## Project Overview

The project investigates the frequency and continuity of aircraft position observations in an archived flight-tracking dataset. Its purpose is to identify differences in observation quality and communicate the limitations of tracking data, rather than to assess flight safety or actual airspace coverage.

## Key Results

| Metric | Result |
| --- | ---: |
| Available trajectory files | 76,917 |
| Randomly selected files | 500 |
| Extracted observations | 728,166 |
| Retained observations after cleaning | 728,165 |
| Valid consecutive observation intervals | 727,018 |
| Median observation interval | 4.02 seconds |
| Intervals over 30 seconds | 8,174 (1.12%) |
| Intervals over 60 seconds | 4,752 (0.65%) |
| Aircraft IDs with at least 100 intervals | 428 |

The Tableau aircraft-count KPI shows 493 identifiers with valid intervals; the 500 figure refers to the original sampled files and identifiers before interval aggregation. The overall long-gap rate is calculated as the total number of intervals exceeding 60 seconds divided by the total number of valid intervals, not the average of aircraft-level percentages.

## Analytical Workflow

```mermaid
flowchart LR
    A[Historical trajectory JSON / gzip] --> B[Random sample: 500 files]
    B --> C[Data validation and cleaning]
    C --> D[Observation interval features]
    D --> E[SQLite and SQL analytics]
    E --> F[Matplotlib charts and CSV reports]
    F --> G[Tableau dashboard]
```

- **Data ingestion:** detect gzip compression, parse nested JSON, extract timestamps and position attributes; sample files reproducibly using random seed 42.
- **Data quality:** profile missing values and duplicates, validate coordinate ranges, preserve ground-state information separately from numerical altitude.
- **Feature engineering:** collapse repeated aircraft timestamps for temporal analysis and calculate consecutive observation intervals using grouped time differences.
- **SQL analytics:** load interval-level and aircraft-level tables into SQLite; use aggregation, ranking, CTEs and `CASE WHEN` to calculate and compare metrics.
- **BI reporting:** export analytical CSVs, create Tableau calculated fields, weighted KPIs, sample-size filters, rankings and interactive chart filtering.

## Visualisations

### Observation interval distribution (up to 60 seconds)

![Distribution of observation intervals](figures/interval_distribution.png)

### Observation interval percentiles

![Observation interval percentiles](figures/interval_percentiles.png)

### Aircraft continuity segmentation

![Aircraft continuity segments](figures/continuity_segments.png)

## Findings

- Half of the observed intervals were no longer than 4.02 seconds, and 95% were no longer than 19.88 seconds.
- The mean interval (21.45 seconds) exceeds the median, indicating a right-skewed distribution with a long tail.
- Among 428 aircraft IDs with at least 100 intervals, 308 have a long-gap rate of at most 1%, 109 have a rate above 1% and at most 5%, and 11 have a rate above 5%.
- Aggregate statistics can obscure differences across aircraft identifiers. Aircraft-level rankings support further data quality investigation rather than safety risk assessment.

## Repository Structure

```text
Aviation-operations-analysis/
├── README.md
├── requirements.txt
├── notebooks/
│   └── coverage_analysis.ipynb
├── figures/
│   ├── interval_distribution.png
│   ├── interval_percentiles.png
│   └── continuity_segments.png
└── reports/
    ├── aircraft_continuity_summary.csv
    ├── continuity_kpis.csv
    └── continuity_segments.csv
```

## Data Source and Reproduction

- Source: [adsb.lol historical data archive](https://www.adsb.lol/docs/open-data/historical), using aircraft trajectory files from the 2026-10-01 archive. The data provider publishes its archive under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- Use the corresponding production release and extract its `traces/` directory. Raw trajectory files are not distributed in this repository. The saved results depend on the exact source release and file set.
- Install the Python dependencies with `python -m pip install -r requirements.txt`. In the notebook, set `data_dir` to the extracted `traces/` directory and run the cells in order from a fresh kernel. Use the repository root or its `notebooks/` directory as the working directory.
- The sampling uses a sorted file list and seed 42. Identical source files and the same analysis environment are needed to reproduce the saved figures and statistics.
- Analytical CSVs and visualisations derived from the archive are attributed to adsb.lol; redistribution of derived databases is subject to ODbL 1.0. Aircraft identifiers in the Tableau CSV are replaced with sequential sample labels, which are not guaranteed to provide anonymity.

## Limitations and Scope

- The 500-file sample is exploratory; it is not a representative sample of global traffic or receiver coverage.
- Gaps may reflect aircraft activity, data recording practices or receiver availability. They cannot be attributed to a single cause from these data alone.
- The 30- and 60-second thresholds and the minimum of 100 intervals are analyst-defined exploratory choices, not official aviation safety standards.
- The overall KPIs and the filtered aircraft-level charts use different statistical populations; the Top 10 ranking uses the filtered population.
- This portfolio extends experience gained in COMP9321 through a distinct sampling and continuity analysis workflow. Original assignment questions, solution code and course-only materials are excluded from the public portfolio. AI assistance was used during development and documentation.
