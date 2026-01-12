"""Data loading and transformation module."""

from pathlib import Path
from typing import Any

import duckdb
import geopandas as gpd
import pandas as pd
from rich.console import Console

from ncea_etl.config import settings

console = Console()


def find_data_files(
    directory: Path,
    extensions: list[str] | None = None,
) -> list[Path]:
    """Find data files in a directory.

    Args:
        directory: Directory to search.
        extensions: File extensions to match (e.g., ['.csv', '.gpkg']).

    Returns:
        List of matching file paths.
    """
    if extensions is None:
        extensions = [".csv", ".gpkg", ".geojson", ".parquet"]

    files = []
    for ext in extensions:
        files.extend(directory.rglob(f"*{ext}"))
    return sorted(files)


def load_csv(path: Path, **kwargs: Any) -> pd.DataFrame:
    """Load a CSV file into a pandas DataFrame.

    Args:
        path: Path to CSV file.
        **kwargs: Additional arguments passed to pd.read_csv.

    Returns:
        DataFrame with the CSV data.
    """
    console.print(f"[blue]Loading CSV:[/blue] {path.name}")
    df = pd.read_csv(path, **kwargs)
    console.print(f"[dim]  Rows: {len(df):,}, Columns: {len(df.columns)}[/dim]")
    return df


def load_geopackage(
    path: Path,
    layer: str | None = None,
    **kwargs: Any,
) -> gpd.GeoDataFrame:
    """Load a GeoPackage layer into a GeoDataFrame.

    Args:
        path: Path to GeoPackage file.
        layer: Layer name to load (if None, loads first layer).
        **kwargs: Additional arguments passed to gpd.read_file.

    Returns:
        GeoDataFrame with the spatial data.
    """
    console.print(f"[blue]Loading GeoPackage:[/blue] {path.name}")

    if layer is None:
        import fiona

        layers = fiona.listlayers(path)
        if layers:
            layer = layers[0]
            console.print(f"[dim]  Using layer: {layer}[/dim]")

    gdf = gpd.read_file(path, layer=layer, **kwargs)
    console.print(
        f"[dim]  Rows: {len(gdf):,}, Columns: {len(gdf.columns)}, "
        f"CRS: {gdf.crs}[/dim]"
    )
    return gdf


def list_geopackage_layers(path: Path) -> list[str]:
    """List all layers in a GeoPackage file."""
    import fiona

    return fiona.listlayers(path)


def to_parquet(df: pd.DataFrame | gpd.GeoDataFrame, path: Path) -> Path:
    """Save a DataFrame to Parquet format.

    Args:
        df: DataFrame to save.
        path: Output path (will add .parquet extension if missing).

    Returns:
        Path to the saved file.
    """
    if path.suffix != ".parquet":
        path = path.with_suffix(".parquet")

    path.parent.mkdir(parents=True, exist_ok=True)

    if isinstance(df, gpd.GeoDataFrame):
        df.to_parquet(path)
    else:
        df.to_parquet(path, index=False)

    console.print(f"[green]Saved:[/green] {path}")
    return path


def to_geojson(gdf: gpd.GeoDataFrame, path: Path) -> Path:
    """Save a GeoDataFrame to GeoJSON format.

    Args:
        gdf: GeoDataFrame to save.
        path: Output path (will add .geojson extension if missing).

    Returns:
        Path to the saved file.
    """
    if path.suffix != ".geojson":
        path = path.with_suffix(".geojson")

    path.parent.mkdir(parents=True, exist_ok=True)

    # Convert to WGS84 for GeoJSON standard
    if gdf.crs and gdf.crs != "EPSG:4326":
        console.print("[dim]  Converting to WGS84 for GeoJSON...[/dim]")
        gdf = gdf.to_crs("EPSG:4326")

    gdf.to_file(path, driver="GeoJSON")
    console.print(f"[green]Saved:[/green] {path}")
    return path


class DuckDBStore:
    """DuckDB-based data store for analytical queries."""

    def __init__(self, db_path: Path | None = None):
        """Initialize the DuckDB store.

        Args:
            db_path: Path to database file. If None, uses in-memory database.
        """
        self.db_path = db_path or (settings.processed_dir / "ncea.duckdb")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = duckdb.connect(str(self.db_path))
        self._install_extensions()

    def _install_extensions(self) -> None:
        """Install and load required DuckDB extensions."""
        self.conn.execute("INSTALL spatial; LOAD spatial;")

    def load_table(self, name: str, df: pd.DataFrame) -> None:
        """Load a DataFrame as a table in DuckDB.

        Args:
            name: Table name.
            df: DataFrame to load.
        """
        self.conn.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM df")
        count = self.conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        console.print(f"[green]Loaded table:[/green] {name} ({count:,} rows)")

    def query(self, sql: str) -> pd.DataFrame:
        """Execute a SQL query and return results as DataFrame.

        Args:
            sql: SQL query string.

        Returns:
            Query results as DataFrame.
        """
        return self.conn.execute(sql).fetchdf()

    def tables(self) -> list[str]:
        """List all tables in the database."""
        result = self.conn.execute("SHOW TABLES").fetchall()
        return [row[0] for row in result]

    def close(self) -> None:
        """Close the database connection."""
        self.conn.close()

    def __enter__(self) -> "DuckDBStore":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
