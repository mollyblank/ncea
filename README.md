# NCEA ETL

ETL pipeline for UK Natural Capital and Ecosystem Assessment data.

## What This Does

Downloads, processes, and visualizes environmental monitoring data from the Defra Data Services Platform. Creates interactive maps and exports for analysis.

## Quick Start

```bash
pip install -e ".[dev]"
```

Run the example pipeline:
```bash
python examples/river_surveillance_pipeline.py
```

## Documentation

- **[DATA_CATALOG.md](DATA_CATALOG.md)** - Detailed documentation of all datasets including schemas, file sizes, and access methods

## Datasets Overview

| Category | Datasets | Status |
|----------|----------|--------|
| **Aquatic Monitoring** | River Surveillance Network, Small Streams Network | API download |
| **Terrestrial Soil** | England Ecosystem Survey (2,484 samples) | Manual |
| **Woodland eDNA** | NFI Soil Biodiversity, Canopy/Subcanopy, ICP Plots | Manual |
| **Acoustic** | National Woodland Bat Survey | Manual |
| **Agricultural** | Crop Map (CROME), Land Classification (ALC) | API download |
| **Spatial Layers** | Trees Outside Woodland, Living England, Peat Map | API download |

See [DATA_CATALOG.md](DATA_CATALOG.md) for full details on each dataset.

## Project Structure

```
src/ncea_etl/
├── acquire.py      # Download from Defra platform
├── catalog.py      # Dataset registry
├── config.py       # Settings (paths, URLs)
├── visualize.py    # Maps and plots
└── cli.py          # Command-line interface

data/
├── raw/            # Downloaded data (gitignored)
├── processed/      # Outputs (gitignored)
└── zipped/         # Manual downloads
```

## Key Technical Details

**Coordinate System:** All datasets use British National Grid (EPSG:27700)

**Download Pattern:** Defra uses Agrimetrics file management API:
```
https://environment.data.gov.uk/file-management-open/data-sets/{agrimetrics_id}/files/{filename}
```

Note: `agrimetrics_id` differs from the dataset page ID. The catalog stores both.

## License

MIT
