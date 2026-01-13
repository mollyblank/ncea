# NCEA Data Harmonization Design

A hybrid STAC + DuckDB lakehouse architecture for unifying UK ecosystem observation data.

## Overview

This document describes the design for harmonizing heterogeneous NCEA datasets into a unified, queryable ecosystem data platform. The approach combines:

- **STAC Catalog** for metadata discovery and external interoperability
- **DuckDB/Parquet Lakehouse** for efficient analytical queries
- **Spatial Context Service** for enriching point observations with landscape data

---

## Problem Statement

NCEA data are currently:

| Challenge | Impact |
|-----------|--------|
| Spread across agencies | No single point of access |
| Delivered in incompatible formats | CSV, ODS, GeoPackage, wide/long formats |
| Lacking common identifiers | Can't link aquatic + terrestrial + molecular data |
| Different coordinate precisions | Exact vs 5km vs 10km delocation |
| No shared variable vocabulary | Same measurement, different names |

This prevents integrated ecosystem modeling, carbon accounting, and AI-based analysis.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     STAC Catalog (Discovery)                     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ Field Obs   │  │ eDNA        │  │ Spatial Layers          │  │
│  │ Collection  │  │ Collection  │  │ Collection              │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                  DuckDB / Parquet Lakehouse                      │
│                                                                  │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────────────┐  │
│  │ sites    │  │ observations │  │ taxa_occurrences          │  │
│  │ .parquet │  │ .parquet     │  │ .parquet                  │  │
│  └──────────┘  └──────────────┘  └───────────────────────────┘  │
│                                                                  │
│  ┌──────────┐  ┌──────────────┐                                 │
│  │ taxa     │  │ spatial_     │                                 │
│  │ .parquet │  │ context      │                                 │
│  └──────────┘  └──────────────┘                                 │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              Spatial Context Extraction Service                  │
│                                                                  │
│  Query point → Living England, CROME, ALC, Peat Map, TOW        │
│  Returns: habitat type, crop class, land grade, peat depth...   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Model

### Core Tables

#### `sites.parquet`

Central registry of all observation locations.

| Column | Type | Description |
|--------|------|-------------|
| `site_id` | UUID | Primary key (generated) |
| `dataset_source` | string | rsn, ssn, ees, nfi, icp |
| `original_id` | string | Source identifier (network_id, Plot_ID, etc.) |
| `geometry` | GEOMETRY | Point in EPSG:27700 |
| `latitude` | float | WGS84 for convenience |
| `longitude` | float | WGS84 for convenience |
| `delocation_method` | string | none, random_offset, centroid |
| `delocation_resolution_m` | int | 0, 5000, 10000 |
| `first_observed` | date | Earliest observation |
| `last_observed` | date | Latest observation |

#### `observations.parquet`

All point measurements in long format.

| Column | Type | Description |
|--------|------|-------------|
| `observation_id` | UUID | Primary key |
| `site_id` | UUID | FK → sites |
| `sample_id` | string | Groups related measurements |
| `observed_at` | timestamp | When measured |
| `variable` | string | Harmonized variable name |
| `value_numeric` | float | Numeric value (nullable) |
| `value_text` | string | Text value (nullable) |
| `unit` | string | Measurement unit |
| `method` | string | Method reference |
| `source_dataset` | string | Origin dataset |
| `source_column` | string | Original column name |

#### `taxa_occurrences.parquet`

Biodiversity records from eDNA and morphological surveys.

| Column | Type | Description |
|--------|------|-------------|
| `occurrence_id` | UUID | Primary key |
| `site_id` | UUID | FK → sites |
| `sample_id` | string | Sample identifier |
| `observed_at` | timestamp | Collection date |
| `taxon_key` | string | FK → taxa |
| `scientific_name` | string | Denormalized for convenience |
| `marker` | string | ITS, COI, 18S, morphological |
| `abundance` | int | Read count or presence (1) |
| `source_dataset` | string | Origin dataset |

#### `taxa.parquet`

Taxonomic reference table.

| Column | Type | Description |
|--------|------|-------------|
| `taxon_key` | string | Primary key (internal) |
| `scientific_name` | string | Canonical name |
| `kingdom` | string | Taxonomic hierarchy |
| `phylum` | string | |
| `class` | string | |
| `order` | string | |
| `family` | string | |
| `genus` | string | |
| `species` | string | |
| `gbif_taxon_key` | int | Optional GBIF link |
| `iucn_status` | string | Conservation status |

#### `spatial_context.parquet`

Pre-computed landscape context for each site.

| Column | Type | Description |
|--------|------|-------------|
| `site_id` | UUID | FK → sites |
| `living_england_habitat` | string | Habitat class |
| `living_england_confidence` | float | Classification confidence |
| `crome_2024_crop` | string | Crop type |
| `alc_grade` | int | Agricultural land grade (1-5) |
| `peat_depth_m` | float | Modelled peat depth |
| `peat_probability` | float | Presence probability |
| `tow_canopy_cover_pct` | float | Tree canopy % in buffer |
| `extracted_at` | timestamp | When context was extracted |

---

## Source Dataset Mapping

### Site Identifiers

| Dataset | Original ID Field | Coordinates | Delocation |
|---------|------------------|-------------|------------|
| RSN | `network_id` + `wims_id` | Exact | None |
| SSN | Similar to RSN | Exact | None |
| EES Soil | `delocated_monad` | 10km centroid | 10km random offset |
| NFI eDNA | `Plot_ID` + `Delocation_Unique_ID` | 5km centroid | 5km UUID-based |
| ICP Plots | Plot codes | Exact | None |

### Variable Harmonization

Variables are mapped to a controlled vocabulary:

```yaml
# variables.yaml
earthworm_count:
  description: "Earthworm count from timed search"
  unit: count
  method: "5-minute hand search within 20x20cm pit"
  sources:
    - dataset: ees_soil
      original_column: earthworm_num_5min

soil_structure_vess:
  description: "Visual Evaluation of Soil Structure score"
  unit: score
  range: [1, 5]
  interpretation:
    1: "Friable, good structure"
    5: "Compact, poor structure"
  sources:
    - dataset: ees_soil
      original_column: vess_block_score

soil_temperature:
  description: "Soil temperature at sampling depth"
  unit: celsius
  sources:
    - dataset: ees_soil
      original_column: soil_temperature
    - dataset: icp_plots
      original_column: soil_temp_c
```

---

## Implementation Phases

### Phase 1: Site Registry

1. Extract sites from RSN GeoPackage
2. Extract sites from SSN GeoPackage
3. Parse EES Soil CSV for unique monads
4. Parse NFI eDNA sample info for plot locations
5. Generate UUIDs, harmonize coordinates
6. Write `sites.parquet`

**Output:** ~2,500 unique sites with standardized identifiers

### Phase 2: Observations Pipeline

1. Define variable vocabulary (start with ~20 key variables)
2. Build transformer for EES Soil → observations
3. Build transformer for RSN chemistry → observations
4. Build transformer for ICP Plots → observations
5. Write `observations.parquet`

**Output:** ~100,000+ observations in unified format

### Phase 3: Taxa Pipeline

1. Parse NFI eDNA OTU tables (ITS, COI, 18S)
2. Pivot from wide to long format
3. Build taxa reference table
4. Link to GBIF where possible
5. Write `taxa.parquet` and `taxa_occurrences.parquet`

**Output:** ~5,000 taxa, ~1M+ occurrences

### Phase 4: Spatial Context

1. Implement point query for each spatial layer
2. Batch extract context for all sites
3. Cache results in `spatial_context.parquet`
4. Build refresh mechanism for updated layers

**Output:** Landscape context for every site

### Phase 5: STAC Catalog

1. Create catalog structure
2. Define collections for each data type
3. Generate items linking to parquet partitions
4. Deploy static catalog or stac-fastapi

**Output:** Standards-compliant discovery layer

---

## File Structure

```
ncea/
├── src/ncea_etl/              # Existing ETL code
│   ├── acquire.py
│   ├── catalog.py
│   └── ...
│
├── src/ncea_harmonize/        # NEW: Harmonization package
│   ├── __init__.py
│   ├── models.py              # Pydantic schemas for tables
│   ├── sites.py               # Site registry builder
│   ├── observations.py        # Observation transformer
│   ├── taxa.py                # Taxa/occurrence transformer
│   ├── spatial.py             # Spatial context extractor
│   ├── variables.py           # Variable vocabulary
│   └── stac.py                # STAC catalog generator
│
├── data/
│   ├── raw/                   # Downloaded source data
│   ├── zipped/                # Manual downloads
│   ├── lakehouse/             # NEW: Harmonized parquet files
│   │   ├── sites.parquet
│   │   ├── observations.parquet
│   │   ├── taxa.parquet
│   │   ├── taxa_occurrences.parquet
│   │   └── spatial_context.parquet
│   └── stac/                  # NEW: STAC catalog
│       ├── catalog.json
│       └── collections/
│
├── config/                    # NEW: Configuration files
│   ├── variables.yaml         # Variable vocabulary
│   └── taxa_mapping.yaml      # Taxonomic mappings
│
└── docs/
    ├── HARMONIZATION_DESIGN.md  # This document
    └── DATA_CATALOG.md          # Dataset documentation
```

---

## Query Examples

Once harmonized, queries become straightforward:

### All earthworm observations
```sql
SELECT s.original_id, s.latitude, s.longitude,
       o.observed_at, o.value_numeric as count
FROM sites s
JOIN observations o ON s.site_id = o.site_id
WHERE o.variable = 'earthworm_count'
```

### Fungal diversity by habitat type
```sql
SELECT sc.living_england_habitat,
       COUNT(DISTINCT t.taxon_key) as species_count
FROM sites s
JOIN taxa_occurrences t ON s.site_id = t.site_id
JOIN spatial_context sc ON s.site_id = sc.site_id
WHERE t.marker = 'ITS'
GROUP BY sc.living_england_habitat
```

### Ecosystem fingerprint per site
```sql
SELECT s.site_id,
       -- Soil indicators
       AVG(CASE WHEN o.variable = 'soil_structure_vess'
           THEN o.value_numeric END) as vess_score,
       AVG(CASE WHEN o.variable = 'earthworm_count'
           THEN o.value_numeric END) as earthworm_count,
       -- Biodiversity
       COUNT(DISTINCT t.taxon_key) as taxa_richness,
       -- Landscape context
       sc.living_england_habitat,
       sc.alc_grade
FROM sites s
LEFT JOIN observations o ON s.site_id = o.site_id
LEFT JOIN taxa_occurrences t ON s.site_id = t.site_id
LEFT JOIN spatial_context sc ON s.site_id = sc.site_id
GROUP BY s.site_id, sc.living_england_habitat, sc.alc_grade
```

---

## Technology Stack

| Component | Technology | Rationale |
|-----------|------------|-----------|
| Storage | Parquet | Columnar, portable, Arrow ecosystem |
| Query Engine | DuckDB | Fast analytics, spatial extension, zero-config |
| Schemas | Pydantic | Validation, type hints, serialization |
| Spatial | GeoPandas + Shapely | Python geospatial standard |
| STAC | pystac | Official Python library |
| Taxonomy | GBIF API | Authoritative name matching |

---

## Success Criteria

1. **Single query across datasets**: Join RSN water quality with NFI soil biodiversity by location
2. **Reproducible pipeline**: Source → Lakehouse transformation is versioned and repeatable
3. **Standards compliance**: STAC catalog passes validation
4. **Query performance**: Aggregations over 1M+ observations in <1 second
5. **Extensibility**: Adding new dataset requires only a new transformer module

---

## References

- [STAC Specification](https://stacspec.org/)
- [Darwin Core Standard](https://dwc.tdwg.org/)
- [GBIF API](https://www.gbif.org/developer/summary)
- [DuckDB Spatial](https://duckdb.org/docs/extensions/spatial.html)
- [NEON Data Products](https://data.neonscience.org/)
