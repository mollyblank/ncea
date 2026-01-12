#!/usr/bin/env python3
"""Example pipeline: River Surveillance Network data download and visualization.

This script demonstrates the full ETL workflow:
1. Download the River Surveillance Network dataset from Defra
2. Load and explore the data structure
3. Create interactive map visualization
4. Create static plot for quick inspection

Usage:
    python examples/river_surveillance_pipeline.py

Outputs:
    - data/processed/rsn_sites_map.html (interactive map)
    - data/processed/rsn_sites_plot.png (static plot)
"""

from pathlib import Path

import geopandas as gpd
from rich.console import Console

from ncea_etl.acquire import download_dataset
from ncea_etl.catalog import get_dataset
from ncea_etl.config import ensure_directories, settings
from ncea_etl.visualize import create_quick_plot, create_site_map, summarize_dataset

console = Console()


def main() -> None:
    """Run the River Surveillance Network pipeline."""
    console.print("\n[bold]NCEA River Surveillance Network Pipeline[/bold]\n")
    ensure_directories()

    # Step 1: Download the dataset
    console.rule("[bold blue]Step 1: Download Dataset")
    dataset = get_dataset("river_surveillance_network")

    raw_dir = settings.raw_dir / dataset.id
    gpkg_dir = raw_dir / "NCEA_River_Surveillance_Network_ARD_Open.gpkg"
    gpkg_path = gpkg_dir / "NCEA_River_Surveillance_Network_ARD_Open.gpkg"

    if not gpkg_path.exists():
        download_dataset("river_surveillance_network")
    else:
        console.print(f"[dim]Dataset already downloaded[/dim]")

    # Step 2: Load and explore data
    console.rule("[bold blue]Step 2: Load and Explore Data")

    console.print("\n[cyan]Loading GeoPackage layers...[/cyan]")
    sites_gdf = gpd.read_file(gpkg_path, layer="RSN_Sites")
    summarize_dataset(sites_gdf, "RSN Sites")

    # Show site status breakdown
    console.print("\n[cyan]Site Status Distribution:[/cyan]")
    status_counts = sites_gdf["site_status"].value_counts()
    for status, count in status_counts.items():
        console.print(f"  {status}: {count}")

    # Show EA area distribution
    console.print("\n[cyan]EA Area Distribution (top 5):[/cyan]")
    area_counts = sites_gdf["ea_area_name_pf"].value_counts().head(5)
    for area, count in area_counts.items():
        console.print(f"  {area}: {count}")

    # Step 3: Create visualizations
    console.rule("[bold blue]Step 3: Create Visualizations")

    # Interactive map
    map_path = settings.processed_dir / "rsn_sites_map.html"
    create_site_map(
        sites_gdf,
        output_path=map_path,
        title="River Surveillance Network Sites",
        color_by="ea_area_name_pf",
        popup_fields=[
            "network_id",
            "wims_id",
            "site_status",
            "ea_area_name_pf",
            "waterbody_id",
            "current_panel",
        ],
        cluster=True,
    )

    # Static plot
    plot_path = settings.processed_dir / "rsn_sites_plot.png"
    create_quick_plot(
        sites_gdf,
        output_path=plot_path,
        title="River Surveillance Network Sites",
        color_by="ea_area_name_pf",
    )

    # Summary
    console.rule("[bold green]Pipeline Complete")
    console.print("\n[bold]Outputs:[/bold]")
    console.print(f"  Interactive map: [link=file://{map_path.absolute()}]{map_path}[/link]")
    console.print(f"  Static plot: [link=file://{plot_path.absolute()}]{plot_path}[/link]")
    console.print("\nOpen the HTML file in a browser to explore the interactive map.")


if __name__ == "__main__":
    main()
