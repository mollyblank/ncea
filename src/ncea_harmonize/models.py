"""Core data models for harmonized ecosystem observations.

Design Philosophy:
- Core schema is minimal and generalizable to any biodiversity survey
- Dataset-specific fields go in 'properties' dict (like STAC extensions)
- Extensions are declared via 'extensions' list for discoverability

This follows the STAC pattern where:
- Core fields are standardized and required
- Extensions add domain-specific fields without breaking compatibility
"""

from datetime import date, datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


# =============================================================================
# Enums
# =============================================================================


class CoordinatePrecision(str, Enum):
    """Precision level of coordinate data."""

    EXACT = "exact"  # No delocation, precise coordinates
    APPROXIMATE = "approximate"  # Delocated for privacy (5km, 10km, etc.)


class ObservationType(str, Enum):
    """Type of observation method."""

    MEASUREMENT = "measurement"  # Numeric measurement (temperature, count)
    PRESENCE = "presence"  # Presence/absence
    CATEGORY = "category"  # Categorical classification
    SCORE = "score"  # Ordinal score (e.g., VESS 1-5)


class TaxonDetectionMethod(str, Enum):
    """How a taxon was detected."""

    EDNA_ITS = "eDNA:ITS"  # Fungal marker
    EDNA_COI = "eDNA:COI"  # Invertebrate marker
    EDNA_18S = "eDNA:18S"  # Eukaryote marker
    MORPHOLOGICAL = "morphological"  # Visual identification
    ACOUSTIC = "acoustic"  # Sound-based detection


# =============================================================================
# Core Models (Generalizable)
# =============================================================================


class Site(BaseModel):
    """A location where observations are made.

    Core fields are minimal - just enough to locate and identify the site.
    All survey-specific metadata goes in 'properties'.

    Extensions:
    - 'ncea:ees' - England Ecosystem Survey fields
    - 'ncea:nfi' - National Forest Inventory fields
    - 'ncea:rsn' - River Surveillance Network fields
    """

    # Identity
    id: UUID = Field(default_factory=uuid4, description="Unique site identifier")
    source_id: str = Field(description="Original identifier from source dataset")
    source_dataset: str = Field(description="Dataset this site came from")

    # Location (required)
    longitude: float = Field(description="WGS84 longitude")
    latitude: float = Field(description="WGS84 latitude")

    # Location metadata
    coordinate_precision: CoordinatePrecision = CoordinatePrecision.EXACT
    precision_meters: int | None = Field(
        None, description="Uncertainty radius in meters (e.g., 5000 for 5km delocation)"
    )

    # Native coordinates (optional, for datasets using local CRS)
    native_x: float | None = Field(None, description="X coordinate in native CRS")
    native_y: float | None = Field(None, description="Y coordinate in native CRS")
    native_crs: str | None = Field(None, description="Native CRS (e.g., EPSG:27700)")

    # Temporal extent
    first_observed: date | None = None
    last_observed: date | None = None

    # Extension system
    extensions: list[str] = Field(
        default_factory=list,
        description="List of extension identifiers used in properties",
    )
    properties: dict[str, Any] = Field(
        default_factory=dict,
        description="Extension-specific properties",
    )


class Observation(BaseModel):
    """A single observation at a site.

    Core fields capture: what, where, when, how much.
    Method-specific details (e.g., VESS layer depths, search duration)
    go in 'properties'.

    Extensions:
    - 'ncea:vess' - Visual Evaluation of Soil Structure details
    - 'ncea:earthworm' - Earthworm survey methodology
    - 'ncea:water_quality' - Water chemistry methods
    """

    # Identity
    id: UUID = Field(default_factory=uuid4)
    site_id: UUID = Field(description="Reference to Site")
    sample_id: str | None = Field(
        None, description="Groups observations from same sample event"
    )

    # When
    observed_at: datetime

    # What (the core observation)
    variable: str = Field(description="Standardized variable name")
    observation_type: ObservationType

    # Value (one of these based on observation_type)
    value_numeric: float | None = None
    value_text: str | None = None

    # Units and method
    unit: str | None = None
    method: str | None = Field(None, description="Brief method description")

    # Provenance
    source_dataset: str
    source_field: str = Field(description="Original field/column name")

    # Extension system
    extensions: list[str] = Field(default_factory=list)
    properties: dict[str, Any] = Field(default_factory=dict)


class Taxon(BaseModel):
    """A taxonomic entity.

    Minimal core - just the identity and classification.
    Source-specific fields (sequence, OTU ID, etc.) go in properties.
    """

    # Identity
    id: str = Field(description="Unique taxon key within this dataset")
    scientific_name: str

    # Classification (all optional - fill what's available)
    kingdom: str | None = None
    phylum: str | None = None
    class_: str | None = Field(None, alias="class")
    order: str | None = None
    family: str | None = None
    genus: str | None = None
    species: str | None = None

    # Lowest identified rank
    rank: str | None = Field(None, description="Lowest rank with identification")

    # External references
    gbif_key: int | None = None
    ncbi_taxon_id: int | None = None

    # Conservation
    iucn_status: str | None = None
    is_invasive: bool = False

    # Extension system
    extensions: list[str] = Field(default_factory=list)
    properties: dict[str, Any] = Field(default_factory=dict)


class TaxonOccurrence(BaseModel):
    """A detection of a taxon at a site.

    Core captures: what taxon, where, when, detection method, abundance.
    Method-specific details go in properties.
    """

    # Identity
    id: UUID = Field(default_factory=uuid4)
    site_id: UUID
    taxon_id: str = Field(description="Reference to Taxon")
    sample_id: str

    # When
    observed_at: datetime

    # Detection
    detection_method: TaxonDetectionMethod
    abundance: int = Field(description="Count or read count")
    abundance_unit: str = Field(
        default="count", description="'count', 'reads', 'relative_abundance'"
    )

    # Provenance
    source_dataset: str

    # Extension system
    extensions: list[str] = Field(default_factory=list)
    properties: dict[str, Any] = Field(default_factory=dict)


# =============================================================================
# Extension Definitions
# =============================================================================
# These document the extension schemas. They're not enforced at runtime
# but serve as contracts for what properties are expected.


class EESExtension:
    """Extension for England Ecosystem Survey properties.

    Site properties (ncea:ees):
        - grid_square_10km: OS grid reference (e.g., 'NT91')
        - plot_number: Survey plot number
        - sampling_point: Point within plot (11, 28, 46, 59)

    Observation properties (ncea:vess):
        - layer_depths: list of layer depths [cm]
        - layer_scores: list of VESS scores per layer
        - total_depth: total assessment depth
        - tillage_pan: presence of compaction layer

    Observation properties (ncea:earthworm):
        - search_duration_min: duration of timed search
        - vertical_channels: presence indicator
        - casts: presence indicator
        - middens: count
    """

    SITE_PREFIX = "ncea:ees"
    VESS_PREFIX = "ncea:vess"
    EARTHWORM_PREFIX = "ncea:earthworm"


class NFIExtension:
    """Extension for National Forest Inventory eDNA properties.

    Site properties (ncea:nfi):
        - delocation_uuid: UUID for delocated position
        - nfi_region: e.g., 'North West England'
        - area_ha: plot area

    Taxon properties (ncea:edna):
        - sequence_id: NMSeqID
        - sequence: DNA sequence
        - n_samples: number of samples with detection

    TaxonOccurrence properties (ncea:edna):
        - quadrat: Q1-Q4
        - surveyor_station: field station name
    """

    SITE_PREFIX = "ncea:nfi"
    EDNA_PREFIX = "ncea:edna"


# =============================================================================
# Parquet Schema Helpers
# =============================================================================


def site_to_record(site: Site) -> dict[str, Any]:
    """Convert Site to flat dict for Parquet storage."""
    record = {
        "id": str(site.id),
        "source_id": site.source_id,
        "source_dataset": site.source_dataset,
        "longitude": site.longitude,
        "latitude": site.latitude,
        "coordinate_precision": site.coordinate_precision.value,
        "precision_meters": site.precision_meters,
        "native_x": site.native_x,
        "native_y": site.native_y,
        "native_crs": site.native_crs,
        "first_observed": site.first_observed.isoformat() if site.first_observed else None,
        "last_observed": site.last_observed.isoformat() if site.last_observed else None,
        "extensions": site.extensions,
    }
    # Flatten properties with prefix
    for key, value in site.properties.items():
        record[f"prop_{key}"] = value
    return record


def observation_to_record(obs: Observation) -> dict[str, Any]:
    """Convert Observation to flat dict for Parquet storage."""
    record = {
        "id": str(obs.id),
        "site_id": str(obs.site_id),
        "sample_id": obs.sample_id,
        "observed_at": obs.observed_at.isoformat(),
        "variable": obs.variable,
        "observation_type": obs.observation_type.value,
        "value_numeric": obs.value_numeric,
        "value_text": obs.value_text,
        "unit": obs.unit,
        "method": obs.method,
        "source_dataset": obs.source_dataset,
        "source_field": obs.source_field,
        "extensions": obs.extensions,
    }
    for key, value in obs.properties.items():
        record[f"prop_{key}"] = value
    return record


def taxon_to_record(taxon: Taxon) -> dict[str, Any]:
    """Convert Taxon to flat dict for Parquet storage."""
    record = {
        "id": taxon.id,
        "scientific_name": taxon.scientific_name,
        "kingdom": taxon.kingdom,
        "phylum": taxon.phylum,
        "class": taxon.class_,
        "order": taxon.order,
        "family": taxon.family,
        "genus": taxon.genus,
        "species": taxon.species,
        "rank": taxon.rank,
        "gbif_key": taxon.gbif_key,
        "ncbi_taxon_id": taxon.ncbi_taxon_id,
        "iucn_status": taxon.iucn_status,
        "is_invasive": taxon.is_invasive,
        "extensions": taxon.extensions,
    }
    for key, value in taxon.properties.items():
        record[f"prop_{key}"] = value
    return record


def occurrence_to_record(occ: TaxonOccurrence) -> dict[str, Any]:
    """Convert TaxonOccurrence to flat dict for Parquet storage."""
    record = {
        "id": str(occ.id),
        "site_id": str(occ.site_id),
        "taxon_id": occ.taxon_id,
        "sample_id": occ.sample_id,
        "observed_at": occ.observed_at.isoformat(),
        "detection_method": occ.detection_method.value,
        "abundance": occ.abundance,
        "abundance_unit": occ.abundance_unit,
        "source_dataset": occ.source_dataset,
        "extensions": occ.extensions,
    }
    for key, value in occ.properties.items():
        record[f"prop_{key}"] = value
    return record
