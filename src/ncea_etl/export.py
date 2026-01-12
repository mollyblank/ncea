"""Export module for creating Felt-compatible outputs."""

from pathlib import Path
from typing import Any

import geopandas as gpd
import pandas as pd
from rich.console import Console

from ncea_etl.config import settings

console = Console()


def prepare_for_felt(
    gdf: gpd.GeoDataFrame,
    output_path: Path | None = None,
    simplify_tolerance: float | None = None,
    properties: list[str] | None = None,
) -> Path:
    """Prepare a GeoDataFrame for upload to Felt.

    Felt accepts GeoJSON and other standard formats. This function:
    - Converts to WGS84 (required for web mapping)
    - Optionally simplifies geometries for smaller file size
    - Optionally filters to specific properties
    - Exports as GeoJSON

    Args:
        gdf: GeoDataFrame to export.
        output_path: Output file path. Defaults to processed dir.
        simplify_tolerance: If set, simplify geometries (degrees for WGS84).
        properties: If set, only include these columns.

    Returns:
        Path to the exported GeoJSON file.
    """
    console.print("[blue]Preparing data for Felt...[/blue]")

    # Work with a copy
    gdf = gdf.copy()

    # Convert to WGS84
    if gdf.crs and gdf.crs != "EPSG:4326":
        console.print(f"[dim]  Converting from {gdf.crs} to WGS84[/dim]")
        gdf = gdf.to_crs("EPSG:4326")
    elif gdf.crs is None:
        console.print("[yellow]  Warning: No CRS set, assuming WGS84[/yellow]")
        gdf = gdf.set_crs("EPSG:4326")

    # Filter properties
    if properties:
        keep_cols = [c for c in properties if c in gdf.columns]
        keep_cols.append(gdf.geometry.name)
        gdf = gdf[keep_cols]
        console.print(f"[dim]  Filtered to {len(keep_cols)} columns[/dim]")

    # Simplify geometries
    if simplify_tolerance:
        console.print(f"[dim]  Simplifying geometries (tolerance={simplify_tolerance})[/dim]")
        gdf.geometry = gdf.geometry.simplify(simplify_tolerance)

    # Determine output path
    if output_path is None:
        output_path = settings.processed_dir / "felt_export.geojson"
    elif output_path.suffix != ".geojson":
        output_path = output_path.with_suffix(".geojson")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Export
    gdf.to_file(output_path, driver="GeoJSON")
    size_mb = output_path.stat().st_size / (1024 * 1024)
    console.print(f"[green]Exported:[/green] {output_path} ({size_mb:.2f} MB)")

    return output_path


def create_point_layer(
    df: pd.DataFrame,
    lon_col: str,
    lat_col: str,
    output_path: Path | None = None,
    properties: list[str] | None = None,
) -> gpd.GeoDataFrame:
    """Create a point layer from a DataFrame with coordinates.

    Args:
        df: DataFrame with coordinate columns.
        lon_col: Name of longitude column.
        lat_col: Name of latitude column.
        output_path: If set, export to this path.
        properties: Columns to include (in addition to geometry).

    Returns:
        GeoDataFrame with point geometries.
    """
    console.print(f"[blue]Creating point layer from {lon_col}, {lat_col}[/blue]")

    # Filter to rows with valid coordinates
    valid_mask = df[lon_col].notna() & df[lat_col].notna()
    df_valid = df[valid_mask].copy()

    if len(df_valid) < len(df):
        dropped = len(df) - len(df_valid)
        console.print(f"[yellow]  Dropped {dropped} rows with missing coordinates[/yellow]")

    # Create GeoDataFrame
    gdf = gpd.GeoDataFrame(
        df_valid,
        geometry=gpd.points_from_xy(df_valid[lon_col], df_valid[lat_col]),
        crs="EPSG:4326",
    )

    console.print(f"[dim]  Created {len(gdf):,} points[/dim]")

    if output_path:
        prepare_for_felt(gdf, output_path, properties=properties)

    return gdf


def merge_layers(
    layers: list[tuple[gpd.GeoDataFrame, str]],
    output_path: Path | None = None,
) -> gpd.GeoDataFrame:
    """Merge multiple GeoDataFrames into a single layer.

    Each layer gets a 'layer_name' column to distinguish features.

    Args:
        layers: List of (GeoDataFrame, name) tuples.
        output_path: If set, export to this path.

    Returns:
        Combined GeoDataFrame.
    """
    console.print(f"[blue]Merging {len(layers)} layers...[/blue]")

    combined_parts = []
    for gdf, name in layers:
        gdf = gdf.copy()
        gdf["layer_name"] = name

        # Ensure WGS84
        if gdf.crs and gdf.crs != "EPSG:4326":
            gdf = gdf.to_crs("EPSG:4326")

        combined_parts.append(gdf)
        console.print(f"[dim]  {name}: {len(gdf):,} features[/dim]")

    combined = gpd.GeoDataFrame(pd.concat(combined_parts, ignore_index=True))
    combined = combined.set_crs("EPSG:4326")

    console.print(f"[green]Combined:[/green] {len(combined):,} total features")

    if output_path:
        prepare_for_felt(combined, output_path)

    return combined


def sample_for_preview(
    gdf: gpd.GeoDataFrame,
    n: int = 1000,
    output_path: Path | None = None,
) -> gpd.GeoDataFrame:
    """Sample a GeoDataFrame for quick preview.

    Useful for large datasets where you want a quick visualization.

    Args:
        gdf: GeoDataFrame to sample.
        n: Number of features to sample.
        output_path: If set, export to this path.

    Returns:
        Sampled GeoDataFrame.
    """
    if len(gdf) <= n:
        console.print(f"[dim]Dataset has {len(gdf)} features, no sampling needed[/dim]")
        sample = gdf
    else:
        console.print(f"[blue]Sampling {n} features from {len(gdf):,}[/blue]")
        sample = gdf.sample(n=n, random_state=42)

    if output_path:
        prepare_for_felt(sample, output_path)

    return sample


def summarize_by_region(
    points: gpd.GeoDataFrame,
    regions: gpd.GeoDataFrame,
    region_id_col: str,
    value_col: str,
    agg_func: str = "mean",
    output_path: Path | None = None,
) -> gpd.GeoDataFrame:
    """Aggregate point data by region for choropleth mapping.

    Args:
        points: Point layer to aggregate.
        regions: Polygon layer defining regions.
        region_id_col: Column in regions identifying each region.
        value_col: Column in points to aggregate.
        agg_func: Aggregation function ('mean', 'sum', 'count', 'median').
        output_path: If set, export to this path.

    Returns:
        Regions GeoDataFrame with aggregated values.
    """
    console.print(f"[blue]Aggregating {value_col} by {region_id_col}...[/blue]")

    # Ensure same CRS
    if points.crs != regions.crs:
        points = points.to_crs(regions.crs)

    # Spatial join
    joined = gpd.sjoin(points, regions, how="left", predicate="within")

    # Aggregate
    agg_funcs: dict[str, Any] = {
        "mean": "mean",
        "sum": "sum",
        "count": "count",
        "median": "median",
    }

    if agg_func not in agg_funcs:
        raise ValueError(f"Unknown agg_func: {agg_func}")

    stats = joined.groupby(region_id_col)[value_col].agg(agg_funcs[agg_func])
    stats = stats.reset_index()
    stats.columns = [region_id_col, f"{value_col}_{agg_func}"]

    # Merge back to regions
    result = regions.merge(stats, on=region_id_col, how="left")

    console.print(f"[dim]  Computed {agg_func} for {len(stats)} regions[/dim]")

    if output_path:
        prepare_for_felt(result, output_path)

    return result
