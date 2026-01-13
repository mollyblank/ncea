# NCEA Data Catalog

Comprehensive documentation of datasets and the harmonized data lakehouse for the UK Natural Capital and Ecosystem Assessment platform.

## Table of Contents

1. [Harmonized Lakehouse](#harmonized-lakehouse) - Unified queryable data
2. [Source Datasets](#source-datasets) - Raw data documentation
3. [Data Access](#data-access) - How to get the data

---

# Harmonized Lakehouse

The harmonization pipeline transforms heterogeneous source datasets into a unified, queryable format stored as Parquet files in `data/lakehouse/`.

## Quick Start

```python
import duckdb

conn = duckdb.connect()

# Query sites
conn.sql("SELECT * FROM 'data/lakehouse/sites.parquet' LIMIT 5")

# Join observations with sites
conn.sql("""
    SELECT s.source_dataset, o.variable, AVG(o.value_numeric) as mean_value
    FROM 'data/lakehouse/sites.parquet' s
    JOIN 'data/lakehouse/observations.parquet' o ON s.id = o.site_id
    GROUP BY s.source_dataset, o.variable
""")
```

## Lakehouse Schema Overview

```
┌─────────────────┐     ┌─────────────────────┐
│     sites       │     │    observations     │
│─────────────────│     │─────────────────────│
│ id (UUID)       │◄────│ site_id (UUID)      │
│ source_id       │     │ variable            │
│ longitude       │     │ value_numeric       │
│ latitude        │     │ observation_type    │
│ extensions[]    │     │ extensions[]        │
│ properties{}    │     │ properties{}        │
└─────────────────┘     └─────────────────────┘
        │
        │               ┌─────────────────────┐
        │               │       taxa          │
        │               │─────────────────────│
        │               │ id (string)         │
        │               │ scientific_name     │
        │               │ kingdom → species   │
        │               │ extensions[]        │
        │               │ properties{}        │
        │               └─────────────────────┘
        │                         ▲
        │                         │
        ▼               ┌─────────────────────┐
┌─────────────────┐     │  taxon_occurrences  │
│                 │     │─────────────────────│
│  (joined via    │◄────│ site_id (UUID)      │
│   site_id)      │     │ taxon_id (string)   │
│                 │     │ detection_method    │
└─────────────────┘     │ abundance           │
                        │ extensions[]        │
                        │ properties{}        │
                        └─────────────────────┘
```

---

## Lakehouse Tables

### sites.parquet

Central registry of all observation locations.

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID | Primary key (generated) |
| `source_id` | string | Original identifier from source dataset |
| `source_dataset` | string | Dataset name (e.g., `ees_soil`, `nfi_edna`) |
| `longitude` | float | WGS84 longitude |
| `latitude` | float | WGS84 latitude |
| `coordinate_precision` | string | `exact` or `approximate` |
| `precision_meters` | int | Uncertainty radius (0, 5000, or 10000) |
| `native_x` | float | Easting in native CRS |
| `native_y` | float | Northing in native CRS |
| `native_crs` | string | Native coordinate system (e.g., `EPSG:27700`) |
| `first_observed` | date | Earliest observation date |
| `last_observed` | date | Latest observation date |
| `extensions` | list | Extension identifiers used |
| `prop_*` | various | Extension-specific properties (see below) |

**Current counts:** 327 sites (221 EES + 106 NFI)

**Extension properties by source:**

For `ees_soil` sites:
| Property | Type | Description |
|----------|------|-------------|
| `prop_ees:grid_square_10km` | string | OS grid square (e.g., `NT91`) |
| `prop_ees:plot_number` | int | Survey plot number |
| `prop_ees:n_samples` | int | Number of sample points |
| `prop_ees:sample_points` | list | Sample point IDs (11, 28, 46, 59) |

For `nfi_edna` sites:
| Property | Type | Description |
|----------|------|-------------|
| `prop_nfi:delocation_uuid` | string | UUID for delocated position |
| `prop_nfi:region` | string | NFI region name |
| `prop_nfi:area_ha` | float | Plot area in hectares |
| `prop_nfi:quadrats` | list | Quadrat IDs (Q1-Q4) |
| `prop_nfi:surveyor_station` | string | Field station name |

---

### observations.parquet

Point measurements in long format. Each row is one measurement.

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID | Primary key |
| `site_id` | UUID | Foreign key → sites |
| `sample_id` | string | Groups observations from same sample event |
| `observed_at` | datetime | When measured |
| `variable` | string | Standardized variable name (see below) |
| `observation_type` | string | `measurement`, `presence`, `score`, or `category` |
| `value_numeric` | float | Numeric value (for measurements/scores) |
| `value_text` | string | Text value (for presence/category) |
| `unit` | string | Measurement unit |
| `method` | string | Brief method description |
| `source_dataset` | string | Origin dataset |
| `source_field` | string | Original column name |
| `extensions` | list | Extension identifiers |
| `prop_*` | various | Method-specific properties |

**Current counts:** 18,360 observations across 9 variables

**Standardized variables:**

| Variable | Type | Unit | Description | Count |
|----------|------|------|-------------|-------|
| `earthworm_count` | measurement | count | Earthworms found in 5-min search | 2,484 |
| `soil_temperature` | measurement | celsius | Soil temperature | 2,467 |
| `litter_thickness` | measurement | cm | Organic litter layer depth | 2,480 |
| `soil_structure_score` | score | VESS 1-5 | Overall VESS score | 2,394 |
| `peat_depth` | measurement | cm | Peat layer depth | 90 |
| `earthworm_channels_present` | presence | - | Vertical burrow presence | 2,483 |
| `earthworm_casts_present` | presence | - | Surface cast presence | 2,483 |
| `peat_present` | presence | - | Peat layer presence | 1,595 |
| `tillage_pan_present` | presence | - | Compaction layer presence | 1,884 |

**Extension properties:**

For earthworm observations (`ncea:earthworm`):
| Property | Type | Description |
|----------|------|-------------|
| `prop_earthworm:search_duration_min` | int | Search duration (5 min) |
| `prop_earthworm:vertical_channels` | string | Channel presence (yes/no) |
| `prop_earthworm:casts` | string | Cast presence (yes/no) |
| `prop_earthworm:middens` | int | Midden count |

For VESS observations (`ncea:vess`):
| Property | Type | Description |
|----------|------|-------------|
| `prop_vess:layer_depths_cm` | list | Depth of each soil layer |
| `prop_vess:layer_scores` | list | VESS score per layer (1-5) |
| `prop_vess:total_depth_cm` | float | Total assessment depth |
| `prop_vess:tillage_pan` | string | Tillage pan presence |

---

### taxa.parquet

Taxonomic reference table for all detected organisms.

| Column | Type | Description |
|--------|------|-------------|
| `id` | string | Primary key (format: `{marker}_{sequence_id}`) |
| `scientific_name` | string | Lowest identified taxonomic name |
| `kingdom` | string | Taxonomic kingdom |
| `phylum` | string | Taxonomic phylum |
| `class` | string | Taxonomic class |
| `order` | string | Taxonomic order |
| `family` | string | Taxonomic family |
| `genus` | string | Taxonomic genus |
| `species` | string | Taxonomic species |
| `rank` | string | Lowest identified rank |
| `gbif_key` | int | GBIF taxon key (if matched) |
| `iucn_status` | string | IUCN conservation status |
| `is_invasive` | bool | Invasive species flag |
| `extensions` | list | Extension identifiers |
| `prop_*` | various | eDNA-specific properties |

**Current counts:** 6,695 taxa

**Taxa by kingdom:**
| Kingdom | Count |
|---------|-------|
| Fungi | 4,842 |
| Animalia | 1,736 |
| Protozoa | 63 |
| Chromista | 51 |
| Plantae | 3 |

**Extension properties (`ncea:edna`):**
| Property | Type | Description |
|----------|------|-------------|
| `prop_edna:sequence_id` | string | Original NMSeqID |
| `prop_edna:marker` | string | Molecular marker (ITS, COI, 18S) |
| `prop_edna:sequence` | string | DNA sequence |
| `prop_edna:n_samples` | int | Number of samples with detection |
| `prop_edna:comments` | string | Taxonomic notes |

---

### occurrences.parquet

Taxon detections at sites (join table between sites and taxa).

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID | Primary key |
| `site_id` | UUID | Foreign key → sites |
| `taxon_id` | string | Foreign key → taxa |
| `sample_id` | string | Sample identifier |
| `observed_at` | datetime | Detection date |
| `detection_method` | string | How detected (see below) |
| `abundance` | int | Read count or individual count |
| `abundance_unit` | string | `reads` or `count` |
| `source_dataset` | string | Origin dataset |
| `extensions` | list | Extension identifiers |
| `prop_*` | various | Method-specific properties |

**Current counts:** 59,591 occurrences

**Detection methods:**
| Method | Taxa | Occurrences | Total Reads |
|--------|------|-------------|-------------|
| `eDNA:ITS` | 3,934 | 37,531 | 16.9M |
| `eDNA:18S` | 1,587 | 12,887 | 11.2M |
| `eDNA:COI` | 649 | 9,173 | 14.5M |

**Extension properties (`ncea:edna`):**
| Property | Type | Description |
|----------|------|-------------|
| `prop_edna:marker` | string | Molecular marker |
| `prop_edna:quadrat` | string | Quadrat ID (Q1-Q4) |
| `prop_edna:surveyor_station` | string | Field station |

---

## Extension Pattern

The schema follows a **STAC-like extension pattern** where:

1. **Core fields** are standardized and present in all records
2. **Extensions** add domain-specific fields without breaking compatibility
3. **Properties** are stored with namespaced prefixes (e.g., `ees:`, `nfi:`, `vess:`)

This allows the same schema to accommodate:
- Different survey methodologies
- New datasets with unique attributes
- Method-specific quality flags and metadata

**Declared extensions:**
| Extension | Purpose | Applied To |
|-----------|---------|------------|
| `ncea:ees` | England Ecosystem Survey metadata | Sites |
| `ncea:nfi` | National Forest Inventory metadata | Sites |
| `ncea:vess` | Visual Soil Structure assessment | Observations |
| `ncea:earthworm` | Earthworm survey methodology | Observations |
| `ncea:edna` | eDNA sequencing metadata | Taxa, Occurrences |

---

## Example Queries

### Soil health by region

```sql
SELECT
    s."prop_ees:grid_square_10km" as grid_square,
    AVG(CASE WHEN o.variable = 'earthworm_count' THEN o.value_numeric END) as mean_earthworms,
    AVG(CASE WHEN o.variable = 'soil_structure_score' THEN o.value_numeric END) as mean_vess
FROM 'data/lakehouse/sites.parquet' s
JOIN 'data/lakehouse/observations.parquet' o ON s.id = o.site_id
WHERE s.source_dataset = 'ees_soil'
GROUP BY grid_square
ORDER BY mean_earthworms DESC
```

### Fungal diversity by family

```sql
SELECT
    t.family,
    COUNT(DISTINCT t.id) as n_species,
    SUM(oc.abundance) as total_reads
FROM 'data/lakehouse/taxa.parquet' t
JOIN 'data/lakehouse/occurrences.parquet' oc ON t.id = oc.taxon_id
WHERE oc.detection_method = 'eDNA:ITS'
  AND t.family IS NOT NULL
GROUP BY t.family
ORDER BY n_species DESC
LIMIT 20
```

### Sites with both soil and eDNA data

```sql
-- Note: Currently separate datasets, but can be spatially joined
SELECT
    ees.source_id as ees_site,
    nfi.source_id as nfi_site,
    ST_Distance(
        ST_Point(ees.longitude, ees.latitude),
        ST_Point(nfi.longitude, nfi.latitude)
    ) * 111000 as distance_m  -- approx meters
FROM 'data/lakehouse/sites.parquet' ees
JOIN 'data/lakehouse/sites.parquet' nfi
    ON ees.source_dataset = 'ees_soil'
    AND nfi.source_dataset = 'nfi_edna'
WHERE distance_m < 10000  -- within 10km
```

---

# Source Datasets

## Quick Reference

| Dataset | Records | Format | Size | Access | Harmonized |
|---------|---------|--------|------|--------|------------|
| River Surveillance Network | 1,600 sites | GeoPackage | 24 MB | API | No |
| Small Streams Network | ~500 sites | GeoPackage | 2.5 MB | API | No |
| **England Ecosystem Survey (Soil)** | 2,484 samples | CSV | 0.9 MB | Manual | **Yes** |
| **NFI Soil Biodiversity eDNA** | 341 samples, 6,695 OTUs | ODS | 1.5 MB | Manual | **Yes** |
| NFI Canopy/Subcanopy eDNA | ~100 samples | ODS | 0.5 MB | Manual | No |
| ICP Expansion Plots | 2 years, 23 tables/year | ODS | 8.9 MB | Manual | No |
| Woodland Bat Survey | Large acoustic dataset | ODS | 59 MB | Manual | No |
| Crop Map of England 2024 | 32M hexagons | GeoPackage | 5.2 GB | API | No |
| Agricultural Land Classification | National coverage | GeoPackage | 15 MB | API | No |
| Trees Outside Woodland | 9 regions | GeoPackage | 6.7 GB | API | No |
| Living England 2022-23 | National habitat map | GeoPackage | Large | API | No |
| England Peat Map | Depth + Extent | GeoPackage | Large | API | No |

---

## Field Observation Datasets

### River Surveillance Network (RSN)

**Source:** Environment Agency via Defra Data Services
**Catalog key:** `river_surveillance_network`
**Status:** Operational (not yet harmonized)

Statistically designed national monitoring network of 1,600 sites across English rivers. Contains water quality samples, ecology samples, and habitat surveys since January 2021.

| Attribute | Value |
|-----------|-------|
| Dataset ID | `21763290-f395-4ca1-bcf6-884c2e7548d4` |
| Agrimetrics ID | `68444e44-461e-45f8-a7f8-d5296eaf2da9` |
| Provider | Environment Agency |
| Temporal coverage | 2021-present |
| Update frequency | Annual |
| Spatial reference | EPSG:27700 (British National Grid) |

**Files:**
- `NCEA_River_Surveillance_Network_ARD_Open.gpkg.zip` (24.1 MB)
- `NCEA_River_Surveillance_Network_ARD_Open.zip` (12.1 MB) - CSV

---

### Small Streams Network (SSN)

**Source:** Environment Agency via Defra Data Services
**Catalog key:** `small_streams_network`
**Status:** In catalog (not yet harmonized)

Monitoring network for small streams and headwaters across England.

| Attribute | Value |
|-----------|-------|
| Dataset ID | `98aca14e-3736-4329-b4b6-ae7c36fa5db1` |
| Agrimetrics ID | `d7b43c60-b2b4-49da-8bdf-61b45326d02c` |
| Provider | Environment Agency |
| Temporal coverage | 2021-present |

**Files:**
- `NCEA_Small_Streams_Network_ARD_Open.gpkg.zip` (2.47 MB)
- `NCEA_Small_Streams_Network_ARD_Open.zip` (1.27 MB) - CSV

---

### England Ecosystem Survey - Soil Field Survey (Year 1)

**Source:** Natural England (manual download)
**Location:** `data/zipped/ESS Soil SA/`
**Status:** ✅ **Harmonized** → `sites.parquet`, `observations.parquet`

National terrestrial soil survey with detailed soil structure and biological activity measurements.

| Attribute | Value |
|-----------|-------|
| Records | 2,484 samples → 221 unique sites |
| Coverage | 203 10km squares |
| Temporal | October 2023 - February 2024 |
| Original columns | 86 |
| Harmonized variables | 9 |

**Source columns → Harmonized variables:**

| Source Column | → | Harmonized Variable | Type |
|--------------|---|---------------------|------|
| `earthworm_num_5min` | → | `earthworm_count` | measurement |
| `soil_temperature` | → | `soil_temperature` | measurement |
| `litter_thickness` | → | `litter_thickness` | measurement |
| `vess_block_score` | → | `soil_structure_score` | score |
| `peat_depth` | → | `peat_depth` | measurement |
| `vertical_channels` | → | `earthworm_channels_present` | presence |
| `casts` | → | `earthworm_casts_present` | presence |
| `peat_present` | → | `peat_present` | presence |
| `tillage_pan` | → | `tillage_pan_present` | presence |

**Additional source columns preserved in extensions:**
- VESS layer details → `ncea:vess` extension
- Earthworm activity signs → `ncea:earthworm` extension
- Sample collection metadata → not currently extracted

---

## Molecular/eDNA Datasets

### NFI Soil Biodiversity eDNA (2023-24)

**Source:** Forest Research (manual download)
**Location:** `data/zipped/temp_soil_bio/`
**Status:** ✅ **Harmonized** → `sites.parquet`, `taxa.parquet`, `occurrences.parquet`

eDNA-based biodiversity assessment of woodland soils using multiple genetic markers.

| Attribute | Value |
|-----------|-------|
| Samples | 341 (4 quadrats × ~85 plots) → 106 unique sites |
| Taxa detected | 6,695 OTUs |
| Occurrences | 59,591 (non-zero detections) |
| Markers | ITS (fungi), COI (invertebrates), 18S (eukaryotes) |

**Source files → Harmonized:**

| Source File | Shape | → | Harmonized |
|-------------|-------|---|------------|
| Sample Information | 341 × 11 | → | 106 sites |
| ITS Dataset | 4,265 × 352 | → | 4,265 taxa, 37,531 occurrences |
| COI Dataset | 693 × 352 | → | 693 taxa, 9,173 occurrences |
| 18S Dataset | 1,737 × 348 | → | 1,737 taxa, 12,887 occurrences |

**Taxonomic breakdown:**
| Kingdom | Marker | Taxa Count |
|---------|--------|------------|
| Fungi | ITS | 4,842 |
| Animalia | COI, 18S | 1,736 |
| Protozoa | 18S | 63 |
| Chromista | 18S | 51 |
| Plantae | 18S | 3 |

---

### NFI Canopy/Subcanopy eDNA (2023-24)

**Source:** Forest Research (manual download)
**Location:** `data/zipped/NCEA_NFI_E_Canopy_Subcanopy 2023-24.zip`
**Status:** Available (not yet harmonized)

Arthropod biodiversity from woodland canopy and subcanopy layers.

**Files:**
- `eDNA Woodland Canopy Subcanopy Sample Information 2023-24.ods`
- `eDNA Woodland Canopy Canopy Dataset 2023-24.ods`
- `eDNA Woodland Canopy Subcanopy Dataset 2023-24.ods`

---

### ICP Expansion Plots (2022-2023)

**Source:** Forest Research (manual download)
**Location:** `data/zipped/NCEA_ICPExpansionPlots_03122025.zip`
**Status:** Available (not yet harmonized)

Intensive woodland monitoring following ICP Forests protocols.

| Attribute | Value |
|-----------|-------|
| Years | 2022, 2023 |
| Tables per year | 23 ODS files |
| Total size | 8.9 MB |

**Data domains:** Deposition, Foliage, Ground vegetation, Litterfall, Meteorology, Site info, Soil solution

---

### National Woodland Bat Survey (2024 Example)

**Source:** Forest Research (manual download)
**Location:** `data/zipped/NCEA National Woodland Bat Survey Example Dataset 2024.zip`
**Status:** Available (not yet harmonized)

Acoustic monitoring of bat activity in woodlands.

| Attribute | Value |
|-----------|-------|
| Format | Single ODS file |
| Size | 59 MB (compressed 50 MB) |

---

## Spatial Context Layers

### Crop Map of England (CROME) 2024

**Source:** Rural Payments Agency via Defra Data Services
**Catalog key:** `crop_map_england_2024`
**Status:** In catalog (for spatial context extraction)

| Attribute | Value |
|-----------|-------|
| Dataset ID | `0903079b-35a2-47de-b805-77a0cc0c57bf` |
| Agrimetrics ID | `2c6afc6a-ece4-4656-ac30-0ebaeb0459a3` |
| Features | ~32 million hexagonal cells |
| Classification | 15+ crop types |

**Files:**
- `Crop_Map_of_England_CROME_2024.gpkg.zip` (5.2 GB)
- `CROME_LUCODE_LOOKUP.XLSX` (13 KB)

---

### Agricultural Land Classification (ALC)

**Source:** Natural England via Defra Data Services
**Catalog key:** `agricultural_land_classification`
**Status:** In catalog (for spatial context extraction)

| Attribute | Value |
|-----------|-------|
| Dataset ID | `af1b847b-037b-4772-9c31-7edf584522aa` |
| Agrimetrics ID | `f33896b6-9847-4f03-b5d9-3c55497a003c` |
| Scale | 1:250,000 |
| Grades | 1 (excellent) to 5 (poor) |

---

### Trees Outside Woodland (TOW)

**Source:** Forest Research via Defra Data Services
**Catalog key:** `trees_outside_woodland`

| Attribute | Value |
|-----------|-------|
| Dataset ID | `9c41b3c6-2453-44f6-9900-e7821f1a1072` |
| Agrimetrics ID | `b01e513d-8aae-4098-98b1-6524a33f0767` |
| Total size | ~6.7 GB (9 regional files) |

---

### Living England 2022-23

**Source:** Natural England via Defra Data Services
**Catalog key:** `living_england_2022`

National habitat map (UKBAP classification).

| Attribute | Value |
|-----------|-------|
| Dataset ID | `042f14b2-3076-420d-b604-9657c0398fae` |

---

### England Peat Map

**Source:** Natural England via Defra Data Services

| Layer | Dataset ID | Content |
|-------|-----------|---------|
| Depth | `fc9e34eb-6119-47fb-a1ab-9508e82eef22` | Modelled peat depth (10m) |
| Extent | `ab92bc06-bd99-47c4-89a3-b93aa9c0db4d` | Peat presence probability |

---

# Data Access

## API Downloads (Defra Data Services)

```python
from ncea_etl.acquire import download_dataset

# Download using catalog key
download_dataset("river_surveillance_network")
download_dataset("crop_map_england_2024")
```

**URL pattern:**
```
https://environment.data.gov.uk/file-management-open/data-sets/{agrimetrics_id}/files/{filename}
```

Note: The `agrimetrics_id` differs from the dataset page ID. Both are stored in the Python catalog.

## Manual Downloads

Some datasets require manual download:

| Source | URL |
|--------|-----|
| Forest Research | https://www.forestresearch.gov.uk/tools-and-resources/ |
| Natural England | Open data portal |
| EIDC | Environmental Information Data Centre |

Place downloaded files in `data/zipped/` and run the harmonization pipeline.

---

## Coordinate Systems

All source datasets use **EPSG:27700** (British National Grid).

The harmonized lakehouse stores both:
- Native coordinates (`native_x`, `native_y`, `native_crs`)
- WGS84 coordinates (`longitude`, `latitude`) for web mapping

## Privacy and Delocation

| Dataset | Precision | Resolution |
|---------|-----------|------------|
| RSN/SSN | Exact | Site-level |
| EES Soil | Approximate | 10km square centroid |
| NFI eDNA | Approximate | 5km centroid + UUID |

The `coordinate_precision` and `precision_meters` fields indicate location uncertainty.

---

## Version History

- **2025-01-13**: Added harmonized lakehouse documentation, EES and NFI now harmonized
- **2025-01**: Added SSN, TOW, CROME, ALC to catalog
- **2024-01**: Initial catalog with RSN pipeline
