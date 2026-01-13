"""Data acquisition module for downloading NCEA datasets."""

import zipfile
from pathlib import Path

import httpx
from rich.console import Console
from rich.progress import (
    BarColumn,
    DownloadColumn,
    Progress,
    TaskID,
    TextColumn,
    TransferSpeedColumn,
)

from ncea_etl.catalog import CATALOG, Dataset, DatasetFile
from ncea_etl.config import ensure_directories, settings

console = Console()


class DownloadError(Exception):
    """Raised when a download fails."""

    pass


def _get_download_url(dataset: Dataset, filename: str) -> str:
    """Construct the download URL for a Defra dataset file."""
    from urllib.parse import quote

    # Use agrimetrics file ID if available (for Defra platform downloads)
    file_id = dataset.agrimetrics_id or dataset.id
    # Defra file management open endpoint (public access, no auth required)
    return (
        f"{settings.defra_base_url}/file-management-open/data-sets"
        f"/{file_id}/files/{quote(filename)}"
    )


def _download_with_progress(
    url: str,
    dest_path: Path,
    progress: Progress,
    task_id: TaskID,
) -> None:
    """Download a file with progress tracking."""
    with httpx.stream(
        "GET",
        url,
        timeout=settings.download_timeout,
        follow_redirects=True,
    ) as response:
        response.raise_for_status()

        total = int(response.headers.get("content-length", 0))
        progress.update(task_id, total=total)

        with open(dest_path, "wb") as f:
            for chunk in response.iter_bytes(chunk_size=settings.chunk_size):
                f.write(chunk)
                progress.update(task_id, advance=len(chunk))


def download_file(
    dataset: Dataset,
    file: DatasetFile,
    output_dir: Path | None = None,
    extract: bool = True,
) -> Path:
    """Download a single file from a dataset.

    Args:
        dataset: The dataset containing the file.
        file: The file to download.
        output_dir: Directory to save to (defaults to raw data dir).
        extract: If True, extract zip files after download.

    Returns:
        Path to the downloaded (or extracted) file.
    """
    ensure_directories()
    output_dir = output_dir or settings.raw_dir / dataset.id

    output_dir.mkdir(parents=True, exist_ok=True)
    dest_path = output_dir / file.filename

    if dest_path.exists():
        console.print(f"[dim]File already exists: {dest_path}[/dim]")
        return dest_path

    url = _get_download_url(dataset, file.filename)
    console.print(f"[blue]Downloading:[/blue] {file.filename}")

    with Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        DownloadColumn(),
        TransferSpeedColumn(),
        console=console,
    ) as progress:
        task_id = progress.add_task(file.filename, total=None)

        try:
            _download_with_progress(url, dest_path, progress, task_id)
        except httpx.HTTPStatusError as e:
            dest_path.unlink(missing_ok=True)
            raise DownloadError(
                f"HTTP {e.response.status_code} downloading {file.filename}"
            ) from e
        except httpx.RequestError as e:
            dest_path.unlink(missing_ok=True)
            raise DownloadError(f"Request failed for {file.filename}: {e}") from e

    if extract and dest_path.suffix == ".zip":
        extract_dir = output_dir / dest_path.stem
        console.print(f"[blue]Extracting:[/blue] {dest_path.name}")
        with zipfile.ZipFile(dest_path, "r") as zf:
            zf.extractall(extract_dir)
        console.print(f"[green]Extracted to:[/green] {extract_dir}")
        return extract_dir

    console.print(f"[green]Downloaded:[/green] {dest_path}")
    return dest_path


def download_dataset(
    dataset_name: str,
    output_dir: Path | None = None,
    extract: bool = True,
) -> list[Path]:
    """Download all files for a dataset.

    Args:
        dataset_name: Name from the catalog (e.g., 'river_surveillance_network').
        output_dir: Directory to save to (defaults to raw data dir).
        extract: If True, extract zip files after download.

    Returns:
        List of paths to downloaded files/directories.
    """
    if dataset_name not in CATALOG:
        available = ", ".join(CATALOG.keys())
        raise KeyError(f"Unknown dataset: {dataset_name}. Available: {available}")

    dataset = CATALOG[dataset_name]
    console.print(f"\n[bold]Dataset:[/bold] {dataset.name}")
    console.print(f"[dim]{dataset.description}[/dim]\n")

    if not dataset.files:
        console.print(
            f"[yellow]No direct download files configured for {dataset_name}.[/yellow]"
        )
        if "download_portal" in dataset.metadata:
            console.print(
                f"[blue]Visit:[/blue] {dataset.metadata['download_portal']}"
            )
        return []

    paths = []
    for file in dataset.files:
        try:
            path = download_file(dataset, file, output_dir, extract)
            paths.append(path)
        except DownloadError as e:
            console.print(f"[red]Error:[/red] {e}")

    return paths


def discover_dataset_files(dataset_id: str) -> dict:
    """Fetch metadata about a dataset from the Defra platform.

    This queries the dataset page to discover available files.
    Useful for datasets not yet in the catalog.
    """
    url = f"{settings.defra_base_url}/dataset/{dataset_id}"
    console.print(f"[blue]Fetching metadata:[/blue] {url}")

    try:
        response = httpx.get(url, timeout=30, follow_redirects=True)
        response.raise_for_status()
        return {
            "url": url,
            "status": "success",
            "note": "Parse HTML to extract file links (not implemented)",
        }
    except httpx.HTTPError as e:
        return {"url": url, "status": "error", "error": str(e)}
