"""Variable vocabulary for harmonizing observation names across datasets.

This module defines the controlled vocabulary for observation variables,
mapping source column names to harmonized names with units and methods.
"""

from dataclasses import dataclass, field


@dataclass
class VariableMapping:
    """Mapping from source column to harmonized variable."""

    dataset: str
    original_column: str


@dataclass
class Variable:
    """A variable in the controlled vocabulary."""

    name: str
    description: str
    unit: str
    method: str | None = None
    value_range: tuple[float | None, float | None] | None = None
    interpretation: dict[int | str, str] | None = None
    sources: list[VariableMapping] = field(default_factory=list)


# Controlled vocabulary of harmonized variables
VARIABLES: dict[str, Variable] = {
    # Soil biological indicators
    "earthworm_count": Variable(
        name="earthworm_count",
        description="Earthworm count from timed search",
        unit="count",
        method="5-minute hand search within 20x20cm pit",
        sources=[
            VariableMapping(dataset="ees", original_column="earthworm_num_5min"),
        ],
    ),
    "earthworm_vertical_channels": Variable(
        name="earthworm_vertical_channels",
        description="Presence of vertical earthworm channels in soil profile",
        unit="presence",
        sources=[
            VariableMapping(dataset="ees", original_column="vertical_channels"),
        ],
    ),
    "earthworm_casts": Variable(
        name="earthworm_casts",
        description="Presence of earthworm casts on soil surface",
        unit="presence",
        sources=[
            VariableMapping(dataset="ees", original_column="casts"),
        ],
    ),
    "earthworm_middens": Variable(
        name="earthworm_middens",
        description="Presence of earthworm middens",
        unit="presence",
        sources=[
            VariableMapping(dataset="ees", original_column="middens"),
        ],
    ),
    # Soil structure (VESS)
    "soil_structure_vess": Variable(
        name="soil_structure_vess",
        description="Visual Evaluation of Soil Structure overall score",
        unit="score",
        value_range=(1, 5),
        interpretation={
            1: "Friable, excellent structure",
            2: "Intact, good structure",
            3: "Firm, moderate structure",
            4: "Compact, poor structure",
            5: "Very compact, degraded structure",
        },
        sources=[
            VariableMapping(dataset="ees", original_column="vess_block_score"),
        ],
    ),
    "soil_structure_vess_layer1": Variable(
        name="soil_structure_vess_layer1",
        description="VESS score for soil layer 1 (topsoil)",
        unit="score",
        value_range=(1, 5),
        sources=[
            VariableMapping(dataset="ees", original_column="vess_score_1"),
        ],
    ),
    "tillage_pan_present": Variable(
        name="tillage_pan_present",
        description="Presence of tillage/compaction pan in soil profile",
        unit="boolean",
        sources=[
            VariableMapping(dataset="ees", original_column="tillage_pan"),
        ],
    ),
    # Soil physical properties
    "soil_temperature": Variable(
        name="soil_temperature",
        description="Soil temperature at sampling depth",
        unit="celsius",
        sources=[
            VariableMapping(dataset="ees", original_column="soil_temperature"),
        ],
    ),
    "litter_thickness": Variable(
        name="litter_thickness",
        description="Thickness of organic litter layer",
        unit="cm",
        sources=[
            VariableMapping(dataset="ees", original_column="litter_thickness"),
        ],
    ),
    "peat_present": Variable(
        name="peat_present",
        description="Presence of peat in soil profile",
        unit="boolean",
        sources=[
            VariableMapping(dataset="ees", original_column="peat_present"),
        ],
    ),
    "peat_depth": Variable(
        name="peat_depth",
        description="Depth of peat layer if present",
        unit="cm",
        sources=[
            VariableMapping(dataset="ees", original_column="peat_depth"),
        ],
    ),
    # Add more variables as needed...
}


def get_variable(name: str) -> Variable | None:
    """Get a variable definition by name."""
    return VARIABLES.get(name)


def find_variable_for_column(dataset: str, column: str) -> str | None:
    """Find the harmonized variable name for a source column.

    Args:
        dataset: Source dataset identifier (e.g., 'ees', 'rsn').
        column: Original column name.

    Returns:
        Harmonized variable name, or None if not mapped.
    """
    for var_name, var in VARIABLES.items():
        for source in var.sources:
            if source.dataset == dataset and source.original_column == column:
                return var_name
    return None


def list_variables_for_dataset(dataset: str) -> list[str]:
    """List all harmonized variables available for a dataset.

    Args:
        dataset: Source dataset identifier.

    Returns:
        List of harmonized variable names.
    """
    variables = []
    for var_name, var in VARIABLES.items():
        for source in var.sources:
            if source.dataset == dataset:
                variables.append(var_name)
                break
    return variables
