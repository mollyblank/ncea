"""Taxa transformer - converts eDNA OTU tables to harmonized occurrences."""

from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4

import pandas as pd
from rich.console import Console

from ncea_harmonize.models import DatasetSource, Marker, Taxon, TaxonOccurrence

console = Console()


def parse_nfi_otu_table(
    otu_path: Path,
    marker: Marker,
) -> tuple[list[Taxon], pd.DataFrame]:
    """Parse an NFI eDNA OTU table (wide format).

    OTU tables have taxonomy columns followed by sample columns.
    Each row is an OTU, each sample column contains read counts.

    Args:
        otu_path: Path to OTU table (ODS or CSV).
        marker: Molecular marker (ITS, COI, 18S).

    Returns:
        Tuple of (taxa list, abundance matrix DataFrame).
    """
    console.print(f"[blue]Parsing {marker.value} OTU table:[/blue] {otu_path}")

    # Read file
    if otu_path.suffix == ".ods":
        df = pd.read_excel(otu_path, engine="odf")
    else:
        df = pd.read_csv(otu_path)

    # Identify taxonomy columns (these are the first ~10 columns)
    taxonomy_cols = [
        "NMSeqID",
        "Sequence",
        "Kingdom",
        "Phylum",
        "Class",
        "Order",
        "Family",
        "Genus",
        "Species",
        "IUCN Threat Status",
    ]

    # Add marker-specific columns
    if marker == Marker.COI:
        taxonomy_cols.append("Invasive")

    # Find which taxonomy columns exist
    existing_tax_cols = [c for c in taxonomy_cols if c in df.columns]

    # Sample columns are everything else (start with NCEA_)
    sample_cols = [c for c in df.columns if c.startswith("NCEA_")]

    console.print(f"  Found {len(df)} OTUs, {len(sample_cols)} samples")

    # Extract taxa
    taxa: list[Taxon] = []
    for _, row in df.iterrows():
        taxon_key = str(row.get("NMSeqID", uuid4()))

        # Build scientific name from lowest available rank
        scientific_name = "Unknown"
        for rank in ["Species", "Genus", "Family", "Order", "Class", "Phylum"]:
            if rank in row and pd.notna(row[rank]) and row[rank] != "":
                scientific_name = str(row[rank])
                break

        taxon = Taxon(
            taxon_key=taxon_key,
            scientific_name=scientific_name,
            kingdom=row.get("Kingdom") if pd.notna(row.get("Kingdom")) else None,
            phylum=row.get("Phylum") if pd.notna(row.get("Phylum")) else None,
            taxon_class=row.get("Class") if pd.notna(row.get("Class")) else None,
            order=row.get("Order") if pd.notna(row.get("Order")) else None,
            family=row.get("Family") if pd.notna(row.get("Family")) else None,
            genus=row.get("Genus") if pd.notna(row.get("Genus")) else None,
            species=row.get("Species") if pd.notna(row.get("Species")) else None,
            iucn_status=(
                row.get("IUCN Threat Status")
                if pd.notna(row.get("IUCN Threat Status"))
                else None
            ),
            is_invasive=(
                row.get("Invasive", "").lower() == "yes"
                if pd.notna(row.get("Invasive"))
                else False
            ),
        )
        taxa.append(taxon)

    # Create abundance matrix (OTU x Sample)
    abundance_df = df[["NMSeqID"] + sample_cols].copy()
    abundance_df = abundance_df.set_index("NMSeqID")

    console.print(f"[green]Extracted {len(taxa)} taxa[/green]")
    return taxa, abundance_df


def transform_nfi_occurrences(
    abundance_df: pd.DataFrame,
    sample_info_df: pd.DataFrame,
    site_lookup: dict[str, UUID],
    marker: Marker,
) -> list[TaxonOccurrence]:
    """Transform OTU abundance matrix to occurrence records.

    Args:
        abundance_df: OTU x Sample abundance matrix.
        sample_info_df: Sample metadata with dates and plot IDs.
        site_lookup: Mapping from Plot_ID to site_id.
        marker: Molecular marker.

    Returns:
        List of TaxonOccurrence objects.
    """
    console.print(f"[blue]Transforming {marker.value} occurrences[/blue]")

    # Build sample to plot lookup
    sample_to_plot = dict(
        zip(sample_info_df["Sample_ID"], sample_info_df["Plot_ID"])
    )
    sample_to_date = dict(
        zip(sample_info_df["Sample_ID"], sample_info_df["Sample_Date"])
    )

    occurrences: list[TaxonOccurrence] = []

    # Iterate through abundance matrix
    for taxon_key in abundance_df.index:
        for sample_id in abundance_df.columns:
            abundance = abundance_df.loc[taxon_key, sample_id]

            # Skip zeros and NaN
            if pd.isna(abundance) or abundance == 0:
                continue

            # Get plot ID for this sample
            plot_id = sample_to_plot.get(sample_id)
            if plot_id is None:
                continue

            # Get site_id
            site_id = site_lookup.get(plot_id)
            if site_id is None:
                continue

            # Get sample date
            sample_date = sample_to_date.get(sample_id)
            if pd.isna(sample_date):
                observed_at = datetime.now()
            else:
                try:
                    observed_at = pd.to_datetime(sample_date)
                except (ValueError, TypeError):
                    observed_at = datetime.now()

            occ = TaxonOccurrence(
                occurrence_id=uuid4(),
                site_id=site_id,
                sample_id=sample_id,
                observed_at=observed_at,
                taxon_key=str(taxon_key),
                scientific_name="",  # Will be joined from taxa table
                marker=marker,
                abundance=int(abundance),
                source_dataset=DatasetSource.NFI,
            )
            occurrences.append(occ)

    console.print(f"[green]Created {len(occurrences)} occurrences[/green]")
    return occurrences


def taxa_to_dataframe(taxa: list[Taxon]) -> pd.DataFrame:
    """Convert taxa to DataFrame."""
    records = [t.model_dump() for t in taxa]
    return pd.DataFrame(records)


def occurrences_to_dataframe(occurrences: list[TaxonOccurrence]) -> pd.DataFrame:
    """Convert occurrences to DataFrame."""
    records = [o.model_dump() for o in occurrences]
    df = pd.DataFrame(records)

    # Convert enums to strings
    df["marker"] = df["marker"].apply(lambda x: x.value)
    df["source_dataset"] = df["source_dataset"].apply(lambda x: x.value)

    return df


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
