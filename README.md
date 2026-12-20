# Smart City Traffic & Accident Big Data Analytics System

## Abstract
A college-level Big Data Analytics project that processes a large-scale
traffic/accident dataset through a genuine Hadoop → Hive → Spark pipeline
and visualizes the results in an interactive Streamlit dashboard. The
project demonstrates the core technologies of a typical Big Data Analytics
syllabus — HDFS, MapReduce, Hive, and Apache Spark — on a realistic,
synthetically generated dataset, entirely on a local Windows machine using
Docker.

> **This is an educational demonstration using 100% synthetic data.**
> It is not an emergency-response system, and it makes no real-world claims
> about accident causation or "dangerous" locations.

## Problem Statement
City traffic authorities collect large volumes of accident records but
often lack an accessible pipeline for processing and analyzing that scale
of data. This project builds a complete, runnable pipeline that ingests a
large accident dataset, processes it using distributed Big Data tools, and
presents descriptive analytics to support (simulated) data-driven decision
making.

## Objectives
- Demonstrate a full Big Data pipeline: **Dataset → HDFS → MapReduce → Hive → Spark → Dashboard**
- Generate a realistic, large, synthetic traffic/accident dataset
- Implement real, compilable Hadoop MapReduce jobs
- Implement Hive tables and 15 analytical SQL queries
- Implement PySpark DataFrame-based analytics (not just Pandas)
- Build an interactive Streamlit dashboard with 8 analytical sections
- Package everything so it runs reliably on Windows 10/11 with Docker Desktop

## Features
- Synthetic dataset generator (10k / 100k / 500k+ rows)
- HDFS ingestion workflow with documented commands
- Two real Hadoop MapReduce jobs (accident count by city; by severity)
- Hive database with raw + ORC tables and 15 analytics queries
- PySpark job computing 15 aggregation result sets
- Streamlit dashboard: Overview, City Analytics, Time Analytics,
  Environmental Analytics, Vehicle & Severity Analytics, Map/Location
  Analytics, Big Data Pipeline status, and an interactive Accident
  Analytics Explorer
- Automated pytest test suite (dataset, dashboard data layer, Spark job,
  and static config validation)
- Full Windows-focused RUN_GUIDE, TROUBLESHOOTING guide, project report,
  and viva Q&A

## Architecture
```
Traffic/Accident Dataset (synthetic CSV)
        |
        v
       HDFS  (distributed storage)
        |
        v
   MapReduce  (city / severity counts, Java)
        |
        v
      Hive  (SQL analytics on structured tables)
        |
        v
   Apache Spark  (PySpark DataFrame analytics, result CSVs)
        |
        v
Streamlit Dashboard  (interactive visual analytics)
```

## Technologies
| Layer            | Technology                              |
|-------------------|------------------------------------------|
| Storage           | Hadoop HDFS (bde2020 Docker images, Hadoop 3.2.1) |
| Batch processing  | Java MapReduce                          |
| Data warehouse    | Apache Hive 2.3 (Derby/Postgres metastore) |
| Distributed compute | Apache Spark 3.1 (PySpark)             |
| Dashboard         | Streamlit + Plotly                      |
| Orchestration     | Docker Desktop + Docker Compose         |
| Language          | Python 3.11+, Java 8                    |

## Modules
| Folder        | Purpose |
|---------------|---------|
| `scripts/`    | Dataset generator, validator, HDFS loader scripts |
| `mapreduce/`  | Java MapReduce Maven project |
| `hive/`       | Hive DDL and analytics SQL |
| `spark/`      | PySpark analytics job |
| `dashboard/`  | Streamlit application |
| `tests/`      | Automated pytest test suite |
| `docker/`     | Dockerfiles for auxiliary services |

## Dataset Description
A synthetic dataset (`scripts/generate_dataset.py`) modeling accident
records across 8 example cities, with fields: `accident_id, city, district,
date, time, year, month, day, hour, latitude, longitude, weather,
road_condition, vehicle_type, accident_type, severity, vehicles_involved,
casualties, traffic_density`. Values follow simple, documented statistical
relationships (e.g., severity skews higher in bad weather/road conditions)
so that the resulting analytics are meaningful for demonstration purposes.
**The data is not real and contains no personally identifiable
information.**

## Installation & Usage
See **[RUN_GUIDE.md](RUN_GUIDE.md)** for complete, step-by-step Windows
instructions. Quick summary:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/generate_dataset.py --rows 100000
docker compose up -d
streamlit run dashboard/app.py
```

## Screenshots
_Add screenshots of the running dashboard here after your own run, e.g._
- `docs/screenshot_overview.png`
- `docs/screenshot_explorer.png`
- `docs/screenshot_map.png`

## Results
All dashboard figures are computed live from the dataset that is actually
loaded — nothing is hard-coded. See `PROJECT_REPORT.md` §18 for the testing
methodology and results summary.

## Limitations
- Single-node/pseudo-distributed Hadoop and Spark setup (not a true
  multi-node cluster) — appropriate for a college project, not production scale
- Hive metastore uses a Docker-local Postgres instance, not a production metastore
- Synthetic dataset — statistical relationships are illustrative, not derived
  from real accident causation research
- The automated test suite validates the dataset, dashboard logic, the
  Spark job (run locally), and static configuration; it does not spin up
  the full Hadoop/Hive Docker cluster inside CI (see `PROJECT_REPORT.md` §17)

## Future Scope
- Multi-node Hadoop cluster deployment
- Real open-government accident datasets (with proper licensing/PII review)
- Optional ML extension (e.g., severity classification) built **after** the
  Big Data pipeline, as a separate module
- Kafka-based streaming ingestion for near-real-time accident feeds
- Role-based access control on the dashboard

## License / Academic Use
Built as an educational Big Data Analytics coursework project. Free to
adapt for academic use with attribution.
