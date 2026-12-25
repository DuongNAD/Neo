import io
import json
from datetime import date

import pytest

from neo_timeline import weather
from neo_timeline.places import MOUNTAIN, Place
from neo_timeline.weather import Hour, cold_fit, fog_fit, load, rain_fit

SPOT = Place("a", "Núi A", 21.1, 105.4, 1000, MOUNTAIN, 1)
DAY, TODAY = date(2026, 12, 23), date(2026, 12, 24)


def block(**changes):
    hourly = {name: [10.0] * 24 for name in weather.HOURLY} | {"weather_code": [3] * 24} | changes
    return {"hourly": hourly}


@pytest.fixture
def server(monkeypatch):
    calls = []

    def answer(request, timeout):
        calls.append(request.full_url)
        return io.BytesIO(json.dumps(block()).encode())

    monkeypatch.setattr(weather.urllib.request, "urlopen", answer)
    return calls


def test_past_day_is_fetched_once_then_read_from_cache(server, tmp_path):
    assert len(load(DAY, [SPOT], tmp_path, TODAY)["a"]) == 24
    load(DAY, [SPOT], tmp_path, TODAY)
    assert len(server) == 1
    assert "N%C3%BAi" not in server[0]  # chỉ gửi toạ độ, không gửi tên


def test_today_is_not_cached_because_the_day_is_not_over(server, tmp_path):
    load(TODAY, [SPOT], tmp_path, TODAY)
    assert not list(tmp_path.iterdir())


def test_missing_numbers_are_dropped_instead_of_filled_in():
    assert weather._hours(block(temperature_2m=[None] * 24)["hourly"]) == [None] * 24


def test_fits_move_in_the_right_direction():
    def hours(temperature=15.0, humidity=70.0, rain=0.0, code=3):
        return [Hour(12, temperature, humidity, rain, 100, code)]

    assert cold_fit(hours(temperature=8)) > 0.9 > 0.1 > cold_fit(hours(temperature=30))
    assert fog_fit(hours(humidity=99)) > 0.7 > 0.1 > fog_fit(hours(humidity=70))
    assert fog_fit(hours(code=45)) > 0.9
    assert rain_fit(hours(rain=5)) > 0.9 > 0.1 > rain_fit(hours())
