#!/usr/bin/env python3
"""Run the full harmonization pipeline on available data.

This script:
1. Extracts sites from EES Soil and NFI eDNA datasets
2. Transforms EES observations to harmonized format
3. Transforms NFI eDNA to taxa and occurrences
4. Saves all outputs to data/lakehouse/

Usage:
    python examples/harmonize_pipeline.py
"""

from pathlib import Path

from rich.console import Console
from rich.table import Table

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ncea_harmonize.sites import (
    build_site_registry,
    save_sites,
    load_site_lookup,
)
from ncea_harmonize.observations import (
    transform_ees_observations,
    observations_to_dataframe,
    save_observations,
)
from ncea_harmonize.taxa import (
    transform_nfi_edna,
    taxa_to_dataframe,
    occurrences_to_dataframe,
    save_taxa,
    save_occurrences,
)

console = Console()


def main() -> None:
    """Run the harmonization pipeline."""
    console.print("\n[bold cyan]NCEA Data Harmonization Pipeline[/bold cyan]")
    console.print("[bold cyan]================================[/bold cyan]\n")

    # Define paths
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / "data"
    lakehouse_dir = data_dir / "lakehouse"

    # Input paths
    ees_path = data_dir / "zipped" / "ESS Soil SA" / "Year 1 EES Soil SA Field Survey Dataset.csv"
    nfi_dir = data_dir / "zipped" / "temp_soil_bio"
    nfi_sample_info = nfi_dir / "eDNA Soil Biodiversity Soil Sample Information 2023-24.ods"
    nfi_its = nfi_dir / "eDNA Soil Biodiversity Soil ITS Dataset 2023-24.ods"
    nfi_coi = nfi_dir / "eDNA Soil Biodiversity Soil COI Dataset 2023-24.ods"
    nfi_18s = nfi_dir / "eDNA Soil Biodiversity Soil 18S Dataset 2023-24.ods"

    # Output paths
    sites_path = lakehouse_dir / "sites.parquet"
    observations_path = lakehouse_dir / "observations.parquet"
    taxa_path = lakehouse_dir / "taxa.parquet"
    occurrences_path = lakehouse_dir / "occurrences.parquet"

    # =========================================================================
    # Step 1: Build Site Registry
    # =========================================================================
    console.rule("[bold blue]Step 1: Build Site Registry")

    sites_df = build_site_registry(
        ees_path=ees_path if ees_path.exists() else None,
        nfi_path=nfi_sample_info if nfi_sample_info.exists() else None,
    )

    if sites_df.empty:
        console.print("[red]No sites extracted - check data paths[/red]")
        return

    save_sites(sites_df, sites_path)

    # =========================================================================
    # Step 2: Transform EES Observations
    # =========================================================================
    console.rule("[bold blue]Step 2: Transform EES Observations")

    if ees_path.exists():
        # Load site lookup
        site_lookup = load_site_lookup(sites_path)

        observations, obs_summary = transform_ees_observations(ees_path, site_lookup)
        obs_df = observations_to_dataframe(observations)
        save_observations(obs_df, observations_path)

        # Show summary
        if not obs_summary.empty:
            console.print("\n[cyan]Observation Summary:[/cyan]")
            table = Table(show_header=True)
            table.add_column("Variable")
            table.add_column("Count", justify="right")
            table.add_column("Type")
            table.add_column("Min", justify="right")
            table.add_column("Max", justify="right")
            table.add_column("Mean", justify="right")

            for _, row in obs_summary.iterrows():
                table.add_row(
                    row["variable"],
                    str(row["count"]),
                    row["type"],
                    f"{row['min']:.1f}" if row["min"] is not None else "-",
                    f"{row['max']:.1f}" if row["max"] is not None else "-",
                    f"{row['mean']:.1f}" if row["mean"] is not None else "-",
                )
            console.print(table)
    else:
        console.print("[yellow]EES Soil data not found - skipping observations[/yellow]")

    # =========================================================================
    # Step 3: Transform NFI eDNA
    # =========================================================================
    console.rule("[bold blue]Step 3: Transform NFI eDNA")

    if nfi_sample_info.exists():
        # Reload site lookup (in case it changed)
        site_lookup = load_site_lookup(sites_path)

        taxa, occurrences = transform_nfi_edna(
            sample_info_path=nfi_sample_info,
            its_path=nfi_its if nfi_its.exists() else None,
            coi_path=nfi_coi if nfi_coi.exists() else None,
            s18_path=nfi_18s if nfi_18s.exists() else None,
            site_lookup=site_lookup,
        )

        if taxa:
            taxa_df = taxa_to_dataframe(taxa)
            save_taxa(taxa_df, taxa_path)

            # Show taxonomy summary
            console.print("\n[cyan]Taxa by Kingdom:[/cyan]")
            kingdom_counts = taxa_df["kingdom"].value_counts()
            for kingdom, count in kingdom_counts.items():
                console.print(f"  {kingdom}: {count}")

        if occurrences:
            occ_df = occurrences_to_dataframe(occurrences)
            save_occurrences(occ_df, occurrences_path)
    else:
        console.print("[yellow]NFI eDNA data not found - skipping taxa[/yellow]")

    # =========================================================================
    # Summary
    # =========================================================================
    console.rule("[bold green]Pipeline Complete")

    console.print("\n[bold]Output Files:[/bold]")
    for path in [sites_path, observations_path, taxa_path, occurrences_path]:
        if path.exists():
            size_mb = path.stat().st_size / 1024 / 1024
            console.print(f"  [green]OK[/green] {path.name}: {size_mb:.2f} MB")
        else:
            console.print(f"  [red]--[/red] {path.name}: not created")

    console.print("\n[dim]Query the lakehouse with DuckDB:[/dim]")
    console.print("[dim]  import duckdb[/dim]")
    console.print(f"[dim]  conn = duckdb.connect()[/dim]")
    console.print(f"[dim]  conn.sql(\"SELECT * FROM '{sites_path}' LIMIT 5\")[/dim]")


if __name__ == "__main__":
    main()
