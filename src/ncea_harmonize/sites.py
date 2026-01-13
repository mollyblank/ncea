"""Site registry builder - extracts sites from source datasets.

This module provides transformers that extract Site objects from various
NCEA datasets. Each transformer handles source-specific parsing and
populates the extension properties appropriately.
"""

from datetime import date
from pathlib import Path
from uuid import uuid4

import pandas as pd
from pyproj import Transformer
from rich.console import Console

from ncea_harmonize.models import CoordinatePrecision, Site, site_to_record

console = Console()

# Coordinate transformer: BNG (EPSG:27700) to WGS84 (EPSG:4326)
_bng_to_wgs84 = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)


def _transform_coords(easting: float, northing: float) -> tuple[float, float]:
    """Convert BNG to WGS84, returns (longitude, latitude)."""
    lon, lat = _bng_to_wgs84.transform(easting, northing)
    return lon, lat


# =============================================================================
# EES Soil Transformer
# =============================================================================


def extract_ees_sites(csv_path: Path) -> list[Site]:
    """Extract sites from England Ecosystem Survey Soil data.

    EES data is structured as one row per sample point (4 points per plot).
    We extract unique sites at the plot level (delocated_monad).

    Coordinates are delocated to 10km square centroids for privacy.

    Args:
        csv_path: Path to EES Soil CSV file.

    Returns:
        List of Site objects with ncea:ees extension properties.
    """
    console.print(f"[blue]Extracting EES sites from:[/blue] {csv_path.name}")

    df = pd.read_csv(csv_path)
    console.print(f"  Read {len(df)} sample records")

    # Group by delocated_monad to get unique sites
    # Aggregate to get temporal extent and sample point info
    site_data = df.groupby("delocated_monad").agg(
        easting=("easting_centroid_delocated", "first"),
        northing=("northing_centroid_delocated", "first"),
        grid_square=("10km_location", "first"),
        plot_number=("plot_number", "first"),
        first_date=("date", "min"),
        last_date=("date", "max"),
        n_samples=("sampling_point", "count"),
        sample_points=("sampling_point", lambda x: list(x.unique())),
    ).reset_index()

    sites: list[Site] = []
    for _, row in site_data.iterrows():
        # Transform coordinates
        lon, lat = _transform_coords(row["easting"], row["northing"])

        # Parse dates
        try:
            first_obs = pd.to_datetime(row["first_date"], dayfirst=True).date()
            last_obs = pd.to_datetime(row["last_date"], dayfirst=True).date()
        except (ValueError, TypeError):
            first_obs = None
            last_obs = None

        site = Site(
            id=uuid4(),
            source_id=row["delocated_monad"],
            source_dataset="ees_soil",
            longitude=lon,
            latitude=lat,
            coordinate_precision=CoordinatePrecision.APPROXIMATE,
            precision_meters=10000,  # 10km delocation
            native_x=row["easting"],
            native_y=row["northing"],
            native_crs="EPSG:27700",
            first_observed=first_obs,
            last_observed=last_obs,
            extensions=["ncea:ees"],
            properties={
                "ees:grid_square_10km": row["grid_square"],
                "ees:plot_number": int(row["plot_number"]),
                "ees:n_samples": int(row["n_samples"]),
                "ees:sample_points": row["sample_points"],
            },
        )
        sites.append(site)

    console.print(f"[green]  Extracted {len(sites)} unique EES sites[/green]")
    return sites


# =============================================================================
# NFI eDNA Transformer
# =============================================================================


def extract_nfi_sites(sample_info_path: Path) -> list[Site]:
    """Extract sites from NFI eDNA sample information.

    NFI data has 4 quadrats per plot. We extract unique sites at plot level.
    Coordinates are delocated to 5km centroids with UUID-based delocation.

    Args:
        sample_info_path: Path to Sample Information ODS file.

    Returns:
        List of Site objects with ncea:nfi extension properties.
    """
    console.print(f"[blue]Extracting NFI sites from:[/blue] {sample_info_path.name}")

    # Read ODS file
    df = pd.read_excel(sample_info_path, engine="odf")

    # Clean column names (there's a trailing space in 'Quadrat ')
    df.columns = df.columns.str.strip()
    console.print(f"  Read {len(df)} sample records")

    # Group by Plot_ID to get unique sites
    site_data = df.groupby("Plot_ID").agg(
        easting=("Centroid_x_Coordinate", "first"),
        northing=("Centroid_y_Coordinate", "first"),
        delocation_uuid=("Delocation_Unique_ID", "first"),
        nfi_region=("NFI_Region", "first"),
        area_ha=("Area_ha", "first"),
        first_date=("Sample_Date", "min"),
        last_date=("Sample_Date", "max"),
        quadrats=("Quadrat", lambda x: list(x.unique())),
        surveyor_station=("Surveyor_Station", "first"),
    ).reset_index()

    sites: list[Site] = []
    for _, row in site_data.iterrows():
        # Transform coordinates
        lon, lat = _transform_coords(row["easting"], row["northing"])

        # Parse dates
        first_obs = row["first_date"].date() if pd.notna(row["first_date"]) else None
        last_obs = row["last_date"].date() if pd.notna(row["last_date"]) else None

        site = Site(
            id=uuid4(),
            source_id=row["Plot_ID"],
            source_dataset="nfi_edna",
            longitude=lon,
            latitude=lat,
            coordinate_precision=CoordinatePrecision.APPROXIMATE,
            precision_meters=5000,  # 5km delocation
            native_x=row["easting"],
            native_y=row["northing"],
            native_crs="EPSG:27700",
            first_observed=first_obs,
            last_observed=last_obs,
            extensions=["ncea:nfi"],
            properties={
                "nfi:delocation_uuid": row["delocation_uuid"],
                "nfi:region": row["nfi_region"],
                "nfi:area_ha": float(row["area_ha"]),
                "nfi:quadrats": row["quadrats"],
                "nfi:surveyor_station": row["surveyor_station"],
            },
        )
        sites.append(site)

    console.print(f"[green]  Extracted {len(sites)} unique NFI sites[/green]")
    return sites


# =============================================================================
# Registry Builder
# =============================================================================


def build_site_registry(
    ees_path: Path | None = None,
    nfi_path: Path | None = None,
) -> pd.DataFrame:
    """Build unified site registry from available datasets.

    Args:
        ees_path: Path to EES Soil CSV (optional).
        nfi_path: Path to NFI Sample Information ODS (optional).

    Returns:
        DataFrame with all sites in unified schema.
    """
    console.print("\n[bold]Building Site Registry[/bold]")

    all_sites: list[Site] = []

    if ees_path and ees_path.exists():
        all_sites.extend(extract_ees_sites(ees_path))

    if nfi_path and nfi_path.exists():
        all_sites.extend(extract_nfi_sites(nfi_path))

    if not all_sites:
        console.print("[yellow]No sites extracted - check input paths[/yellow]")
        return pd.DataFrame()

    console.print(f"\n[bold green]Total sites: {len(all_sites)}[/bold green]")

    # Convert to DataFrame
    records = [site_to_record(site) for site in all_sites]
    df = pd.DataFrame(records)

    # Show summary by dataset
    console.print("\n[cyan]Sites by dataset:[/cyan]")
    for dataset, count in df["source_dataset"].value_counts().items():
        console.print(f"  {dataset}: {count}")

    return df


def save_sites(df: pd.DataFrame, output_path: Path) -> None:
    """Save site registry to Parquet file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    console.print(f"[green]Saved site registry to:[/green] {output_path}")


# =============================================================================
# Site Lookup Helper
# =============================================================================


def load_site_lookup(parquet_path: Path) -> dict[str, str]:
    """Load site lookup mapping source_id -> id.

    Args:
        parquet_path: Path to sites.parquet file.

    Returns:
        Dict mapping source_id to site UUID string.
    """
    df = pd.read_parquet(parquet_path, columns=["id", "source_id"])
    return dict(zip(df["source_id"], df["id"]))
