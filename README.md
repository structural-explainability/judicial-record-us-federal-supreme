# judicial-record-us-federal-supreme

[![Repo](https://img.shields.io/badge/repo-GitHub-black?logo=github)](https://github.com/structural-explainability/judicial-record-us-federal-supreme)
[![Tooling](https://img.shields.io/badge/python-3.15%2B-blue?logo=python)](./pyproject.toml)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg)](./LICENSE)

[![CI](https://github.com/structural-explainability/judicial-record-us-federal-supreme/actions/workflows/ci-python.yml/badge.svg?branch=main)](https://github.com/structural-explainability/judicial-record-us-federal-supreme/actions/workflows/ci-python.yml)
[![Links](https://github.com/structural-explainability/judicial-record-us-federal-supreme/actions/workflows/links.yml/badge.svg?branch=main)](https://github.com/structural-explainability/judicial-record-us-federal-supreme/actions/workflows/links.yml)
[![Dependabot](https://img.shields.io/badge/Dependabot-enabled-brightgreen.svg)](https://github.com/structural-explainability/judicial-record-us-federal-supreme/security)

> Implementation repository for accountable judicial records from the Supreme Court of the United States.

## Overview

The United States Federal Supreme Court judicial record implementation
produces accountable judicial records for selected decisions of the
Supreme Court of the United States.

This repository applies the shared requirements defined by:

- `accountable-record-spec`
- `judicial-record-spec`

It produces export bundles intended to be checked by:

- `se-verification-judicial-record`

This repository is an implementation corpus.
It does not define the Accountable Record contract,
the Judicial Record domain profile, or the verifier check set.

The repository answers questions like:

- How can a real Supreme Court case be represented as an accountable judicial record?
- What source records support each record?
- What claims, holdings, citations, dependencies, and later-treatment records are declared?
- What provenance is preserved?
- What interpretation remains external?
- What export bundle is produced for verification?
- What does the verifier report about the exported record?

The repository supports inspection, contestation, audit, and continued use
of judicial records under persistent disagreement.

## Purpose

The purpose of this repository is to produce real, checkable judicial
record examples for selected Supreme Court cases.

The implementation preserves separations among:

- source records
- source spans
- case identity records
- claims
- holdings
- citations
- declared dependencies
- later treatment
- provenance
- explanations
- curator notes
- verifier outputs

The repository helps test whether the Accountable Record and Judicial Record
specifications are usable against real judicial materials.

It also provides concrete export bundles that can be checked by the
judicial-record verifier.

This repository does not determine what a case means.
It does not decide whether a legal claim is correct, binding, legitimate,
authoritative, or normatively justified.

It records and exports the structures needed for inspection.

## Versioning and Stability

Current versions are pre-v1.

This repository is being developed alongside:

- `accountable-record-spec`
- `judicial-record-spec`
- `se-verification-judicial-record`

During this phase, dependencies may track main branches while the
specifications, export bundle shape, and verifier checks are being tested
against real records.

v1 will commit to:

- the repository structure for this jurisdictional implementation
- the selected record corpus included in the release
- export bundles for included records
- verifier reports for included records
- source and provenance documentation
- compatibility with stable versions of the relevant specs and verifier

v1 does not claim:

- comprehensive Supreme Court coverage
- authoritative legal interpretation
- legal correctness
- precedential analysis
- replacement of legal research systems
- closure over later treatment
- closure over domain disagreement

## Extension Policy

Extension is permitted through additional curated records, additional source
records, or additional jurisdictional implementation repositories.

Any extension MUST:

- preserve conformance with `accountable-record-spec`
- preserve conformance with `judicial-record-spec`
- preserve the separation of source, claim, holding, dependency,
  provenance, explanation, and interpretation
- identify source records explicitly
- declare source spans when available
- distinguish citations from dependencies
- distinguish holdings from broader claims
- distinguish later treatment from source authority
- keep curator interpretation external to the record authority
- produce export bundles suitable for verification
- remain neutral with respect to legal correctness, authority,
  legitimacy, obligation, enforcement, and normative judgment

Additional jurisdictions should be implemented in separate repositories
following the established naming convention.

Examples:

- `judicial-record-us-federal-supreme`
- `judicial-record-us-missouri-supreme`
- `judicial-record-us-federal-appellate-8th`
- `judicial-record-eu-cjeu`

## Scope

This repository defines and maintains:

- selected Supreme Court case records
- source metadata for selected cases
- normalized source records when appropriate
- case-level record files
- claim records
- holding records
- citation records
- dependency records
- later-treatment records
- provenance records
- export bundles
- verifier reports
- methodology notes for this jurisdictional implementation

This repository does NOT define:

- the general Accountable Record contract
- the general Judicial Record specification
- the judicial-record verifier
- a comprehensive corpus of Supreme Court decisions
- legal advice
- binding legal interpretation
- precedent-ranking logic
- automated legal reasoning
- legal authority, legitimacy, obligation, or enforcement
- replacement for CourtListener, official reporters, court records,
  legal databases, or legal research systems

## Relationship to Other Work

- This repository implements `judicial-record-spec`.
- `judicial-record-spec` specializes `accountable-record-spec`.
- `accountable-record-spec` operationalizes Structural Explainability
  constraints for accountable record systems.
- `se-verification-judicial-record` checks export bundles produced by
  judicial-record implementations.
- This repository provides real Supreme Court records for verifier testing.
- Other jurisdictional repositories may implement the same domain profile
  for other courts or legal systems.
- `se-admin` may maintain registry metadata for this repository and related
  implementation repositories.

## Clarifying Statement

This repository defines accountable judicial records, not legal correctness.

A judicial record in this repository preserves the structures needed to inspect
how a case record was assembled, what sources it refers to, what claims and
holdings were declared, what dependencies were recorded, what later treatment
was observed, and what provenance supports the record.

The repository does not decide whether a legal claim is true, binding,
legitimate, authoritative, enforceable, or correctly interpreted.

It exists so that judicial records can remain inspectable across disagreement,
reinterpretation, citation, later treatment, and time.

## Current Corpus

Current initial records:

- `brown-v-board-of-education-1954`
- `schuette-v-coalition-2014`

Candidate records may be tracked in:

- `data/records/us-federal-supreme/CASE_SELECTION.md`

The initial corpus is intentionally small.
The goal is to produce complete, inspectable, verifier-checkable records.

## Repository Contents

- [README.md](./README.md) - Repository overview
- [DECISIONS.md](./DECISIONS.md) - Design decisions and rationale
- [METHODOLOGY.md](./METHODOLOGY.md) - Record construction methodology
- [MANIFEST.toml](./MANIFEST.toml) - Repository identity and contract metadata
- [CITATION.cff](./CITATION.cff) - Citation metadata
- [LICENSE](./LICENSE) - Licensing terms
- [AGENTS.md](./AGENTS.md) - Agent guidance
- [CLAUDE.md](./CLAUDE.md) - Claude-specific guidance
- [docs/](./docs/) - Documentation
- [data/sources/](./data/sources/) - Source metadata and source materials
- [data/records/](./data/records/) - Curated case records
- [data/exports/](./data/exports/) - Verifier-facing export bundles
- [data/reports/](./data/reports/) - Verifier reports
- [src/](./src/) - Python package for local validation and export generation
- [tests/](./tests/) - Tests and fixtures
- [scripts/](./scripts/) - Helper scripts

## Command Reference

<details>
<summary>Show command reference</summary>

### In a machine terminal

Open a machine terminal where you want the project:

```shell
git clone https://github.com/structural-explainability/judicial-record-us-federal-supreme

cd judicial-record-us-federal-supreme
code .
```

### In a VS Code terminal

```shell
uv self update
uv python pin 3.15
uv lock --upgrade
uv sync --extra dev --extra docs --upgrade

# install git hooks once per clone
uvx pre-commit install

# autofix and manual fix issues
git add -A
uvx pre-commit run --all-files
# repeat if changes were made
git add -A
uvx pre-commit run --all-files

# list available records
uv run judicial-record-us-federal-supreme list-records

# build export bundles
uv run judicial-record-us-federal-supreme build-exports

# run local validation
uv run judicial-record-us-federal-supreme validate-local

# run verifier reports
uv run judicial-record-us-federal-supreme run-verifier

# do chores
uv run python -m pyright
uv run python -m pytest

# save progress
git add -A
git commit -m "update"
git push -u origin main
```

</details>

## Citation

[CITATION.cff](./CITATION.cff)

## License

[MIT](./LICENSE)

## Manifest

[SE_MANIFEST.toml](./SE_MANIFEST.toml)
