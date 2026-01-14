# NCEA Data Sources

Detailed provenance documentation for all datasets in the NCEA platform.

---

## Overview

| Dataset | Provider | Programme | License | Access Method |
|---------|----------|-----------|---------|---------------|
| River Surveillance Network | Environment Agency | NCEA | OGL v3.0 | Defra API |
| Small Streams Network | Environment Agency | NCEA | OGL v3.0 | Defra API |
| England Ecosystem Survey (Soil) | Natural England | NCEA | OGL v3.0 | Manual |
| NFI Soil Biodiversity eDNA | Forest Research | NCEA | OGL v3.0 | Manual |
| NFI Canopy/Subcanopy eDNA | Forest Research | NCEA | OGL v3.0 | Manual |
| ICP Expansion Plots | Forest Research | NCEA | OGL v3.0 | Manual |
| National Woodland Bat Survey | Forest Research | NCEA | OGL v3.0 | Manual |
| Crop Map of England (CROME) | Rural Payments Agency | - | OGL v3.0 | Defra API |
| Agricultural Land Classification | Natural England | - | OGL v3.0 | Defra API |
| Trees Outside Woodland | Forest Research | NCEA | OGL v3.0 | Defra API |
| Living England | Natural England | NCEA | OGL v3.0 | Defra API |
| England Peat Map | Natural England | NCEA | OGL v3.0 | Defra API |

---

## Field Observation Datasets

### River Surveillance Network (RSN)

**Full Name:** NCEA River Surveillance Network Analysis Ready Dataset

**Provider:** Environment Agency

**Programme:** Natural Capital and Ecosystem Assessment (NCEA)

**Description:**
A statistically designed national monitoring network established to provide robust evidence on the ecological condition of English rivers. The network covers 1,600 sites selected using a stratified random sampling approach to be representative of river types across England.

**What it measures:**
- Water quality parameters (nutrients, dissolved oxygen, pH, etc.)
- Macroinvertebrate communities (ecological indicators)
- River habitat characteristics
- Fish populations (at selected sites)

**Temporal coverage:** January 2021 - present (updated annually)

**Spatial coverage:** England (national, statistically representative)

**Sampling design:** Stratified random sample across river typologies

**Data collection:** Environment Agency field teams using standardized protocols

**Citation:**
> Environment Agency (2024). NCEA River Surveillance Network Analysis Ready Dataset. Available from Defra Data Services Platform.

**Access:**
- **Platform:** Defra Data Services
- **URL:** https://environment.data.gov.uk/dataset/21763290-f395-4ca1-bcf6-884c2e7548d4
- **API ID:** `68444e44-461e-45f8-a7f8-d5296eaf2da9`
- **License:** Open Government Licence v3.0

---

### Small Streams Network (SSN)

**Full Name:** NCEA Small Streams Network Analysis Ready Dataset

**Provider:** Environment Agency

**Programme:** Natural Capital and Ecosystem Assessment (NCEA)

**Description:**
Monitoring network specifically targeting small streams and headwater catchments that are often underrepresented in traditional river monitoring. These watercourses are critical for biodiversity and water quality but have historically lacked systematic monitoring.

**What it measures:**
- Water quality parameters
- Macroinvertebrate communities
- Physical habitat characteristics
- Riparian condition

**Temporal coverage:** 2021 - present

**Spatial coverage:** England (headwater catchments)

**Citation:**
> Environment Agency (2024). NCEA Small Streams Network Analysis Ready Dataset. Available from Defra Data Services Platform.

**Access:**
- **Platform:** Defra Data Services
- **URL:** https://environment.data.gov.uk/dataset/98aca14e-3736-4329-b4b6-ae7c36fa5db1
- **API ID:** `d7b43c60-b2b4-49da-8bdf-61b45326d02c`
- **License:** Open Government Licence v3.0

---

### England Ecosystem Survey - Soil Field Survey

**Full Name:** England Ecosystem Survey: Soil Assessment - Year 1 Field Survey Dataset

**Provider:** Natural England

**Programme:** Natural Capital and Ecosystem Assessment (NCEA)

**Description:**
National terrestrial soil survey designed to assess soil health indicators across England. Part of the broader England Ecosystem Survey, this component focuses on physical soil structure, biological activity, and carbon storage potential. Data collection follows standardized protocols adapted from established soil monitoring frameworks.

**What it measures:**

*Biological indicators:*
- Earthworm abundance (5-minute timed search)
- Earthworm activity signs (vertical channels, surface casts, middens)

*Soil structure (VESS protocol):*
- Visual Evaluation of Soil Structure scores (1-5 scale)
- Layer-by-layer assessment of soil aggregation
- Tillage pan detection
- Total assessment depth

*Soil properties:*
- Soil temperature
- Litter layer thickness
- Peat presence and depth

*Sample collection:*
- Soil cores for laboratory analysis (A, B, C samples)
- Kew corer samples for eDNA analysis
- Mineral soil samples

**Temporal coverage:** October 2023 - February 2024 (Year 1)

**Spatial coverage:**
- 203 10km grid squares across England
- 221 survey plots
- 2,484 individual sample points (4 points per plot)

**Sampling design:**
Stratified random sample based on habitat type and geographic distribution. Plot locations are delocated to 10km grid square centroids for privacy.

**Data collection:**
Trained field surveyors following standardized NCEA protocols. VESS methodology follows Ball et al. (2007).

**Privacy note:**
Exact plot locations are not released. Coordinates represent approximate centroids within 10km grid squares.

**Citation:**
> Natural England (2024). England Ecosystem Survey: Soil Assessment - Year 1 Field Survey Dataset. Natural England Open Data.

**Access:**
- **Platform:** Natural England Open Data / EIDC
- **Download:** Manual download required
- **Local path:** `data/zipped/ESS Soil SA/`
- **License:** Open Government Licence v3.0

**References:**
- Ball, B.C., Batey, T., & Munkholm, L.J. (2007). Field assessment of soil structural quality - a development of the Peerlkamp test. Soil Use and Management, 23(4), 329-337.

---

## Molecular/eDNA Datasets

### NFI Soil Biodiversity eDNA

**Full Name:** NCEA NFI England Soil Biodiversity eDNA Dataset 2023-24

**Provider:** Forest Research (an agency of the Forestry Commission)

**Programme:** Natural Capital and Ecosystem Assessment (NCEA)

**Description:**
Environmental DNA (eDNA) survey of woodland soil biodiversity using metabarcoding techniques. Soil samples were collected from National Forest Inventory plots and analysed for fungi, invertebrates, and other eukaryotes using multiple genetic markers. This provides a molecular-level assessment of below-ground biodiversity in English woodlands.

**What it measures:**

*Molecular markers:*
- **ITS (Internal Transcribed Spacer):** Targets fungi, including mycorrhizal species, saprotrophs, and pathogens
- **COI (Cytochrome c oxidase I):** Targets invertebrates, including earthworms, enchytraeids, and soil arthropods
- **18S rRNA:** Targets broader eukaryotes, including protists, nematodes, and microarthropods

*Output data:*
- Operational Taxonomic Units (OTUs) with taxonomic assignments
- Read counts per sample (relative abundance proxy)
- Full taxonomic hierarchy (Kingdom to Species)
- IUCN conservation status where available
- Invasive species flags

**Temporal coverage:** November 2023 - early 2024

**Spatial coverage:**
- ~85 NFI plots across England
- 341 samples (4 quadrats per plot)
- Locations delocated to 5km grid centroids

**Sampling design:**
Plots selected from existing National Forest Inventory network. Four quadrat samples per plot for spatial replication.

**Laboratory methods:**
- DNA extraction from soil samples
- PCR amplification with marker-specific primers
- High-throughput sequencing (Illumina)
- Bioinformatic processing and taxonomic assignment

**Privacy note:**
Plot locations protected via UUID-based delocation system. Coordinates represent 5km grid centroids.

**Citation:**
> Forest Research (2024). NCEA NFI England Soil Biodiversity eDNA Dataset 2023-24. Forest Research Open Data.

**Access:**
- **Platform:** Forest Research website
- **Download:** Manual download required
- **Local path:** `data/zipped/temp_soil_bio/`
- **License:** Open Government Licence v3.0

**Files:**
| File | Content | Shape |
|------|---------|-------|
| Sample Information | Plot metadata, coordinates, dates | 341 × 11 |
| ITS Dataset | Fungal OTUs | 4,265 × 352 |
| COI Dataset | Invertebrate OTUs | 693 × 352 |
| 18S Dataset | Eukaryote OTUs | 1,737 × 348 |

---

### NFI Canopy/Subcanopy eDNA

**Full Name:** NCEA NFI England Canopy and Subcanopy eDNA Dataset 2023-24

**Provider:** Forest Research

**Programme:** Natural Capital and Ecosystem Assessment (NCEA)

**Description:**
eDNA survey targeting arthropod biodiversity in woodland canopy and subcanopy layers. Complements the soil biodiversity survey by sampling above-ground invertebrate communities.

**What it measures:**
- Arthropod communities in canopy layer
- Arthropod communities in subcanopy layer
- Taxonomic composition and relative abundance

**Temporal coverage:** 2023-24

**Access:**
- **Platform:** Forest Research website
- **Download:** Manual download required
- **Local path:** `data/zipped/NCEA_NFI_E_Canopy_Subcanopy 2023-24.zip`
- **License:** Open Government Licence v3.0

---

### ICP Expansion Plots

**Full Name:** NCEA ICP Forests Expansion Plots Dataset

**Provider:** Forest Research

**Programme:** Natural Capital and Ecosystem Assessment (NCEA) / ICP Forests

**Description:**
Intensive woodland monitoring following the International Co-operative Programme on Assessment and Monitoring of Air Pollution Effects on Forests (ICP Forests) Level II protocols. These plots provide detailed, multi-domain measurements of forest ecosystem condition and function.

**What it measures:**

| Domain | Parameters |
|--------|------------|
| Atmospheric deposition | Wet and dry deposition chemistry, throughfall |
| Foliage | Leaf chemistry, nutrient status, condition assessment |
| Ground vegetation | Species composition, cover estimates |
| Litterfall | Litter production, decomposition, nutrient cycling |
| Meteorology | Temperature, precipitation, humidity (hourly data) |
| Site characteristics | Soil type, topography, stand structure |
| Soil solution | Soil water chemistry at multiple depths |

**Temporal coverage:** 2022, 2023

**Data volume:** 23 tables per year, 8.9 MB total

**Citation:**
> Forest Research (2024). NCEA ICP Forests Expansion Plots Dataset. Forest Research Open Data.

**Access:**
- **Platform:** Forest Research website
- **Download:** Manual download required
- **Local path:** `data/zipped/NCEA_ICPExpansionPlots_03122025.zip`
- **License:** Open Government Licence v3.0

---

### National Woodland Bat Survey

**Full Name:** NCEA National Woodland Bat Survey Example Dataset 2024

**Provider:** Forest Research

**Programme:** Natural Capital and Ecosystem Assessment (NCEA)

**Description:**
Acoustic monitoring survey of bat activity in woodland habitats. Uses automated bat detectors to record echolocation calls, which are then processed to identify species and quantify activity levels.

**What it measures:**
- Bat species presence/absence
- Activity levels (calls per unit time)
- Temporal patterns of activity
- Species-specific call characteristics

**Methods:**
- Automated acoustic detectors deployed in woodland sites
- Call identification using acoustic analysis software
- Standardized survey protocols

**Access:**
- **Platform:** Forest Research website
- **Download:** Manual download required
- **Local path:** `data/zipped/NCEA National Woodland Bat Survey Example Dataset 2024.zip`
- **Size:** 59 MB (50 MB compressed)
- **License:** Open Government Licence v3.0

---

## Spatial Context Layers

### Crop Map of England (CROME)

**Full Name:** Crop Map of England 2024

**Provider:** Rural Payments Agency (RPA)

**Programme:** Not NCEA-specific (national agricultural monitoring)

**Description:**
Annual map of crop types across England derived from satellite imagery analysis. Uses machine learning classification of Sentinel-1 radar data to identify land cover and crop types at field parcel level.

**What it maps:**
- 15+ crop types (wheat, barley, oilseed rape, etc.)
- Grassland (improved and semi-improved)
- Woodland
- Water bodies
- Other land cover classes

**Methods:**
- Sentinel-1 C-band SAR imagery (January-August 2024)
- Random Forest classification algorithm
- Validation against ~11,000 field observations
- Hexagonal grid output (~32 million cells)

**Temporal coverage:** 2024 growing season

**Spatial coverage:** England (national)

**Resolution:** Hexagonal cells (~20m diameter)

**Accuracy:** Varies by crop type; overall ~85%

**Citation:**
> Rural Payments Agency (2024). Crop Map of England (CROME) 2024. Defra Data Services Platform.

**Access:**
- **Platform:** Defra Data Services
- **URL:** https://environment.data.gov.uk/dataset/0903079b-35a2-47de-b805-77a0cc0c57bf
- **API ID:** `2c6afc6a-ece4-4656-ac30-0ebaeb0459a3`
- **Size:** 5.2 GB (GeoPackage)
- **License:** Open Government Licence v3.0

---

### Agricultural Land Classification (ALC)

**Full Name:** Provisional Agricultural Land Classification

**Provider:** Natural England

**Programme:** Not NCEA-specific (legacy dataset)

**Description:**
Classification of agricultural land quality based on long-term climate, site characteristics, and soil properties. Originally mapped in the 1960s-80s, digitised from 1:250,000 scale published maps.

**What it maps:**
- Grade 1: Excellent quality (most flexible for agriculture)
- Grade 2: Very good quality
- Grade 3: Good to moderate quality (subdivided into 3a and 3b in detailed surveys)
- Grade 4: Poor quality
- Grade 5: Very poor quality
- Non-agricultural: Urban, woodland, etc.

**Factors considered:**
- Climate (temperature, rainfall, transpiration)
- Site (gradient, microrelief, flood risk)
- Soil (texture, structure, depth, stoniness, chemistry)

**Spatial coverage:** England and Wales

**Scale:** 1:250,000 (strategic level; site-specific surveys at 1:10,000 also exist)

**Limitations:**
- Provisional classification based on reconnaissance survey
- Does not account for management or improvement
- Boundaries are indicative, not definitive

**Citation:**
> Natural England (2023). Provisional Agricultural Land Classification. Defra Data Services Platform.

**Access:**
- **Platform:** Defra Data Services
- **URL:** https://environment.data.gov.uk/dataset/af1b847b-037b-4772-9c31-7edf584522aa
- **API ID:** `f33896b6-9847-4f03-b5d9-3c55497a003c`
- **Size:** 15 MB (GeoPackage)
- **License:** Open Government Licence v3.0

---

### Trees Outside Woodland (TOW)

**Full Name:** Trees Outside Woodland

**Provider:** Forest Research

**Programme:** Natural Capital and Ecosystem Assessment (NCEA)

**Description:**
National map of tree canopy cover outside of designated woodland areas. Identifies individual trees, tree groups, and small woodlands that fall below the threshold for inclusion in the National Forest Inventory.

**What it maps:**
- Lone trees
- Tree groups
- Small woodlands (<0.5 ha or <20m width)
- Linear features (hedgerows, avenues)

**Methods:**
- LIDAR point cloud analysis (canopy height models)
- Sentinel-2 multispectral imagery
- Object-based classification
- Minimum mapping unit: canopy >3m tall, >5m² area

**Spatial coverage:** England (9 regional files)

**Citation:**
> Forest Research (2024). Trees Outside Woodland. Defra Data Services Platform.

**Access:**
- **Platform:** Defra Data Services
- **URL:** https://environment.data.gov.uk/dataset/9c41b3c6-2453-44f6-9900-e7821f1a1072
- **API ID:** `b01e513d-8aae-4098-98b1-6524a33f0767`
- **Size:** ~6.7 GB total (9 regional files)
- **License:** Open Government Licence v3.0

---

### Living England

**Full Name:** Living England Habitat Map 2022-23

**Provider:** Natural England

**Programme:** Natural Capital and Ecosystem Assessment (NCEA)

**Description:**
National habitat probability map showing the extent and distribution of broad habitat types across England. Created using machine learning classification of satellite imagery, calibrated against field survey data.

**What it maps:**
Habitat classes aligned to UK Biodiversity Action Plan (UKBAP) broad habitats:
- Broadleaved woodland
- Coniferous woodland
- Arable and horticulture
- Improved grassland
- Neutral grassland
- Calcareous grassland
- Acid grassland
- Fen, marsh and swamp
- Heather and dwarf shrub
- Bog
- Inland rock
- Built-up areas
- And others

**Methods:**
- Sentinel-2 multispectral imagery
- Machine learning classification (Random Forest)
- Probability surface output
- Validated against field survey points

**Spatial coverage:** England (national)

**Resolution:** ~10m

**Citation:**
> Natural England (2024). Living England Habitat Map 2022-23. Defra Data Services Platform.

**Access:**
- **Platform:** Defra Data Services
- **URL:** https://environment.data.gov.uk/dataset/042f14b2-3076-420d-b604-9657c0398fae
- **License:** Open Government Licence v3.0

---

### England Peat Map

**Full Name:** England Peat Map

**Provider:** Natural England

**Programme:** Natural Capital and Ecosystem Assessment (NCEA)

**Description:**
Modelled maps of peat soil distribution across England, providing both presence probability and estimated depth. Critical for carbon accounting, land management planning, and conservation prioritisation.

**What it maps:**

*Peat Extent layer:*
- Probability of peat presence (0-100%)
- Based on >20% soil organic carbon threshold
- Areas shown where probability >50%

*Peat Depth layer:*
- Estimated peat depth in meters
- Confidence/uncertainty scores
- 10m resolution

**Methods:**
- Machine learning models trained on soil survey data
- Environmental covariates (topography, climate, vegetation)
- Validated against borehole and soil pit data

**Spatial coverage:** England (national)

**Resolution:** 10m

**Citation:**
> Natural England (2024). England Peat Map. Defra Data Services Platform.

**Access:**
- **Peat Depth:** https://environment.data.gov.uk/dataset/fc9e34eb-6119-47fb-a1ab-9508e82eef22
- **Peat Extent:** https://environment.data.gov.uk/dataset/ab92bc06-bd99-47c4-89a3-b93aa9c0db4d
- **Portal:** https://england-peat-map-portal-ncea.hub.arcgis.com/
- **License:** Open Government Licence v3.0

---

## Data Access Methods

### Defra Data Services API

Datasets hosted on the Defra Data Services Platform can be downloaded programmatically:

```python
from ncea_etl.acquire import download_dataset

# Download by catalog key
download_dataset("river_surveillance_network")
```

**URL pattern:**
```
https://environment.data.gov.uk/file-management-open/data-sets/{agrimetrics_id}/files/{filename}
```

Note: The `agrimetrics_id` (used for download) differs from the `dataset_id` (shown on the web page). Both are stored in the Python catalog.

### Manual Downloads

Some datasets require manual download from provider websites:

| Provider | URL |
|----------|-----|
| Forest Research | https://www.forestresearch.gov.uk/tools-and-resources/ |
| Natural England | https://naturalengland-defra.opendata.arcgis.com/ |
| EIDC | https://eidc.ac.uk/ |

Downloaded files should be placed in `data/zipped/` for processing by the harmonization pipeline.

---

## License

All datasets listed here are published under the **Open Government Licence v3.0**, which permits:
- Copying, publishing, distributing and transmitting the data
- Adapting the data
- Exploiting the data commercially and non-commercially

With the requirement to:
- Acknowledge the source of the data

Full license text: https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/

---

## Contact and Support

For questions about specific datasets, contact the data providers:

| Provider | Contact |
|----------|---------|
| Environment Agency | enquiries@environment-agency.gov.uk |
| Natural England | enquiries@naturalengland.org.uk |
| Forest Research | research.info@forestresearch.gov.uk |
| Rural Payments Agency | ruralpayments@defra.gov.uk |
