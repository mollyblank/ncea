"""Spatial context extraction - queries landscape layers for site locations."""

from datetime import datetime
from pathlib import Path
from uuid import UUID

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
from rich.console import Console

from ncea_harmonize.models import SpatialContext

console = Console()


class SpatialContextExtractor:
    """Extracts landscape context from spatial layers for point locations.

    This class loads spatial layers (GeoPackages) and provides methods
    to query them for any point location, returning habitat type, crop
    classification, land grade, etc.
    """

    def __init__(
        self,
        living_england_path: Path | None = None,
        crome_path: Path | None = None,
        alc_path: Path | None = None,
        peat_depth_path: Path | None = None,
        peat_extent_path: Path | None = None,
    ):
        """Initialize with paths to spatial layer files.

        Layers are loaded lazily on first query.
        """
        self._paths = {
            "living_england": living_england_path,
            "crome": crome_path,
            "alc": alc_path,
            "peat_depth": peat_depth_path,
            "peat_extent": peat_extent_path,
        }
        self._layers: dict[str, gpd.GeoDataFrame | None] = {}

    def _load_layer(self, name: str) -> gpd.GeoDataFrame | None:
        """Load a spatial layer if not already loaded."""
        if name in self._layers:
            return self._layers[name]

        path = self._paths.get(name)
        if path is None or not path.exists():
            self._layers[name] = None
            return None

        console.print(f"[blue]Loading spatial layer:[/blue] {name}")
        try:
            gdf = gpd.read_file(path)
            # Ensure BNG projection
            if gdf.crs is None:
                gdf = gdf.set_crs("EPSG:27700")
            elif gdf.crs != "EPSG:27700":
                gdf = gdf.to_crs("EPSG:27700")

            self._layers[name] = gdf
            console.print(f"[green]Loaded {len(gdf)} features[/green]")
            return gdf
        except Exception as e:
            console.print(f"[red]Failed to load {name}: {e}[/red]")
            self._layers[name] = None
            return None

    def query_point(
        self,
        easting: float,
        northing: float,
        buffer_radius_m: int = 100,
    ) -> SpatialContext:
        """Query all spatial layers for a point location.

        Args:
            easting: British National Grid easting.
            northing: British National Grid northing.
            buffer_radius_m: Buffer radius for area-based queries.

        Returns:
            SpatialContext with values from all available layers.
        """
        point = Point(easting, northing)
        context = SpatialContext(
            site_id=UUID("00000000-0000-0000-0000-000000000000"),  # Placeholder
            buffer_radius_m=buffer_radius_m,
            extracted_at=datetime.now(),
        )

        # Query Living England
        le_gdf = self._load_layer("living_england")
        if le_gdf is not None:
            matches = le_gdf[le_gdf.contains(point)]
            if len(matches) > 0:
                row = matches.iloc[0]
                context.living_england_habitat = row.get("A_pred")
                context.living_england_confidence = row.get("A_prob")

        # Query CROME
        crome_gdf = self._load_layer("crome")
        if crome_gdf is not None:
            matches = crome_gdf[crome_gdf.contains(point)]
            if len(matches) > 0:
                row = matches.iloc[0]
                context.crome_2024_crop = row.get("cromeid")
                context.crome_2024_lucode = row.get("lucode")

        # Query ALC
        alc_gdf = self._load_layer("alc")
        if alc_gdf is not None:
            matches = alc_gdf[alc_gdf.contains(point)]
            if len(matches) > 0:
                row = matches.iloc[0]
                grade_str = row.get("ALC_GRADE", "")
                try:
                    # Extract numeric grade from strings like "Grade 2"
                    if isinstance(grade_str, str) and "Grade" in grade_str:
                        context.alc_grade = int(grade_str.replace("Grade", "").strip())
                    elif isinstance(grade_str, (int, float)):
                        context.alc_grade = int(grade_str)
                except (ValueError, TypeError):
                    pass

        # Query Peat Depth
        peat_depth_gdf = self._load_layer("peat_depth")
        if peat_depth_gdf is not None:
            matches = peat_depth_gdf[peat_depth_gdf.contains(point)]
            if len(matches) > 0:
                row = matches.iloc[0]
                context.peat_depth_m = row.get("depth_m")

        # Query Peat Extent
        peat_extent_gdf = self._load_layer("peat_extent")
        if peat_extent_gdf is not None:
            matches = peat_extent_gdf[peat_extent_gdf.contains(point)]
            if len(matches) > 0:
                row = matches.iloc[0]
                context.peat_probability = row.get("probability")

        return context

    def extract_for_sites(
        self,
        sites_df: pd.DataFrame,
        buffer_radius_m: int = 100,
    ) -> pd.DataFrame:
        """Extract spatial context for all sites.

        Args:
            sites_df: DataFrame with site_id, easting, northing columns.
            buffer_radius_m: Buffer radius for area-based queries.

        Returns:
            DataFrame with spatial context for each site.
        """
        console.print(f"[blue]Extracting spatial context for {len(sites_df)} sites[/blue]")

        contexts: list[SpatialContext] = []
        for _, row in sites_df.iterrows():
            ctx = self.query_point(
                easting=row["easting"],
                northing=row["northing"],
                buffer_radius_m=buffer_radius_m,
            )
            ctx.site_id = row["site_id"]
            contexts.append(ctx)

        # Convert to DataFrame
        records = [ctx.model_dump() for ctx in contexts]
        df = pd.DataFrame(records)

        console.print(f"[green]Extracted context for {len(df)} sites[/green]")
        return df


def save_spatial_context(df: pd.DataFrame, output_path: Path) -> None:
    """Save spatial context to Parquet file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    console.print(f"[green]Saved spatial context to:[/green] {output_path}")
