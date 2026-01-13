"""Site registry builder - extracts and harmonizes site locations from all datasets."""

from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import pandas as pd
from pyproj import Transformer
from rich.console import Console

from ncea_harmonize.models import DatasetSource, DelocationType, Site

console = Console()

# Coordinate transformer: BNG (EPSG:27700) to WGS84 (EPSG:4326)
_transformer = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)


def _bng_to_wgs84(easting: float, northing: float) -> tuple[float, float]:
    """Convert British National Grid to WGS84 lat/lon."""
    lon, lat = _transformer.transform(easting, northing)
    return lat, lon


def extract_rsn_sites(gpkg_path: Path) -> list[Site]:
    """Extract sites from River Surveillance Network GeoPackage.

    Args:
        gpkg_path: Path to RSN GeoPackage file.

    Returns:
        List of Site objects.
    """
    console.print(f"[blue]Extracting RSN sites from:[/blue] {gpkg_path}")

    gdf = gpd.read_file(gpkg_path, layer="RSN_Sites")

    sites = []
    for _, row in gdf.iterrows():
        easting = row.geometry.x
        northing = row.geometry.y
        lat, lon = _bng_to_wgs84(easting, northing)

        site = Site(
            site_id=uuid4(),
            dataset_source=DatasetSource.RSN,
            original_id=str(row.get("network_id", row.get("wims_id", ""))),
            easting=easting,
            northing=northing,
            latitude=lat,
            longitude=lon,
            delocation_method=DelocationType.NONE,
            delocation_resolution_m=0,
            site_name=row.get("site_name"),
            metadata={
                "wims_id": row.get("wims_id"),
                "site_status": row.get("site_status"),
                "ea_area": row.get("ea_area_name_pf"),
                "waterbody_id": row.get("waterbody_id"),
            },
        )
        sites.append(site)

    console.print(f"[green]Extracted {len(sites)} RSN sites[/green]")
    return sites


def extract_ssn_sites(gpkg_path: Path) -> list[Site]:
    """Extract sites from Small Streams Network GeoPackage.

    Args:
        gpkg_path: Path to SSN GeoPackage file.

    Returns:
        List of Site objects.
    """
    console.print(f"[blue]Extracting SSN sites from:[/blue] {gpkg_path}")

    gdf = gpd.read_file(gpkg_path, layer="SSN_Sites")

    sites = []
    for _, row in gdf.iterrows():
        easting = row.geometry.x
        northing = row.geometry.y
        lat, lon = _bng_to_wgs84(easting, northing)

        site = Site(
            site_id=uuid4(),
            dataset_source=DatasetSource.SSN,
            original_id=str(row.get("network_id", row.get("wims_id", ""))),
            easting=easting,
            northing=northing,
            latitude=lat,
            longitude=lon,
            delocation_method=DelocationType.NONE,
            delocation_resolution_m=0,
            site_name=row.get("site_name"),
            metadata={
                "wims_id": row.get("wims_id"),
                "site_status": row.get("site_status"),
            },
        )
        sites.append(site)

    console.print(f"[green]Extracted {len(sites)} SSN sites[/green]")
    return sites


def extract_ees_sites(csv_path: Path) -> list[Site]:
    """Extract sites from England Ecosystem Survey Soil data.

    EES data is delocated to 10km squares, so coordinates represent
    approximate centroids with 10km uncertainty.

    Args:
        csv_path: Path to EES Soil CSV file.

    Returns:
        List of Site objects (one per unique monad).
    """
    console.print(f"[blue]Extracting EES sites from:[/blue] {csv_path}")

    df = pd.read_csv(csv_path)

    # Group by delocated_monad to get unique sites
    site_df = df.groupby("delocated_monad").agg(
        {
            "easting_centroid_delocated": "first",
            "northing_centroid_delocated": "first",
            "10km_location": "first",
        }
    ).reset_index()

    sites = []
    for _, row in site_df.iterrows():
        easting = row["easting_centroid_delocated"]
        northing = row["northing_centroid_delocated"]
        lat, lon = _bng_to_wgs84(easting, northing)

        site = Site(
            site_id=uuid4(),
            dataset_source=DatasetSource.EES,
            original_id=row["delocated_monad"],
            easting=easting,
            northing=northing,
            latitude=lat,
            longitude=lon,
            delocation_method=DelocationType.RANDOM_OFFSET,
            delocation_resolution_m=10000,
            metadata={
                "grid_square_10km": row["10km_location"],
            },
        )
        sites.append(site)

    console.print(f"[green]Extracted {len(sites)} EES sites[/green]")
    return sites


def extract_nfi_sites(sample_info_path: Path) -> list[Site]:
    """Extract sites from NFI eDNA sample information.

    NFI data is delocated to 5km centroids with UUID-based delocation.

    Args:
        sample_info_path: Path to Sample Information ODS/CSV file.

    Returns:
        List of Site objects (one per unique plot).
    """
    console.print(f"[blue]Extracting NFI sites from:[/blue] {sample_info_path}")

    # Read file (handle both ODS and CSV)
    if sample_info_path.suffix == ".ods":
        df = pd.read_excel(sample_info_path, engine="odf")
    else:
        df = pd.read_csv(sample_info_path)

    # Group by Plot_ID to get unique sites
    site_df = df.groupby("Plot_ID").agg(
        {
            "Centroid_x_Coordinate": "first",
            "Centroid_y_Coordinate": "first",
            "Delocation_Unique_ID": "first",
            "NFI_Region": "first",
            "Area_ha": "first",
        }
    ).reset_index()

    sites = []
    for _, row in site_df.iterrows():
        easting = row["Centroid_x_Coordinate"]
        northing = row["Centroid_y_Coordinate"]
        lat, lon = _bng_to_wgs84(easting, northing)

        site = Site(
            site_id=uuid4(),
            dataset_source=DatasetSource.NFI,
            original_id=row["Plot_ID"],
            easting=easting,
            northing=northing,
            latitude=lat,
            longitude=lon,
            delocation_method=DelocationType.CENTROID,
            delocation_resolution_m=5000,
            metadata={
                "delocation_uuid": row["Delocation_Unique_ID"],
                "nfi_region": row["NFI_Region"],
                "area_ha": row["Area_ha"],
            },
        )
        sites.append(site)

    console.print(f"[green]Extracted {len(sites)} NFI sites[/green]")
    return sites


def build_site_registry(
    rsn_path: Path | None = None,
    ssn_path: Path | None = None,
    ees_path: Path | None = None,
    nfi_path: Path | None = None,
) -> pd.DataFrame:
    """Build unified site registry from all available datasets.

    Args:
        rsn_path: Path to RSN GeoPackage (optional).
        ssn_path: Path to SSN GeoPackage (optional).
        ees_path: Path to EES Soil CSV (optional).
        nfi_path: Path to NFI Sample Information file (optional).

    Returns:
        DataFrame with all sites in unified schema.
    """
    all_sites: list[Site] = []

    if rsn_path and rsn_path.exists():
        all_sites.extend(extract_rsn_sites(rsn_path))

    if ssn_path and ssn_path.exists():
        all_sites.extend(extract_ssn_sites(ssn_path))

    if ees_path and ees_path.exists():
        all_sites.extend(extract_ees_sites(ees_path))

    if nfi_path and nfi_path.exists():
        all_sites.extend(extract_nfi_sites(nfi_path))

    console.print(f"\n[bold]Total sites in registry: {len(all_sites)}[/bold]")

    # Convert to DataFrame
    records = [site.model_dump() for site in all_sites]
    df = pd.DataFrame(records)

    # Convert enums to strings for parquet compatibility
    df["dataset_source"] = df["dataset_source"].apply(lambda x: x.value)
    df["delocation_method"] = df["delocation_method"].apply(lambda x: x.value)

    return df


def save_site_registry(df: pd.DataFrame, output_path: Path) -> None:
    """Save site registry to Parquet file.

    Args:
        df: Site registry DataFrame.
        output_path: Output path for Parquet file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    console.print(f"[green]Saved site registry to:[/green] {output_path}")
