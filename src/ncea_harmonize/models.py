"""Pydantic models for harmonized data tables.

These models define the schema for the unified lakehouse tables:
- Site: Monitoring location registry
- Observation: Point measurements in long format
- TaxonOccurrence: Biodiversity records
- Taxon: Taxonomic reference
- SpatialContext: Landscape context per site
"""

from datetime import date, datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class DelocationType(str, Enum):
    """Methods used to protect sensitive site locations."""

    NONE = "none"
    RANDOM_OFFSET = "random_offset"
    CENTROID = "centroid"


class DatasetSource(str, Enum):
    """Source datasets for harmonized data."""

    RSN = "rsn"  # River Surveillance Network
    SSN = "ssn"  # Small Streams Network
    EES = "ees"  # England Ecosystem Survey
    NFI = "nfi"  # National Forest Inventory eDNA
    ICP = "icp"  # ICP Expansion Plots


class Marker(str, Enum):
    """Molecular markers for eDNA data."""

    ITS = "ITS"  # Fungi
    COI = "COI"  # Invertebrates
    S18 = "18S"  # Eukaryotes
    MORPHOLOGICAL = "morphological"


class Site(BaseModel):
    """A monitoring site in the unified registry.

    Sites are the primary join key across all datasets. Each unique
    observation location gets a site_id, with the original identifier
    preserved for traceability.
    """

    site_id: UUID = Field(default_factory=uuid4)
    dataset_source: DatasetSource
    original_id: str = Field(description="Original identifier from source dataset")

    # Geometry (stored separately in GeoParquet, referenced here)
    easting: float = Field(description="British National Grid easting")
    northing: float = Field(description="British National Grid northing")
    latitude: float | None = Field(None, description="WGS84 latitude")
    longitude: float | None = Field(None, description="WGS84 longitude")

    # Delocation metadata
    delocation_method: DelocationType = DelocationType.NONE
    delocation_resolution_m: int = Field(
        0, description="Spatial uncertainty in meters (0, 5000, or 10000)"
    )

    # Temporal extent
    first_observed: date | None = None
    last_observed: date | None = None

    # Optional metadata
    site_name: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Observation(BaseModel):
    """A single measurement at a site.

    All point observations are normalized to this long format,
    with harmonized variable names from the controlled vocabulary.
    """

    observation_id: UUID = Field(default_factory=uuid4)
    site_id: UUID
    sample_id: str | None = Field(None, description="Groups related measurements")

    observed_at: datetime
    variable: str = Field(description="Harmonized variable name")

    # Value (one of these will be populated)
    value_numeric: float | None = None
    value_text: str | None = None

    unit: str
    method: str | None = None

    # Provenance
    source_dataset: DatasetSource
    source_column: str = Field(description="Original column name")


class Taxon(BaseModel):
    """A taxon in the reference table.

    Taxonomic information from eDNA and morphological surveys,
    with optional links to GBIF for authoritative matching.
    """

    taxon_key: str = Field(description="Internal unique key")
    scientific_name: str

    # Taxonomic hierarchy
    kingdom: str | None = None
    phylum: str | None = None
    taxon_class: str | None = Field(None, alias="class")
    order: str | None = None
    family: str | None = None
    genus: str | None = None
    species: str | None = None

    # External references
    gbif_taxon_key: int | None = None
    iucn_status: str | None = None
    is_invasive: bool = False


class TaxonOccurrence(BaseModel):
    """A biodiversity record at a site.

    Records from eDNA sequencing or morphological identification,
    with abundance (read counts for eDNA, counts for morphological).
    """

    occurrence_id: UUID = Field(default_factory=uuid4)
    site_id: UUID
    sample_id: str

    observed_at: datetime
    taxon_key: str
    scientific_name: str = Field(description="Denormalized for convenience")

    marker: Marker
    abundance: int = Field(description="Read count (eDNA) or individual count")

    # Provenance
    source_dataset: DatasetSource


class SpatialContext(BaseModel):
    """Landscape context extracted for a site.

    Pre-computed values from spatial layers, enabling joins
    between point observations and landscape characteristics.
    """

    site_id: UUID

    # Living England habitat map
    living_england_habitat: str | None = None
    living_england_confidence: float | None = None

    # Crop Map of England
    crome_2024_crop: str | None = None
    crome_2024_lucode: str | None = None

    # Agricultural Land Classification
    alc_grade: int | None = Field(None, ge=1, le=5)

    # Peat Map
    peat_depth_m: float | None = None
    peat_probability: float | None = None

    # Trees Outside Woodland
    tow_canopy_cover_pct: float | None = None
    tow_nearest_tree_m: float | None = None

    # Extraction metadata
    extracted_at: datetime | None = None
    buffer_radius_m: int = Field(
        100, description="Buffer used for area-based extractions"
    )
