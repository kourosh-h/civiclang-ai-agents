# Third-party licenses

Nothing from these packages is copied into this repository. They are installed by `pip` when you run the
helper agent or the tests, and each one is used under its own license. All of them allow commercial use.
Versions are the ones the tests ran with on 3 Dec 2026.

## Direct dependencies

| Package | Version | License | Used for |
|---|---|---|---|
| [anthropic](https://github.com/anthropics/anthropic-sdk-python) | 2.16.0 | Apache-2.0 | Claude API client (only for the optional model call) |
| [mcp](https://modelcontextprotocol.io) | 2.3.0 | MIT | MCP server and client |
| [pydantic](https://github.com/pydantic/pydantic) | 2.14.4 | MIT | Input validation of tool arguments |
| [pytest](https://docs.pytest.org/en/latest/) | 9.2.0 | MIT | Tests (development only) |

## Installed with them

| Package | Version | License |
|---|---|---|
| [annotated-types](https://github.com/annotated-types/annotated-types) | 0.8.0 | MIT |
| [anyio](https://github.com/agronholm/anyio) | 4.16.0 | MIT |
| [attrs](https://github.com/python-attrs/attrs) | 26.1.0 | MIT |
| [cffi](https://github.com/python-cffi/cffi) | 2.1.1 | MIT-0 |
| [click](https://github.com/pallets/click/) | 8.5.1 | BSD-3-Clause |
| [cryptography](https://github.com/pyca/cryptography) | 51.0.0 | Apache-2.0 OR BSD-3-Clause |
| [docstring_parser](https://github.com/rr-/docstring_parser) | 0.18.0 | MIT |
| [h11](https://github.com/python-hyper/h11) | 0.16.0 | MIT |
| [httpcore2](https://github.com/pydantic/httpx2) | 2.17.0 | BSD-3-Clause |
| [httpx2](https://github.com/pydantic/httpx2) | 2.17.0 | BSD-3-Clause |
| [idna](https://github.com/kjd/idna) | 3.20 | BSD-3-Clause |
| [iniconfig](https://github.com/pytest-dev/iniconfig) | 2.3.1 | MIT |
| [jiter](https://github.com/pydantic/jiter/) | 0.19.0 | MIT |
| [jsonschema](https://github.com/python-jsonschema/jsonschema) | 4.26.0 | MIT |
| [jsonschema-specifications](https://github.com/python-jsonschema/jsonschema-specifications) | 2025.9.1 | MIT |
| [mcp-types](https://modelcontextprotocol.io) | 2.3.0 | MIT |
| [opentelemetry-api](https://github.com/open-telemetry/opentelemetry-python/tree/main/opentelemetry-api) | 1.45.3 | Apache-2.0 |
| [packaging](https://github.com/pypa/packaging) | 26.4 | Apache-2.0 OR BSD-2-Clause |
| [pluggy](https://github.com/pytest-dev/pluggy) | 1.7.0 | MIT |
| [pycparser](https://github.com/eliben/pycparser) | 3.12 | BSD-3-Clause |
| [pydantic_core](https://github.com/pydantic/pydantic) | 2.50.5 | MIT |
| [Pygments](https://pygments.org) | 2.21.0 | BSD-2-Clause |
| [PyJWT](https://github.com/jpadilla/pyjwt) | 2.15.1 | MIT |
| [python-multipart](https://github.com/Kludex/python-multipart) | 0.0.34 | Apache-2.0 |
| [referencing](https://github.com/python-jsonschema/referencing) | 0.37.0 | MIT |
| [rpds-py](https://github.com/crate-py/rpds) | 2026.9.1 | MIT |
| [sniffio](https://github.com/python-trio/sniffio) | 1.3.1 | MIT OR Apache-2.0 |
| [sse-starlette](https://github.com/sysid/sse-starlette) | 3.7.1 | BSD-3-Clause |
| [starlette](https://github.com/Kludex/starlette) | 1.10.0 | BSD-3-Clause |
| [truststore](https://github.com/sethmlarson/truststore) | 0.10.5 | MIT |
| [typing-inspection](https://github.com/pydantic/typing-inspection) | 0.4.5 | MIT |
| [typing_extensions](https://github.com/python/typing_extensions) | 4.16.0 | PSF-2.0 |
| [uvicorn](https://uvicorn.dev/) | 0.55.0 | BSD-3-Clause |


## Tools used only to make the screenshots

These tools ran on the author's computer to take and convert the pictures. None of them is part of the
repository or needed to run it.

| Tool | Version | License |
|---|---|---|
| [Node.js](https://nodejs.org) | 22.23.5 | MIT |
| [Playwright](https://playwright.dev) | 1.63.0 | Apache-2.0 |
| [Chromium](https://www.chromium.org) | as bundled with Playwright | BSD-3-Clause and others |
| [Pillow](https://python-pillow.org) | 13.0.0 | MIT-CMU (HPND) |
| [FFmpeg](https://ffmpeg.org) | 6.1.1 | LGPL-2.1 or later (GPL for some builds) |

## Services and tools named in the docs

| Item | License or terms | Where |
|---|---|---|
| [Mermaid](https://github.com/mermaid-js/mermaid) diagrams | MIT, rendered by GitHub | docs |
| [GitHub Actions](https://docs.github.com/actions) `actions/checkout`, `actions/setup-python`, `actions/setup-node` | MIT | `.github/workflows/ci.yml` |

## Node.js for the AI filter tests

The AI filter in `guards/ai-filter/` and the site safety layer in `guards/site-safety/` are plain JavaScript and its tests use the test runner built into
[Node.js](https://nodejs.org) (MIT), version 22. No npm packages are installed.

## Inkwell for Mac

The Mac app's code is not in this repository. It uses only the parts below besides its own code.

| Item | Version | License |
|---|---|---|
| Swift, AppKit, WebKit, Security (Keychain) | Swift 5, macOS 13 or newer | Part of macOS and Xcode, under Apple's terms |
| [Young Serif](https://github.com/noirblancrouge/YoungSerif) font | as shipped in the app | SIL Open Font License 1.1 |
| [Public Sans](https://github.com/uswds/public-sans) font | as shipped in the app | SIL Open Font License 1.1 |

## Screenshots

The screenshots show the CivicLang product. Fonts, icons and other third-party assets inside the product are
listed with their licenses on the live site's Sources page.
