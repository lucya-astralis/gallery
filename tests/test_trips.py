# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright © 2026 lucya.systems — https://lucya.systems
"""Trip itinerary: which leg a day is filed under, and side trips riding
along on their base's chip — a new region (Sendai) and a revisit of a leg
already done (Sapporo)."""

from datetime import datetime

from aperture import trips


TRIP = trips.TRIPS["japan_2026"]


def test_day_outside_any_side_trip_is_the_leg():
    assert trips.trip_stop_on(TRIP, "2026-10-01", "en") == "Kanto"
    assert trips.trip_stop_on(TRIP, "2026-08-20", "en") == "Hokkaido"


def test_side_trip_counts_from_arrival_not_departure():
    # left Tokyo at 23:00 the evening before: that evening stays plain Kanto
    assert trips.trip_stop_on(TRIP, "2026-10-02", "en") == "Kanto"
    assert trips.trip_stop_on(TRIP, "2026-10-03", "en") == "Kanto · ↗ Sendai"
    assert trips.trip_stop_on(TRIP, "2026-10-03", "jp") == "関東 · ↗ 仙台"


def test_revisit_rides_on_the_base_leg_every_day_it_covers():
    for day in ("2026-12-18", "2026-12-19", "2026-12-20"):
        assert trips.trip_stop_on(TRIP, day, "en") == "Kanto · ↗ Sapporo"
    assert trips.trip_stop_on(TRIP, "2026-12-21", "en") == "Kanto"


def test_okinawa_rides_on_kanto_from_the_evening_it_lands():
    # MM 511 lands at OKA 19:55 on the 6th, MM 508 leaves on the 9th
    for day in ("2026-11-06", "2026-11-07", "2026-11-08", "2026-11-09"):
        assert trips.trip_stop_on(TRIP, day, "en") == "Kanto · ↗ Okinawa"
    assert trips.trip_stop_on(TRIP, "2026-11-09", "jp") == "関東 · ↗ 沖縄"
    assert trips.trip_stop_on(TRIP, "2026-11-05", "en") == "Kanto"
    assert trips.trip_stop_on(TRIP, "2026-11-10", "en") == "Kanto"


def test_trip_ends_at_the_flight_home():
    assert TRIP["stops"][-1]["end"] == "2027-01-01T10:45:00"
    assert trips.trip_stop_on(TRIP, "2027-01-01", "en") == "Kanto"
    assert trips.trip_stop_on(TRIP, "2027-01-02", "en") is None


def test_side_trips_start_from_a_leg_and_end_after_they_start():
    legs = {s["city"] for s in TRIP["stops"]}
    for side in TRIP["side_trips"]:
        assert side["from"] in legs
        assert side["start"] <= side.get("arrive", side["start"]) < side["end"]


def test_the_trip_is_over_when_the_flight_home_has_left_by_japans_clock():
    at = lambda s: datetime.fromisoformat(s)
    assert not trips.is_over(TRIP, at("2027-01-01T10:44:00+09:00"))
    assert trips.is_over(TRIP, at("2027-01-01T10:46:00+09:00"))
    assert trips.is_over(TRIP, at("2027-01-01T02:46:00+01:00"))      # the same minute in Berlin


def test_a_stay_counts_its_first_and_last_day():
    assert trips._days("2026-08-10", "2026-08-16T14:30:00") == 7
    assert trips._days("2026-10-03T04:00:00", "2026-10-03T21:40:00") == 1


def _trip_page(client, monkeypatch, over):
    """The dashboard on an album the fixture archive has."""
    monkeypatch.setitem(trips.TRIPS, "berlin", {**TRIP, "stops": TRIP["stops"], "side_trips": TRIP["side_trips"]})
    monkeypatch.setattr(trips, "is_over", lambda cfg, now=None: over)
    return client.get("/album/berlin").text


def test_a_trip_that_is_over_looks_back(client, monkeypatch):
    page = _trip_page(client, monkeypatch, True)
    assert "data-over" in page and 'class="g-trip__sum"' in page and "<dd>146</dd>" in page
    for gone in ("data-cd=", "data-trip-clock", "data-stop-wx", "g-flight"):
        assert gone not in page, gone


def test_a_trip_underway_still_counts(client, monkeypatch):
    page = _trip_page(client, monkeypatch, False)
    assert "data-over" not in page and "g-trip__sum" not in page
    for there in ("data-cd=", "data-trip-clock", "data-stop-wx", "g-flight"):
        assert there in page, there
