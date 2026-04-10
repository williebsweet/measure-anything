# measure-anything

An Agent Skills library that operationalizes Douglas Hubbard's *How to Measure Anything* (3rd Edition) framework into composable, individually-invocable skills for Claude Code and compatible agent clients.

## What It Does

Helps you make better decisions by systematically reducing uncertainty around "immeasurable" business concepts -- employee engagement, product-market fit, acquisition risk, operational efficiency -- through calibrated estimation, decomposition, value-of-information analysis, and Monte Carlo simulation.

## Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) for package management
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) or a compatible agent client

## Installation

```bash
git clone https://github.com/williebsweet/measure-anything.git
cd measure-anything
uv sync
```

## Quickstart

Start with calibration training to establish your estimation baseline:

```
/calibration-trainer
```

Then begin a measurement project:

```
/measurement-definition
```

Or use the guided workflow:

```
/measure
```

## Available Skills

| Skill | Status | Description |
|-------|--------|-------------|
| `calibration-trainer` | Done | Train and assess your uncertainty estimation accuracy |
| `measurement-definition` | Planned | Define what to measure by clarifying the decision it supports |
| `decomposition` | Planned | Break a measurement problem into observable components |
| `prior-estimation` | Planned | Estimate uncertainty ranges for each component |
| `value-of-information` | Planned | Calculate whether further measurement is worth the cost |
| `measurement-design` | Planned | Design a practical measurement approach |
| `monte-carlo-sim` | Planned | Run Monte Carlo simulations with sensitivity analysis |
| `bayesian-update` | Planned | Update estimates after collecting new data |
| `measure` | Planned | Guided workflow orchestrating all skills |

## Attribution

The methodology implemented in this library is based on Douglas W. Hubbard's
*How to Measure Anything: Finding the Value of "Intangibles" in Business*
(3rd Edition, Wiley, 2014). Calibration training questions in the question bank
include items adapted from supplementary materials provided with the book.

This project is an independent implementation and is not affiliated with or
endorsed by Douglas Hubbard or Hubbard Decision Research.

## Design

See [DESIGN.md](DESIGN.md) for the full specification.

## License

Apache-2.0
