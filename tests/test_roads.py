import io
import json
from dataclasses import replace

import pytest

from neo_timeline import roads
from neo_timeline.places import MOUNTAIN, Place

NEAR = Place("gan", "Gần", 21.1, 105.4, 1000, MOUNTAIN, 1)
OFFROAD = Place("xa-duong", "Xa đường", 21.3, 105.4, 1000, MOUNTAIN, 1)


@pytest.fixture
def server(monkeypatch):
    calls = []

    def answer(request, timeout):
        calls.append(request.full_url)
        body = {
            "distances": [[0, 40_000, 60_000]],
            "durations": [[0, 3600, 5400]],
            "destinations": [{"distance": 5}, {"distance": 100}, {"distance": 6000}],
        }
        return io.BytesIO(json.dumps(body).encode())

    monkeypatch.setattr(roads.urllib.request, "urlopen", answer)
    return calls


def test_uses_road_distance_and_estimates_places_far_from_any_road(server, tmp_path):
    found = roads.load(21.0, 105.5, [NEAR, OFFROAD], tmp_path)
    assert found["gan"] == (40, 1)
    assert found["xa-duong"] == roads.estimate(roads.distance_km(21.0, 105.5, 21.3, 105.4))


def test_second_run_does_not_call_the_network(server, tmp_path):
    first = roads.load(21.0, 105.5, [NEAR, OFFROAD], tmp_path)
    assert roads.load(21.0, 105.5, [NEAR, OFFROAD], tmp_path) == first
    assert len(server) == 1


def test_request_sends_only_coordinates(server, tmp_path):
    roads.load(21.0, 105.5, [NEAR, OFFROAD], tmp_path)
    assert "105.50000,21.00000;105.40000,21.10000" in server[0]
    assert "Gần" not in server[0] and "gan" not in server[0]


def test_moving_a_place_ignores_the_old_cached_road(server, tmp_path):
    roads.load(21.0, 105.5, [NEAR, OFFROAD], tmp_path)
    roads.load(21.0, 105.5, [replace(NEAR, lat=22.0), replace(OFFROAD, lat=22.1)], tmp_path)
    assert len(server) == 2
