# Meridian · 2026–2126

Part of the [futures](../) research monorepo.

Open [index.html](index.html) in a modern browser. The portable file contains the Blood WebAssembly module, all three Geist typefaces, maps, forecast inputs, political ballots, research notes, checks and licenses. It runs without a server or network connection. Outbound links open source documents.

- **New frontiers** is the opening illustrated scenario. It deliberately combines breakups, deeper federal unions and conflict overlays. The numbers beside it are the ten-member mean on fixed source geography.
- **Panel borders** in the scenario selector draws the narrower mean-vote political map. Select a member to use that member's individual projections and votes. **2026 borders** holds the starting boundaries fixed. The border rules describe these specific questions only.
- **Conflicts → Play all 11 scenarios** follows hypothetical changes of control across the century. Each scene can also be inspected on its own. Scrub backward or forward, change speed, or use the arrow keys. Each tick is a year. Overlapping episodes switch to the latest start in the tour. Blue and red describe control or competing licensing areas, the white-edged line is the front, and the dashed line encloses the affected administrative areas. All simulated positions are hypothetical. The four additional replays have a dedicated Evidence and alternatives view. New frontiers shows Québec independence in 2072 and a subsequent negotiated Labrador transfer in 2092, with Newfoundland remaining Canadian. It also shows a Russia–Belarus union in 2066 and separation in 2088. These outcomes have no panel probability.
- **Edit borders** lets you transfer a whole source area or a constituent district, including to a new state. Repeat transfers to form a larger state. The latest effective year wins and ties favor the latest edit. Changes are session-only, with undo and JSON download. A location without available subdivisions can move as a whole. No freehand partition of an individual district is supported.
- **Forecasts** compares political judgments, regions, country rankings and member research. Search with **/**. Click an indicator for its unit, member range, observation ledger where available, and annual CSV export.
- **Methodology** explains formulas, eligibility, sources and historical checks. The [findings](research/findings.md) explain how to interpret the results.

## Build

Run these from this directory. Use the official Blood 0.0.23 toolchain, Bun, rsync, Clang and a matching wasm-ld. The local build used Clang 23 and LLD 23. The script honors a project-local linker under .tools/llvm. For a different installation set BLOOD_WASM_LD to the matching executable.

```sh
git clone https://github.com/anomalyco/blood .tools/blood
git -C .tools/blood checkout f69f57afe13fd710f78842f9c62c890c1d4cbb0f
sh .tools/blood/tools/install/install.sh --version 0.0.23
export PATH="$HOME/.blood/bin:$PATH"
bun install --frozen-lockfile
scripts/build.sh verify
bun scripts/audit.js
bun scripts/pack.js
```

[Blood source](src/atlas.blood) implements the model, ui.kit.slider, scenario tabs, playback, speed, layer and member actions, and projection kernels. The upstream ui-preview build stages the package manifest, ui.web.Surface and zero-import frame wrapper. The browser host reads real control IDs, selected flags and values from that frame. The build exposes the three additional calculation exports on the host instance. [Browser code](web/app.js) binds the accessible controls to HTML, projects the UI state, handles keyboard and pointer input, and draws the research views. [Canvas renderer](web/map.js) uses shared TopoJSON arcs and regional masks. The native UI canvas has a per-node limit of 256 strokes and 128 triangles. The map uses browser paths instead of dropping geometry. The web host and examples were also checked against dev d79b8dda8c80d4953a2f749ba93f87660b2c0c1e, which differed in Windows-specific files only under pkg/ui.

## Reproduction

The checked-in normalized inputs and geography are sufficient to rebuild offline after installing dependencies. The source URLs and SHA-256 digests are in [sources](data/sources.json) and [map sources](data/map-sources.json). Original archives are cached under .tools/data on the build machine. Online source URLs may change. Compare hashes before replacing a baseline.

```sh
uv venv --python 3.12 .tools/venv
uv pip install --python .tools/venv/bin/python numpy pillow scipy pyshp playwright
. .tools/venv/bin/activate
# Only for regeneration from the original, hash-matched archives
python scripts/inputs.py
python scripts/validation.py
node_modules/.bin/mapshaper .tools/data/ne_10m_admin_1_states_provinces.shp -filter-fields adm0_a3,gu_a3,name,name_en,region,iso_3166_2 -simplify 12% keep-shapes -o format=topojson quantization=100000 .tools/admin.json
python scripts/geography.py
# Run against the built portable file with /usr/bin/chromium
python scripts/smoke.py
python scripts/replay.py
python scripts/final.py
```

The UN archives use local names Medium.gz and OtherVariants.gz. WDI ZIP names use the indicator codes. Natural Earth ZIP files must be unpacked into the same directory. The Python build prepares public geographic data and statistical inputs. It does not run in the browser. Tests exercise the real Wasm surface in Chromium, including representative forward and reverse control-area changes in every replay. The audit independently recalculates country endpoints and verifies all 101 annual means, with coverage tracked by series.

## Files

- [Political questions and votes](data/ballots.csv) and [raw submissions](research/panel/)
- [Annual world results and five country snapshots](data/forecast.csv), [numerical audit](data/audit.json) and [country anchors](data/anchors.csv)
- [Common protocol](research/protocol.md), [follow-up method](research/review.md), [member checks](research/checks/) and [institutional analysis](research/institutions.md)
- [Panel map](Panel-2126.png), [alternative map](Frontiers-2126.png), [app image](Meridian.png)

## Additional regional cases

The original ballots are frozen. [Four additional scenarios](research/scenarios.json) address the questions raised after elicitation. Open **Conflicts** and choose a region. Use **Evidence and alternatives** to inspect the assumptions and linked sources. The Québec–Labrador replay includes an interactive calculation of the joint chance under your own assumption about a transfer conditional on independence.

- [Québec and Labrador](research/labrador.md) · [2072](Labrador-2072.png) and [2092](Labrador-2092.png)
- [Belarus](research/belarus.md) · [2066](Belarus-2066.png) and [2088](Belarus-2088.png)
- [Armenia and the Aegean](research/caucasus-aegean.md) · sovereignty, transit rights, maritime licensing and the status of islands.

Run `python scripts/settlements.py` after building the app to reproduce the close-ups. It checks the status of Labrador, Québec, Newfoundland and Minsk by hit-testing the rendered map and verifies the conditional probability example. The underlying 4,596 source geometries include a single multipolygon for Newfoundland and Labrador. The renderer uses the existing disconnected polygon parts to give the island group and Labrador separate controls. It preserves their common Canadian statistical baseline.
