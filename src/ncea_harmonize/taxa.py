"""Taxa transformer - converts eDNA OTU tables to harmonized occurrences.

This module handles the transformation of wide-format OTU tables
(taxa × samples) into the normalized Taxon and TaxonOccurrence formats.
"""

from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4

import pandas as pd
from rich.console import Console

from ncea_harmonize.models import (
    Taxon,
    TaxonDetectionMethod,
    TaxonOccurrence,
    taxon_to_record,
    occurrence_to_record,
)

console = Console()


# =============================================================================
# Marker Configuration
# =============================================================================

MARKER_CONFIG = {
    "ITS": {
        "detection_method": TaxonDetectionMethod.EDNA_ITS,
        "target_group": "Fungi",
        "abundance_unit": "reads",
    },
    "COI": {
        "detection_method": TaxonDetectionMethod.EDNA_COI,
        "target_group": "Invertebrates",
        "abundance_unit": "reads",
    },
    "18S": {
        "detection_method": TaxonDetectionMethod.EDNA_18S,
        "target_group": "Eukaryotes",
        "abundance_unit": "reads",
    },
}


# =============================================================================
# NFI eDNA Transformer
# =============================================================================


def parse_nfi_otu_table(
    otu_path: Path,
    marker: str,
) -> tuple[list[Taxon], pd.DataFrame]:
    """Parse an NFI eDNA OTU table (wide format).

    OTU tables have:
    - Taxonomy columns (NMSeqID, Kingdom, Phylum, ..., Species)
    - Sample columns (NCEA_ES_*) containing read counts

    Args:
        otu_path: Path to OTU table (ODS or CSV).
        marker: Molecular marker (ITS, COI, 18S).

    Returns:
        Tuple of (list of Taxon objects, abundance DataFrame).
    """
    console.print(f"[blue]Parsing {marker} OTU table:[/blue] {otu_path.name}")

    # Read file
    if otu_path.suffix == ".ods":
        df = pd.read_excel(otu_path, engine="odf")
    else:
        df = pd.read_csv(otu_path)

    console.print(f"  Shape: {df.shape}")

    # Identify columns
    taxonomy_cols = [
        "NMSeqID", "Sequence", "Kingdom", "Phylum", "Class", "Order",
        "Family", "Genus", "Species", "IUCN Threat Status", "Comments",
        "Number of samples in which OTU occurs"
    ]

    # Find which taxonomy columns exist
    existing_tax_cols = [c for c in taxonomy_cols if c in df.columns]

    # Sample columns start with NCEA_
    sample_cols = [c for c in df.columns if c.startswith("NCEA_")]
    console.print(f"  Found {len(sample_cols)} sample columns")

    # Extract taxa
    taxa: list[Taxon] = []
    for _, row in df.iterrows():
        seq_id = str(row.get("NMSeqID", ""))
        if not seq_id:
            continue

        # Determine the lowest rank with a name
        rank = None
        scientific_name = "Unknown"
        for r in ["Species", "Genus", "Family", "Order", "Class", "Phylum", "Kingdom"]:
            if r in row and pd.notna(row[r]) and str(row[r]).strip():
                scientific_name = str(row[r]).strip()
                rank = r.lower()
                break

        # Build properties for eDNA extension
        properties = {
            "edna:sequence_id": seq_id,
            "edna:marker": marker,
        }
        if "Sequence" in row and pd.notna(row["Sequence"]):
            properties["edna:sequence"] = str(row["Sequence"])
        if "Number of samples in which OTU occurs" in row:
            n_samples = row["Number of samples in which OTU occurs"]
            if pd.notna(n_samples):
                properties["edna:n_samples"] = int(n_samples)
        if "Comments" in row and pd.notna(row["Comments"]):
            properties["edna:comments"] = str(row["Comments"])

        taxon = Taxon(
            id=f"{marker}_{seq_id}",
            scientific_name=scientific_name,
            kingdom=row.get("Kingdom") if pd.notna(row.get("Kingdom")) else None,
            phylum=row.get("Phylum") if pd.notna(row.get("Phylum")) else None,
            class_=row.get("Class") if pd.notna(row.get("Class")) else None,
            order=row.get("Order") if pd.notna(row.get("Order")) else None,
            family=row.get("Family") if pd.notna(row.get("Family")) else None,
            genus=row.get("Genus") if pd.notna(row.get("Genus")) else None,
            species=row.get("Species") if pd.notna(row.get("Species")) else None,
            rank=rank,
            iucn_status=(
                str(row.get("IUCN Threat Status"))
                if pd.notna(row.get("IUCN Threat Status"))
                else None
            ),
            is_invasive=(
                str(row.get("Invasive", "")).lower() == "yes"
                if pd.notna(row.get("Invasive"))
                else False
            ),
            extensions=["ncea:edna"],
            properties=properties,
        )
        taxa.append(taxon)

    # Create abundance matrix (just the sample columns with NMSeqID as index)
    abundance_df = df[["NMSeqID"] + sample_cols].copy()
    abundance_df = abundance_df.set_index("NMSeqID")
    # Add marker prefix to index
    abundance_df.index = marker + "_" + abundance_df.index.astype(str)

    console.print(f"[green]  Extracted {len(taxa)} taxa[/green]")
    return taxa, abundance_df


def transform_nfi_occurrences(
    abundance_df: pd.DataFrame,
    sample_info_df: pd.DataFrame,
    site_lookup: dict[str, str],
    marker: str,
) -> list[TaxonOccurrence]:
    """Transform OTU abundance matrix to occurrence records.

    Args:
        abundance_df: Taxon ID × Sample abundance matrix.
        sample_info_df: Sample metadata with dates and plot IDs.
        site_lookup: Mapping from Plot_ID to site UUID.
        marker: Molecular marker (ITS, COI, 18S).

    Returns:
        List of TaxonOccurrence objects.
    """
    console.print(f"[blue]Transforming {marker} occurrences[/blue]")

    marker_config = MARKER_CONFIG.get(marker, MARKER_CONFIG["ITS"])

    # Clean column names in sample info
    sample_info_df.columns = sample_info_df.columns.str.strip()

    # Build lookups from sample info
    sample_to_plot = dict(zip(sample_info_df["Sample_ID"], sample_info_df["Plot_ID"]))
    sample_to_date = dict(zip(sample_info_df["Sample_ID"], sample_info_df["Sample_Date"]))
    sample_to_quadrat = dict(zip(sample_info_df["Sample_ID"], sample_info_df["Quadrat"]))
    sample_to_station = dict(zip(
        sample_info_df["Sample_ID"],
        sample_info_df.get("Surveyor_Station", pd.Series(dtype=str))
    ))

    occurrences: list[TaxonOccurrence] = []
    skipped_no_site = 0
    skipped_no_sample = 0

    # Iterate through abundance matrix
    for taxon_id in abundance_df.index:
        for sample_id in abundance_df.columns:
            abundance = abundance_df.loc[taxon_id, sample_id]

            # Skip zeros and NaN
            if pd.isna(abundance) or abundance == 0:
                continue

            # Get plot ID for this sample
            plot_id = sample_to_plot.get(sample_id)
            if plot_id is None:
                skipped_no_sample += 1
                continue

            # Get site_id
            site_id_str = site_lookup.get(plot_id)
            if site_id_str is None:
                skipped_no_site += 1
                continue

            site_id = UUID(site_id_str)

            # Get sample date
            sample_date = sample_to_date.get(sample_id)
            if pd.isna(sample_date):
                observed_at = datetime.now()
            else:
                observed_at = pd.to_datetime(sample_date)

            # Build extension properties
            properties = {
                "edna:marker": marker,
            }
            quadrat = sample_to_quadrat.get(sample_id)
            if pd.notna(quadrat):
                properties["edna:quadrat"] = str(quadrat)
            station = sample_to_station.get(sample_id)
            if pd.notna(station):
                properties["edna:surveyor_station"] = str(station)

            occ = TaxonOccurrence(
                id=uuid4(),
                site_id=site_id,
                taxon_id=taxon_id,
                sample_id=sample_id,
                observed_at=observed_at,
                detection_method=marker_config["detection_method"],
                abundance=int(abundance),
                abundance_unit=marker_config["abundance_unit"],
                source_dataset="nfi_edna",
                extensions=["ncea:edna"],
                properties=properties,
            )
            occurrences.append(occ)

    console.print(f"[green]  Created {len(occurrences)} occurrences[/green]")
    if skipped_no_site > 0:
        console.print(f"[yellow]  Skipped {skipped_no_site} records (no matching site)[/yellow]")
    if skipped_no_sample > 0:
        console.print(f"[yellow]  Skipped {skipped_no_sample} records (unknown sample)[/yellow]")

    return occurrences


# =============================================================================
# Full NFI Pipeline
# =============================================================================


def transform_nfi_edna(
    sample_info_path: Path,
    its_path: Path | None,
    coi_path: Path | None,
    s18_path: Path | None,
    site_lookup: dict[str, str],
) -> tuple[list[Taxon], list[TaxonOccurrence]]:
    """Transform all NFI eDNA data to harmonized format.

    Args:
        sample_info_path: Path to Sample Information ODS.
        its_path: Path to ITS OTU table (optional).
        coi_path: Path to COI OTU table (optional).
        s18_path: Path to 18S OTU table (optional).
        site_lookup: Mapping from Plot_ID to site UUID.

    Returns:
        Tuple of (all taxa, all occurrences).
    """
    console.print("\n[bold]Transforming NFI eDNA Data[/bold]")

    # Load sample info
    sample_info_df = pd.read_excel(sample_info_path, engine="odf")

    all_taxa: list[Taxon] = []
    all_occurrences: list[TaxonOccurrence] = []

    # Process each marker
    for marker, path in [("ITS", its_path), ("COI", coi_path), ("18S", s18_path)]:
        if path is None or not path.exists():
            continue

        taxa, abundance_df = parse_nfi_otu_table(path, marker)
        occurrences = transform_nfi_occurrences(
            abundance_df, sample_info_df, site_lookup, marker
        )

        all_taxa.extend(taxa)
        all_occurrences.extend(occurrences)

    console.print(f"\n[bold green]Total: {len(all_taxa)} taxa, {len(all_occurrences)} occurrences[/bold green]")
    return all_taxa, all_occurrences


# =============================================================================
# DataFrame Conversion
# =============================================================================


def taxa_to_dataframe(taxa: list[Taxon]) -> pd.DataFrame:
    """Convert taxa to DataFrame for Parquet storage."""
    records = [taxon_to_record(t) for t in taxa]
    return pd.DataFrame(records)


def occurrences_to_dataframe(occurrences: list[TaxonOccurrence]) -> pd.DataFrame:
    """Convert occurrences to DataFrame for Parquet storage."""
    records = [occurrence_to_record(o) for o in occurrences]
    return pd.DataFrame(records)


def save_taxa(df: pd.DataFrame, output_path: Path) -> None:
    """Save taxa to Parquet file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    console.print(f"[green]Saved taxa to:[/green] {output_path}")


def save_occurrences(df: pd.DataFrame, output_path: Path) -> None:
    """Save occurrences to Parquet file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    console.print(f"[green]Saved occurrences to:[/green] {output_path}")
