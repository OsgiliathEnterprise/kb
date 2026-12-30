---
title: Process the GM-SEUS Solar Dataset with GDAL, DuckDB, and Parquet
diataxis: How-to Guide
domain: data-engineering
topic: geospatial-data
source: HackerNews
source_url: https://tech.marksblogg.com/american-solar-farms-v3.html
date: 2026-12-29
keywords:
- knowledge-base
- geospatial-data
- data-engineering
- how-to
---
# Process the GM-SEUS Solar Dataset with GDAL, DuckDB, and Parquet

Version 3 of the Ground-Mounted Solar Energy in the United States dataset contains more than **5.4 million panels**, refreshed arrays, and new project and inverter datasets. The source workflow uses **GDAL 3.9.3** for geospatial inspection and **DuckDB 1.5.4** with the `h3`, `lindel`, `json`, `parquet`, and `spatial` extensions to convert GeoPackage data into analysis-ready Parquet files.

![GeoPackage to Parquet geospatial pipeline](gmseus-duckdb-geospatial-pipeline.svg)

## 1. Install and inspect the tools

On the Ubuntu/WSL environment used by the author:

```bash
sudo add-apt-repository ppa:ubuntugis/ubuntugis-unstable
sudo apt update
sudo apt install gdal-bin
```

Download the DuckDB CLI release matching your platform, then start it and install the required extensions:

```sql
INSTALL h3 FROM community;
INSTALL lindel FROM community;
INSTALL json;
INSTALL parquet;
INSTALL spatial;
```

QGIS 4.2.3 was used for map visualization; it is optional for the data conversion itself.

## 2. Download and inspect the GeoPackages

The source downloads a roughly **1.8 GB ZIP** from Zenodo record `25738720` and extracts the `.gpkg` files:

```bash
wget -O GMSEUS_v3.zip 'https://zenodo.org/records/25738720/files/GMSEUS.zip?download=1'
unzip -j GMSEUS_v3.zip '*.gpkg'
```

Inspect projection metadata before transforming coordinates:

```bash
gdalsrsinfo -o proj4 GMSEUS_RooftopArrays_v3_0.gpkg
```

The reported rooftop-array projection is an Albers Equal Area projection centered at latitude 23 and longitude -96. Do not assume every layer uses the same CRS; inspect each file.

## 3. Convert GeoPackage layers to Parquet

The source query reads a GeoPackage with `ST_READ`, transforms geometry to the dataset projection, flips coordinates where needed, computes a bounding box, and orders rows by a Hilbert key before writing ZSTD-compressed Parquet with 15,000-row groups:

```sql
COPY (
  SELECT *, bbox: {
    'xmin': ST_XMIN(ST_EXTENT(geometry)),
    'ymin': ST_YMIN(ST_EXTENT(geometry)),
    'xmax': ST_XMAX(ST_EXTENT(geometry)),
    'ymax': ST_YMAX(ST_EXTENT(geometry))
  }
  FROM (
    SELECT fid,
           geometry: ST_FLIPCOORDINATES(
             ST_TRANSFORM(geom, '+proj=aea +lat_0=23 +lon_0=-96 +lat_1=29.5 +lat_2=45.5 +x_0=0 +y_0=0 +ellps=GRS80 +towgs84=0,0,0,0,0,0,0 +units=m +no_defs', 'EPSG:4326'))
    FROM ST_READ('GMSEUS_RooftopArrays_v3_0.gpkg')
  )
  ORDER BY HILBERT_ENCODE([ST_Y(ST_CENTROID(geometry)), ST_X(ST_CENTROID(geometry))]::double[2])
) TO 'GMSEUS_RooftopArrays_v3_0.parquet' (
  FORMAT 'PARQUET', CODEC 'ZSTD', COMPRESSION_LEVEL 22, ROW_GROUP_SIZE 15000
);
```

This is a source-specific, version-sensitive query; validate the expression syntax against the exact DuckDB/GDAL versions before adopting it. Similar `COPY ... TO Parquet` statements were used for projects and other layers.

## 4. Profile the converted data

The author reports **6,688 rooftop-array records** and **20,565 project records**. Use counts and distribution queries to validate each conversion:

```sql
SELECT COUNT(*) FROM 'GMSEUS_RooftopArrays_v3_0.parquet';
SELECT COUNT(*) FROM 'GMSEUS_Projects_v3_0.parquet';
```

DuckDB `SUMMARIZE`, `approx_unique`, and grouped `NULL`/minimum/maximum statistics were used to profile project fields. Check for sentinel values such as `-9999`, unexpected null rates, duplicate identifiers, and geometry validity before downstream analysis.

## Operational cautions

- Allow several GB of temporary disk space for the ZIP, GeoPackages, and Parquet outputs.
- Pin tool and extension versions; spatial SQL behavior is version-sensitive.
- Keep source GeoPackages immutable and treat Parquet outputs as derived artifacts with a reproducible query and CRS record.
- The commands above are source-based notes, not commands executed during this KB enrichment run.

## References

- [Original GM-SEUS v3 review](https://tech.marksblogg.com/american-solar-farms-v3.html)
- [Zenodo dataset record 25738720](https://zenodo.org/records/25738720)
- [DuckDB spatial extension documentation](https://duckdb.org/docs/stable/extensions/spatial.html)
- [GDAL documentation](https://gdal.org/)
