"""Observation transformer - converts source data to harmonized observations.

This module transforms raw survey data into the standardized Observation format.
Method-specific details are stored in properties with extension prefixes.
"""

from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4

import pandas as pd
from rich.console import Console

from ncea_harmonize.models import (
    Observation,
    ObservationType,
    observation_to_record,
)

console = Console()


# =============================================================================
# Variable Definitions
# =============================================================================
# These define how source columns map to standardized variables.
# Each entry specifies: variable name, observation type, unit, and method.


EES_VARIABLES = {
    # Core measurements
    "earthworm_num_5min": {
        "variable": "earthworm_count",
        "type": ObservationType.MEASUREMENT,
        "unit": "count",
        "method": "5-minute timed search",
    },
    "soil_temperature": {
        "variable": "soil_temperature",
        "type": ObservationType.MEASUREMENT,
        "unit": "celsius",
        "method": "probe measurement",
    },
    "litter_thickness": {
        "variable": "litter_thickness",
        "type": ObservationType.MEASUREMENT,
        "unit": "cm",
        "method": "ruler measurement",
    },
    "vess_block_score": {
        "variable": "soil_structure_score",
        "type": ObservationType.SCORE,
        "unit": "VESS 1-5",
        "method": "Visual Evaluation of Soil Structure",
    },
    "peat_depth": {
        "variable": "peat_depth",
        "type": ObservationType.MEASUREMENT,
        "unit": "cm",
        "method": "probe measurement",
    },
    # Presence/absence indicators
    "vertical_channels": {
        "variable": "earthworm_channels_present",
        "type": ObservationType.PRESENCE,
        "unit": None,
        "method": "visual observation",
    },
    "casts": {
        "variable": "earthworm_casts_present",
        "type": ObservationType.PRESENCE,
        "unit": None,
        "method": "visual observation",
    },
    "peat_present": {
        "variable": "peat_present",
        "type": ObservationType.PRESENCE,
        "unit": None,
        "method": "soil assessment",
    },
    "tillage_pan": {
        "variable": "tillage_pan_present",
        "type": ObservationType.PRESENCE,
        "unit": None,
        "method": "VESS assessment",
    },
}


# =============================================================================
# EES Soil Transformer
# =============================================================================


def transform_ees_observations(
    csv_path: Path,
    site_lookup: dict[str, str],
) -> tuple[list[Observation], pd.DataFrame]:
    """Transform EES Soil data to harmonized observations.

    This creates one Observation per variable per sample point.
    VESS layer details are stored in extension properties.

    Args:
        csv_path: Path to EES Soil CSV file.
        site_lookup: Mapping from source_id (delocated_monad) to site UUID.

    Returns:
        Tuple of (observations list, summary DataFrame).
    """
    console.print(f"[blue]Transforming EES observations from:[/blue] {csv_path.name}")

    df = pd.read_csv(csv_path)
    console.print(f"  Read {len(df)} sample records")

    observations: list[Observation] = []
    skipped_no_site = 0

    for _, row in df.iterrows():
        # Get site ID
        monad = row["delocated_monad"]
        site_id_str = site_lookup.get(monad)
        if site_id_str is None:
            skipped_no_site += 1
            continue

        site_id = UUID(site_id_str)

        # Parse observation date
        try:
            observed_at = pd.to_datetime(row["date"], dayfirst=True)
        except (ValueError, TypeError):
            observed_at = datetime.now()

        # Create sample ID from monad + sampling point
        sample_id = f"{monad}_pt{row['sampling_point']}"

        # Process each mapped variable
        for source_col, var_def in EES_VARIABLES.items():
            if source_col not in df.columns:
                continue

            value = row.get(source_col)
            if pd.isna(value):
                continue

            # Handle different value types
            value_numeric = None
            value_text = None

            if var_def["type"] == ObservationType.PRESENCE:
                # Convert yes/no to boolean-like text
                if isinstance(value, str):
                    value_text = value.lower()
                else:
                    value_text = "yes" if value else "no"
            elif var_def["type"] in (ObservationType.MEASUREMENT, ObservationType.SCORE):
                try:
                    value_numeric = float(value)
                except (ValueError, TypeError):
                    value_text = str(value)
            else:
                value_text = str(value)

            # Build extension properties
            properties = {}
            extensions = []

            # Add earthworm extension for earthworm observations
            if source_col in ["earthworm_num_5min", "vertical_channels", "casts"]:
                extensions.append("ncea:earthworm")
                # Add related context
                if source_col == "earthworm_num_5min":
                    properties["earthworm:search_duration_min"] = 5
                    if pd.notna(row.get("vertical_channels")):
                        properties["earthworm:vertical_channels"] = row["vertical_channels"]
                    if pd.notna(row.get("casts")):
                        properties["earthworm:casts"] = row["casts"]
                    if pd.notna(row.get("middens")):
                        properties["earthworm:middens"] = int(row["middens"])

            # Add VESS extension for soil structure observations
            if source_col == "vess_block_score":
                extensions.append("ncea:vess")
                # Capture layer details
                layer_depths = []
                layer_scores = []
                for i in range(1, 6):
                    depth = row.get(f"layer_depth_{i}")
                    score = row.get(f"vess_score_{i}")
                    if pd.notna(depth) and pd.notna(score):
                        layer_depths.append(float(depth))
                        layer_scores.append(float(score))

                if layer_depths:
                    properties["vess:layer_depths_cm"] = layer_depths
                    properties["vess:layer_scores"] = layer_scores
                if pd.notna(row.get("vess_total_depth")):
                    properties["vess:total_depth_cm"] = float(row["vess_total_depth"])
                if pd.notna(row.get("tillage_pan")):
                    properties["vess:tillage_pan"] = row["tillage_pan"]

            obs = Observation(
                id=uuid4(),
                site_id=site_id,
                sample_id=sample_id,
                observed_at=observed_at,
                variable=var_def["variable"],
                observation_type=var_def["type"],
                value_numeric=value_numeric,
                value_text=value_text,
                unit=var_def["unit"],
                method=var_def["method"],
                source_dataset="ees_soil",
                source_field=source_col,
                extensions=extensions,
                properties=properties,
            )
            observations.append(obs)

    console.print(f"[green]  Created {len(observations)} observations[/green]")
    if skipped_no_site > 0:
        console.print(f"[yellow]  Skipped {skipped_no_site} records (no matching site)[/yellow]")

    # Create summary
    summary = _summarize_observations(observations)

    return observations, summary


def _summarize_observations(observations: list[Observation]) -> pd.DataFrame:
    """Create summary of observations by variable."""
    if not observations:
        return pd.DataFrame()

    records = []
    obs_by_var = {}
    for obs in observations:
        if obs.variable not in obs_by_var:
            obs_by_var[obs.variable] = []
        obs_by_var[obs.variable].append(obs)

    for variable, obs_list in obs_by_var.items():
        numeric_values = [o.value_numeric for o in obs_list if o.value_numeric is not None]
        records.append({
            "variable": variable,
            "count": len(obs_list),
            "type": obs_list[0].observation_type.value,
            "unit": obs_list[0].unit,
            "numeric_count": len(numeric_values),
            "min": min(numeric_values) if numeric_values else None,
            "max": max(numeric_values) if numeric_values else None,
            "mean": sum(numeric_values) / len(numeric_values) if numeric_values else None,
        })

    return pd.DataFrame(records)


# =============================================================================
# DataFrame Conversion
# =============================================================================


def observations_to_dataframe(observations: list[Observation]) -> pd.DataFrame:
    """Convert observations to DataFrame for Parquet storage."""
    records = [observation_to_record(obs) for obs in observations]
    return pd.DataFrame(records)


def save_observations(df: pd.DataFrame, output_path: Path) -> None:
    """Save observations to Parquet file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    console.print(f"[green]Saved observations to:[/green] {output_path}")
