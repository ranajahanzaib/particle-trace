"""Tests for bounded, real ColliderML dataset ingestion."""

import sys
from types import ModuleType

import pytest

from particle_trace.dataset import DatasetLoader


class Frame:
    def __init__(self, rows):
        self.rows = rows

    def to_dicts(self):
        return self.rows


def test_event_row_lists_are_unzipped_and_aligned():
    rows = DatasetLoader._unpack_event_row(
        {"event_id": 7, "particle_id": [101, 102], "pdg_id": [13, 22], "energy": 2.0}
    )
    assert rows == [
        {"particle_id": 101, "pdg_id": 13, "energy": 2.0},
        {"particle_id": 102, "pdg_id": 22, "energy": 2.0},
    ]


def test_event_row_rejects_misaligned_lists():
    with pytest.raises(ValueError, match="Misaligned object columns"):
        DatasetLoader._unpack_event_row({"event_id": 4, "particle_id": [1, 2], "energy": [3.0]})


def test_official_loader_joins_collections_by_event_id(monkeypatch):
    calls = {}

    def load_tables(config):
        calls.update(config)
        return {"request": config}

    def collect_tables(_tables):
        return {
            "particles": Frame([{"event_id": 12, "particle_id": [99], "pdg_id": [13]}]),
            "tracker_hits": Frame([{"event_id": 12, "particle_id": [99], "x": [1.5]}]),
            "calo_hits": Frame([]),
            "tracks": Frame([]),
        }

    package = ModuleType("colliderml")
    core = ModuleType("colliderml.core")
    core.load_tables = load_tables
    core.collect_tables = collect_tables
    hf_download = ModuleType("colliderml.core.hf_download")
    hf_download.DownloadSpec = lambda **kwargs: kwargs
    download_calls = []
    hf_download.download_config = lambda spec, out_dir: download_calls.append((spec, out_dir))
    monkeypatch.setitem(sys.modules, "colliderml", package)
    monkeypatch.setitem(sys.modules, "colliderml.core", core)
    monkeypatch.setitem(sys.modules, "colliderml.core.hf_download", hf_download)

    events = DatasetLoader().load_events(2)

    assert calls["max_events"] == 2
    assert calls["dataset_id"] == "CERN/ColliderML-Release-1"
    assert len(download_calls) == 4
    assert [spec["config"] for spec, _ in download_calls] == [
        "ttbar_pu0_particles",
        "ttbar_pu0_tracker_hits",
        "ttbar_pu0_calo_hits",
        "ttbar_pu0_tracks",
    ]
    assert len(events) == 1
    assert events[0]["event_id"] == 12
    assert events[0]["particles"] == [{"particle_id": 99, "pdg_id": 13}]
    assert events[0]["tracker_hits"] == [{"particle_id": 99, "x": 1.5}]
    assert events[0]["calo_hits"] == []

