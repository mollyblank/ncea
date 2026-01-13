"""NCEA Dataset Catalog - Registry of known datasets and their access patterns."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class DatasetType(Enum):
    """Classification of dataset types."""

    FIELD_OBSERVATION = "field_observation"
    MOLECULAR = "molecular"
    SPATIAL = "spatial"


class DataFormat(Enum):
    """Supported data formats."""

    CSV = "csv"
    GEOPACKAGE = "gpkg"
    GEOJSON = "geojson"
    SHAPEFILE = "shp"
    PARQUET = "parquet"


@dataclass
class DatasetFile:
    """A downloadable file within a dataset."""

    filename: str
    format: DataFormat
    description: str = ""
    size_mb: float | None = None
    download_url: str | None = None  # Direct URL if known


@dataclass
class Dataset:
    """Metadata for an NCEA dataset."""

    id: str
    name: str
    description: str
    dataset_type: DatasetType
    dataset_page_url: str
    files: list[DatasetFile] = field(default_factory=list)
    spatial_reference: str = "EPSG:27700"  # British National Grid default
    license: str = "Open Government Licence v3.0"
    metadata: dict[str, Any] = field(default_factory=dict)
    # Agrimetrics file management ID (different from dataset page ID)
    agrimetrics_id: str | None = None

    @property
    def defra_dataset_url(self) -> str:
        """Full URL to the dataset page on Defra platform."""
        return f"https://environment.data.gov.uk/dataset/{self.id}"

    def get_download_url(self, filename: str) -> str:
        """Get the download URL for a file in this dataset."""
        if self.agrimetrics_id:
            from urllib.parse import quote
            return (
                f"https://api.agrimetrics.co.uk/file-management/data-sets/"
                f"{self.agrimetrics_id}/files/{quote(filename)}"
            )
        raise ValueError(f"No agrimetrics_id configured for dataset {self.name}")


# Known NCEA datasets
CATALOG: dict[str, Dataset] = {
    "river_surveillance_network": Dataset(
        id="21763290-f395-4ca1-bcf6-884c2e7548d4",
        name="River Surveillance Network",
        description=(
            "Statistically designed national monitoring network of 1,600 sites "
            "across English rivers. Contains water quality samples, ecology samples, "
            "and habitat surveys since January 2021."
        ),
        dataset_type=DatasetType.FIELD_OBSERVATION,
        dataset_page_url="https://environment.data.gov.uk/dataset/21763290-f395-4ca1-bcf6-884c2e7548d4",
        agrimetrics_id="68444e44-461e-45f8-a7f8-d5296eaf2da9",
        files=[
            DatasetFile(
                filename="NCEA_River_Surveillance_Network_ARD_Open.zip",
                format=DataFormat.CSV,
                description="Full dataset as CSV tables",
                size_mb=12.1,
            ),
            DatasetFile(
                filename="NCEA_River_Surveillance_Network_ARD_Open.gpkg.zip",
                format=DataFormat.GEOPACKAGE,
                description="Full dataset as GeoPackage",
                size_mb=24.1,
            ),
        ],
        metadata={
            "provider": "Environment Agency",
            "programme": "NCEA",
            "temporal_coverage": "2021-present",
            "update_frequency": "annual",
        },
    ),
    "living_england_2022": Dataset(
        id="042f14b2-3076-420d-b604-9657c0398fae",
        name="Living England 2022-23",
        description=(
            "National habitat map showing extent and distribution of broad habitats "
            "across England aligned to UKBAP classification. Created using satellite "
            "imagery and machine learning."
        ),
        dataset_type=DatasetType.SPATIAL,
        dataset_page_url="https://environment.data.gov.uk/dataset/042f14b2-3076-420d-b604-9657c0398fae",
        files=[
            DatasetFile(
                filename="Living_England_2022-23.gpkg",
                format=DataFormat.GEOPACKAGE,
                description="Habitat classification layer",
            ),
        ],
        metadata={
            "provider": "Natural England",
            "programme": "NCEA",
            "classification": "UKBAP broad habitats",
        },
    ),
    "peat_map_depth": Dataset(
        id="fc9e34eb-6119-47fb-a1ab-9508e82eef22",
        name="England Peat Map - Soil Depth",
        description=(
            "Modelled depth of peaty soils across England at 10m resolution. "
            "Includes confidence scores for predictions."
        ),
        dataset_type=DatasetType.SPATIAL,
        dataset_page_url="https://environment.data.gov.uk/dataset/fc9e34eb-6119-47fb-a1ab-9508e82eef22",
        files=[
            DatasetFile(
                filename="England_Peat_Map_Depth.gpkg",
                format=DataFormat.GEOPACKAGE,
                description="Peat depth predictions",
            ),
        ],
        metadata={
            "provider": "Natural England",
            "programme": "NCEA",
            "resolution": "10m",
            "portal": "https://england-peat-map-portal-ncea.hub.arcgis.com/",
        },
    ),
    "peat_map_extent": Dataset(
        id="ab92bc06-bd99-47c4-89a3-b93aa9c0db4d",
        name="England Peat Map - Soil Extent",
        description=(
            "Extent of peaty soils (>20% organic content) across England. "
            "Shows areas where probability of occurrence is above 50%."
        ),
        dataset_type=DatasetType.SPATIAL,
        dataset_page_url="https://environment.data.gov.uk/dataset/ab92bc06-bd99-47c4-89a3-b93aa9c0db4d",
        files=[
            DatasetFile(
                filename="England_Peat_Map_Extent.gpkg",
                format=DataFormat.GEOPACKAGE,
                description="Peat extent layer",
            ),
        ],
        metadata={
            "provider": "Natural England",
            "programme": "NCEA",
        },
    ),
    "trees_outside_woodland": Dataset(
        id="9c41b3c6-2453-44f6-9900-e7821f1a1072",
        name="Trees Outside Woodland",
        description=(
            "National map of canopy cover >3m tall and >5m² area outside the "
            "National Forest Inventory. Categorized into lone trees, groups, "
            "and small woodlands."
        ),
        dataset_type=DatasetType.SPATIAL,
        dataset_page_url="https://environment.data.gov.uk/dataset/9c41b3c6-2453-44f6-9900-e7821f1a1072",
        agrimetrics_id="b01e513d-8aae-4098-98b1-6524a33f0767",
        files=[
            DatasetFile(
                filename="FR_TOW_V1_East_Midlands.zip",
                format=DataFormat.GEOPACKAGE,
                description="East Midlands region",
                size_mb=693.0,
            ),
            DatasetFile(
                filename="FR_TOW_V1_Eastern.zip",
                format=DataFormat.GEOPACKAGE,
                description="Eastern region",
                size_mb=853.0,
            ),
            DatasetFile(
                filename="FR_TOW_V1_London.zip",
                format=DataFormat.GEOPACKAGE,
                description="London region",
                size_mb=71.0,
            ),
            DatasetFile(
                filename="FR_TOW_V1_North_East.gdb.zip",
                format=DataFormat.GEOPACKAGE,
                description="North East region (GDB format)",
                size_mb=291.0,
            ),
            DatasetFile(
                filename="FR_TOW_V1_North_West.zip",
                format=DataFormat.GEOPACKAGE,
                description="North West region",
                size_mb=596.0,
            ),
            DatasetFile(
                filename="FR_TOW_V1_South_East.zip",
                format=DataFormat.GEOPACKAGE,
                description="South East region",
                size_mb=1100.0,
            ),
            DatasetFile(
                filename="FR_TOW_V1_South_West.zip",
                format=DataFormat.GEOPACKAGE,
                description="South West region",
                size_mb=1100.0,
            ),
            DatasetFile(
                filename="FR_TOW_V1_West_Midlands.zip",
                format=DataFormat.GEOPACKAGE,
                description="West Midlands region",
                size_mb=559.0,
            ),
            DatasetFile(
                filename="FR_TOW_V1_Yorkshire_and_Humber.zip",
                format=DataFormat.GEOPACKAGE,
                description="Yorkshire and Humber region",
                size_mb=541.0,
            ),
        ],
        metadata={
            "provider": "Forest Research",
            "programme": "NCEA",
            "source": "LIDAR + Sentinel-2",
            "total_size_gb": 6.7,
        },
    ),
    "small_streams_network": Dataset(
        id="98aca14e-3736-4329-b4b6-ae7c36fa5db1",
        name="Small Streams Network",
        description=(
            "Monitoring network for small streams and headwaters across England. "
            "Complements the River Surveillance Network with focus on smaller "
            "watercourses often missed by traditional monitoring."
        ),
        dataset_type=DatasetType.FIELD_OBSERVATION,
        dataset_page_url="https://environment.data.gov.uk/dataset/98aca14e-3736-4329-b4b6-ae7c36fa5db1",
        agrimetrics_id="d7b43c60-b2b4-49da-8bdf-61b45326d02c",
        files=[
            DatasetFile(
                filename="NCEA_Small_Streams_Network_ARD_Open.gpkg.zip",
                format=DataFormat.GEOPACKAGE,
                description="Full dataset as GeoPackage",
                size_mb=2.47,
            ),
            DatasetFile(
                filename="NCEA_Small_Streams_Network_ARD_Open.zip",
                format=DataFormat.CSV,
                description="Full dataset as CSV tables",
                size_mb=1.27,
            ),
        ],
        metadata={
            "provider": "Environment Agency",
            "programme": "NCEA",
            "temporal_coverage": "2021-present",
            "update_frequency": "annual",
        },
    ),
    "crop_map_england_2024": Dataset(
        id="0903079b-35a2-47de-b805-77a0cc0c57bf",
        name="Crop Map of England (CROME) 2024",
        description=(
            "Polygon dataset of crop types across England with ~32 million hexagonal "
            "cells classifying 15+ crop types, grassland, woodland, and water bodies. "
            "Created using Sentinel-1 radar imagery from Jan-Aug 2024."
        ),
        dataset_type=DatasetType.SPATIAL,
        dataset_page_url="https://environment.data.gov.uk/dataset/0903079b-35a2-47de-b805-77a0cc0c57bf",
        agrimetrics_id="2c6afc6a-ece4-4656-ac30-0ebaeb0459a3",
        files=[
            DatasetFile(
                filename="Crop_Map_of_England_CROME_2024.gpkg.zip",
                format=DataFormat.GEOPACKAGE,
                description="Full dataset as GeoPackage",
                size_mb=5212.0,
            ),
            DatasetFile(
                filename="Crop_Map_of_England_CROME_2024.geojson.zip",
                format=DataFormat.GEOJSON,
                description="Full dataset as GeoJSON",
                size_mb=3338.0,
            ),
            DatasetFile(
                filename="CROME_LUCODE_LOOKUP.XLSX",
                format=DataFormat.CSV,
                description="Land use code lookup table",
                size_mb=0.013,
            ),
        ],
        metadata={
            "provider": "Rural Payments Agency",
            "classification": "Random Forest from Sentinel-1",
            "temporal_coverage": "2024",
            "update_frequency": "annual",
        },
    ),
    "agricultural_land_classification": Dataset(
        id="af1b847b-037b-4772-9c31-7edf584522aa",
        name="Agricultural Land Classification (Provisional)",
        description=(
            "Classification of agricultural land into five grades based on climate, "
            "site, and soil factors. Grade 1 is best quality, Grade 5 is poorest. "
            "Digitised from 1:250,000 published maps."
        ),
        dataset_type=DatasetType.SPATIAL,
        dataset_page_url="https://environment.data.gov.uk/dataset/af1b847b-037b-4772-9c31-7edf584522aa",
        agrimetrics_id="f33896b6-9847-4f03-b5d9-3c55497a003c",
        files=[
            DatasetFile(
                filename="Provisional_Agricultural_Land_Classification_ALC.gpkg.zip",
                format=DataFormat.GEOPACKAGE,
                description="Full dataset as GeoPackage",
                size_mb=15.1,
            ),
            DatasetFile(
                filename="Provisional_Agricultural_Land_Classification_ALC.shp.zip",
                format=DataFormat.SHAPEFILE,
                description="Full dataset as Shapefile",
                size_mb=14.8,
            ),
        ],
        metadata={
            "provider": "Natural England",
            "scale": "1:250,000",
            "grades": "1 (best) to 5 (poorest)",
        },
    ),
}


def get_dataset(name: str) -> Dataset:
    """Get a dataset by its catalog name."""
    if name not in CATALOG:
        available = ", ".join(CATALOG.keys())
        raise KeyError(f"Unknown dataset: {name}. Available: {available}")
    return CATALOG[name]


def list_datasets(dataset_type: DatasetType | None = None) -> list[Dataset]:
    """List all datasets, optionally filtered by type."""
    datasets = list(CATALOG.values())
    if dataset_type:
        datasets = [d for d in datasets if d.dataset_type == dataset_type]
    return datasets
