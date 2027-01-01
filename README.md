# Aviation Data Platform

An end-to-end aviation data engineering and analytics platform
integrating automated data ingestion, relational databases,
data quality validation, statistical analysis, graph analytics,
interactive visualisation and containerised services.

## 1. Project Overview

This project investigates aviation observation continuity,
operational characteristics and network connectivity through
an integrated data engineering and analytics workflow.

The platform transforms raw aviation observations into structured,
validated and analysis-ready datasets, supporting operational
monitoring, statistical investigation and interactive reporting.

## 2. Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python, SQL |
| Database | PostgreSQL |
| Data Processing | Pandas, NumPy |
| Workflow Orchestration | Prefect |
| Statistical Analysis | SciPy, Statsmodels |
| Graph Analytics | NetworkX, Union-Find, K-Triangle Core |
| Visualisation | Matplotlib, Seaborn, Plotly |
| Dashboard | Streamlit |
| Testing | Pytest |
| Containerisation | Docker, Docker Compose |
| Version Control | Git, GitHub |

## 3. System Architecture

```mermaid
flowchart TD
    A[Live Aviation API] --> C[Python ETL Pipeline]
    B[Historical and Reference Data] --> D[Batch Data Processing]
    C --> E[(PostgreSQL)]
    D --> E
    P[Prefect Orchestration] --> C
    E --> F[Data Quality Validation]
    E --> G[SQL Analytical Views]
    G --> H[Jupyter Notebooks]
    G --> I[Streamlit Dashboard]
    H --> J[Statistical and Graph Analytics]
```

The PostgreSQL database, Prefect server, scheduled ETL
pipeline and Streamlit dashboard run as separate services
within a local Docker Compose environment.

## 4. Data Engineering

- Live aviation data ingestion through API requests.
- Historical and reference data processing.
- Automated extraction, transformation and loading.
- PostgreSQL relational database design and SQL analytical views.
- Missing-value, duplicate and coordinate validation.
- Scheduled workflows with five-minute collection intervals.
- Task retries, execution logging and workflow monitoring.

## 5. Data Analytics

### Exploratory Data Analysis

- Descriptive statistics and distribution analysis.
- Aviation observation continuity.
- Temporal patterns and operational characteristics.
- Data quality and anomaly exploration.

[View Notebook 01](notebooks/01_exploratory_data_analysis.ipynb)

### Advanced Diagnostic Analysis

- Statistical hypothesis testing.
- Paired aircraft-level comparisons.
- Bootstrap confidence intervals.
- Multivariable logistic regression.
- Cluster-robust statistical inference.
- Interaction effect analysis.
- Graph connectivity and cycle detection.
- K-triangle core decomposition and graph queries.

[View Notebook 02](notebooks/02_advanced_diagnostic_analysis.ipynb)

### Selected Analytical Findings

The diagnostic logistic regression analysis examined
155,012 observations.

After adjustment for speed group, ground status was associated
with higher odds of long observation gaps than airborne status
(odds ratio: 2.86; 95% confidence interval: 1.21–6.76).

A separate paired bootstrap analysis examined differences
across 121 aircraft using 10,000 bootstrap iterations.

These findings are exploratory associations rather than
evidence of causation.

Graph algorithms are evaluated separately using a
demonstration airport network.

## 6. Interactive Dashboard

The Streamlit dashboard connects to PostgreSQL and provides
interactive visualisation of aviation monitoring and analytical
data.

## 7. Software Engineering and Deployment

- Modular Python source code.
- Automated unit testing with Pytest.
- Environment-based configuration management.
- Reproducible containerised runtime environments.
- Multi-service orchestration using Docker Compose.
- Service health checks and dependency management.
- Persistent PostgreSQL storage.

The containerised Prefect workflow has been successfully
executed and monitored through the local Prefect interface.

## 8. Repository Structure

```text
Aviation-operations-analysis/
├── docs/                  # Technical documentation
├── notebooks/             # Statistical and exploratory analysis
├── pipelines/             # Prefect workflows
├── sql/                   # Database schema and analytical views
├── src/                   # Data processing and graph algorithms
├── tests/                 # Automated unit tests
├── dashboard.py           # Streamlit dashboard
├── fetch_aircraft.py      # Live data ingestion
├── Dockerfile             # Application container definition
├── docker-compose.yml     # Multi-service orchestration
├── requirements.txt       # Runtime dependencies
└── .env.example           # Environment configuration template
```

## 9. Project Roadmap

- [x] Data ingestion and transformation
- [x] PostgreSQL database integration
- [x] Automated workflow orchestration
- [x] Data quality validation
- [x] Exploratory data analysis
- [x] Advanced diagnostic analysis
- [x] Graph analytics
- [x] Interactive dashboard
- [x] Automated testing
- [x] Local Docker containerisation
- [ ] Predictive modelling
- [ ] Decision support analysis
- [ ] Cloud deployment

## 10. Author

Xinxue Li

Master of Information Technology  
University of New South Wales (UNSW)