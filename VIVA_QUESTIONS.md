# VIVA QUESTIONS & ANSWERS

## Big Data Fundamentals

**1. What is Big Data?**
Big Data refers to datasets that are too large, fast-moving, or varied to
be efficiently stored, managed, or analyzed using traditional single-machine
tools like a spreadsheet or a single relational database.

**2. What are the 4 (or 5) Vs of Big Data?**
Volume (amount of data), Velocity (speed of generation/processing), Variety
(different formats — structured, semi-structured, unstructured), and
Veracity (data quality/trustworthiness). A fifth "V", Value, is sometimes
added to emphasize the usefulness extracted from the data.

**3. Why is this a Big Data project rather than a normal database project?**
It uses a distributed storage system (HDFS) and distributed processing
frameworks (MapReduce, Spark) instead of a single relational database, and
is designed to scale from thousands to hundreds of thousands (or more) of
records without changing the processing logic.

## HDFS

**4. Why use HDFS instead of a normal file system?**
HDFS splits files into blocks and distributes/replicates them across
multiple machines (DataNodes), so it can store datasets far larger than any
single disk and tolerate node failures. In this project it also acts as the
common storage layer that MapReduce, Hive, and Spark all read from.

**5. What is a NameNode?**
The NameNode is the HDFS master server. It stores metadata — the
directory structure and which blocks belong to which file — but not the
actual file data itself.

**6. What is a DataNode?**
A DataNode stores the actual data blocks on its local disk and reports
block status back to the NameNode. In this project's single-node setup,
there is one DataNode container.

**7. What is the replication factor, and what value does this project use?**
Replication factor is how many copies of each data block HDFS keeps for
fault tolerance. This project sets it to 1 (`dfs.replication=1`) because
there is only one DataNode — a real multi-node cluster would typically use
3.

**8. How is data loaded into HDFS in this project?**
Using `hdfs dfs -put` (wrapped in `scripts/load_to_hdfs.sh`), which uploads
the locally generated `accidents.csv` into `/smartcity/accidents/` inside HDFS.

## MapReduce

**9. What is MapReduce?**
A programming model for processing large datasets in parallel across a
cluster, in two phases: a **Map** phase that transforms input records into
key-value pairs, and a **Reduce** phase that aggregates values for each key.

**10. What does the Mapper do in this project?**
For the city-count job, the mapper reads each CSV line and emits
`(city_name, 1)` for every accident record. For the severity-count job, it
emits `(severity_value, 1)`.

**11. What does the Reducer do in this project?**
It receives all the `1`s emitted for a given key (e.g., a specific city)
and sums them, producing the total accident count for that key.

**12. What is a Combiner, and does this project use one?**
A Combiner performs a local, partial reduce on each Mapper's output before
it is shuffled across the network, reducing data transfer. This project
reuses the Reducer class itself as the Combiner for both jobs.

**13. Why skip the header row in the Mapper?**
The CSV's first line contains column names (`accident_id,city,...`), not
actual data. If it were processed like a normal row, it would incorrectly
count as one extra (bogus) record.

## Hive

**14. What is Hive?**
A data warehouse system built on top of Hadoop that lets you query data
stored in HDFS using SQL-like syntax (HiveQL), which is translated into
MapReduce/Tez/Spark jobs under the hood.

**15. How is Hive different from a traditional SQL database (like MySQL)?**
Traditional databases are optimized for fast, transactional reads/writes on
smaller datasets with strict schemas enforced on write. Hive is optimized
for large-scale batch analytics ("schema-on-read") over data sitting in
HDFS, and is not designed for fast single-row lookups or frequent updates.

**16. What is the difference between the `accidents_raw` and `accidents` tables in this project?**
`accidents_raw` is an **external** table pointing directly at the CSV file
in HDFS (fast to set up, slower to query repeatedly). `accidents` is a
**managed** table stored in the columnar ORC format, which Hive can scan
much faster for repeated analytical queries.

**17. What does `TBLPROPERTIES ("skip.header.line.count"="1")` do?**
It tells Hive to ignore the first line of each underlying file (the CSV
header) when reading the external table, so it isn't treated as a data row.

## Spark

**18. What is Apache Spark?**
A distributed data processing engine that performs computations largely
in-memory, making it significantly faster than traditional disk-based
MapReduce for iterative or interactive analytics workloads.

**19. How does Spark compare to MapReduce?**
Spark generally runs faster because it minimizes disk I/O by caching
intermediate data in memory (via RDDs/DataFrames), and it offers a much
richer, higher-level API (DataFrames, SQL, ML) compared to MapReduce's
low-level map/reduce functions.

**20. Why use PySpark specifically (instead of just Pandas)?**
PySpark's DataFrame operations distribute computation across a cluster and
scale to datasets that don't fit in a single machine's memory, whereas
Pandas runs single-threaded, in-memory on one machine. This project uses
Pandas only for small, local dashboard filtering, and PySpark for the
actual heavy aggregation work, per the assignment's Big-Data requirement.

**21. What does `.coalesce(1)` do in the Spark script, and why is it used here?**
It merges the DataFrame's output partitions into a single partition before
writing, so Spark produces one clean output CSV file (instead of many
`part-*` files) — convenient for a small-scale college demo, though it
would be avoided for genuinely huge datasets in production.

## Docker

**22. Why use Docker for this project instead of installing Hadoop/Hive/Spark natively on Windows?**
Native installation of a Hadoop/Hive/Spark stack on Windows is notoriously
complex and fragile. Docker packages each component with its exact
dependencies into isolated containers, so the whole stack can be started
with a single `docker compose up -d` command reliably across different machines.

**23. What is the difference between an "image" and a "container" in Docker?**
An image is a read-only template/blueprint (e.g., `bde2020/hadoop-namenode`).
A container is a running instance created from that image — you can start,
stop, and remove containers without affecting the underlying image.

## Dashboard & General

**24. What is Streamlit, and why is it used here?**
Streamlit is a Python framework for quickly building interactive
data-application dashboards without writing HTML/CSS/JavaScript. It is used
here to visualize the results of the Big Data pipeline (city analytics,
time trends, maps, filters) in a way a non-technical user can explore.

**25. How does data flow through this project, end to end?**
Synthetic CSV dataset → uploaded into HDFS → processed by two Java
MapReduce jobs (city and severity counts) → modeled and queried in Hive
with 15 SQL analytics → re-processed at the DataFrame level in PySpark
into 15 result CSVs → all visualized together in the Streamlit dashboard,
which also reads the raw dataset directly for its interactive filters.

**26. What is the role of synthetic data in this project, and why not use real accident data?**
Synthetic data avoids privacy/PII concerns, licensing restrictions, and
dependency on an external download, while still being structured and
statistically varied enough to exercise every part of the pipeline
realistically. It is clearly labeled as non-real throughout the documentation.

**27. How could this project be scaled to a real production Big Data deployment?**
Deploy Hadoop/Spark across multiple physical or cloud VM nodes instead of
one Docker host, increase HDFS replication (e.g., to 3), swap the Hive
metastore to a production-grade external database, and connect to a real,
continuously updated data source (potentially via a streaming layer like Kafka).

**28. What are the main limitations of this project?**
It runs on a single-node/pseudo-distributed cluster (not representative of
true distributed performance), uses synthetic rather than real data, and
has no authentication on the dashboard or Hadoop services — all acceptable
trade-offs for a local college demonstration but not for a production system.

**29. Is this project a predictive/ML system?**
No. It is explicitly a descriptive/historical Big Data Analytics project.
It reports what happened in the (synthetic) historical data — counts,
distributions, trends — and does not predict future accidents or claim any
location is inherently "dangerous" beyond a historical frequency count.
An ML extension is mentioned only as optional future scope, built on top of
the already-working Big Data pipeline.

**30. Why does the dashboard read from `results/` (Spark output) in addition to the raw CSV?**
The raw CSV is used for the dashboard's fast, interactive filtering
(Accident Analytics Explorer). The `results/` folder holds the outputs
Spark actually computed as part of the Big Data pipeline, and is shown in
the "Big Data Pipeline" section to make the Spark step concretely visible
and demonstrable during a viva, rather than only running invisibly in the background.
