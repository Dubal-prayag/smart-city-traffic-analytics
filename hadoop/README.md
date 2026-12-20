# Hadoop Configuration Notes

This project does **not** require you to manually edit Hadoop XML config
files (`core-site.xml`, `hdfs-site.xml`, etc.) — the Docker images used in
`docker-compose.yml` (from the `bde2020/hadoop-*` project) generate these
automatically from environment variables passed in the compose file.

## Key configuration (set in `docker-compose.yml` under `x-hadoop-common-env`)

| Setting | Value | Meaning |
|---|---|---|
| `CORE_CONF_fs_defaultFS` | `hdfs://namenode:9000` | The default HDFS URI all Hadoop clients use |
| `HDFS_CONF_dfs_replication` | `1` | Single DataNode in this setup — real clusters typically use 3 |
| `HDFS_CONF_dfs_permissions_enabled` | `false` | Simplifies permissions for a local college demo |
| `HDFS_CONF_dfs_webhdfs_enabled` | `true` | Enables the WebHDFS REST API and web UIs |

## Cluster topology (single-node / pseudo-distributed)

- 1x NameNode (`namenode`) — HDFS master, Web UI on port 9870
- 1x DataNode (`datanode`) — HDFS storage node, Web UI on port 9864
- 1x ResourceManager (`resourcemanager`) — YARN master, Web UI on port 8088
- 1x NodeManager (`nodemanager`) — YARN worker, Web UI on port 8042

If you need to inspect or override the generated XML config files directly,
they can be viewed inside any Hadoop container at `/etc/hadoop/`:

```powershell
docker compose exec namenode cat /etc/hadoop/core-site.xml
docker compose exec namenode cat /etc/hadoop/hdfs-site.xml
```

For a genuine multi-node cluster (beyond this college project's scope),
you would instead configure `workers` file entries and per-node
`hdfs-site.xml`/`yarn-site.xml` files pointing at real separate hosts.
