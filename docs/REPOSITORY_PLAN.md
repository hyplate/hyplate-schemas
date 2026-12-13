# hyplate-schemas: repository plan

> **Update:** the legacy `hypschemas` code (package, tests, CI workflow) has been lifted and shifted into this repository and renamed to `hyplate-schemas` (import `hyplate_schemas`). Statements below that say no code exists, or that `hypschemas` is preserved separately, describe the state before that move. See the root [README.md](../README.md) for the package.

The common data language of Hyplate. It defines records crossing ingestion, knowledge, intelligence, measurement and API boundaries so services do not invent incompatible copies.

## Status and delivery scope

This repository was recreated as part of the owner-requested 19-repository structure. It currently contains setup documentation. Application code, the planned directories below, automated test suites and deployment pipelines are **not implemented** unless separately present and documented. Repository creation and a successful documentation push do not mean a product is live.

| Item | Plan |
| --- | --- |
| Architecture group | Shared libraries |
| Deliverable numbers | 15 |
| First delivery phase | P1 |
| Planned implementation | Python (Pydantic) |
| Intended runtime or distribution | Library (git tags) |
| Coordination owner | Hyplate Database |
| Current visibility | Private, by explicit owner decision |

The repository specification lists this unit as **private**. The owner's current instruction keeps every repository private, including units intended for eventual public release. No licence or publication permission is implied.

## Responsibilities and planned contents

Record models for every type; generates JSON Schema and TypeScript types on release.

The following is a **proposed content map**, not a claim that these directories already exist. It makes the repository boundary concrete; a scoped implementation brief may refine the layout.

| Planned path | What it will contain |
| --- | --- |
| `src/hyplate_schemas/` | Pydantic v2 records for articles, outlets, entities, stories, spans, provenance and service events |
| `schemas/` | Generated JSON Schema and type-generation inputs |
| `tests/fixtures/` | Shared valid and invalid examples, Unicode offsets and compatibility cases |
| `migrations/` | Contract migration notes for breaking releases |

## Interfaces and dependencies

Related repositories: [hyplate-common](https://github.com/hyplate/hyplate-common), [hyplate-db](https://github.com/hyplate/hyplate-db), [hyplate-api](https://github.com/hyplate/hyplate-api), [hyplate-api-client-ts](https://github.com/hyplate/hyplate-api-client-ts).

Shared records come from `hyplate-schemas`; services exchange versioned contracts rather than copying each other's private implementation. Generated API clients follow the OpenAPI contract owned by `hyplate-api`. Model and dataset artifacts belong in their approved Hugging Face repositories, not as large or confidential files in Git history. Dependencies listed here are architectural relationships, not packages already installed.

## Boundaries

Owns record definitions and validation, not database access, crawling, model inference or HTTP routing. Existing hypschemas is preserved; adopting its code requires a separate reviewed migration.

Legacy repositories under the organisation remain preserved. This repository's creation does not rename them, migrate their code, replace their stored data or prove compatibility with them.

## First delivery milestone

Specify phase-one records and prove round-trip validation and generated-type compatibility. Breaking changes require a major version and migration notes.

Before implementation starts, agree the relevant specification baseline, inputs and outputs, failure behaviour, owner and acceptance criteria. Later-phase work remains backlog even though its repository exists.

## Development and verification

Clone the repository for documentation review:

```sh
git clone https://github.com/hyplate/hyplate-schemas.git
cd hyplate-schemas
```

There is no supported application install, run, test or deployment command yet. Do not infer a working package or service from the planned stack. When implementation is commissioned, replace this statement with verified prerequisites, configuration examples and commands that actually work.

Python work follows the supplied Python 3.12, `uv`, Ruff, typing and pytest conventions. TypeScript work follows strict typing and the shared UI/API-client contracts. Apply those conventions only where relevant to this repository. Running services must implement `/health`, `/info`, `/metrics` and versioned operational events; content and library repositories do not need fake server endpoints.

Verification must cover this unit's own contracts and the milestone above, including negative/error cases. Keep secrets, private test splits, production data and private feedback out of Git. Use synthetic or rights-approved fixtures; do not make live network calls merely by importing a library.

## Review, release and project references

Changes should be scoped, reviewable and documented. Shared package breaking changes require versioning and migration notes. Production deployment, model promotion, public content and score releases have their own approvals. Hyplate measures language rather than intent; published scores must be deterministic, traceable and supported by evidence. Never publish individual-journalist scores or present LLM drafts as measured results.

This repository's default branch is `main`. Branch protection, runnable CI, access-team enforcement and application deployment are not claimed by this README; consult the repository settings and delivery evidence. The coordinator maintains shared guidance in [hyplate-platform/agent-context](https://github.com/hyplate/hyplate-platform/tree/main/agent-context), including the [current 19-repository map](https://github.com/hyplate/hyplate-platform/blob/main/agent-context/REPOSITORIES.md).

Source baseline for these repository responsibilities: **Product Scope v1.7**, **GitHub Repository Structure v1.2**, **Internal Deliverables Specification v1.3**, **API Endpoint Catalogue v1.3**, **Design Specification v1.0**, and the supplied domain briefs. Original documents remain in the owner's project workspace. These documents define the plan; remaining technical decisions and implementation approvals are recorded separately.

## Current repository structure

The owner has selected the earlier 19-repository setup, with every new repository prefixed `hyplate-`. References to later products or retired repositories describe deferred architecture, not repositories currently provisioned. The original 30-repository specification is historical context; the latest owner instruction controls this setup.

The root `.gitignore` includes `.env`, `.venv/`, `.vscode/`, `**.ruff_cache/` and `**__pycache__/`, as requested. No application or publication is started by this reset.
