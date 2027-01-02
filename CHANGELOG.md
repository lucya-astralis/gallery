# Changelog

Every release aperture has had, newest first. The number lives in exactly one
place in the code — `VERSION` in `aperture/brand.py` — and this file is the
only place that says what it means; the rules are in
[README → Versions](README.md#versions).

`MAJOR.MINOR.PATCH`, read as a promise to whoever runs it:

* **MAJOR** — the program is a different shape than it was. Read the entry
  before upgrading.
* **MINOR** — something new to see or to set. Drop-in unless the entry has a
  **Before you upgrade** line, which is where a required step is named.
* **PATCH** — fixes, refactors, docs, tests. Nothing new to learn.

An entry is written in the same commit that earns it, so the version and the
notes are never one commit apart.

---

## 3.5.0 — 2027-01-02

**A trip that is over looks back.** Until now the trip dashboard stayed on a
countdown of zeros, with Japan's clock and today's weather running on.

* Once the last stop has ended (`trips.is_over`, by Japan's clock) the
  dashboard shows what the trip came to: days, legs, side trips, photos.
  Every stay says how long it was, pictures are larger, and the route and
  the map wear the album's colour. Clock, weather and flight numbers go, and
  the page no longer asks for the weather or ticks every second.
* `/api/album/…` adds `over`, `days` and `count` to `trip`, and `days` to
  each stop and side trip.
* A folder the trip's cards already lead to is not listed again under
  *Folders*.
* Two or more featured albums fill the row; the label on an album's reel is
  readable on every photo, and is not repeated under it.

## 3.4.0 — 2026-11-20

**The gallery on Facet 1.8: Nova with depth.** The backdrop behind the
public pages is the same Nova in the gallery's or the album's colour, now
drawn with depth: a soft light at its edge, a bright edge on each shard, a
halo round the main line and a fine grain, so the long falls no longer band.
It stays still, as before; nothing moves under the glass bar.

* `static/f/facet.css` and `static/f/facet.js` are Facet 1.8 (they were
  1.6), with the font paths pointing at `/static/fonts/` as before. This
  brings Facet 1.7's data figures along; the gallery does not use them yet.
* `static/f/gallery.css` derives Nova's new light, edge and halo from the
  accent, like the rest of Nova, so an amber album has amber light.
* The console is unchanged (still Nebula).

## 3.3.0 — 2026-11-20

**A security release.** Everyone running Aperture should take it: the first
item below let anything that reaches the console's port in without a
password.

**Before you upgrade:** if your console runs WITHOUT a password and you open
it by a host name (`nas.local:8090`, `aperture.lan:8090`), list that name in
`APERTURE_HOSTS` (comma-separated, no port) or set a password. Loopback and
addresses typed as an IP keep working as they are; with a password nothing
changes. New passwords need 12 characters; an existing one keeps working.

* **Console: no way past the door through the Host header.** The guard asked
  `request.url.path` whether a route was open, and Starlette built that from
  the Host header, so `Host: x/login?` opened every route, read and write,
  without a session or a CSRF token (CVE-2026-48710). The guard now checks
  the path the router dispatches on, a Host header that is not a name or an
  IP is a 400, and Starlette is at 1.10.0.
* **Console without a password: no DNS rebinding.** It answered any host
  name, so a web page could point its own name at 127.0.0.1 and drive the
  console from the operator's browser. It now answers loopback, IP
  addresses, `APERTURE_HOSTS` and the address it was paired with Lucent at;
  the Lucent connector routes keep checking their own token.
* **Album descriptions carry no markup.** Raw HTML in an `album_*.md` came
  through to the album page and to `/api` (served with CORS `*`). It is now
  shown as text; attributes and link schemes are allowlisted, so no
  `javascript:` or `data:` links and no `{: onclick=… }`.
* **Photos only reach photo decoders.** A `.jpg` that was really another
  format went into that format's decoder. Decoding is limited to JPEG, MPO,
  PNG, WebP, GIF, TIFF, BMP, HEIF and AVIF (`aperture/imaging.py`).
* **Sign-in:** a global ceiling on failed attempts on top of the
  per-address one (50 in 10 minutes, then 60 s), a bounded failure table,
  12 characters for a new password. `X-Forwarded-Proto` is believed only
  from `FORWARDED_ALLOW_IPS`. A non-ASCII CSRF header is a 403, not a 500.
* **Dependencies:** FastAPI 0.165.0, Starlette 1.10.0, python-multipart
  0.0.34, Pillow 13.0.0, pillow-heif 1.8.1, Jinja2 3.1.6, Markdown 3.11.3,
  uvicorn 0.54.0, which together close the advisories against the versions
  this replaces.
* **Build:** the image workflow's actions are pinned to commits.
* **Tests:** `tests/test_security_fixes.py` reproduces each of these. The
  route tests flatten included routers (`tests/_routes.py`), which FastAPI
  now nests, so they check the routes they are meant to check again.

## 3.2.0 — 2026-11-11

**A new gallery, built on Facet from the ground up.** The public pages are
new templates, a new stylesheet and a new script; the routes, the data, the
search, the themes and gallery.cfg are the same. `FRONTEND=nebula` brings
the old pages back while the new ones settle; it will go in a later release.

* **Pages:** welcome with a full-bleed photo reel and the archive's facts;
  albums with featured posters and the archive grid; an album with its reel
  or cover, its facts, sub-albums, tags, sort and day groups; a photo with
  its stage, actions, file, palette, tags and EXIF, and a lightbox (arrows,
  swipe, `f`, Esc); search with filters, facets, colours and the vision
  group; statistics; a 404.
* **No script needed:** the sort menu is a `<details>`, the reshuffle is a
  link, every tile has a real `src`. The script (`static/f/gallery.js`) adds
  the reels' motion, the lightbox and the original-quality swap.
* **Nova, in the gallery's colour.** With no wallpaper configured the
  backdrop is Facet's Nova, tinted by the accent of the gallery or the
  album; a configured wallpaper shows under a veil, light or dark.
* **Kept as building blocks:** the server-drawn charts (`_charts.html`) and
  the trip dashboard (`_trip.html`, `_trip_map.html`, `trip.js`), restyled
  through `static/f/blocks.css`.
* `gallery.cfg faces` (Nebula Mono and icons) still switches the faces.

## 3.1.0 — 2026-11-11

**The gallery wears Facet.** The public pages move from Nebula to Facet, the
design language of lucya.systems' platform; the console stays on Nebula and
is now the tool's own, complete fallback while its settings move to Lucent.

* **Light and dark, same rank.** Every colour token is a `light-dark()` pair;
  the page follows the system, and the new appearance link in the nav pins
  light or dark (a `theme` cookie, like the language: no script, no flash).
* **Pictures keep the dark ground.** The hero reel, the welcome viewfinder,
  the photo stage and the lightbox stay `color-scheme: dark`, so their
  chrome stays white on a photograph in both modes.
* **The accent knows both grounds.** `accent` in gallery.cfg / album.cfg now
  comes out as `light-dark(deep, acc)`: the face already measured against
  white on the light page, the familiar one on the dark.
* **Corners by role.** Cards and photo tiles 8 px, controls 4, menus 12,
  tags and facets as pills. Coloured glows are gone; state is said by fill
  and line.
* Lucent's connector gained albums, tags, short links and the change log
  (see Lucent's CONNECTOR.md §5).

## 3.0.0 — 2026-11-10

The console is called **Aperture** now, and both surfaces speak **Nebula
2.2**. Aperture is the part of aperture an operator works in, so it carries
the product's name; the public half is still the gallery. Nebula 2.0 moved the
language from a console toward a desktop application, and this release follows
it on both sides: the chrome is quieter, the committing button is solid, the
accent keeps state alone, and the page has depth.

**Before you upgrade:** nothing has to change on the day. The variables were
renamed with the surface — `CONSOLE_ENABLED`, `CONSOLE_PORT`, `CONSOLE_BIND`
and `CONSOLE_ALLOW_OPEN` are now `APERTURE_ENABLED`, `APERTURE_PORT`,
`APERTURE_BIND` and `APERTURE_ALLOW_OPEN`, `CONSOLE_HOST` in `.env` is
`APERTURE_HOST`, and the role `APERTURE_ROLE=console` is
`APERTURE_ROLE=aperture`. The old names keep working throughout 3.x (a new
name wins when both are set, and `docker-compose.yml` falls back to the old
ones), and every start logs a warning naming each old one still in use. Rename
them when you next touch the file. `data/console/` keeps its name, so the
password, the audit log and the backups stay where they are. Browsers from
2024 on are the floor now (relative colour, container queries).

**Aperture**

* Every screen, the door, the boot screen, the title, the log lines, the CLI's
  `passwd` and the docs say Aperture where they said console. The bar reads
  *lucya.systems aperture*, the footer *Version 3.0.0*, and System's last
  group is *Aperture* (Password, About). Jobs and pauses it queues are
  recorded `by: aperture`.
* The CLI's own interactive menu keeps the word console: it is the terminal
  one.

**Nebula 2.2, on both surfaces**

* **The interface voice.** Labels, counts, buttons, tabs, badges and the meta
  lines are Space Grotesk 500 in sentence case, one step smaller and in the
  label tone, instead of mono caps tracked wide. The chrome scale moved up to
  match (11.5 / 12.5 / 13 / 14 / 22px) and the caps tracking is gone.
  Measured values take tabular figures; mono stays for what is code: config
  keys as written, paths, file names, hexes, diffs, raw EXIF. The fixed words
  on the welcome viewfinder (`Rec`, `Live view`, `Frame`, `No signal`), the
  trip stamp (`In Kanto`, `T-12 days`) and the feed label (`Curated`,
  `Featured`, `Random`) are written in sentence case too.
* **Buttons.** The one button in a row that commits is a solid `--acc-deep`
  face with a white label; the others are outlined glass with a full `--text`
  label, a `--line-strong` hairline and one row height. The welcome hero's
  call to action keeps its white label on hover instead of flipping to black.
* **The accent keeps state alone.** Section-label glyphs, card-title glyphs
  and the rail's glyphs are mist; the bar's hairline is `--chrome`; a trip
  album's day chip and album-text list markers are neutral. Every tint, ring
  and glow is relative colour (`oklch(from var(--acc) l c h / a)`), so an
  album or site accent retints everything from `--acc` alone. The kind
  palette (`--hue-*`) is defined for avatars, marks and tags.
* **Depth.** Cards and Aperture's panes sit on the page with a contact
  shadow (`--shadow-0`) and rise `--lift` on hover onto `--shadow-1`; the bar
  casts `--shadow-bar` once there is page under it; a dialog pushes the page
  back to `--blur-2`. The wallpaper grid is gone; the ground has a neutral key
  light and a vignette, and in the gallery the picture moves with a slight
  parallax on scroll (off for reduced motion and under Lite). The trip map
  keeps its graticule as its own `--trip-grid`.
* **The platform.** Page changes crossfade with the bar held still; the
  bar's scrolled state is read off a scroll timeline (the gallery's scroll
  listener is only the fallback); Aperture's dialogs and toasts enter through
  `@starting-style`; headings balance their lines and running text avoids a
  last line of one word.
* **Panes answer to their own width.** Aperture's settings stack is a query
  container, and a row drops its control under its prose below 560px of pane
  instead of below a 900px window.
* **The keyboard.** Aperture ships `nebula.js` 2.2.0 verbatim: the section
  tabs are a tablist and every pick-one control (the settings toggles, the
  Library's sort and size, the Albums view's filter and sort) is a radiogroup
  of radios, one tab stop each, with the arrow keys, Home and End inside and
  focus kept across the re-render a pick causes.
* **Forced colours** come last in both sheets, so Windows high contrast mode
  wins over the components and the controls that carry state take
  `Highlight`.
* Both sheets carry `--nebula-version: "2.2.0"`, so the nebula repo's linter
  can say which Nebula they speak.


### Rerelease: Lucent (beta)

**Beta, on the branch `beta/lucent` only.** The same 3.0.0, released again with one addition: Aperture can be paired with
**Lucent**, the new lucya.systems platform that ties the tools together the
way vCenter ties ESXi hosts together. Aperture keeps working on its own: an
Aperture that is not paired behaves exactly as the first 3.0.0 did.

- **Pairing:** `python -m aperture.cli lucent join <lucent-url> <code>` with
  the one-time code from Lucent > Tools; `lucent status` and `lucent leave`
  show and end it. The pairing lives in `DATA_DIR/console/lucent.json`
  (mode 0600) and holds only a SHA-256 of the connector secret.
- **Sign in with Lucent:** the sign-in page offers it once paired, beside the
  operator password, which keeps working. OpenID Connect, authorization code
  with PKCE; the ID token is HS256 with this Aperture's own client secret, so
  checking it needs `hmac` and no new dependency. A session says which door
  opened it: `/api/session` now carries `via` and `who`.
- **Connector API** under `/lucent/v1/` on Aperture's port: `manifest`,
  `status` (photos, archive, indexer, storage) and the actions `scan`,
  `pause`, `resume`. Lucent calls it with the connector secret as a bearer
  token. Actions go through the same control channel as the CLI and are
  audited with `by: lucent`. The contract is CONNECTOR.md in the lucent
  repository.

**Before you upgrade:** nothing. Lucent needs to reach Aperture's port for
status and actions; without a pairing nothing listens for it.

## 2.10.0 — 2026-11-02

**Before you upgrade:** nothing to do, unless you relied on the shipped clip: a
gallery with no `wallpaper =` now shows nova instead. Set `wallpaper =` to keep
a clip of your own; `bg.mp4` and `bg-poster.jpg` no longer ship.

* **The default wallpaper is nova**, the artwork the console wears: the wide
  cut on desktop, the square on phones, turned to the page's accent (site or
  album) through `GET /bg/{name}`. Any `wallpaper` or `wallpaper_mobile` in an
  `album.cfg` or `gallery.cfg` still wins.
* **It gets its own treatment**, because the stock one is set for a photograph:
  full colour, brightness `.95`, a flat dim. `wallpaper_tint` and
  `wallpaper_dim` still override it.
* The two cuts moved to the gallery's `static/bg/`; the console reads them from
  there.

## 2.9.0 — 2026-10-26

**Before you upgrade:** nothing to do.

* **A side trip to Okinawa**, 6–9 Nov 2026 from the Kanto base, with its
  flights (MM 511 NRT 16:25 → OKA 19:55, MM 508 OKA 18:30 → NRT 21:00). Its
  row counts down under the timeline, and the day headers of those four days
  read `Kanto · ↗ Okinawa`. Photos go in `japan_2026/okinawa`.
* **Insets on the route map.** Okinawa lies far south of the map's crop. It is
  drawn the way a map of Japan usually draws it: in a hairline frame in the
  empty Pacific corner, enlarged, and the side trip's dotted route runs into
  it. `tools/generate_trip_map.py` takes a new such region as one `INSETS`
  entry, and the rest of the map's geometry is unchanged.

## 2.8.1 — 2026-10-26

**Before you upgrade:** nothing to do.

* **The trip module, rebuilt to Nebula.** The countdown, the leg cards, the
  side trips and the route map now follow the six rules like the rest of
  the site. The module stays on the same dark ground as the album cards
  beside it, and the map stays on black. The phase lives in the top edge and
  the state marks only, with no colour wash and no glow, and every state
  carries a word or a shape as well as its colour.
* The countdown is set in the mono voice at Nebula's display step, as a
  measured value. Names keep their own case everywhere in the module: the
  stamp reads `IN Kanto`, the map labels `Kansai`, and a side trip's city is
  no longer uppercased.
* The module says each thing once. The top line keeps only the leg count
  and the Japan clock, since the hero right below already shows the name and
  dates and the countdown's sentence names the phase. The countdown, the flight
  date and the day counters are plain type instead of boxed chips, and
  the arrows between the leg cards are gone. On a trip album, the hero no
  longer has its own "Trip" chip above the title.
* Side trips are a labelled list under the timeline now, not a run of
  dashed chips. Each row has the same columns: the leg cards' state dot, the
  place, the date and the counter, with the flights on their own line.
* The weather glyph is tinted warm or cool, never in a leg's state colour. The
  map's caption is translated markup now, not a fixed CSS string, and the
  progress bars carry their value as `--p`, so the module has no `!important`.

## 2.8.0 — 2026-10-25

**Before you upgrade:** nothing to do. Nothing looks different until you
switch it on.

* **Nebula's own faces and icons, behind a switch in the console.** Site →
  Look → `faces` (gallery.cfg `faces = nebula`) dresses both the gallery and
  the console in the faces drawn for the language:
  **Nebula Mono** for every label and readout, **Nebula Wordmark** for the
  wordmark and the welcome screen's big word, and **Nebula Icons** for every
  icon. It takes on the next page, no restart. Unset, `NEBULA_FACES` decides
  for the server, and that is off: every page draws JetBrains Mono,
  Ethnocentric and Font Awesome exactly as before, and none of the new files
  is fetched. `doctor` flags a `faces` that is neither `stock` nor `nebula`.
* On, the chrome's fonts cost 7 KB instead of about 70 KB, and the icons
  5 KB instead of 8 KB. Japanese in a label still falls through to the same
  Noto Sans JP subset, and a face `gallery.cfg` brings with `font = …` still
  wins over the wordmark.
* The markup is the same either way: `nebula-icons.css` names the same
  `fa-*` classes as `fa-icons.css`, generated by the new
  `tools/build_nebula_icons.py`, and a test holds the two to one list. See
  [README → Nebula's own faces](README.md#nebulas-own-faces-nebula_faces).

## 2.7.2 — 2026-10-23

**Before you upgrade:** nothing to do.

* **The Japan album no longer locks up in Safari once you have scrolled
  it.** On a trip album the countdown ticks every second, and each tick
  made WebKit lay out the entire page again — every photo tile you had
  already scrolled past included, since 2.4.3 keeps those rendered, and
  twice over for each flex or grid container between the page and the
  tiles. On 980 photos that was ~100 ms of every second, and every photo
  arriving cost another 60–80 ms. While it lasted, taps went unanswered
  and painted tiles showed as empty boxes; the further down you had been,
  the worse it got. A small album never had enough tiles to notice.
* Every photo tile is now a layout boundary of its own (CSS containment),
  so what happens inside one — its photo arriving, the shimmer, it being
  brought back on screen — is laid out inside it: 0.2 ms instead of
  60–80 ms in WebKit. Tile sizes and positions are unchanged.
* The countdown digits and the JST clock are boundaries too, and the tick
  changes their text in place and only when it has changed (it used to
  rewrite some thirty readouts a second with what they already said):
  0.1 ms a tick instead of ~100 ms. The trip module looks exactly as
  before.

## 2.7.1 — 2026-10-23

**Before you upgrade:** nothing to do.

* **Big albums no longer stall on a far or thin connection.** The photo
  grid used to leave the loading to the browser, which asks only "is this
  tile near the screen?" — so every tile a flick ran past started its
  thumbnail, nothing ever called one off, and the screen you stopped on was
  last in line for a link shared with a few hundred others. On a 980-photo
  album behind a link like Japan → Germany, one flick left 190 thumbnails in
  flight and the stop took 12 s to fill; p90 for a thumbnail was 30 s. That
  was the "it appears, complete, after half a minute".
  The page now decides itself: what is on screen first and at once, then
  reading ahead a few at a time in the direction you scroll, nothing new
  while you flick, and a request whose tile is two screens behind you is
  dropped (and asked for again if you come back). Measured the same way:
  ~1.8 s after a flick, p90 under 2 s, about half the requests. Safari,
  which read ahead by next to nothing and left two to four tiles of every
  screen empty on arrival, now has the next screen ready while you read
  this one. Without script the grid is the plain lazy-loading one it was.
* **Every tile still waiting shows the skeleton sweep, not just the first
  screen's.** Since 2.4.3 only the tiles there on arrival had the class the
  shimmer waited for; everything further down was a plain dark box with no
  sign it was loading. (The shimmer still runs only on screen, and still
  not at all on a slow link.)
* A photo that arrives while its tile is off screen no longer fades in:
  nobody sees it, and each fade is a GPU layer for half a second — a stream
  of them under the finger is the kind of pressure under which iOS Safari
  throws away tiles it had already painted, so scrolling back up found
  photos you had seen as empty boxes.

## 2.7.0 — 2026-10-18

**Before you upgrade:** nothing to do.

* **A mark of its own.** Aperture now has its own mark from the lucya.systems
  brand kit: an aperture closed down, six straight blades in the grammar of
  the lucya wing. It is the console's favicon and stands in its bar and on
  its sign-in card, and it splits on hover as the wing did. The boot screen
  and the footer keep the house's eagle.
* **The unbranded default.** A gallery whose `gallery.cfg` names no `logo`
  now shows that mark instead of the viewfinder brackets. A gallery that
  names its own logo is untouched.

## 2.6.0 — 2026-10-04

**Before you upgrade:** nothing to do. (Sapporo's December photos go into
the existing `japan_2026/hokkaido/sapporo`; 札幌 is already in the JP subset.)

* **Revisits.** A side trip can go back to a region a leg already covered —
  the first one is **Sapporo, 18–20 Dec**, flown from Tokyo. That leg keeps
  its shape, dot and done state on the route map; only the dotted route
  back there is added, and the leg's dot takes the "you are here" pulse
  while you are there. Its photos share the leg's Sapporo album; the day
  headers tell the winter days apart (`KANTO · ↗ SAPPORO`).
* **A side trip's row counts down** like a leg card does — "in 75 days",
  "day 2 of 3", ✓ — and shows a date span when it lasts more than a day.
* **Flights on a side trip** (`flights` in its config): number, airports and
  times, on a line of their own under the row.
* `tools/generate_trip_map.py` now reads the side trips straight from
  `aperture/trips.py` instead of keeping its own copy, and places a new
  side-trip label itself. A new side trip is one entry plus a re-run.
* **Fix:** the Kanto leg — and with it the trip — ended at midnight on
  2 January; it now ends at the flight home, 1 January 10:45 (LH 715, HND),
  like every other leg ends at its departure.
* `python -m aperture.cli trip <album>` shows revisits and flights.

## 2.5.0 — 2026-10-03

**Before you upgrade:** rebuild the JP subset on the server, where
`photos/` is (`python tools/build_jp_subset.py`) — the side trip brings new
kanji (仙台, 東北, 寄り道), and so do Sendai's and Tōhoku's `album_jp.md`.
Until then they show as tofu on the Japanese pages.

* **Side trips.** A trip can now carry excursions that are not legs of their
  own — `side_trips` in `aperture/trips.py`, each with the leg it starts
  from, when it left, arrived and headed back, and an album filed under the
  region it actually lies in. The first one is a day in **Sendai** (Tōhoku)
  from the Kanto base, in `japan_2026/tohoku/sendai`.
* The trip dashboard lists a side trip as a slim row under the timeline,
  linking into its album, with the same upcoming / here / done states as a
  leg. While it runs the status stamp says where you are, and the countdown
  keeps running to the leg's end.
* The route map shows the side trip's region (Tōhoku) a size quieter than a
  stop's, a thin dashed out-and-back from the base, and a small dot; the
  base hands its "you are here" pulse over for as long as you are away.
  Regenerated with `tools/generate_trip_map.py` — the three stops' shapes
  are unchanged.
* Day headers on the days a side trip covers name both:
  `KANTO · ↗ SENDAI`. Counted from the arrival, so a night-time departure
  doesn't file the evening before under it.
* `python -m aperture.cli trip <album>` lists side trips too.

## 2.4.3 — 2026-09-30

**Before you upgrade:** nothing to do.

* **Cards and tiles no longer go missing on a slow connection** — not
  even their placeholder. Every card on a page used to wait, invisible,
  for the scroll observer to say "on screen" before it faded in; on a
  phone that observer is late exactly when the page is busy with the
  thumbnails a slow link trickles in, and a flick scrolled whole rows of
  nothing into view. Only the screenful that is there when the page
  arrives builds up now; every card further down is simply there.
* **Photos already loaded stay there when you scroll back up.** A photo
  tile is still not laid out until the visitor gets near it, which keeps a
  big album's arrival light — but it used to be dropped again as soon as
  it left the screen, and iOS Safari threw the painted photo away with it
  and had to rebuild every tile on the way back. A tile that has once come
  within two screens of the viewport now stays rendered.
* 2.4.1 blamed the shimmer's GPU layers alone; the shimmer is still gone
  from slow links, but it was not the whole story (the sakura petals
  were not either).

## 2.4.2 — 2026-09-27

**Before you upgrade:** nothing to do.

* **Self-watch says what it counted**: the photos check read *15 entries*
  next to a Library of 1195 photos. It lists only the top of the photo tree
  — every round, over whatever share it is on, so it does not walk it — and
  now says so: *reachable · 15 top-level folders*, without the folders a
  NAS keeps for itself (`@eaDir`, `#recycle`) and without stray files.
* The Self-watch card no longer opens on an empty gap while all is well.

## 2.4.1 — 2026-09-27

**Before you upgrade:** nothing to do.

* **Scrolling back up on a slow connection no longer finds the page blank.**
  The skeleton shimmer over a card whose thumbnail is still loading is a GPU
  layer each, and it ran on every card that had not got its image yet — on a
  slow link that is everything scrolled past, 85 at once on a 150-photo
  album and growing with every row. iOS Safari answers that many layers by
  dropping the ones it is not showing, and what it drops first is what was
  already painted: the welcome hero and the album reel came back empty.
  The shimmer now runs only on cards that are on screen (about one
  screenful, ~25), and on a slow link not at all — a plain placeholder
  until the photo arrives.

## 2.4.0 — 2026-09-27

Aperture **watches its own ground** — and when the storage goes away, it says
so instead of falling over.

**Before you upgrade:** nothing to do. The watch is on by default
(`HEALTH_INTERVAL=10`) and so is the failsafe (`FAILSAFE=1`). If an uptime
monitor or a load balancer looks at the gallery, point it at the new
`/healthz`: 200 while it can serve, 503 while it cannot.

* **Self-watch**: every serving process looks at the four directories it
  stands on — photos, data, thumbnails, previews — every ten seconds, and a
  minute apart at what an operator should hear about before a visitor does:
  a volume under 5 % / 1 GiB free, a photo share on SMB/NFS with no periodic
  rescan (it delivers no file events), a public instance that can write the
  photo tree, a `-wal` file that is not being checkpointed, an indexer with
  no heartbeat, a last scan that failed or was held. Every probe runs on a
  thread of its own with a timeout, so a hard NFS mount that *hangs* rather
  than fails does not take the watch down with it.
* **Failsafe**: a NAS that switches itself off at night while the app keeps
  running used to turn every page into a bare *Internal Server Error*. Now,
  after two failed rounds, the gallery answers every request with **503 and
  a page that says what is going on** — in the visitor's language, naming
  the archive, refreshing itself every minute. It is built from memory: no
  template, no font, no file on the way to it, because the disk may be what
  is gone. The API answers 503 JSON, images a bare 503, and `Retry-After`
  tells a CDN or a crawler that this is temporary. A request that trips over
  the storage *between* two rounds (EHOSTDOWN, ESTALE, a disk I/O error from
  sqlite…) gets the same page instead of the 500 and makes the watch look at
  once. It comes back by itself after three good rounds in a row — a NAS
  that is booting answers, stops, and answers again — and the indexer then
  asks for a scan.
* **Nothing is removed while the ground is gone**: scans do not run while
  the storage is down; a scan whose walk could not list a folder (a share
  that went away half-way through) keeps every row instead of reading the
  missing half as deleted; the watcher holds its queue, and looks before it
  forgets a file whose share may simply be gone.
* **Console**: a mark beside the indexer lamp — red *failsafe*, amber *N
  warnings*, nothing while all is well — and a **Self-watch** card on
  System → Indexer with every check, the reason, the last transitions and
  *Check now*. Both follow the live status; a toast says when the storage
  goes and when it comes back.
* **CLI**: `health` looks now, from the CLI's own process, and puts the
  server's view beside it — exit 0 all well, 1 warnings, 2 storage down, so
  a cron job or a script can ask too. `status` carries a *health* line.

## 2.3.0 — 2026-09-25

The console shows the machine **live**.

**Before you upgrade:** nothing to do. Behind a reverse proxy, the console's
`/api/ops/live` is a long-lived response (server-sent events): nginx passes it
as it is (the response says `X-Accel-Buffering: no`), a proxy that buffers
anyway only slows it back down to the old 30-second poll, which stays as the
fallback.

* **Live status**: one stream from the console to the page carries every
  change of the indexer's status the moment it happens — a scan starting,
  how far it is, a pause, a queued job, the end of a scan — instead of a
  poll every 30 seconds that knew nothing of a scan it had not started.
  It follows the session: when that ends (idle, signed out, a new
  password) the stream says so and the page goes to the door, and the
  stream itself never counts as activity.
* **A scan says how far it is**: the indexer publishes its progress about
  once a second — photo 312 of 799, and which one — and, the first time
  vision is switched on, the model download in MB. The lamp in the bar
  reads *scanning 39%*, and both indexer cards (Overview and System) carry
  a bar, the count and the file, while the dot breathes (not for reduced
  motion).
* **Only the moving part moves**: an update swaps the status block of a
  card and nothing around it — an open *Scope, force, a reason*, a
  half-typed album path, the focus all stay where they are.
* **Scans you did not start**: when the periodic scan or the watcher ends
  one that changed something, a line says what (*Scan: 3 indexed ·
  3 thumbnails*), and the Overview recounts.
* System → Vision follows the live status too.

## 2.2.0 — 2026-09-25

**Vision**: the search can look at what is in the pictures. Optional, and off
unless you switch it on.

**Before you upgrade:** nothing to do — vision stays off. To switch it on,
set `VISION=1` (docker-compose: for the gallery and the console alike) and
restart. The next scan downloads the model once (~217 MB into
`DATA_DIR/models`, each file checked against a pinned SHA-256) and reads
every photo, about 40 ms each on a small server; until it has, the search
finds only what it found before. The image gains two small libraries
(onnxruntime, tokenizers), not the model.

* **Search by what is in a photo**: "sunset over the sea",
  "Sonnenuntergang am Meer", "夕日", "red torii gate", "Tempel" find the
  photos that show it, whether or not a name or a tag says so — one
  multilingual model (CLIP ViT-B/32 with a multilingual text side), running
  on this machine; no photo leaves it. A search reads in ~10 ms once the
  model is loaded.
* **Its own group, and one click to leave it out**: those matches show on
  /search under *Looks like “…”*, apart from what the words found by name,
  with a note that they can be wrong (an archive without a cat still has a
  nearest animal). *Search the pictures too* above the results switches
  them off for that search — `vision=off` in the address, kept by every
  facet, chip and sort link on the page.
* **The filters still hold**: a picture search inside `album:`, `date:`,
  `color:` and the rest looks only inside what they allow, and never shows
  a photo the words already found.
* **System → Vision** in the console: on or off, the model, how far the
  scan has read the photos, where the files are — and, when it is off, the
  one line of docker-compose that switches it on. Switched in the
  environment only, never in a file the photo share can write.

## 2.1.1 — 2026-09-25

* **The search opens without a word typed**: the magnifier is the search
  field's own button now — a square segment at its left end, split off by a
  hairline and lifted a step, with a hover and a focus ring. Clicked with the field empty it opens /search browsing
  every photo by its facets — colour swatches first — which used to be
  reachable only by pressing Enter in an empty field, which nobody guesses.
  The field's hint names colours too: *Albums, files, tags, cameras,
  colours*.

## 2.1.0 — 2026-09-25

Colour, in two senses: the photos can be searched by theirs, and the site's
own accent now carries through everything — the palettes, the console and
its backdrop.

**Before you upgrade:** nothing to do. Two columns are added to the index on
start (`colors`, `palette`); the next scan fills them in for every photo
already there, about 10 ms a photo, and until it has, a colour search finds
nothing.

* **Search by colour**: every photo's main colours are read off its
  thumbnail when it is indexed and named — red, orange, yellow, green,
  teal, blue, purple, pink, brown, black, grey, white. `color:blue` (also
  `colour:`, `farbe:blau`, `color:青`, or a hex) works on /search,
  `/api/photos?q=`, the CLI and the console. /search gets a row of colour
  swatches above its facets — so an empty search browses the archive by
  colour — and the photo page a strip of the picture's colours at their
  share of it, each band a link to more photos in that colour. The
  console's Library has the same swatches as a facet and the strip in its
  inspector.
* **The palettes follow the accent**: mist and stardust are kept as
  positions relative to the accent (a fixed lightness ladder, a small
  chroma, the accent's hue plus an offset per kind, in OKLCH), so a green
  site gets a sage mist and a red one a rosé, and an album with its own
  accent turns its palette too. The built-in accent gives exactly the
  colours 2.0.0 had; silver stays neutral.
* **The console wears the site's accent**: gallery.cfg `accent` repaints
  the console as well, door included, and its `nova` backdrop is turned to
  the same hue (greys and blacks stay). Typing a colour under Site → Look
  previews it on the whole console — backdrop and palette cards included —
  before it is saved.
* **About names who stands behind it**: next to the maker, the console's
  About place names **lucya.systems** as the manufacturer and **Nebula**,
  the design language both surfaces wear, with a link to where it is kept.

## 2.0.0 — 2026-09-24

The console, rebuilt around what you came to do: a different shape, the same
files. It is now a set of places with addresses, a Library over every photo
with a real selection, and a tag manager.

**Before you upgrade:** nothing to do. No cfg key, file name, sidecar format
or database column changed, and the gallery itself is untouched — pull,
rebuild, restart. What changes is where things are in the console: albums
are the **Albums** place (no sidecar tree any more), photos and tagging are
the **Library**, and Operations is **System**. Old bookmarks to the console's
root still land on the Overview.

**New**

* **Seven places on a rail**: Overview, Library, Albums, Tags, Site, Links
  and System. They replace the header's five places, the album tree in the
  sidebar and Operations' eleven tabs.
* **Every place has an address**, so Back, a reload and a bookmark land
  where they were: `/library/japan_2026/kansai`, `/albums/berlin_dec_2025`,
  `/system/doctor`.
* **A command palette** (`Ctrl K` or `/`) reaches every place, album,
  setting, tag and action by typing. `Shift Enter` on an album opens its
  photos.
* **Keyboard**: `?` lists the keys, `g` and a letter jumps to a place.
* **Albums is a table**: cover, photos, config and text state per album,
  with a filter, "unwritten" and "with issues" views and three sort orders.
* **The Library** is every photo in one grid, with filters for album, tag
  (and "untagged"), year, camera and status, and the gallery's own search
  grammar (`camera:`, `lens:`, `date:` …) plus `tag:`, `album:` and `is:`.
  Every facet counts what ticking it would give.
* **Selection like a photo tool**: click, Ctrl-click, Shift-click, a lasso
  across the gaps, `Ctrl A` for everything that matches, `Ctrl I` to invert,
  arrow keys with Shift to extend.
* **Tags in one go**: the inspector shows each tag in the selection as
  "on all" or "on 2 of 6" — click the second to put it on the rest. `T`
  jumps to the field; commas add several; recently used tags are one click.
* **Undo for tags**: `Ctrl Z` gives every photo its own earlier tags back,
  `Ctrl Shift Z` redoes.
* **The loupe**: `Space` shows the photo large (the gallery's preview, never
  the original), `←`/`→` step through, `X` picks it.
* **Acting on a selection**: feature or unfeature, make a cover, give a photo
  a pretty link, copy the paths.
* **The Tags place manages the vocabulary**: rename a tag everywhere, merge
  two by renaming one onto the other, delete one from every photo — each
  sidecar backed up and audited. It also points out tags that are probably
  the same one (`tokio` / `tokyo`) with a Merge button.
* **An album's tabs are topics, not files**: Details, Photos, Look, Text,
  Files, Raw file (the Site: Identity, Look, Front page, Footer, Files, Raw
  file). A tab with an unsaved edit carries an amber mark, one with an issue
  a red one; a search in the settings looks through every tab.
* **A setting is a row**: its name in words, the key as the file spells it,
  a line of prose, the control on the right.
* **Review before save**: Save (or `Ctrl S`) shows the exact lines that will
  change as a diff — rendered by the same parser and the same code path the
  save uses — and what the check would still say afterwards.
* **Unsaved edits wait per file**: moving to another album no longer asks
  you to throw them away. The bar's amber mark counts every file with
  something waiting and opens a tray to review, save or discard each.
* **Fixes for what the check finds**: most issues come with a one-click fix
  (remove the unknown line, drop the missing photo from `featured`, use the
  lightened accent), on the file's page and on the Overview. A fix is staged
  like any edit, so it goes through the same review.
* **History for every file the console writes**: the backups each save
  already kept are listed per file, with a diff of what restoring one would
  change and a Restore button. A restore is itself backed up, so it can be
  undone the same way.
* **Upload descriptions as .md files**: an album's **Files** tab takes
  album_en.md / album_de.md / album_jp.md next to icons and fonts, several
  at once; the name says the language (`album_de.md`, `tech-ja.md`). They go
  through the description route, so each write is audited and backed up and
  the old text is one click away under History.
* **Many albums at once**: tick albums in the Albums table and set (or
  remove) one key on all of them, after previewing every file's diff.
* **Saved views** in the Library: name the current filters and apply them
  again with one click (kept in this browser).
* **Activity** in System: every write this console has made, filterable,
  each a click from the file it touched.
* **The Overview reads the archive**: a To do strip (untagged photos,
  albums without text or cfg, what the check found, photos not indexed,
  unsaved files — each a click from where it is done), photos over time as
  a column per month, and ranked bars for albums, tags (with how much is
  tagged) and cameras, every row a click into the Library filtered to it.
* **The gallery's search, like the Library**: `/search` puts a column of
  facets beside the results — album (drilling into sub-albums), tag, year,
  camera — each counting the photos it would leave and linking to the
  search with it added or, when it is on, taken away. With nothing typed it
  browses every photo instead of sending you to /albums. Plain links, so it
  needs no script; on a phone the facets are chips above the results.
* **`tag:` and `album:` in the search grammar** — on /search, `/api/photos?q=`
  and the CLI alike. A tag is matched whole; an album is that folder and
  everything under it.
* **Colour that belongs to Nebula**: kind-icons and charts wear **mist**,
  the silver of the heading gradient leaning toward the accent — on the
  rail, card titles, facts, tabs and the gallery's facets, and in four
  ranked steps on the charts. One family, so nothing competes with the
  accent, which stays for state. **gallery.cfg `palette`** picks between
  three tints from that silver — `mist` (the default), `silver` (neutral)
  and `stardust` (a faint cast per kind) — for the gallery and the console
  alike, under Site → Look, picked from three preview cards that each wear
  their own palette (the kind-icons, a ring's steps, a run of columns);
  picking one repaints the console before you save. Bars and columns fall
  like the headings, light to deep.
* **The Overview is a bento**: one pane of glass, the cards sharing their
  hairlines with no gaps, on a six-column grid — the to-do strip and a slim
  photos-over-time strip across the top, then three cards to a row.
* **Rings on the Overview** where the question is *what share*: how much of
  the archive is tagged, which cameras, which file formats (with what each
  costs on disk). Each ring is one colour family — the glyph hue of what it
  counts, in four steps from light to dark, the largest part lightest, the
  rest one grey — never a hue per slice. Hover a slice or its legend row to
  read it in the middle; click a camera or a format for its photos.
* The bar shows the **indexer's lamp** on every screen.

**Changed**

* An album's editor no longer has a Photos tab; its **Photos** button opens
  the album in the Library.
* **System is eight sections instead of eleven tabs**, in a column: Indexer,
  Storage, Health check, Privacy, Backup, Activity, Password, About.
  *Storage* joins the disk figures and the thumbnail/preview report that
  were two screens; the Indexer drops the counts and statistics the
  Overview already shows and folds scope/force away. *Featured*, *Front
  page*, *Translations* and *Lookup* are gone from the console — their jobs
  moved into the Library, the Site editor, the checks and a photo's new
  **Diagnostics** in the inspector; `python -m aperture.cli` still has all
  of them, and old addresses land on the section that took over. A photo a
  report names now opens in the Library, picked.
* Tags moved out of Operations into a place of their own.

---

## 1.11.3 — 2026-09-23

Both surfaces caught up with the rules Nebula wrote down since 1.11.2.

**Fixed**

* **`hidden` always hides.** One base rule in each sheet now beats every
  component's own `display`, instead of a `[hidden]` line per component —
  anything a script hides is gone from the screen and the tab order, not
  only the handful that had remembered their line.
* **The console's toast reports; it no longer wears the accent.** Its edge
  is grey, a warning finally shows amber instead of falling back to the
  accent, and every toast carries a glyph as well as its colour.
* **The touch target and the door's width are tokens** (`--tap`,
  `--door-w`), and the sign-in button is 44px tall on a desktop too.

**Changed**

* **The console reads less like a terminal.** It now speaks Nebula's two
  voices the way the gallery does: card, group and dialog headings, the
  names in a list of facts, empty states, hints, the save bar's line and
  the toast are sans and sentence case. Mono stays on what is chrome or an
  identifier.
* **Settings are one sheet, not a pile of boxes.** The keys share their
  hairlines, a set key no longer wears an accent edge (being written in the
  file is not a state), and a key is shown as the file writes it:
  `wallpaper_mobile`, never `WALLPAPER_MOBILE`. The same goes for the key
  in a config warning.
* **Reading copy is `--text-dim` at the faintest**, as Nebula's first rule
  asks. Help text, notes and empty states were a step fainter.
* **The toast is Nebula's**: the menu surface, a sentence, a coloured glyph,
  and it sits clear of the save bar.
* Every tracked label takes the tracking paired with its size
  (`--tr-chrome-*`), so there are no hand-typed `em` values left.

---

## 1.11.2 — 2026-09-23

The console's door, held to the Nebula rules written down for it.

**Fixed**

* **A refused sign-in says so without the red.** The error line carries a
  warning glyph in front of the words, so it still reads as a refusal in
  forced colours or to anyone who cannot tell red from grey.
* **Signing in no longer cuts the card off mid-fade.** The page used to move
  on after a fixed 300 ms while the card's fade ran for 450; it now waits for
  the fade to finish, with the fade's own duration as the fallback.

## 1.11.1 — 2026-09-23

The viewer's bar fits a phone.

**Fixed**

* **The lightbox bar on a phone.** It floated as a narrow box in the middle
  of the screen and wrapped into three rows, with Download alone on the last
  one and a dead cell beside the counter. It now spans the screen in two
  rows: the file name on top, the counter, Load original and Download
  side by side below — and once the original is in, Download takes the
  whole row. It also clears the home indicator.
* **Load original keeps its icon.** Opening a photo in the viewer replaced
  the button's whole content with its label and dropped the icon.

---

## 1.11.0 — 2026-09-23

Every gallery says which aperture it runs, and the update check asks
images.lucya.sh.

**Added**

* **`GET /api/version`.** The version this gallery runs, with the date, link
  and one-line summary of its changelog entry — public and CORS-open like the
  rest of the API, and listed in `/api`.

**Changed**

* **The update check asks a gallery, not a file.** The console now reads
  `https://images.lucya.sh/api/version`: the maker's own gallery always runs
  the newest release, so its answer is the latest one. `UPDATE_URL` can point
  at any other aperture's `/api/version` instead.

**Removed**

* **`tools/build_update_manifest.py`** and the uploaded `latest.json` it wrote
  — there is nothing to publish by hand after a release any more.

## 1.10.0 — 2026-09-23

A photo replaced under the same name is picked up as a new picture.

**Added**

* **Every photo is hashed.** The index keeps the SHA-256 of each file. When a
  photo is edited and uploaded again under its old name, the scan (or the
  watcher) sees different bytes, deletes the old thumbnail, preview and full
  JPEG, and builds them again from the new file — also when the upload kept
  the old timestamp, which used to leave the old picture in the gallery for
  good. The same file copied over again is recognised as unchanged and
  nothing is re-encoded.
* **Photo URLs carry a version stamp.** `/thumb/`, `/preview/` and `/full/`
  are asked for with `?v=` plus the start of the hash, on every page, in the
  lightbox and in the API's `urls`. Only a stamped URL is cached for a year,
  so a replaced photo gets a new address and no browser keeps the old one. A
  plain URL still answers, cached for an hour.

**Worth knowing:** nothing to do, but the first scan after the upgrade reads
every photo once to hash it — on a large share over SMB that scan takes as
long as reading the whole library. Later scans only read files whose mtime
or size changed.

## 1.9.0 — 2026-09-20

The location bar reads as a path again.

**Changed**

* **Every step of the trail carries a mark.** *Home* a house, *Albums* a stack
  of photos, a folder its folder — open on the one you are standing in — a
  photo a picture, a search its magnifier. An album with its own emblem
  (`album.cfg` `icon =`) still shows that instead, so the trail is scanned
  rather than read.
* **The trail is grey again.** It used to be accent-purple end to end, which
  said *state* on a line where nothing had any. The steps above you are dim,
  the step you are on is bright, and the accent appears exactly once on the
  row: on the mark of where you are. Tappable is carried by the hairline
  under each label, which lights up on hover.
* **The back button follows it.** Quiet grey on a desktop with the accent on
  the hover border; on a phone it stays a thumb-sized button but is filled
  with glass rather than an accent tint, and the accent comes back on the
  press.
* **On a phone both rows hold one height.** The back button and the trail
  pane share the bar's floor, the way they already matched on a desktop. Every
  step keeps its name here too: a trail of marks alone fits a deep path on one
  line and halves the bar's height, but the path is the one thing on the page
  that has to be unambiguous, so it is allowed to wrap instead.
* **Every measure in the bar comes off a scale.** The route line had picked
  up a hand-typed 14px gap, an 18px and a 20px margin, a 38px and a 40px
  height and two different icon sizes — the exact drift the design language's
  fifth rule exists to stop. It now reads two named measures (the gap, and
  the thumb target both panes share), and the marks sit in one icon box: an
  album's own emblem and a generic glyph measured 12.8px and 14.3px in the
  same slot before, which is what happens when a size has no name.
* **`--fs-ico`.** That icon step is now a token, in all three copies of the
  sheet. It was the value `.92em`, spelled out once in the gallery and once
  in the console — two apps, one number, no way to keep them together.
* **One definition for all five pages.** The bar is a macro now
  (`_pathbar.html`) instead of the same markup copied into the album, photo,
  index, search and statistics templates.

---

## 1.8.0 — 2026-09-15

The console says when there is a newer aperture.

**New**

* **Update notice.** The console asks lucya.sh, at most twice a day, whether a
  newer release exists. When one does, the *Changelog* place gets a dot and
  *Home* a card with the version, its one-line summary and a link to the
  notes. The *Changelog* place always shows the check — up to date, newer
  release, could not ask — with a *Check again* button. Nothing is downloaded
  or installed, and the request carries no version and no identifier. The
  server asks, not the browser, so the console's CSP is unchanged.
* **`UPDATE_CHECK` and `UPDATE_URL`.** `UPDATE_CHECK=0` never asks;
  `UPDATE_URL` reads the answer from somewhere else.
* **`tools/build_update_manifest.py`** writes the file that is published, from
  `VERSION` and the newest entry here.

---

## 1.7.1 — 2026-09-14

The trip timeline shows the trip, not the albums' marks.

**Fixed**

* **No album icons on the trip's leg cards.** A region album's `icon = …`
  (Kansai, Hokkaido, Kanto) was also drawn in front of its name on the trip
  timeline. It still shows on the album's card, hero title and breadcrumb.

---

## 1.7.0 — 2026-09-14

Everything the CLI can do, in the console — and what the thumbnails cost on
disk.

**New**

* **Operations has a tab for every CLI command.** *Overview*, *Doctor*,
  *Derivatives*, *Featured*, *Tags*, *GPS*, *Front page* (the welcome feed
  and the trips), *Lookup* (an album, a photo, a cfg as the app parses it,
  the search), *Translations*, *Export* and *Password*. Each serves the same
  function the CLI renders, so the two cannot disagree. Only `menu`, `help`
  and `term`, which are about the terminal itself, stay in the terminal.
* **What the generated trees cost.** A *Disk* card on the overview, and
  `python -m aperture.cli disk`, show the size and file count of the
  thumbnails, the previews and the HEIC conversions, what that is per photo
  and as a share of the originals, how full each volume involved is, and how
  much of a tier is still in a format it no longer writes (the JPEG
  thumbnails from before WebP, say) — with a way to delete those.
* **The doctor's fixes are buttons.** Rebuilding missing and stale
  derivatives, deleting orphaned files, recomputing the featured flags and
  stripping GPS from the originals are *jobs*: queued on the control channel
  like a scan, run by the indexer, followed in the console with a progress
  bar and a summary. After a doctor run, *What now* offers exactly the jobs
  and scans its findings call for.
* **The archive's statistics on the overview** — date span, largest albums,
  shots per capture month, formats, and whether the index and the disk agree
  — the dashboard `dash` draws, as bars.
* **The config export is a download**, and *resume* can ask for a scan right
  away, like `resume --scan`.
* **The console password can be set and changed in the console.** Changing
  it asks for the current one and ends every session. Removing it is only
  offered where the console may run without one (a loopback bind, or
  `CONSOLE_ALLOW_OPEN=1`) — anywhere else it would stand open until the next
  start and then refuse to start.

**Fixed**

* **`export` works again.** It looked for the metadata folder names in the
  wrong module and failed on every run.

---

## 1.6.1 — 2026-09-14

The folders a NAS keeps for itself stay out of the gallery.

**Fixed**

* **`@eaDir` is not an album.** A Synology writes its own thumbnails of every
  photo into `@eaDir/<photo>/SYNOPHOTO_THUMB_*.jpg`, and because those are
  JPEGs the scan indexed each one as a photo of an album called
  `<album>/@eaDir/<photo>` — in the album list, the search and `/stats`. Such
  folders are now ignored at any depth and in any case: Synology's `@eaDir`,
  `@tmp`, `@sharebin`, `#recycle` and `#snapshot`, QNAP's `@Recycle`,
  `@Recently-Snapshot` and `.@__thumb`, the ones macOS and Windows leave on a
  share, and `lost+found`. The scan no longer walks into them at all, which
  also spares it a round trip per NAS thumbnail on an SMB share; the watcher
  drops their events, `doctor` does not count them, the media routes do not
  serve them, the console does not list them and refuses to write into one.
  The first scan after the upgrade takes the rows that got in out of the
  index; `thumbs --prune --apply` then clears the thumbnails that were built
  for them.

---

## 1.6.0 — 2026-09-13

Search by what a photo was shot with, long lists that open up, unlisted
albums, and the release notes inside the console.

**New**

* **The search reads EXIF.** A word now matches the camera and the lens as
  well as the album, file name and tag, and filters narrow what the words
  found: `camera:x100v`, `lens:"35mm f/2"`, `iso:3200` or a range like
  `iso:800-3200` and `iso:1600-`, `f:2.8` (also typed as `f/2.8` or `ƒ2.8`),
  `mm:35` or `mm:24-70`, and `date:2026`, `date:2026-08`, `date:2026-08-15`
  or `date:2026-08-01..2026-08-20`. A bare date is a date too. Each filter
  shows as a chip under the search header, and a chip leads to the same
  search without it; a filter the search cannot read is struck through and
  ignored instead of emptying the results.
* **EXIF values link to their photos.** On a photo page the camera, lens,
  capture date, aperture, ISO and focal length each open the search for
  every photo that shares them, and so do the bars of the camera, focal
  length, aperture and ISO charts on `/stats`. The same grammar answers `q`
  on `/api/photos` and `python -m aperture.cli search`, which also lists the
  filters it ignored.
* **Long lists open up instead of stopping at "and N more".** The album,
  camera and tag charts on `/stats` show their top rows and put the rest
  behind *+N more*, which opens in place and names every one — the tail used
  to be a single row that added them up. It needs no JavaScript, and a folded
  bar is still as long as its count says against the whole chart. In the
  console, the Doctor report, *Needs attention* and *Unwritten* show their
  first rows and a button for the rest, and a list you opened stays open
  while the home screen refreshes during a scan.
* **Unlisted albums.** `unlisted = true` in an album.cfg takes the album, and
  every album under it, out of every list the gallery draws: `/albums`, the
  sub-album cards of its parent, the search, `/stats`, the welcome screen's
  counts and random feed, and the lists of the JSON API (`/api/albums`,
  `/api/photos`, `/api/showcase`, `/api/shuffle`, `/api/tags`, `/api/stats`).
  A parent shown as a whole collection stops at it, and none of its photos
  becomes a parent's cover. Its page, its photos and a `/s/` link to it keep
  working for whoever has the address, and those pages ask search engines
  not to index them. It is a way to share an album, not a lock. The console
  offers the switch with the album's other basics.
* **A Changelog place in the console**, next to Operations: every release
  this build knows about, the newest open and each older one a click away,
  and which version this build is. It says who makes the software —
  [lucya.sh](https://lucya.sh), with a picture — and links to the code on
  [GitHub](https://github.com/lucya-astralis/gallery).

**Fixed**

* `q` on `/api/photos` no longer treats `%` and `_` as wildcards.

**Before you upgrade**

* The image now carries `CHANGELOG.md`. Rebuild it rather than restarting
  the old one, or the console's Changelog place reports that the notes are
  not part of the build.
* The first start adds five columns to the index and fills them from the
  EXIF it already holds, once; on a library of a few thousand photos that
  takes seconds.

**For maintainers**

* Camera, lens, focal length, aperture and ISO are index columns now
  (`capture.facts`, `db.migrate`), and `aperture/search.py` is the one search
  grammar.
* `stats.collect()` no longer takes `more_label` and `stats.album_rows()` no
  longer takes `other_label`. Rows past a chart's limit are marked `extra`
  (`stats.fold`), and the `bars` / `album_bars` macros take the label of the
  disclosure instead.
* `albums.unlisted_clause()` is the one SQL condition for unlisted albums and
  `albums.is_unlisted()` the one question; a new listing that counts or shows
  photos across albums should use them. A saved `unlisted` shows within two
  seconds, which is how long the answer is kept.
* `brand.REPO_URL`, `brand.MAKER_NAME` and `brand.MAKER_URL` hold the links of
  the Changelog place, which renders the notes on the server at `/api/about`;
  only a `## X.Y.Z — date` heading counts as a release there.
* The test fixture's photos now really carry their capture date, aperture,
  focal length and ISO: Pillow dropped the Exif sub-IFD the fixture wrote,
  so none of those had ever reached the index in a test.

---

## 1.5.1 — 2026-09-13

A scan that finds nothing no longer empties the gallery, and the photo viewer
can be used from the keyboard alone.

**Fixed**

* **An unmounted share no longer wipes the index.** When the photo share is
  not there, a `nofail` mount leaves an empty folder, and the periodic scan
  used to read that as every photo having been deleted — the site went empty
  until the share came back and a scan re-indexed it. A whole-gallery scan
  that finds no photo at all while the index still holds some now changes
  nothing and says so: a warning in the log, `held` in the scan result, and a
  mark in `status`, `scan` and the console's scan readout. `scan --force` is
  the way to clear the index when the gallery really is empty.
* **The fullscreen viewer keeps focus.** Opening it moves focus to its close
  button and makes the page behind it inert, so Tab no longer walks out into
  links that cannot be seen; closing it hands focus back to what opened it.
* **A skip link.** The first Tab on every page offers *Skip to content*, which
  jumps past the header straight into the page.

---

## 1.5.0 — 2026-09-13

The console wears the gallery's icons, and its header folds instead of jumping.

**New**

* **Icons across the console**, from the same Font Awesome subset the gallery
  draws on: the places and actions in the header, every tab, status mark, card
  heading and button, a magnifier in each filter field, and the sign-in door.
  The ✕ ▶ ↑ ↓ ⠿ ↗ → characters that stood in for icons are icons now.

**Fixed**

* **The pane header no longer jumps on scroll.** Past 18px it used to swap to
  a layout 40px shorter, so the page under it lurched, and near that point it
  could flicker between the two. It keeps its height now: the file path slides
  up under the pane's edge as you scroll and comes back down as you return,
  and only the bar's shade and shadow change once content runs under it. The
  title no longer steps down in size.

**For maintainers**

* `tools/build_fa_subset.py` scans the console's templates and scripts too,
  and the console serves the gallery's generated `fa-icons.css`.

---

## 1.4.1 — 2026-09-13

Pretty links move under `/s/`.

**Changed**

* A link is now **`/s/<name>`** instead of `/<name>`. At the root, links and
  the gallery's own pages shared one namespace: every page a later release
  added was a name some link might already use, which 1.4.0 held off with a
  list of reserved names. `/s/` belongs to links alone, so the list is gone —
  `albums`, `stats` and `api` are ordinary link names now — and no future
  page can take over an address that is already printed somewhere.

**Before you upgrade**

* A link handed out as `/<name>` under 1.4.0 is `/s/<name>` now; the old
  address answers 404. `links.cfg` itself does not change.

---

## 1.4.0 — 2026-09-13

Pretty links.

**New**

* **A short address for an album or a photo.** `https://<site>/tokyo` instead
  of `/album/japan_2026/tokyo`, and `/fuji` for one picture. The list is a new
  file, `photos/.gallery/links.cfg` — one `name = target` line per link, in the
  grammar every other cfg file uses — so it lives with the photos, survives a
  rebuild of `data/`, and needs no scan and no restart.
* The console has a fourth place, **Links**: name a link, point it at an album
  (the field completes album paths) or pick a photo, then copy or open the
  address. An album's header and a photo's metadata panel each carry a
  **Link…** button that opens the form already pointing at them. Renaming,
  re-pointing and deleting are there too; every write gets a backup and an
  audit line like any other.
* The gallery answers `/<name>` with a **302 and `no-store`** — never a 301,
  which a browser keeps for good — so a link can be re-pointed later. A name
  that is not a link, or a link whose target has gone, is the ordinary 404.
* **Check all** and `doctor` report a link that would answer 404: a target
  that no longer resolves in the index, a name that is not a link name, a
  name the gallery already uses for a page of its own.

**Before you upgrade**

* Set `PUBLIC_BASE_URL` if you want the console to show and open full
  addresses. Without it the Links screen still works and shows `/name`: the
  console is on its own port and cannot know the address visitors use.

---

## 1.3.0 — 2026-09-12

The door stops being a bare form.

**New**

* The door says **why** you are looking at it. A session that idles out drops
  you there with no explanation, which reads as the tool having thrown you
  out; it now names the reason — timed out, signed out, or twelve hours up.
  The text is chosen server-side from a fixed list and nothing from the query
  string is ever rendered.
* **You land back where you were.** A timeout writes down which screen was
  open and the console restores it once, on the way back in. Signing out on
  purpose deliberately leaves no note — that is a decision to stop.
* A **Caps Lock** warning, and a **Show / Hide** for the password that keeps
  the caret where it was.
* The lockout **counts down**. After three tries the server backs off to five
  minutes; the door printed that number once and then stood there lying about
  it with the button still inviting another go. The button now says how long
  is left and comes back on its own.
* The card carries a hidden `username` field, because one account with no name
  is the shape a password manager cannot file — most will not offer to save
  the credential at all without it.
* The card fades out on the way to the console, instead of the browser
  flashing between two documents. The mark in the card splits on hover the
  way the header's does; it deliberately does not play the boot build.

**Fixed**

* `/login` had a `next` parameter that could only ever carry `/` — the console
  has no router — so it was an open-redirect sink standing open for no
  benefit. Removed.

---

## 1.2.0 — 2026-09-12

The console gets a face of its own.

**New**

* A boot screen. The mark draws itself in one piece at a time, the signal
  drops, and it comes back solid — the same sequence the site's own splash
  plays, at the same timings. It covers the seconds the console spends
  fetching what it needs, it plays **once per browser session**, any click or
  key takes it away, and it is never shown at all to someone whose system
  asks for less motion. Nothing of the tool is visible behind it: the
  backdrop is the room the console already lives in, with the furniture not
  yet in it.
* The logo is markup now, not a picture — inline SVG in the nav, the footer,
  the sign-in card and the boot screen. An `<img>` is a closed document and
  nothing outside it can reach a path; that is what made the mark unable to
  draw itself or to split into colour.
* The mark in the header splits into its two colour flanks on hover and
  snaps back — the animation's own language, in half a second.
* The sign-in card carries the version. Behind a password the footer is not
  reachable, and the version is the first thing to check when the tool
  behaves unlike the notes for it.

**Fixed**

* The sign-in card kept its wordmark on a phone. The rule that drops it is
  about the app bar — two lines of brand text plus a menu handle plus two
  buttons do not fit across 375px — and it was never scoped to it.

---

## 1.1.0 — 2026-09-12

The console stops being a form you land in the middle of.

**New**

* A front door: `/` is a dashboard built out of routes that already existed —
  index state, what the last scan did, the albums, what still needs writing
  about — rather than the first album's editor.
* **Operations** in the console speaks the same language as the home screen:
  the same words for the same states, the same colours, the same readouts.
* The console keeps a log of what it wrote, and tells you which albums have a
  description in which language.
* The sidebar holds one kind of thing: albums. Everything else moved into the
  three entries in the header (Home / Gallery / Operations).

**Changed**

* The CLI is five modules split by what a command does (`aperture/cli/`:
  render, operate, reports, screens, entry) instead of one file, and the
  interactive dashboard draws again.
* `main.py` became layered modules; `settings`, the cfg checks, `static_url`,
  `is_image` and the camera names each have one implementation and one name.
* The console wears the gallery's own fonts and one name per status colour.
* Derivatives are written upright — a photo is indexed the way it is shown.
* An album is required on the console's read routes too, not only the writes.
* `nebula/` is its own repository; this one links it instead of copying it.

**Fixed**

* The runtime's refusal reads correctly when the photo directory is missing.

## 1.0.0 — 2026-09-11

Two programs became one. The gallery and the *Configurator* shipped as one
package, one image and one version, and the number restarted at 1.0 because a
version is a promise about a thing and this was a new thing. (The gallery's
own line had reached 7.2; see *Before 1.0* below.)

**New**

* One `aperture/` package with two surfaces: gallery on `:8000`, console on
  `:8090`. `APERTURE_ROLE` (`all` / `public` / `console`) decides which
  listeners a process opens, and the indexer follows the *public* role, so
  every shape has exactly one writer on the SQLite file.
* The console has a door: a password, a session, and one function that decides
  where a write may land.
* The CLI's operational surface — live state, scan, pause / resume, `doctor` —
  is in the console too, over the same control channel.
* A characterization test net over the public surface.

**Changed**

* One grammar and one registry for what a cfg file may say, which closed two
  drifts the two old validators had been hiding.
* The container runs as uid 10001 and trusts the proxy it is actually behind.

**Before you upgrade**

* The container no longer runs as root: the host directories and any CIFS
  share must be owned by uid 10001 (the image's `chown` never reaches a bind
  mount).
* The console needs a password, or its listener stays closed. That is the
  intended behaviour, not a failure to start.
* Set `FORWARDED_ALLOW_IPS` to the proxy, or forwarded headers are ignored.

---

## Before 1.0

There was a *gallery* (1.0 → 7.2) and a *Configurator*, two programs with two
version lines, neither of them recorded here. They ended at the commit above.
The JSON API did **not** restart with them: its contract is versioned on its
own by `API_VERSION`, and the endpoints kept their shape.
