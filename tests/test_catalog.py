"""Tests for the dataset catalog."""

import pytest

from ncea_etl.catalog import CATALOG, DatasetType, get_dataset, list_datasets


def test_catalog_not_empty() -> None:
    """Catalog should contain datasets."""
    assert len(CATALOG) > 0


def test_get_known_dataset() -> None:
    """Should retrieve known datasets by name."""
    ds = get_dataset("river_surveillance_network")
    assert ds.name == "River Surveillance Network"
    assert ds.dataset_type == DatasetType.FIELD_OBSERVATION


def test_get_unknown_dataset_raises() -> None:
    """Should raise KeyError for unknown datasets."""
    with pytest.raises(KeyError):
        get_dataset("nonexistent_dataset")


def test_list_all_datasets() -> None:
    """Should list all datasets."""
    datasets = list_datasets()
    assert len(datasets) == len(CATALOG)


def test_list_datasets_by_type() -> None:
    """Should filter datasets by type."""
    field_datasets = list_datasets(DatasetType.FIELD_OBSERVATION)
    assert all(d.dataset_type == DatasetType.FIELD_OBSERVATION for d in field_datasets)

    spatial_datasets = list_datasets(DatasetType.SPATIAL)
    assert all(d.dataset_type == DatasetType.SPATIAL for d in spatial_datasets)


def test_dataset_has_required_fields() -> None:
    """All datasets should have required fields."""
    for name, ds in CATALOG.items():
        assert ds.id, f"{name} missing id"
        assert ds.name, f"{name} missing name"
        assert ds.description, f"{name} missing description"
        assert ds.dataset_type, f"{name} missing dataset_type"
        assert ds.defra_dataset_url.startswith("https://"), f"{name} bad URL"
