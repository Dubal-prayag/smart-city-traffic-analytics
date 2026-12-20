#!/bin/bash
# load_to_hdfs.sh
# Run this INSIDE the Hadoop namenode container:
#   docker compose exec namenode bash /data/scripts/load_to_hdfs.sh
#
# It creates the HDFS directory structure and uploads the dataset.

set -e

HDFS_BASE="/smartcity/accidents"
LOCAL_FILE="${1:-/data/data/accidents.csv}"

echo "== Creating HDFS directories =="
hdfs dfs -mkdir -p "${HDFS_BASE}"

echo "== Checking local file: ${LOCAL_FILE} =="
if [ ! -f "${LOCAL_FILE}" ]; then
  echo "ERROR: local file not found: ${LOCAL_FILE}"
  echo "Generate it first with: python scripts/generate_dataset.py --rows 100000"
  exit 1
fi

echo "== Uploading dataset to HDFS =="
hdfs dfs -put -f "${LOCAL_FILE}" "${HDFS_BASE}/accidents.csv"

echo "== Listing HDFS directory =="
hdfs dfs -ls "${HDFS_BASE}"

echo "== Sample of uploaded file =="
hdfs dfs -cat "${HDFS_BASE}/accidents.csv" | head -n 5

echo "Done. Dataset is available at hdfs://${HDFS_BASE}/accidents.csv"
