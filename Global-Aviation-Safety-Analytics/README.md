# Global Aviation Safety & Accident Prevention Analytics

## Project Overview

An end-to-end aviation safety analytics project that analyzes historical aviation accidents and incidents to identify recurring hazards, explore contributing factors, and recommend preventive actions.

The project integrates data engineering, big data processing, cloud data warehousing, workflow orchestration, and business intelligence.

## Business Objectives

- Analyze historical aviation accident and incident records.
- Identify patterns across flight phases, aircraft categories, severity, and geographic locations.
- Explore reported contributing factors and recurring hazard categories.
- Develop data-driven preventive action recommendations.
- Build interactive dashboards to communicate safety insights.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data inspection and processing |
| PySpark | Large-scale data cleaning |
| Apache NiFi | File ingestion |
| Apache Airflow | Workflow orchestration |
| Snowflake | Cloud data warehouse and SQL analytics |
| Power BI | Interactive dashboards |
| Git & GitHub | Version control |

## Data Pipeline Architecture

1. **Data Ingestion:** Apache NiFi transfers source Parquet files into the landing layer.
2. **Data Processing:** PySpark cleans, standardizes, and prepares the records.
3. **Workflow Automation:** Apache Airflow orchestrates file checks, record counts, cleaning, and Snowflake loading.
4. **Data Warehousing:** Snowflake stores raw, cleaned, and analytical datasets.
5. **Analytics:** SQL views and exploratory hazard classifications support safety analysis.
6. **Visualization:** Power BI presents interactive dashboards and preventive recommendations.

## Dataset

Source: [Aviation Safety Occurrences – Hugging Face](https://huggingface.co/datasets/himaxym/aviation-safety-occurrences)

- Total records: 223,623
- Original columns: 29
- Duplicate IDs identified: 0
- Occurrence types: Accidents, incidents, and combat losses

## Key Analytical Findings

- Landing and takeoff are prominent recorded accident phases.
- Piston aircraft account for a substantial share of recorded accident occurrences.
- Cause summaries are available for 84.35% of accident records.
- Fourteen exploratory hazard categories were developed using cause-summary text.
- Eight preventive actions were proposed for operational review.
- Geographic coordinates are available for a subset of records.

## Power BI Dashboards

### Page 1 – Hazard Analysis & Geographic Distribution
Interactive analysis of hazard categories, occurrence locations, and historical accident records.

### Page 2 – Accident Trends, Severity & Flight Phase
Annual accident trends, severity distribution, and flight-phase analysis.

### Page 3 – Preventive Action Recommendations
Preventive action register, priority distribution, and responsible teams.

## Project Structure

```text
Global-Aviation-Safety-Analytics/
├── airflow/
│   ├── dags/
│   ├── Dockerfile
│   └── docker-compose.yaml
├── powerbi/
│   └── Global_Aviation_Safety_Analytics.pbix
├── python/
│   ├── clean_data.py
│   ├── clean_data_airflow.py
│   ├── inspect_data.py
│   ├── load_clean_snowflake.py
│   ├── load_clean_snowflake_airflow.py
│   ├── load_snowflake.py
│   └── ...
└── README.md
```

## Important Data Limitations

- The dataset is a community-consolidated source, not an official ICAO master dataset.
- Hazard categories are exploratory, keyword-based classifications and require expert validation.
- Some cause summaries are AI-enriched; source and enrichment metadata should be retained.
- Missing geographic coordinates and country codes limit geographic coverage.
- Historical accident counts are not accident-risk rates. Flight-hour or departure denominators are unavailable.
- The 2026 data is incomplete.
- Preventive actions are proposed recommendations, not approved aviation operating procedures.

## Future Enhancements

- Improve hazard classification using validated machine learning models.
- Integrate authoritative aviation safety datasets.
- Add flight-hour and departure exposure data for risk-rate analysis.
- Improve geographic coverage through validated location enrichment.
- Develop automated data quality monitoring.

## Author

Developed as an end-to-end aviation safety analytics and data engineering portfolio project.