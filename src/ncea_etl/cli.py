"""Command-line interface for NCEA ETL pipeline."""

from pathlib import Path
from typing import Annotated, Optional

import typer
from rich.console import Console
from rich.table import Table

from ncea_etl.catalog import CATALOG, DatasetType, list_datasets

app = typer.Typer(
    name="ncea",
    help="ETL pipeline for UK Natural Capital and Ecosystem Assessment data.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def catalog(
    dataset_type: Annotated[
        Optional[str],
        typer.Option("--type", "-t", help="Filter by type: field_observation, molecular, spatial"),
    ] = None,
) -> None:
    """List available datasets in the catalog."""
    filter_type = None
    if dataset_type:
        try:
            filter_type = DatasetType(dataset_type)
        except ValueError:
            console.print(f"[red]Unknown type: {dataset_type}[/red]")
            console.print("Valid types: field_observation, molecular, spatial")
            raise typer.Exit(1)

    datasets = list_datasets(filter_type)

    table = Table(title="NCEA Dataset Catalog")
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Description")
    table.add_column("Files", justify="right")

    for ds in datasets:
        table.add_row(
            ds.name,
            ds.dataset_type.value,
            ds.description[:60] + "..." if len(ds.description) > 60 else ds.description,
            str(len(ds.files)),
        )

    console.print(table)


@app.command()
def info(
    name: Annotated[str, typer.Argument(help="Dataset name from catalog")],
) -> None:
    """Show detailed information about a dataset."""
    if name not in CATALOG:
        console.print(f"[red]Unknown dataset: {name}[/red]")
        console.print(f"Available: {', '.join(CATALOG.keys())}")
        raise typer.Exit(1)

    ds = CATALOG[name]

    console.print(f"\n[bold cyan]{ds.name}[/bold cyan]")
    console.print(f"[dim]ID: {ds.id}[/dim]\n")
    console.print(ds.description)
    console.print(f"\n[bold]Type:[/bold] {ds.dataset_type.value}")
    console.print(f"[bold]License:[/bold] {ds.license}")
    console.print(f"[bold]CRS:[/bold] {ds.spatial_reference}")
    console.print(f"[bold]URL:[/bold] {ds.defra_dataset_url}")

    if ds.metadata:
        console.print("\n[bold]Metadata:[/bold]")
        for key, value in ds.metadata.items():
            console.print(f"  {key}: {value}")

    if ds.files:
        console.print("\n[bold]Files:[/bold]")
        for f in ds.files:
            size = f"{f.size_mb:.1f} MB" if f.size_mb else "unknown size"
            console.print(f"  - {f.filename} ({f.format.value}, {size})")
            if f.description:
                console.print(f"    [dim]{f.description}[/dim]")


@app.command()
def download(
    name: Annotated[str, typer.Argument(help="Dataset name from catalog")],
    output: Annotated[
        Optional[Path],
        typer.Option("--output", "-o", help="Output directory"),
    ] = None,
    no_extract: Annotated[
        bool,
        typer.Option("--no-extract", help="Don't extract zip files"),
    ] = False,
) -> None:
    """Download a dataset from the catalog."""
    from ncea_etl.acquire import download_dataset

    try:
        paths = download_dataset(name, output_dir=output, extract=not no_extract)
        if paths:
            console.print(f"\n[green]Downloaded {len(paths)} file(s)[/green]")
    except KeyError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)


@app.command()
def process(
    name: Annotated[str, typer.Argument(help="Dataset name from catalog")],
    output: Annotated[
        Optional[Path],
        typer.Option("--output", "-o", help="Output file path"),
    ] = None,
    sample: Annotated[
        Optional[int],
        typer.Option("--sample", "-s", help="Sample N features for preview"),
    ] = None,
) -> None:
    """Process a downloaded dataset and export for visualization."""
    from ncea_etl.config import settings
    from ncea_etl.export import prepare_for_felt, sample_for_preview
    from ncea_etl.load import find_data_files, load_csv, load_geopackage

    if name not in CATALOG:
        console.print(f"[red]Unknown dataset: {name}[/red]")
        raise typer.Exit(1)

    ds = CATALOG[name]
    data_dir = settings.raw_dir / ds.id

    if not data_dir.exists():
        console.print(f"[yellow]No data found. Run 'ncea download {name}' first.[/yellow]")
        raise typer.Exit(1)

    # Find and load data files
    gpkg_files = find_data_files(data_dir, [".gpkg"])
    csv_files = find_data_files(data_dir, [".csv"])

    if gpkg_files:
        gdf = load_geopackage(gpkg_files[0])
        if sample:
            gdf = sample_for_preview(gdf, n=sample)

        output_path = output or settings.processed_dir / f"{name}.geojson"
        prepare_for_felt(gdf, output_path)

    elif csv_files:
        console.print(f"[blue]Found {len(csv_files)} CSV files[/blue]")
        for csv_file in csv_files[:5]:
            console.print(f"  - {csv_file.name}")
        console.print("\n[yellow]Use Python API for CSV processing with coordinates[/yellow]")

    else:
        console.print("[yellow]No supported data files found[/yellow]")


if __name__ == "__main__":
    app()
