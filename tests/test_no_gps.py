# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright © 2026 lucya.systems — https://lucya.systems
"""With STRIP_GPS on, /full/ never hands out a photo that says where it was
taken, not even when the original could not be rewritten."""
import io

import pytest
from PIL import ExifTags, Image

from aperture import ops, scanner
from aperture.runtime import settings

XMP = (b'<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
       b'<rdf:Description xmlns:exif="http://ns.adobe.com/exif/1.0/" exif:GPSLatitude="48,8.1N"/></rdf:RDF></x:xmpmeta>')


def _exif():
    exif = Image.Exif()
    exif[ExifTags.Base.Make] = "Camera"            # Pillow writes no EXIF whose main part is empty
    exif.get_ifd(ExifTags.IFD.GPSInfo).update({1: "N", 2: (48.0, 8.0, 7.0), 3: "E", 4: (11.0, 34.0, 30.0)})
    return exif


@pytest.fixture
def place(indexed, photos_dir, monkeypatch):
    monkeypatch.setattr(scanner, "strip_gps_inplace", lambda _p: False)      # as in a read-only folder
    made = []

    def put(name, **how):
        p = photos_dir / "tech" / name
        Image.new("RGB", (300, 200), "red").save(p, **how)
        made.append(p)
        return p
    yield put
    for p in made:
        p.unlink()


@pytest.mark.parametrize("name, how", [("home.jpg", {"exif": True}), ("home.png", {"exif": True}), ("xmp.jpg", {"xmp": XMP})])
def test_a_photo_that_still_has_its_location_goes_out_without(client, place, name, how):
    how = {**how, **({"exif": _exif()} if "exif" in how else {})}
    src = place(name, **how)
    before = src.read_bytes()
    assert scanner.carries_gps(src)
    r = client.get(f"/full/tech/{name}?v=abc")
    assert r.status_code == 200 and r.headers["content-type"] == "image/jpeg"
    assert b"GPSLatitude" not in r.content and "immutable" not in r.headers.get("cache-control", "")
    with Image.open(io.BytesIO(r.content)) as img:
        assert not scanner._has_gps(img.getexif()) and img.size == (300, 200)
    assert src.read_bytes() == before                                          # the original stays as it is
    assert scanner.clean_copy_path(settings.fulls_dir, f"tech/{name}") not in ops.orphan_derivatives()


def test_two_photos_of_one_name_keep_their_own_copies(client, place, photos_dir):
    place("twin.jpg", exif=_exif())
    p = photos_dir / "tech" / "twin.png"
    place("twin.png", exif=_exif())
    Image.new("RGB", (50, 40), "blue").save(p, exif=_exif())
    sizes = [Image.open(io.BytesIO(client.get(f"/full/tech/{n}").content)).size for n in ("twin.jpg", "twin.png", "twin.jpg")]
    assert sizes == [(300, 200), (50, 40), (300, 200)]


def test_a_photo_without_a_location_is_the_original(client, place):
    src = place("clean.jpg")
    assert client.get("/full/tech/clean.jpg").content == src.read_bytes()


def test_switched_off_the_original_goes_out(client, place):
    src = place("home.jpg", exif=_exif())
    object.__setattr__(settings, "strip_gps", False)
    try:
        assert client.get("/full/tech/home.jpg").content == src.read_bytes()
    finally:
        object.__setattr__(settings, "strip_gps", True)
