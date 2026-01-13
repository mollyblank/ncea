# NCEA Data Catalog

Comprehensive documentation of datasets available for the UK Natural Capital and Ecosystem Assessment platform.

## Quick Reference

| Dataset | Records | Format | Size | Access |
|---------|---------|--------|------|--------|
| River Surveillance Network | 1,600 sites | GeoPackage | 24 MB | API |
| Small Streams Network | ~500 sites | GeoPackage | 2.5 MB | API |
| England Ecosystem Survey (Soil) | 2,484 samples | CSV | 0.9 MB | Manual |
| NFI Soil Biodiversity eDNA | 341 samples, 5,400+ OTUs | ODS | 1.5 MB | Manual |
| NFI Canopy/Subcanopy eDNA | ~100 samples | ODS | 0.5 MB | Manual |
| ICP Expansion Plots | 2 years, 23 tables/year | ODS | 8.9 MB | Manual |
| Woodland Bat Survey | Large acoustic dataset | ODS | 59 MB | Manual |
| Crop Map of England 2024 | 32M hexagons | GeoPackage | 5.2 GB | API |
| Agricultural Land Classification | National coverage | GeoPackage | 15 MB | API |
| Trees Outside Woodland | 9 regions | GeoPackage | 6.7 GB | API |
| Living England 2022-23 | National habitat map | GeoPackage | Large | API |
| England Peat Map | Depth + Extent | GeoPackage | Large | API |

---

## Field Observation Datasets

### River Surveillance Network (RSN)

**Source:** Environment Agency via Defra Data Services
**Catalog key:** `river_surveillance_network`
**Status:** Fully operational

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
- `NCEA_River_Surveillance_Network_ARD_Open.gpkg.zip` (24.1 MB) - GeoPackage with multiple layers
- `NCEA_River_Surveillance_Network_ARD_Open.zip` (12.1 MB) - CSV tables

**GeoPackage Layers:**
- RSN_Sites - Site locations and metadata
- Water quality samples
- Ecology samples
- Habitat surveys

---

### Small Streams Network (SSN)

**Source:** Environment Agency via Defra Data Services
**Catalog key:** `small_streams_network`
**Status:** In catalog, ready to download

Monitoring network for small streams and headwaters across England. Complements the River Surveillance Network with focus on smaller watercourses often missed by traditional monitoring.

| Attribute | Value |
|-----------|-------|
| Dataset ID | `98aca14e-3736-4329-b4b6-ae7c36fa5db1` |
| Agrimetrics ID | `d7b43c60-b2b4-49da-8bdf-61b45326d02c` |
| Provider | Environment Agency |
| Temporal coverage | 2021-present |
| Update frequency | Annual |

**Files:**
- `NCEA_Small_Streams_Network_ARD_Open.gpkg.zip` (2.47 MB)
- `NCEA_Small_Streams_Network_ARD_Open.zip` (1.27 MB) - CSV

---

### England Ecosystem Survey - Soil Field Survey (Year 1)

**Source:** Natural England (manual download)
**Location:** `data/zipped/ESS Soil SA/`
**Status:** Manual download available

National terrestrial soil survey with detailed soil structure and biological activity measurements.

| Attribute | Value |
|-----------|-------|
| Records | 2,484 samples |
| Coverage | 203 10km squares, 221 plots |
| Temporal | October 2023 - February 2024 |
| Columns | 86 variables |

**Key Variables:**

*Location (delocated for privacy):*
- `delocated_monad` - Plot identifier
- `10km_location` - OS grid square (e.g., NT91)
- `easting_centroid_delocated`, `northing_centroid_delocated` - Approximate coordinates

*Biological indicators:*
- `earthworm_num_5min` - Earthworm count in 5-minute search (0-100+)
- `vertical_channels`, `casts`, `middens` - Earthworm activity signs

*Soil structure (VESS - Visual Evaluation of Soil Structure):*
- `vess` - Whether VESS was conducted
- `vess_score_1` to `vess_score_5` - Layer scores (1=friable, 5=compacted)
- `vess_block_score` - Overall score
- `layer_depth_1` to `layer_depth_5` - Depth of each layer (cm)
- `tillage_pan` - Presence of compaction layer

*Soil properties:*
- `soil_temperature` - Degrees Celsius
- `litter_thickness` - Organic layer depth
- `peat_present` - yes/no/NA
- `peat_depth` - Depth if present

*Sample collection:*
- `sampleA`, `sampleB`, `sampleC` - Core samples taken (yes/no)
- `sampleM` - Mineral soil sample
- `kew_rA`, `kew_rB` - Kew corer samples (for eDNA)

**Sample Point Distribution:**
| Point ID | Count | Notes |
|----------|-------|-------|
| 11 | 608 | Corner points |
| 28 | 610 | |
| 46 | 603 | |
| 59 | 606 | |
| Other | 57 | Alternative positions when corners inaccessible |

---

## Molecular/eDNA Datasets

### NFI Soil Biodiversity eDNA (2023-24)

**Source:** Forest Research (manual download)
**Location:** `data/zipped/NCEA_NFI_E_Soil_Biodiversity 2023-24.zip`
**Status:** Manual download available

eDNA-based biodiversity assessment of woodland soils using multiple genetic markers.

| Attribute | Value |
|-----------|-------|
| Samples | 341 (across 4 quadrats per plot) |
| Plots | ~85 NFI plots |
| Markers | ITS (fungi), COI (invertebrates), 18S (eukaryotes) |

**Files:**

| File | Shape | Content |
|------|-------|---------|
| Sample Information | 341 × 11 | Plot metadata with coordinates |
| ITS Dataset | 4,265 × 352 | Fungal OTUs |
| COI Dataset | 693 × 352 | Invertebrate OTUs |
| 18S Dataset | ~500 × 352 | Microbial eukaryotes |

**Sample Information Columns:**
- `Sample_ID` - e.g., NCEA_ES_110_Q1
- `Plot_ID` - e.g., NCEA_ES_110
- `Quadrat` - Q1-Q4
- `Sample_Date`
- `Sample_Comment` - Soil type notes
- `Surveyor_Station`
- `Delocation_Unique_ID` - UUID for privacy
- `NFI_Region` - e.g., "North West England"
- `Centroid_x_Coordinate`, `Centroid_y_Coordinate` - Delocated (5km resolution)
- `Area_ha` - Plot area

**OTU Dataset Structure (wide format):**
- `NMSeqID` - Sequence identifier
- `Sequence` - DNA sequence
- `Kingdom` → `Species` - Full taxonomic hierarchy
- `IUCN Threat Status` - Conservation status if known
- `Invasive` - Flag for invasive species (COI only)
- Sample columns (341 columns) - Read counts per sample

**Taxonomic Coverage:**
- Fungi: Mycorrhizal associations, saprotrophs, pathogens
- Invertebrates: Earthworms (Lumbricidae), enchytraeids, other soil fauna
- Eukaryotes: Protists, nematodes, microarthropods

---

### NFI Canopy/Subcanopy eDNA (2023-24)

**Source:** Forest Research (manual download)
**Location:** `data/zipped/NCEA_NFI_E_Canopy_Subcanopy 2023-24.zip`
**Status:** Manual download available

Arthropod biodiversity from woodland canopy and subcanopy layers.

**Files:**
- `eDNA Woodland Canopy Subcanopy Sample Information 2023-24.ods` (10 KB)
- `eDNA Woodland Canopy Canopy Dataset 2023-24.ods` (154 KB)
- `eDNA Woodland Canopy Subcanopy Dataset 2023-24.ods` (315 KB)

---

### ICP Expansion Plots (2022-2023)

**Source:** Forest Research (manual download)
**Location:** `data/zipped/NCEA_ICPExpansionPlots_03122025.zip`
**Status:** Manual download available

Intensive woodland monitoring following ICP Forests protocols. Multi-year data across multiple measurement domains.

| Attribute | Value |
|-----------|-------|
| Years | 2022, 2023 |
| Tables per year | 23 ODS files |
| Total size | 8.9 MB |

**Data Domains:**

| Code | Domain | Tables | Description |
|------|--------|--------|-------------|
| DP | Deposition | DEM, LQA, PLD | Atmospheric deposition chemistry |
| FO | Foliage | FOM, FOT, LQA, PLF | Leaf chemistry and condition |
| GR | Ground | IRP, PLI | Ground vegetation surveys |
| LF | Litterfall | LFA, LFC, LFD, LFP, LQA | Litter production and chemistry |
| MM | Meteorology | MEH, MEM, PLM | Weather data (MEH is 5.5MB - hourly records) |
| SI | Site | PLT, STA | Site characteristics |
| SS | Soil solution | LQA, PSS, SSM | Soil water chemistry |

---

### National Woodland Bat Survey (2024 Example)

**Source:** Forest Research (manual download)
**Location:** `data/zipped/NCEA National Woodland Bat Survey Example Dataset 2024.zip`
**Status:** Manual download available

Acoustic monitoring of bat activity in woodlands.

| Attribute | Value |
|-----------|-------|
| Format | Single ODS file |
| Size | 59 MB (compressed 50 MB) |
| Content | Acoustic detection records |

Likely contains: timestamps, species identifications, call characteristics, site metadata.

---

## Spatial Context Layers

### Crop Map of England (CROME) 2024

**Source:** Rural Payments Agency via Defra Data Services
**Catalog key:** `crop_map_england_2024`
**Status:** In catalog, ready to download

| Attribute | Value |
|-----------|-------|
| Dataset ID | `0903079b-35a2-47de-b805-77a0cc0c57bf` |
| Agrimetrics ID | `2c6afc6a-ece4-4656-ac30-0ebaeb0459a3` |
| Features | ~32 million hexagonal cells |
| Classification | 15+ crop types, grassland, woodland, water |
| Method | Random Forest on Sentinel-1 radar (Jan-Aug 2024) |
| Ground truth | 11,000+ field observations |

**Files:**
- `Crop_Map_of_England_CROME_2024.gpkg.zip` (5.2 GB)
- `Crop_Map_of_England_CROME_2024.geojson.zip` (3.3 GB)
- `CROME_LUCODE_LOOKUP.XLSX` (13 KB) - Land use code lookup

---

### Agricultural Land Classification (ALC)

**Source:** Natural England via Defra Data Services
**Catalog key:** `agricultural_land_classification`
**Status:** In catalog, ready to download

| Attribute | Value |
|-----------|-------|
| Dataset ID | `af1b847b-037b-4772-9c31-7edf584522aa` |
| Agrimetrics ID | `f33896b6-9847-4f03-b5d9-3c55497a003c` |
| Scale | 1:250,000 |
| Classification | 5 grades |

**Grades:**
- Grade 1: Excellent quality agricultural land
- Grade 2: Very good quality
- Grade 3: Good to moderate quality
- Grade 4: Poor quality
- Grade 5: Very poor quality

**Files:**
- `Provisional_Agricultural_Land_Classification_ALC.gpkg.zip` (15.1 MB)
- `Provisional_Agricultural_Land_Classification_ALC.shp.zip` (14.8 MB)

---

### Trees Outside Woodland (TOW)

**Source:** Forest Research via Defra Data Services
**Catalog key:** `trees_outside_woodland`
**Status:** In catalog, ready to download

| Attribute | Value |
|-----------|-------|
| Dataset ID | `9c41b3c6-2453-44f6-9900-e7821f1a1072` |
| Agrimetrics ID | `b01e513d-8aae-4098-98b1-6524a33f0767` |
| Method | LIDAR + Sentinel-2 |
| Criteria | Canopy >3m tall, >5m² area |
| Total size | ~6.7 GB |

**Regional Files:**
| Region | File | Size |
|--------|------|------|
| East Midlands | FR_TOW_V1_East_Midlands.zip | 693 MB |
| Eastern | FR_TOW_V1_Eastern.zip | 853 MB |
| London | FR_TOW_V1_London.zip | 71 MB |
| North East | FR_TOW_V1_North_East.gdb.zip | 291 MB |
| North West | FR_TOW_V1_North_West.zip | 596 MB |
| South East | FR_TOW_V1_South_East.zip | 1.1 GB |
| South West | FR_TOW_V1_South_West.zip | 1.1 GB |
| West Midlands | FR_TOW_V1_West_Midlands.zip | 559 MB |
| Yorkshire & Humber | FR_TOW_V1_Yorkshire_and_Humber.zip | 541 MB |

---

### Living England 2022-23

**Source:** Natural England via Defra Data Services
**Catalog key:** `living_england_2022`
**Status:** In catalog (agrimetrics ID needed for download)

National habitat map showing extent and distribution of broad habitats across England aligned to UKBAP classification.

| Attribute | Value |
|-----------|-------|
| Dataset ID | `042f14b2-3076-420d-b604-9657c0398fae` |
| Classification | UKBAP broad habitats |
| Method | Satellite imagery + machine learning |

---

### England Peat Map

**Source:** Natural England via Defra Data Services
**Status:** In catalog (agrimetrics IDs needed for download)

Two complementary layers for peat mapping.

**Soil Depth** (`peat_map_depth`):
| Attribute | Value |
|-----------|-------|
| Dataset ID | `fc9e34eb-6119-47fb-a1ab-9508e82eef22` |
| Resolution | 10m |
| Content | Modelled peat depth with confidence scores |

**Soil Extent** (`peat_map_extent`):
| Attribute | Value |
|-----------|-------|
| Dataset ID | `ab92bc06-bd99-47c4-89a3-b93aa9c0db4d` |
| Criteria | >20% organic content, >50% probability |

---

## Data Access Patterns

### API Downloads (Defra Data Services)

Datasets on the Defra platform use the Agrimetrics file management API:

```
https://environment.data.gov.uk/file-management-open/data-sets/{agrimetrics_id}/files/{filename}
```

**Important:** The `agrimetrics_id` differs from the dataset page ID. Both are stored in the catalog.

### Manual Downloads

Some datasets require manual download from:
- **Forest Research:** https://www.forestresearch.gov.uk/tools-and-resources/
- **Natural England:** Publications and open data portal
- **EIDC:** Environmental Information Data Centre

---

## Coordinate Systems

| Dataset | Native CRS | Notes |
|---------|------------|-------|
| RSN, SSN | EPSG:27700 | British National Grid |
| EES Soil | EPSG:27700 | Delocated to 10km squares |
| NFI eDNA | EPSG:27700 | Delocated to 5km centroids |
| CROME | EPSG:27700 | |
| ALC | EPSG:27700 | |
| TOW | EPSG:27700 | |

All datasets use British National Grid. Convert to WGS84 (EPSG:4326) for web mapping.

---

## Privacy and Delocation

Several datasets use location delocation to protect sensitive sites:

| Dataset | Method | Resolution |
|---------|--------|------------|
| EES Soil | Random offset within 10km square | 10km |
| NFI eDNA | UUID + centroid | 5km |
| RSN/SSN | Site-level (not delocated) | Exact |

---

## Version History

- **2024-01**: Initial catalog with RSN pipeline
- **2025-01**: Added SSN, TOW, CROME, ALC, manual datasets
