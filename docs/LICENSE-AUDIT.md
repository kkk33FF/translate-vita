# License review — 2026-11-30

Source baseline reviewed: `3d183d1` (v0.9.7-alpha.3). Project owner has selected GPL-3.0-only for original software source. This document records limitations, not legal clearance or a certification of past releases.

## Source provenance and compatibility

- Rubi for Vita: `translation-plugin/native-capture/main.c` acknowledges the capture design and includes an import guard closely related to upstream `include/vjo_import.h`. The guard was introduced at upstream revision `8486c97b0fa7e47ea74f4e160e8bb459b0c7d5de`, whose LICENSE is GPL-3.0. The inspected upstream HEAD `c780e80` contains EUPL-1.2; a GPL restoration commit `8da51d7` exists on a separate branch. The precise originally consulted revision remains unverified. Treat the guard conservatively as GPL-covered, preserve attribution and applicable original terms, and investigate any additional upstream material if identified. See `third-party-notices/NOTICE.txt`. No guard changes were made for this license update.
- taiHEN and BearSSL: existing MIT notices retained. Principal Python dependencies reviewed include FastAPI, Uvicorn, Pillow, Requests, cryptography and psutil; no obvious GPLv3 conflict identified in their reviewed versions. Verify exact versions, transitive dependencies, native libraries, runtime exceptions and bundled notices before distributing binaries.
- Font resources: no tracked font files were found. Native build scripts generate UI bitmap labels using Heiti TC and Menlo, including individual ASCII glyphs. Their OS/2 fsType field was zero on the reviewed Mac (macOS 15.3). The [macOS Sequoia license](https://www.apple.com/legal/sla/docs/macOSSequoia.pdf) permits display and printing of content while running macOS and conditions embedding on the font's restrictions. This does not explicitly establish the rights to redistribute reusable bitmap glyphs in a non-macOS application. Runtime subtitle rendering uses host fonts. No font changes were made; redistribution clearance for the generated assets remains unresolved. Review before further binary distribution.
- Screenshots, third-party game content, services and other non-owned materials are not independently relicensed by the project notice.

## Corresponding Source and existing releases

GitHub tags v0.9.6-alpha.2, v0.9.7-alpha.1, v0.9.7-alpha.2 and v0.9.7-alpha.3 have source archives; the three generic Vita binary assets are identical at these tags. This does not prove that all Corresponding Source or required notices are present. Existing tags and binaries are unchanged by this documentation update.

Known build entry points: `requirements-desktop.txt`, `scripts/package_desktop.py`, `.github/workflows/desktop-release.yml`, `install-sdk.sh`, `build-vita.sh`, `translation-plugin/native-capture/build.sh`, `translation-plugin/manager/build.sh`, and `scripts/refresh_desktop_plugin.py`. The public generic native build uses `PSV_DESKTOP=1`; the private build path may embed private connection configuration and must not be published. Exact toolchain/library versions and a clean public native rebuild remain unverified; these references are not a validated complete build recipe.

## Before further binary distribution

- Verify applicable upstream attribution and license terms, including exact native dependencies and font-generated assets.
- Provide complete Corresponding Source, including necessary build scripts and source for covered dependencies unless an applicable exception applies, for each distributed binary version; preserve original notices and supply the GPL text. Review existing release distribution obligations separately.
- Verify actual macOS, Windows and VPK archive contents and required notices. Do not assume a root LICENSE alone cures previous distributions.
- Keep private API keys, tokens, certificates and personal pairing information out of the public source and release assets.

This source-only licensing update does not change software behavior or binaries. No rebuild or hardware test is required to review the text itself; no new binary distribution is authorized or certified by this review.
