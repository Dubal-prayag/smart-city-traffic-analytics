# RUN GUIDE — Smart City Traffic & Accident Big Data Analytics System
### Target OS: Windows 10 / 11

This guide assumes **no prior Hadoop/Spark experience**. Follow the
sections in order the first time. Each step lists the exact **COMMAND**,
the **EXPECTED OUTPUT**, and **WHAT IT MEANS**.

Where you should run each command is marked as one of:
- **PowerShell** — Windows PowerShell (the default terminal in VS Code / Windows Terminal)
- **Command Prompt** — `cmd.exe` (only used where noted; PowerShell works for almost everything)
- **Docker container terminal** — a shell *inside* a running container, reached with `docker compose exec ...`

---

## SECTION 1 — PC Requirements

- Windows 10 (64-bit, version 2004+) or Windows 11
- 8 GB RAM minimum, 16 GB strongly recommended (Hadoop + Hive + Spark containers together use several GB)
- 20 GB free disk space
- Virtualization enabled in BIOS (required by Docker Desktop / WSL2)
- Administrator access to install software

---

## SECTION 2 — What to Install

1. **Docker Desktop** (with WSL2 backend) — https://www.docker.com/products/docker-desktop/
2. **Python 3.11+** — https://www.python.org/downloads/ (check "Add python.exe to PATH" during install)
3. **VS Code** (optional but recommended) — https://code.visualstudio.com/
4. **Java 8 (JDK)** — only needed if you want to compile/run the MapReduce jar *outside* Docker.
   If you compile it inside the Hadoop container (recommended, see Section 10), you do **not**
   need Java installed on Windows itself.
5. **Git** (optional) — only needed if you want to clone this project from a Git repository
   instead of unzipping it.

---

## SECTION 3 — How to Verify Installation

**PowerShell:**
```powershell
docker --version
docker compose version
python --version
```
**EXPECTED OUTPUT:**
```
Docker version 24.x.x, build xxxxxxx
Docker Compose version v2.x.x
Python 3.11.x
```
**WHAT IT MEANS:** All three tools are installed and on your PATH. If any
command says "not recognized", reinstall that tool and make sure "Add to
PATH" was checked, then open a **new** PowerShell window.

Also open Docker Desktop once and confirm it says "Docker Desktop is running"
(green icon in the system tray).

---

## SECTION 4 — How to Download / Open the Project

1. Unzip `Smart-City-Big-Data-Analytics.zip` to a simple path, e.g. `C:\projects\smart-city-bda`
   (avoid paths with spaces or special characters).
2. Open PowerShell and navigate into it:

```powershell
cd C:\projects\smart-city-bda
```
**EXPECTED OUTPUT:** Your prompt now shows `C:\projects\smart-city-bda>`.
**WHAT IT MEANS:** You are in the project root — every command below is
run from here unless stated otherwise.

---

## SECTION 5 — How to Create the Python Virtual Environment

**PowerShell:**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```
**Command Prompt equivalent (if you use cmd.exe instead):**
```
.venv\Scripts\activate.bat
```
**EXPECTED OUTPUT:** Your prompt now starts with `(.venv)`.
**WHAT IT MEANS:** You have an isolated Python environment so project
dependencies do not clash with other Python projects on your PC.

> If PowerShell blocks the activation script with a execution-policy error,
> run this once (as your normal user, not admin):
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

Then install dependencies:
```powershell
pip install -r requirements.txt
```
**EXPECTED OUTPUT:** A long list of `Successfully installed ...` lines ending
with no errors.
**WHAT IT MEANS:** pandas, streamlit, plotly, pyspark and pytest are now
installed in `.venv`.

---

## SECTION 6 — How to Generate the Dataset

**PowerShell:**
```powershell
python scripts/generate_dataset.py --rows 100000
```
**EXPECTED OUTPUT:**
```
  ...generated 50000 / 100000 rows
Done. Wrote 100,000 synthetic rows to data/accidents.csv
NOTE: This dataset is 100% synthetic demo data for coursework/testing only.
```
**WHAT IT MEANS:** `data/accidents.csv` now contains 100,000 synthetic
accident records. For a quick smoke test use `--rows 10000`; for a bigger
Big-Data-flavored demo use `--rows 500000` (takes a bit longer, larger file).

Validate it:
```powershell
python scripts/validate_dataset.py --file data/accidents.csv
```
**EXPECTED OUTPUT:** `VALIDATION PASSED`
**WHAT IT MEANS:** All required columns are present and numeric fields are
actually numeric — the file is safe to load into HDFS/Hive/Spark.

---

## SECTION 7 — How to Start Docker

**PowerShell (from the project root):**
```powershell
docker compose up -d
```
**EXPECTED OUTPUT:** A list of services being created:
```
 ✔ Container smartcity-namenode              Started
 ✔ Container smartcity-datanode              Started
 ✔ Container smartcity-resourcemanager       Started
 ✔ Container smartcity-nodemanager           Started
 ✔ Container smartcity-hive-metastore-postgresql   Started
 ✔ Container smartcity-hive-metastore        Started
 ✔ Container smartcity-hive-server           Started
 ✔ Container smartcity-spark-master          Started
 ✔ Container smartcity-spark-worker          Started
 ✔ Container smartcity-dashboard             Started
```
**WHAT IT MEANS:** All 10 containers (HDFS, YARN, Hive, Spark, Dashboard)
are now running in the background. The first run downloads several GB of
images and can take 5–15 minutes depending on your internet connection.

Check status any time:
```powershell
docker compose ps
```

---

## SECTION 8 — How to Verify Hadoop/HDFS

Open the NameNode Web UI in your browser: **http://localhost:9870**
**EXPECTED OUTPUT:** A page titled "Overview 'namenode:9000' (active)" with
"Live Nodes: 1".
**WHAT IT MEANS:** HDFS is running and the DataNode has successfully
registered with the NameNode.

Command-line check (**Docker container terminal**):
```powershell
docker compose exec namenode hdfs dfsadmin -report
```
**EXPECTED OUTPUT:** Output ending with `Live datanodes (1):` and details
about the one datanode.
**WHAT IT MEANS:** HDFS is healthy and ready to store files.

---

## SECTION 9 — How to Upload the Dataset to HDFS

**PowerShell (runs the bash script inside the namenode container):**
```powershell
docker compose exec namenode bash /data/scripts/load_to_hdfs.sh
```
**EXPECTED OUTPUT:**
```
== Creating HDFS directories ==
== Uploading dataset to HDFS ==
== Listing HDFS directory ==
Found 1 items
-rw-r--r--   1 root supergroup   ... /smartcity/accidents/accidents.csv
== Sample of uploaded file ==
accident_id,city,district,...
Done. Dataset is available at hdfs://.../accidents.csv
```
**WHAT IT MEANS:** Your dataset is now stored in HDFS at
`/smartcity/accidents/accidents.csv`, ready for MapReduce and Hive.

Manual equivalent commands (for reference, run the same way):
```
hdfs dfs -mkdir -p /smartcity/accidents
hdfs dfs -put accidents.csv /smartcity/accidents/
hdfs dfs -ls /smartcity/accidents
hdfs dfs -cat /smartcity/accidents/accidents.csv | head
hdfs dfs -rm /smartcity/accidents/accidents.csv     # delete/reload if needed
```

---

## SECTION 10 — How to Compile/Run MapReduce

**Step 1 — Build the jar inside the namenode container.** The container
already has Java + Hadoop installed (nothing extra needed on Windows), and
`docker-compose.yml` already mounts the project's `mapreduce/` folder into
the container at `/data/mapreduce`. Compile directly with `javac` against
the Hadoop classpath already present in the image (no Maven-Central network
access required):

```powershell
docker compose exec namenode bash -c "
  mkdir -p /tmp/build/com/smartcity/mapreduce &&
  cp /data/mapreduce/src/main/java/com/smartcity/mapreduce/*.java /tmp/build/com/smartcity/mapreduce/ &&
  cd /tmp/build &&
  javac -classpath \$(hadoop classpath) -d . com/smartcity/mapreduce/*.java &&
  jar -cvf /data/mapreduce/smartcity-mapreduce.jar -C . .
"
```
> If your machine *does* have internet access reachable from inside the
> container and you prefer Maven, you can instead install Maven in the
> container and run `mvn package` from `/data/mapreduce`; the `javac`
> approach above is the recommended path because it needs no extra downloads.

**EXPECTED OUTPUT:** No compiler errors; a file
`mapreduce/smartcity-mapreduce.jar` appears.
**WHAT IT MEANS:** The Java MapReduce code compiled successfully against
the Hadoop libraries bundled in the container.

**Step 2 — Run the "accident count by city" job:**
```powershell
docker compose exec namenode hadoop jar /data/mapreduce/smartcity-mapreduce.jar com.smartcity.mapreduce.CityCountDriver /smartcity/accidents/accidents.csv /smartcity/output/city_count
```
**EXPECTED OUTPUT:** MapReduce progress logs ending with
`map 100% reduce 100%` and `Job ... completed successfully`.
**WHAT IT MEANS:** Hadoop distributed the counting work across
map and reduce tasks and wrote results to HDFS.

**Step 3 — View the results:**
```powershell
docker compose exec namenode hdfs dfs -cat /smartcity/output/city_count/part-r-00000
```
**EXPECTED OUTPUT:** Lines like `Ahmedabad   12453`.

**Step 4 — Run the "accident count by severity" job the same way:**
```powershell
docker compose exec namenode hadoop jar /data/mapreduce/smartcity-mapreduce.jar com.smartcity.mapreduce.SeverityCountDriver /smartcity/accidents/accidents.csv /smartcity/output/severity_count
```

---

## SECTION 11 — How to Run Hive

**Step 1 — Open a beeline shell inside the Hive server container:**
```powershell
docker compose exec hive-server beeline -u jdbc:hive2://localhost:10000
```
**EXPECTED OUTPUT:** A `0: jdbc:hive2://localhost:10000>` prompt.

**Step 2 — Run the scripts (in a new PowerShell window, or paste file
contents into the beeline prompt):**
```powershell
docker compose exec hive-server beeline -u jdbc:hive2://localhost:10000 -f /hive/create_tables.sql
docker compose exec hive-server beeline -u jdbc:hive2://localhost:10000 -f /hive/load_data.sql
docker compose exec hive-server beeline -u jdbc:hive2://localhost:10000 -f /hive/analytics.sql
```
**EXPECTED OUTPUT:** Table creation confirmations, a row count from
`load_data.sql`, then result tables for all 15 analytics queries.
**WHAT IT MEANS:** Your data is now queryable with standard SQL through
Hive, backed by files stored in HDFS.

You can also browse Hive at **http://localhost:10002** (Hive Web UI).

---

## SECTION 12 — How to Run Spark

**Option A — Run against the Docker Spark cluster:**
```powershell
docker compose exec spark-master /spark/bin/spark-submit /spark/smart_city_analysis.py --input hdfs://namenode:9000/smartcity/accidents/accidents.csv --output /data/data/results
```
**EXPECTED OUTPUT:** Log lines `Computing: city-wise accident counts`, ...,
ending with `All Spark analytics results written to: /data/data/results`.

**Option B — Quick local test (no Docker needed), from your `.venv`:**
```powershell
python spark/smart_city_analysis.py --input data/accidents.csv --output results --local
```
**WHAT IT MEANS:** Either way, Spark reads the CSV, cleans it, computes 15
result sets using the Spark DataFrame API, and writes them as CSVs the
dashboard can read from the `results/` folder. You can watch job progress
on the Spark Master UI: **http://localhost:8080**.

---

## SECTION 13 — How to Start Streamlit

**PowerShell (from your `.venv`, project root):**
```powershell
streamlit run dashboard/app.py
```
**EXPECTED OUTPUT:**
```
  You can now view your Streamlit app in your browser.
  Local URL: http://localhost:8501
```
**WHAT IT MEANS:** The dashboard is live and reading directly from
`data/accidents.csv` (or the bundled sample if you haven't generated a
dataset yet) plus the Spark results in `results/`.

(Alternatively, if you started the full Docker stack, the dashboard is
already running as a container — see Section 14.)

---

## SECTION 14 — Dashboard URL

**http://localhost:8501**

If running via Docker Compose instead of locally, the same URL applies —
Docker maps container port 8501 to your machine's port 8501.

---

## SECTION 15 — How to Stop Everything

```powershell
docker compose stop
```
**EXPECTED OUTPUT:** `Container smartcity-... Stopped` for each service.
**WHAT IT MEANS:** Containers are stopped but not deleted — your HDFS data
and Hive metastore persist in Docker volumes for next time.

To also stop the local Streamlit server, go to its terminal window and
press `Ctrl+C`.

---

## SECTION 16 — How to Restart Everything

```powershell
docker compose start
```
or, for a completely fresh start (re-creates containers, keeps volumes):
```powershell
docker compose up -d
```
**EXPECTED OUTPUT:** Same as Section 7.
**WHAT IT MEANS:** All previously stopped containers resume; HDFS/Hive data
from before is still there.

To wipe everything (including HDFS data) and start clean:
```powershell
docker compose down -v
```

---

## SECTION 17 — Common Errors and Exact Fixes

| Error | Fix |
|---|---|
| `docker: command not found` | Docker Desktop not installed or not on PATH — reinstall and restart PC |
| Docker Desktop stuck "starting" | Enable virtualization in BIOS; ensure WSL2 is installed (`wsl --install` in an admin PowerShell) |
| `port is already allocated` | Another program is using that port (e.g. 8501, 9870). Stop it, or change the left-hand port number in `docker-compose.yml` (e.g. `"8502:8501"`) |
| `Activate.ps1 cannot be loaded because running scripts is disabled` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then retry |
| `ModuleNotFoundError: No module named 'streamlit'` | You forgot to activate `.venv` or run `pip install -r requirements.txt` |
| Namenode UI shows "Live Nodes: 0" | The datanode hasn't registered yet — wait 30–60s after `docker compose up -d`, or check `docker compose logs datanode` |
| `hadoop jar` says `ClassNotFoundException` | The jar wasn't built correctly — re-run the compile step in Section 10 and confirm no compiler errors appeared |
| Hive `beeline` hangs on connect | The Hive metastore/server containers take ~30–60s to fully start after `docker compose up -d`; wait and retry |
| Spark job `Connection refused` to `spark-master:7077` | The `spark-master` container isn't up yet — check `docker compose ps` and `docker compose logs spark-master` |
| Dashboard shows "No dataset found" | You haven't run `python scripts/generate_dataset.py` yet, and the bundled sample CSV was removed — regenerate it |
| Dashboard map is empty | Confirm `data/accidents.csv` still has `latitude`/`longitude` columns (don't rename/remove them if editing the generator) |
| `docker compose up -d` very slow the first time | Normal — it is downloading several GB of Hadoop/Hive/Spark images. Subsequent runs are fast |

For anything not listed here, see **TROUBLESHOOTING.md** for a deeper
diagnostic checklist.
