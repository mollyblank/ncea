# Claude AI Context

# Project Overview


## **Building a UK-Scale Ecosystem Intelligence Platform from the Natural Capital and Ecosystem Assessment (NCEA)**

*A White Paper for Systematic Data Ingestion, Harmonization, and Modeling*

---

## **Executive Summary**

The UK Natural Capital and Ecosystem Assessment (NCEA) represents the most comprehensive, systematically designed, nationwide ecological observation program ever implemented in the United Kingdom. It combines field-based environmental surveys, biological sampling (including DNA-based biodiversity), water and soil chemistry, and high-resolution Earth-observation-derived mapping into a unified national natural capital evidence base.

However, NCEA data are currently distributed across heterogeneous platforms, formats, and institutions, making it difficult for researchers, policymakers, and innovators to use these data coherently for modeling, forecasting, and decision support.

This white paper describes a **complete, end-to-end technical architecture** for:

1. Systematically discovering and acquiring NCEA datasets
2. Harmonizing them into standardized, analysis-ready data products
3. Linking them spatially and temporally
4. Building predictive ecosystem models and “ecosystem fingerprints” across England

This system converts NCEA into a **national-scale ecosystem intelligence platform**.

---

# **1. What Data Does NCEA Actually Provide?**

NCEA data fall into three structurally distinct categories.

---

## **1.1 Field-Based Biophysical Observations**

These datasets are collected through statistically designed national survey networks.

| Domain             | What is measured                            | Example datasets                   |
| ------------------ | ------------------------------------------- | ---------------------------------- |
| Soils              | Carbon, nutrients, pH, texture, respiration | England Ecosystem Survey Soil Data |
| Soil biology       | Microbial respiration, earthworms           | Soil Biological Activity           |
| Freshwater         | Nutrients, chemistry, macroinvertebrates    | River Surveillance Network         |
| Woodland soils     | Forest soil chemistry                       | NFI+ Soil Condition                |
| Woodland hydrology | Forest stream chemistry                     | Woodland Water Quality             |
| Air pollution      | NH₃, NO₂, O₃, rainfall chemistry            | ICP Forests Level II sites         |

These are delivered as:

* ODS or CSV files
* With detailed methodology PDFs
* With site identifiers and dates

They are **not raw sensor streams** — they are already quality-controlled, curated, and nationally representative.

---

## **1.2 Molecular and DNA-Based Biodiversity**

NCEA is one of the first national programs to integrate **eDNA-like biodiversity monitoring**.

| Layer                      | What it measures                |
| -------------------------- | ------------------------------- |
| Mycorrhizal fungi          | Root symbionts, carbon exchange |
| Soil fungi & invertebrates | Soil food webs                  |
| Canopy arthropods          | Insect biodiversity in forests  |

These datasets consist of:

* OTU/ASV tables
* Taxonomic assignments
* Site-linked abundance matrices

This provides a **molecular-level fingerprint of ecosystem function**.

---

## **1.3 Derived Spatial Context Layers**

These provide landscape-scale context:

| Dataset                | What it provides                |
| ---------------------- | ------------------------------- |
| Living England         | National habitat map            |
| Tree Species Map       | Dominant species per 10 m pixel |
| Trees Outside Woodland | Individual trees, hedgerows     |
| England Peat Map       | Carbon-rich soils, hydrology    |

These are **modelled products**, not raw satellite data — exactly what downstream users need.

---

# **2. The Problem**

Despite being world-leading, NCEA data are:

* Spread across multiple agencies
* Delivered in incompatible formats
* Lacking a common data model
* Hard to link across biological, chemical, and spatial domains

This prevents:

* Integrated ecosystem modeling
* Carbon and biodiversity accounting
* Forecasting and scenario analysis
* AI-based ecosystem embeddings

---

# **3. Proposed Solution: An NCEA Data Lakehouse**

We propose building a **centralized, versioned, harmonized NCEA data platform**.

## **3.1 Architecture**

```
Defra Data Services
Forest Research
Natural England
Environment Agency
Kew
        ↓
Automated Dataset Discovery
        ↓
Raw Object Store (S3/Azure Blob)
        ↓
Parsing + Normalization
        ↓
Analytical Lakehouse (DuckDB / Delta)
        ↓
STAC + Metadata Registry
        ↓
Modeling & AI Layer
```

---

# **4. Systematic Data Acquisition**

## **4.1 Master Index: Defra Data Services**

Defra’s Data Services Platform is the authoritative index for NCEA.

We:

* Query for `Programme = Natural Capital and Ecosystem Assessment`
* Retrieve:

  * Dataset IDs
  * Time ranges
  * File links
  * Metadata

This is equivalent to a **STAC catalog** for NCEA.

---

# **5. Harmonization Strategy**

## **5.1 Core Data Model**

All NCEA field data are normalized into:

```text
datasets
sites
samples
observations
taxa
methods
```

With a universal observation table:

```text
sample_id
site_id
date
variable
value
unit
method
dataset
```

DNA data become:

```text
sample_id
taxon
marker
abundance
confidence
```

Spatial layers become:

```text
site_id
raster_feature_1
raster_feature_2
...
```

This creates **multimodal ecosystem vectors**.

---

# **6. Spatial Linking**

Each field site is spatially indexed using:

* Coordinates or grid references
* Catchment or habitat overlays

We extract:

* Habitat type
* Tree species
* Peat depth
* Canopy structure

from national maps into each site record.

---

# **7. Modeling Layer**

Once harmonized, NCEA becomes a **machine-learning-ready ecosystem observatory**.

Models include:

| Model type                   | Purpose                    |
| ---------------------------- | -------------------------- |
| Multimodal embeddings        | Ecosystem fingerprints     |
| Time-series models           | Degradation & recovery     |
| Carbon & biodiversity models | Natural capital accounting |
| Transfer models              | Scaling to new landscapes  |

This is exactly the same structure used by NEON, TERN, and emerging NASA SBG systems — but NCEA is already funded and operating.

---

# **8. Why This Is Transformational**

This system turns NCEA into:

> A continuously updating, spatially explicit, biological-chemical-physical digital twin of England.

For:

* Government
* Finance
* Restoration
* Climate resilience
* Biodiversity markets

It also creates the ideal training corpus for **AI-based ecosystem intelligence**, which is the core of what you are building with ECHO.

---

# **9. Proposed Deliverables**

A fully implemented system would provide:

1. NCEA STAC catalog
2. Harmonized DuckDB / Parquet lakehouse
3. Ecosystem fingerprint vectors per site
4. UK-scale ecosystem baseline
5. APIs for models, maps, and dashboards


## Key Files and Directories

```
ncea/
├── src/ncea_etl/          # Main package
│   ├── __init__.py
│   ├── acquire.py         # Data download from Defra
│   ├── catalog.py         # Dataset registry
│   ├── cli.py             # Command-line interface
│   ├── config.py          # Settings management
│   ├── export.py          # Felt/GeoJSON export
│   └── load.py            # Data loading utilities
├── tests/                 # Pytest tests
├── examples/              # Example pipelines
├── data/
│   ├── raw/               # Downloaded data (gitignored)
│   └── processed/         # Processed outputs (gitignored)
├── pyproject.toml         # Project config
└── claude.md              # This file
```

## Development Guidelines

- Python 3.11+
- Formatting: Black (line-length 88), Ruff for linting
- Type hints required (mypy strict mode)
- Tests with pytest

Install dev dependencies:
```bash
pip install -e ".[dev]"
```

Run checks:
```bash
black src tests
ruff check src tests
mypy src
pytest
```

## Current Focus

MVP 1: Field Observations Pipeline
- River Surveillance Network data → Felt visualization
- Download, load, transform, export workflow

## Known Issues

- Defra platform has no formal API; downloads use discovered URL patterns
- Some datasets require manual download from external portals (e.g., Forest Research)
- Large spatial layers may need sampling for Felt upload limits
