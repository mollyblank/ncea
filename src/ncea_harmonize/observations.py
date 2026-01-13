"""Observation transformer - converts source data to harmonized observations."""

from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4

import pandas as pd
from rich.console import Console

from ncea_harmonize.models import DatasetSource, Observation
from ncea_harmonize.variables import VARIABLES, find_variable_for_column

console = Console()


def transform_ees_observations(
    csv_path: Path,
    site_lookup: dict[str, UUID],
) -> list[Observation]:
    """Transform England Ecosystem Survey soil data to observations.

    Args:
        csv_path: Path to EES Soil CSV file.
        site_lookup: Mapping from original_id (delocated_monad) to site_id.

    Returns:
        List of Observation objects.
    """
    console.print(f"[blue]Transforming EES observations from:[/blue] {csv_path}")

    df = pd.read_csv(csv_path)
    observations: list[Observation] = []

    # Columns to transform (mapped to harmonized variables)
    columns_to_transform = [
        ("earthworm_num_5min", "earthworm_count", "count"),
        ("vertical_channels", "earthworm_vertical_channels", "presence"),
        ("casts", "earthworm_casts", "presence"),
        ("middens", "earthworm_middens", "presence"),
        ("vess_block_score", "soil_structure_vess", "score"),
        ("vess_score_1", "soil_structure_vess_layer1", "score"),
        ("tillage_pan", "tillage_pan_present", "boolean"),
        ("soil_temperature", "soil_temperature", "celsius"),
        ("litter_thickness", "litter_thickness", "cm"),
        ("peat_present", "peat_present", "boolean"),
        ("peat_depth", "peat_depth", "cm"),
    ]

    for _, row in df.iterrows():
        monad = row["delocated_monad"]
        site_id = site_lookup.get(monad)

        if site_id is None:
            console.print(f"[yellow]Warning: No site found for monad {monad}[/yellow]")
            continue

        # Parse survey date
        survey_date = row.get("survey_date")
        if pd.isna(survey_date):
            observed_at = datetime.now()  # Fallback
        else:
            try:
                observed_at = pd.to_datetime(survey_date)
            except (ValueError, TypeError):
                observed_at = datetime.now()

        # Sample identifier (combine monad and sample point)
        sample_id = f"{monad}_{row.get('sample_point_id', 'unknown')}"

        for original_col, harmonized_name, unit in columns_to_transform:
            if original_col not in df.columns:
                continue

            value = row.get(original_col)
            if pd.isna(value):
                continue

            # Handle different value types
            value_numeric = None
            value_text = None

            if isinstance(value, (int, float)):
                value_numeric = float(value)
            elif isinstance(value, str):
                # Try to parse as number, otherwise keep as text
                try:
                    value_numeric = float(value)
                except ValueError:
                    value_text = value

            # Get method from variable definition
            var_def = VARIABLES.get(harmonized_name)
            method = var_def.method if var_def else None

            obs = Observation(
                observation_id=uuid4(),
                site_id=site_id,
                sample_id=sample_id,
                observed_at=observed_at,
                variable=harmonized_name,
                value_numeric=value_numeric,
                value_text=value_text,
                unit=unit,
                method=method,
                source_dataset=DatasetSource.EES,
                source_column=original_col,
            )
            observations.append(obs)

    console.print(f"[green]Created {len(observations)} EES observations[/green]")
    return observations


def observations_to_dataframe(observations: list[Observation]) -> pd.DataFrame:
    """Convert observations to DataFrame.

    Args:
        observations: List of Observation objects.

    Returns:
        DataFrame with observations.
    """
    records = [obs.model_dump() for obs in observations]
    df = pd.DataFrame(records)

    # Convert enums to strings
    df["source_dataset"] = df["source_dataset"].apply(lambda x: x.value)

    return df


def save_observations(df: pd.DataFrame, output_path: Path) -> None:
    """Save observations to Parquet file.

    Args:
        df: Observations DataFrame.
        output_path: Output path for Parquet file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    console.print(f"[green]Saved observations to:[/green] {output_path}")
