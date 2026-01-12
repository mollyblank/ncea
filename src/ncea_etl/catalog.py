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
        files=[],
        metadata={
            "provider": "Forest Research",
            "programme": "NCEA",
            "source": "LIDAR + Sentinel-2",
            "download_portal": "https://www.forestresearch.gov.uk/tools-and-resources/fthr/trees-outside-woodland-map/",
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
