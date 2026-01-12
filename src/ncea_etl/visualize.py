"""Visualization module for NCEA data using folium and matplotlib."""

from pathlib import Path
from typing import Any

import folium
import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from folium.plugins import MarkerCluster
from rich.console import Console

from ncea_etl.config import settings

console = Console()


def create_site_map(
    gdf: gpd.GeoDataFrame,
    output_path: Path | None = None,
    title: str = "NCEA Monitoring Sites",
    color_by: str | None = None,
    popup_fields: list[str] | None = None,
    cluster: bool = True,
) -> folium.Map:
    """Create an interactive folium map of monitoring sites.

    Args:
        gdf: GeoDataFrame with point geometries.
        output_path: If provided, save HTML to this path.
        title: Map title.
        color_by: Column name to color points by.
        popup_fields: Columns to show in popups.
        cluster: If True, cluster nearby points.

    Returns:
        Folium Map object.
    """
    console.print(f"[blue]Creating map:[/blue] {title}")

    # Ensure WGS84
    if gdf.crs and gdf.crs != "EPSG:4326":
        gdf = gdf.to_crs("EPSG:4326")

    # Calculate center
    bounds = gdf.total_bounds  # [minx, miny, maxx, maxy]
    center_lat = (bounds[1] + bounds[3]) / 2
    center_lon = (bounds[0] + bounds[2]) / 2

    # Create map
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=6,
        tiles="cartodbpositron",
    )

    # Add title
    title_html = f"""
    <div style="position: fixed; top: 10px; left: 50px; z-index: 1000;
                background-color: white; padding: 10px; border-radius: 5px;
                box-shadow: 2px 2px 5px rgba(0,0,0,0.3);">
        <h4 style="margin: 0;">{title}</h4>
        <p style="margin: 0; font-size: 12px;">{len(gdf):,} sites</p>
    </div>
    """
    m.get_root().html.add_child(folium.Element(title_html))

    # Prepare marker group
    if cluster:
        marker_group = MarkerCluster()
    else:
        marker_group = folium.FeatureGroup(name="Sites")

    # Color palette
    colors = [
        "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
        "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf",
    ]

    # Get unique values for coloring
    color_map: dict[Any, str] = {}
    if color_by and color_by in gdf.columns:
        unique_vals = gdf[color_by].dropna().unique()
        for i, val in enumerate(unique_vals):
            color_map[val] = colors[i % len(colors)]

    # Add markers
    for _, row in gdf.iterrows():
        # Get coordinates
        if hasattr(row.geometry, "y"):
            lat, lon = row.geometry.y, row.geometry.x
        else:
            continue

        # Determine color
        if color_by and color_by in gdf.columns:
            color = color_map.get(row[color_by], "#3388ff")
        else:
            color = "#3388ff"

        # Build popup
        if popup_fields:
            popup_html = "<br>".join(
                f"<b>{f}:</b> {row[f]}"
                for f in popup_fields
                if f in gdf.columns
            )
        else:
            popup_html = f"<b>Site</b>"

        # Create marker
        marker = folium.CircleMarker(
            location=[lat, lon],
            radius=6,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7,
            popup=folium.Popup(popup_html, max_width=300),
        )
        marker_group.add_child(marker)

    m.add_child(marker_group)

    # Add legend if coloring
    if color_by and color_map:
        legend_html = f"""
        <div style="position: fixed; bottom: 50px; right: 50px; z-index: 1000;
                    background-color: white; padding: 10px; border-radius: 5px;
                    box-shadow: 2px 2px 5px rgba(0,0,0,0.3); max-height: 300px;
                    overflow-y: auto;">
            <h5 style="margin: 0 0 10px 0;">{color_by}</h5>
        """
        for val, color in list(color_map.items())[:10]:
            legend_html += f"""
            <div style="display: flex; align-items: center; margin: 2px 0;">
                <div style="width: 15px; height: 15px; background-color: {color};
                            border-radius: 50%; margin-right: 5px;"></div>
                <span style="font-size: 11px;">{val}</span>
            </div>
            """
        if len(color_map) > 10:
            legend_html += f"<p style='font-size: 10px;'>... and {len(color_map) - 10} more</p>"
        legend_html += "</div>"
        m.get_root().html.add_child(folium.Element(legend_html))

    # Save if path provided
    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        m.save(str(output_path))
        console.print(f"[green]Saved map:[/green] {output_path}")

    return m


def create_quick_plot(
    gdf: gpd.GeoDataFrame,
    output_path: Path | None = None,
    title: str = "NCEA Sites",
    color_by: str | None = None,
    figsize: tuple[int, int] = (12, 10),
) -> plt.Figure:
    """Create a quick matplotlib plot of sites.

    Args:
        gdf: GeoDataFrame with geometries.
        output_path: If provided, save figure to this path.
        title: Plot title.
        color_by: Column name to color by.
        figsize: Figure size.

    Returns:
        Matplotlib Figure object.
    """
    console.print(f"[blue]Creating plot:[/blue] {title}")

    # Ensure WGS84 for plotting
    if gdf.crs and gdf.crs != "EPSG:4326":
        gdf = gdf.to_crs("EPSG:4326")

    fig, ax = plt.subplots(figsize=figsize)

    # Plot
    if color_by and color_by in gdf.columns:
        gdf.plot(
            ax=ax,
            column=color_by,
            legend=True,
            legend_kwds={"loc": "lower right", "fontsize": 8},
            markersize=10,
            alpha=0.7,
        )
    else:
        gdf.plot(ax=ax, markersize=10, alpha=0.7, color="#3388ff")

    ax.set_title(f"{title}\n({len(gdf):,} features)", fontsize=14)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")

    # Add a simple basemap outline for context (England approximate bounds)
    ax.set_xlim(-6, 2)
    ax.set_ylim(49.5, 56)

    plt.tight_layout()

    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        console.print(f"[green]Saved plot:[/green] {output_path}")

    return fig


def summarize_dataset(df: pd.DataFrame | gpd.GeoDataFrame, name: str = "Dataset") -> None:
    """Print a summary of a dataset.

    Args:
        df: DataFrame or GeoDataFrame to summarize.
        name: Name to display.
    """
    console.print(f"\n[bold cyan]{name}[/bold cyan]")
    console.print(f"  Rows: {len(df):,}")
    console.print(f"  Columns: {len(df.columns)}")

    if isinstance(df, gpd.GeoDataFrame):
        console.print(f"  CRS: {df.crs}")
        console.print(f"  Geometry type: {df.geometry.geom_type.iloc[0]}")

    console.print("\n  [dim]Columns:[/dim]")
    for col in df.columns[:15]:
        dtype = df[col].dtype
        non_null = df[col].notna().sum()
        console.print(f"    {col}: {dtype} ({non_null:,} non-null)")
    if len(df.columns) > 15:
        console.print(f"    ... and {len(df.columns) - 15} more columns")
