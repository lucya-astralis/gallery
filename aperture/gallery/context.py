# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright © 2026 lucya.systems — https://lucya.systems
"""What every gallery response shares.

The templates and their globals, the request's language, the public base URL,
and the CORS JSON helper the API answers with.
"""

from __future__ import annotations

import json
from functools import partial

from fastapi import Request
from fastapi.responses import JSONResponse

from .. import brand, branding, config, i18n, scanner, templating, theme
from ..runtime import settings


# Every route that hands out a derived or configured FILE (thumbs, previews,
# originals, album fonts and icons, wallpapers, brand assets, the generated
# theme sheets) sends this. A year is safe because none of those URLs is
# ambiguous: a photo URL carries the photo's content stamp (see PLAIN_PHOTO
# below), and the generated ones carry a `?v=` stamp derived from the source
# file's mtime, so a change produces a different URL rather than a stale hit. HTML is the exception and
# gets no-store — see the security_headers middleware in gallery/app.py.
IMMUTABLE = {"Cache-Control": "public, max-age=31536000"}

# The photo routes are the exception to "keyed on the photo's own path": a
# photo replaced under the same name keeps its path. So the pages ask for
# them with the photo's version stamp (`?v=`, scanner.media_url), and only
# those URLs are immutable. A plain one — an old bookmark, an embed built
# before stamps, a photo not hashed yet — is kept an hour at most, so a
# replaced photo shows through it the same day.
PLAIN_PHOTO = {"Cache-Control": "public, max-age=3600"}


def photo_cache(v: str | None) -> dict:
    """The Cache-Control a /thumb/, /preview/ or /full/ answer gets."""
    return IMMUTABLE if v else PLAIN_PHOTO


# ----- language (EN / DE / JP) -------------------------------------------
# The site is served in three languages. The `lang` cookie (set via the
# nav selector -> /lang/{code}) wins; first-time visitors fall back to
# their Accept-Language header, then English. Album descriptions live in
# per-language markdown files (album_en.md / album_de.md / album_jp.md,
# see albums.album_description); UI strings come from i18n.py.
def request_lang(request: Request) -> str:
    # gallery.cfg `translations = off`: one language for everyone, whatever
    # the cookie or the browser asks for
    if not config.site_translations():
        return config.site_language()
    cookie = (request.cookies.get("lang") or "").strip().lower()
    if cookie in i18n.LANGS:
        return cookie
    accept = request.headers.get("accept-language", "").lower()
    for part in accept.split(","):
        code = part.split(";", 1)[0].strip()[:2]
        if code == "de":
            return "de"
        if code == "ja":
            return "jp"
        if code == "en":
            return "en"
    return config.site_language()


def _i18n_context(request: Request) -> dict:
    """Per-request template context: `t('key')` translates into the active
    language, `lang`/`html_lang` drive the selector and <html lang=…>, and
    the localized month_label overrides the app-wide default for the
    album-card date chips."""
    lang = request_lang(request)
    ground = request.cookies.get("theme", "system")
    ground = ground if ground in ("system", "light", "dark") else "system"
    return {
        "lang": lang,
        "theme": ground,
        "theme_next": {"system": "light", "light": "dark", "dark": "system"}[ground],
        "html_lang": i18n.HTML_LANG[lang],
        # empty when gallery.cfg turns translations off: no selector at all
        "langs": [
            {"code": code, "label": i18n.LANG_LABELS[code], "active": code == lang}
            for code in i18n.LANGS
        ] if config.site_translations() else [],
        "t": partial(i18n.t, lang),
        "month_label": partial(i18n.month_label, lang),
        "date_label": partial(i18n.date_label, lang),
        # Who this archive belongs to (gallery.cfg — see aperture/branding.py).
        # Per request rather than a template global because one of its values,
        # the meta description, is localized.
        "brand": branding.site_brand(lang),
        # Nebula's identity tint (gallery.cfg `palette`), as <html data-palette>.
        "palette": config.site_palette(),
    }


# ----- request facts ------------------------------------------------------
def public_base_url(request: Request) -> str:
    if settings.public_base_url:
        return settings.public_base_url
    return str(request.base_url).rstrip("/")


def is_mobile_request(request: Request) -> bool:
    """Phone detection for the welcome_mobile/_desktop split. MDN's
    recommended heuristic: 'Mobi' anywhere in the User-Agent — catches
    iPhones and Android phones; Android tablets (no 'Mobi') and iPads in
    desktop mode deliberately get the desktop feed."""
    return "mobi" in request.headers.get("user-agent", "").lower()


def json_cors(payload, max_age: int = 300, vary: str | None = None) -> JSONResponse:
    resp = JSONResponse(payload)
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Cache-Control"] = f"public, max-age={max_age}" if max_age > 0 else "no-store"
    if vary:
        # language-dependent payloads (descriptions, stats, EXIF labels) must
        # not be served to another language out of a shared cache
        resp.headers["Vary"] = vary
    return resp


# ----- templates ----------------------------------------------------------
templates = templating.make_templates(templating.WEB_DIR, context_processors=[_i18n_context],
                                      first="templates_facet" if settings.frontend == "facet" else None)
templates.env.globals["frontend"] = settings.frontend
templates.env.globals["wears_nova"] = theme.wears_nova

templates.env.globals["app_version"] = brand.VERSION

# Who BUILT the gallery. Fixed, config-free, and the counterpart to the
# per-request `brand` context (the OPERATOR's name, logo and links) that
# _i18n_context injects above.
templates.env.globals["vendor"] = brand.CONTEXT
templates.env.globals["public_base_url"] = public_base_url
templates.env.globals["site_font"] = theme.site_font
templates.env.globals["site_bg"] = theme.site_bg
templates.env.globals["theme_css_url"] = theme.theme_css_url
# /thumb/, /preview/ and /full/ addresses with the photo's version stamp
templates.env.globals["media_url"] = scanner.media_url


def tile_tint(img) -> str:
    """A photo's two strongest colours ("#7e5843 #b79779"), from the palette
    the scan stored: a tile shows them while its thumbnail is on its way or
    being decoded, instead of a grey box. Empty when the photo has none."""
    raw = img.get("palette") if hasattr(img, "get") else None
    try:
        pal = json.loads(raw) if isinstance(raw, str) else (raw or [])
        cols = [str(c[0]) for c in pal[:2]]
    except (ValueError, TypeError, IndexError, KeyError):
        return ""
    cols = [c for c in cols if c.startswith("#") and len(c) in (4, 7) and all(x in "0123456789abcdefABCDEF" for x in c[1:])]
    return " ".join(cols)


templates.env.globals["tile_tint"] = tile_tint
