---
title: Write and Query Sensor Data from Python with InfluxDB 3
diataxis: How-to Guide
domain: programming
topic: databases
source: TheNewStack
source_url: https://thenewstack.io/python-sensor-data-influxdb/
date: 2026-12-22
keywords:
- knowledge-base
- databases
- programming
- how-to
---
# Write and Query Sensor Data from Python with InfluxDB 3

## Goal

Create a small time-series pipeline that writes sensor readings from Python and queries them with SQL, without running a separate database server process.

## 1. Prepare the instance and credentials

The article uses the InfluxDB 3 CLI (`influxdb3`) to authenticate, create a database with a 30-day retention period, and create a database-scoped token:

```bash
influxdb3 auth login --oauth
influxdb3 show databases
influxdb3 create database --retention-period 30d get-started
influxdb3 create token --permission "db:get-started:read,write" --name "get-started-python"
```

Use a resource token for the application, not your interactive CLI login. The token is shown only once. Keep the Python client's `INFLUX_*` names distinct from the CLI's `INFLUXDB3_*` configuration; the article warns that mixing them can change CLI authentication behavior and cause admin failures.

## 2. Install the Python client

The official client README requires Python 3.10 or newer (3.11+ recommended). Pandas is optional for basic use but is needed for the dataframe and `write_file()` features used here.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install influxdb3-python pandas

export INFLUX_HOST="https://YOUR_INSTANCE.enterprise.influxdb.io"
export INFLUX_DATABASE="get-started"
read -s INFLUX_TOKEN && export INFLUX_TOKEN
```

## 3. Write a batch of readings

Each `Point` has a measurement/table name, a tag for the room, numeric fields, and a timestamp. The client converts the points to line protocol and writes them in one request; the first write creates the table and its columns.

```python
import os
import random
from datetime import datetime, timedelta, timezone
from influxdb_client_3 import InfluxDBClient3, Point

client = InfluxDBClient3(
    host=os.environ["INFLUX_HOST"],
    token=os.environ["INFLUX_TOKEN"],
    database=os.environ["INFLUX_DATABASE"],
)

rooms = ["Kitchen", "Living Room", "Office"]
now = datetime.now(timezone.utc)
points = []

# One reading per room per minute for the last hour.
for minutes_ago in range(60):
    ts = now - timedelta(minutes=minutes_ago)
    for room in rooms:
        points.append(
            Point("home")
            .tag("room", room)
            .field("temp", round(random.uniform(19.5, 23.5), 1))
            .field("hum", round(random.uniform(30.0, 45.0), 1))
            .time(ts)
        )

client.write(points)
print(f"Wrote {len(points)} points")  # 180 points
client.close()
```

Run the script with `python write_data.py` after saving it under that name. For historical imports, the official README also documents `write_file()` for CSV, JSON, Parquet, Feather, and ORC, and `WriteOptions` for batching, retries, and callbacks.

## 4. Query with SQL and return a dataframe

In a separate process, create the client from the same environment variables. `query_dataframe()` returns a pandas DataFrame; `frame_type="polars"` selects Polars instead.

```python
import os
from influxdb_client_3 import InfluxDBClient3

client = InfluxDBClient3(
    host=os.environ["INFLUX_HOST"],
    token=os.environ["INFLUX_TOKEN"],
    database=os.environ["INFLUX_DATABASE"],
)

summary = client.query_dataframe("""
SELECT room,
       ROUND(AVG(temp), 2) AS avg_temp,
       ROUND(AVG(hum), 2) AS avg_hum,
       COUNT(*) AS readings
FROM home
WHERE time >= now() - INTERVAL '1 hour'
GROUP BY room
ORDER BY room
""")
print(summary)

# Optional 15-minute downsampling for one room.
trend = client.query_dataframe("""
SELECT date_bin(INTERVAL '15 minutes', time) AS window,
       ROUND(AVG(temp), 2) AS avg_temp
FROM home
WHERE room = 'Kitchen'
  AND time >= now() - INTERVAL '1 hour'
GROUP BY window
ORDER BY window
""")
print(trend)
client.close()
```

Always include a time filter as the dataset grows. `date_bin()` aligns windows to clock boundaries (`:00`, `:15`, `:30`, `:45`), so a one-hour range can include partial windows at both ends. New writes can take a few seconds to become queryable. The article's CLI equivalent is `influxdb3 query --database get-started "SELECT * FROM home LIMIT 5"`; the Python package also documents an `influx3 query -d DATABASE "SELECT ..."` query CLI, so use the command belonging to the CLI version you installed.

## Operational checks

- Scope tokens to the required database and read/write permissions, and rotate or delete unused tokens.
- Keep time in the query predicate and use tags for dimensions that are frequently filtered.
- Treat an empty result immediately after a write as possible replication/visibility delay, not necessarily data loss.
- The official client resolves CLI configuration in this order: flags, `INFLUXDB3_*` variables, legacy `INFLUX_*` variables, then defaults. For V3 API writes, `accept_partial` defaults to `True`; partial failures raise `InfluxDBPartialWriteException` with structured `line_errors`. Set `write_accept_partial=False` to reject partial batches.
- The examples were source-checked against the article and the official client README; they were not executed against a live InfluxDB instance in this run.

## References

- [Original article: Store and query sensor data in Python without running a database](https://thenewstack.io/python-sensor-data-influxdb/)
- [Official InfluxDB 3 Python client README](https://github.com/InfluxCommunity/influxdb3-python)
- [InfluxDB 3 Python client documentation](https://influxdb3-python.readthedocs.io/en/latest/)
