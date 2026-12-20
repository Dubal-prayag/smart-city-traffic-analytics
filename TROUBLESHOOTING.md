# TROUBLESHOOTING GUIDE

This guide goes deeper than RUN_GUIDE.md §17 for issues that need more
diagnosis. Work through the relevant section top to bottom.

## 1. Docker Desktop / Docker Compose issues

**Symptom:** `docker compose up -d` hangs or containers keep restarting.
- Run `docker compose ps` — look for a status of `Restarting`.
- Check that specific container's logs: `docker compose logs <service-name>`
  (e.g. `docker compose logs namenode`).
- Ensure Docker Desktop has enough resources: Settings → Resources → set
  Memory to at least 6 GB, CPUs to at least 4.
- If WSL2 is unhealthy, run in an **admin** PowerShell:
  ```powershell
  wsl --shutdown
  wsl --update
  ```
  then restart Docker Desktop.

**Symptom:** `Cannot connect to the Docker daemon`.
- Docker Desktop is not running — open it from the Start Menu and wait for
  the whale icon to turn steady (not animated) before retrying.

**Symptom:** A port like `9870`, `8501`, `8080`, `10000` is already in use.
- Find what's using it: `netstat -ano | findstr :9870` (PowerShell), then
  either stop that process or change the left-hand port number in
  `docker-compose.yml`, e.g. `"9871:9870"`, and use the new port in your browser.

## 2. HDFS issues

**Symptom:** `hdfs dfsadmin -report` shows `Live datanodes (0)`.
- The datanode container may have failed to register. Check:
  `docker compose logs datanode`
- Common cause: the datanode started before the namenode finished
  formatting. Fix: `docker compose restart datanode`, wait 30s, re-check.

**Symptom:** `hdfs dfs -put` fails with `No such file or directory`.
- You're running the command on Windows directly instead of inside the
  container. HDFS client commands only work **inside** a Hadoop container.
  Use: `docker compose exec namenode hdfs dfs -ls /`
- Confirm the local file path is correct relative to the container's mounted
  volume (`/data/data/accidents.csv`, since `./data` is mounted to `/data/data`).

**Symptom:** `Permission denied` writing to HDFS.
- This project disables HDFS permission checks
  (`HDFS_CONF_dfs_permissions_enabled: "false"`) for simplicity. If you
  changed that setting, either revert it or run commands as the `root` user
  inside the container (the default for these images).

## 3. MapReduce issues

**Symptom:** Compile fails with `package org.apache.hadoop... does not exist`.
- You're compiling outside the Hadoop container without the Hadoop jars on
  the classpath. Compile **inside** the `namenode` container using
  `javac -classpath $(hadoop classpath) ...` as shown in RUN_GUIDE.md §10,
  or run `mvn package` inside a container/image that has both Maven and
  network access to Maven Central.

**Symptom:** `ClassNotFoundException` when running `hadoop jar`.
- Double-check the fully-qualified class name matches the package declared
  at the top of the `.java` file: `com.smartcity.mapreduce.CityCountDriver`.
- Re-run the `jar -cvf` step and confirm the `.class` files are actually
  inside the jar: `jar -tf smartcity-mapreduce.jar`.

**Symptom:** MapReduce job finishes but output directory is empty or missing `part-r-00000`.
- The output directory must **not already exist** — Hadoop refuses to
  overwrite it. Delete it first:
  `hdfs dfs -rm -r /smartcity/output/city_count`

**Symptom:** Output counts look wrong (e.g., all cities show tiny counts).
- The mapper skips the header row by checking if the line starts with
  `accident_id`. If you changed the CSV structure (moved the header, added
  a BOM, changed delimiter), update `CityCountMapper.java`/
  `SeverityCountMapper.java` accordingly.

## 4. Hive issues

**Symptom:** `beeline` connection refused.
- Hive server needs the metastore and Postgres containers healthy first.
  Wait ~60 seconds after `docker compose up -d`, then retry.
  Check: `docker compose logs hive-server` and `docker compose logs hive-metastore`.

**Symptom:** `create_tables.sql` runs but `accidents_raw` returns 0 rows.
- Confirm the CSV is actually present at the HDFS path referenced in
  `LOCATION '/smartcity/accidents/'` (Section 9 must be completed first).
- Confirm `skip.header.line.count=1` is set (it is, in `create_tables.sql`)
  so the header row isn't counted as data.

**Symptom:** Hive query errors on `SUM(COUNT(*)) OVER ()` syntax.
- This requires Hive 2.x+ with windowing enabled (default in the bundled
  image). If using a different/older Hive image, replace that query with a
  two-step query (compute counts, then divide by a separately computed total).

## 5. Spark issues

**Symptom:** `spark-submit` fails with `Connection refused: spark-master:7077`.
- The Spark master container isn't ready yet, or `docker compose exec` is
  targeting the wrong service. Check `docker compose ps` and
  `docker compose logs spark-master`.

**Symptom:** `FileNotFoundException` reading the HDFS path from Spark.
- Confirm you uploaded the dataset first (Section 9) and used the full
  `hdfs://namenode:9000/...` URI, not a local path, when running against
  the Docker cluster.

**Symptom:** Spark job runs but produces empty result CSVs.
- Check the row count printed by the script (`Loaded N valid records`). If
  N is 0, your input CSV likely has a different header order/casing than
  the fixed schema in `smart_city_analysis.py` — align the column order or
  update `SCHEMA`.

**Symptom:** `python spark/smart_city_analysis.py --local` fails with a Java error.
- PySpark requires a JDK to be present locally (Java 8, 11, or 17 are the
  most broadly compatible). Install a JDK and ensure `JAVA_HOME` is set, or
  run Spark only inside Docker (Option A in RUN_GUIDE.md §12) where Java is
  already provided by the image.

## 6. Streamlit dashboard issues

**Symptom:** `streamlit: command not found`.
- Activate the virtual environment first: `.venv\Scripts\Activate.ps1`.

**Symptom:** Dashboard loads but shows "No dataset found".
- Run `python scripts/generate_dataset.py --rows 100000` and refresh the
  browser tab.

**Symptom:** Map page is blank.
- Confirm `latitude`/`longitude` columns are present and numeric
  (`python scripts/validate_dataset.py --file data/accidents.csv`).

**Symptom:** "Big Data Pipeline" section always shows warnings even after
running Hadoop/Hive/Spark.
- The dashboard only checks for **local** result files, since it doesn't
  have direct HDFS/Hive access by default. Copy Spark's output into
  `results/` (already the default `--output` target) and, optionally, copy
  MapReduce output locally with
  `docker compose exec namenode hdfs dfs -get /smartcity/output/city_count /data/data/../mapreduce_output`.

## 7. General debugging checklist

1. `docker compose ps` — are all expected containers `Up`?
2. `docker compose logs <service>` — any repeated errors/stack traces?
3. Is the dataset validated (`validate_dataset.py`) before uploading it anywhere?
4. Are you running HDFS/Hive/Spark commands **inside** the right container,
   not directly in Windows PowerShell?
5. Did you wait long enough after `docker compose up -d` for dependent
   services (metastore → hive-server, namenode → datanode) to become healthy?

If you're still stuck, capture the exact command and full error text and
compare it against the syllabus-provided troubleshooting session, or ask
your instructor/TA with that exact text — most Big Data course issues are
timing/ordering issues (a dependent service not being ready yet), not code bugs.
