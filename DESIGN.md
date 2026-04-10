# measure-anything: Design & Implementation Specification

## Project Overview

**measure-anything** is a general-purpose Agent Skills library that operationalizes Douglas Hubbard's "How to Measure Anything" (3rd Edition) framework into composable, individually-invocable skills for Claude Code and compatible agent clients.

The library enables users to make better decisions by systematically reducing uncertainty around "immeasurable" business concepts — employee engagement, product-market fit, acquisition risk, operational efficiency — through calibrated estimation, decomposition, value-of-information analysis, and Monte Carlo simulation.

**Target users:** People making company management, product, and investment decisions who need structured methods for quantifying uncertainty and deciding where measurement effort is worth the cost.

**Core design principle:** Every skill is usable at a rough level without prerequisites, but rewards going through the full pipeline with visibly better outputs. The precision of output scales with the precision of input, and the user can see that relationship explicitly.

---

## Repository Structure

```
measure-anything/
├── README.md                              # Project overview, installation, quickstart
├── DESIGN.md                              # This document
├── PLAN.md                                # v2+ roadmap and deferred features
├── LICENSE
├── pyproject.toml                         # Single dependency manifest (uv)
├── .gitignore                             # Includes .measure/
├── .claude/
│   └── skills/                            # Agent skills (auto-discovered by Claude Code)
│       ├── _lib/                          # Shared Python utilities (not a skill)
│       │   ├── __init__.py
│       │   └── script_runner.py
│       ├── measure/                       # Meta-orchestrator
│       │   ├── SKILL.md
│       │   └── references/
│       │       └── workflow-states.md
│       ├── calibration-trainer/
│       │   ├── SKILL.md
│       │   ├── scripts/
│       │   │   └── score_calibration.py
│       │   ├── references/
│       │   │   └── scoring-methodology.md
│       │   └── assets/
│       │       ├── interval_questions.json
│       │       └── binary_questions.json
│       ├── measurement-definition/
│       │   ├── SKILL.md
│       │   └── references/
│       │       └── clarification-chain.md
│       ├── decomposition/
│       │   ├── SKILL.md
│       │   └── references/
│       │       └── decomposition-patterns.md
│       ├── prior-estimation/
│       │   ├── SKILL.md
│       │   └── references/
│       │       └── estimation-heuristics.md
│       ├── value-of-information/
│       │   ├── SKILL.md
│       │   ├── scripts/
│       │   │   └── compute_evpi.py
│       │   └── references/
│       │       └── voi-theory.md
│       ├── measurement-design/
│       │   ├── SKILL.md
│       │   └── references/
│       │       ├── sampling-methods.md
│       │       └── rule-of-five.md
│       ├── monte-carlo-sim/
│       │   ├── SKILL.md
│       │   ├── scripts/
│       │   │   └── run_simulation.py
│       │   └── references/
│       │       └── distribution-fitting.md
│       └── bayesian-update/
│           ├── SKILL.md
│           ├── scripts/
│           │   └── update_posteriors.py
│           └── references/
│               └── conjugate-priors.md
└── tests/
    └── scenarios/
        ├── remote-work-policy/
        │   ├── scenario.md
        │   └── expected_outputs/
        ├── feature-prioritization/
        │   ├── scenario.md
        │   └── expected_outputs/
        ├── churn-reduction/
        │   ├── scenario.md
        │   └── expected_outputs/
        └── acquisition-due-diligence/
            ├── scenario.md
            └── expected_outputs/
```

> **Note:** Skills live under `.claude/skills/` so Claude Code auto-discovers them
> as slash commands. The `_lib/` directory uses a leading underscore to signal it
> is shared code, not a skill.

### Runtime local storage (gitignored)

Created automatically by skills at runtime. Never committed.

```
.measure/
├── calibration.json
├── config.json
├── question_bank/
│   ├── interval_questions.json       # Copied from assets on first run
│   └── binary_questions.json         # Tracks asked/unanked per question
└── projects/
    ├── index.json
    └── {slug}/
        ├── status.json
        ├── definition.json
        ├── decomposition.json
        ├── priors.json
        ├── voi.json
        ├── measurements.json
        └── simulations/
            ├── run_001.json
            └── run_001.png
```

---

## Agent Skills Spec Compliance

All skills follow the [Agent Skills Specification](https://agentskills.io/specification).

### SKILL.md format

Every skill MUST have:

```yaml
---
name: skill-name
description: >
  Max 1024 chars. Describes what the skill does AND when to use it.
  Must include both sequential triggers (when used as part of the
  measure-anything pipeline) and standalone triggers (when invoked
  directly).
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv
metadata:
  author: measure-anything
  version: "1.0"
  family: measure-anything
---
```

### Progressive disclosure

- **SKILL.md body:** Under 500 lines. Core procedure only — the steps the agent follows on every invocation.
- **references/:** Deeper methodology, theory, edge cases. Loaded only when the user requests depth or the skill detects a tier 2+ situation.
- **scripts/:** Deterministic computation. Tested independently. Called by the agent during execution.
- **assets/:** Static resources (question banks, templates, schemas).

### Inter-skill routing

Each skill includes a `## Next Steps` section at the bottom of SKILL.md that names related skills the user might invoke next. Skills suggest but never force routing. Only the `measure` meta-orchestrator actively sequences.

Example pattern:
```markdown
## Next Steps

- If you want to quantify whether measuring this further is worthwhile, use the **value-of-information** skill.
- If you're ready to put ranges on each component, use the **prior-estimation** skill.
- To run the full guided workflow, use the **measure** skill.
```

---

## Design Principles

### 1. Usable rough, rewards depth

Every skill accepts whatever the user gives it. No skill gates on prerequisites. Instead, every skill classifies input quality into tiers and labels its output accordingly:

| Tier | Label | Meaning |
|------|-------|---------|
| **Tier 1 — Rough** | "Directional" | User gave vague inputs, point estimates, or skipped upstream steps. Output is framed as "this suggests X is likely/unlikely." |
| **Tier 2 — Estimated** | "Estimated" | User gave ranges but has no calibration history. Output includes numbers with explicit uncertainty bands. |
| **Tier 3 — Calibrated** | "Calibrated" | User has calibration history, gave ranges informed by the full pipeline. Output is a number with a defensible confidence interval. |

Skills always compute at every tier. The framing of the output changes, not the gating. After giving a rough result, the skill offers the upgrade path: "to sharpen this, I'd need X — want to go deeper?"

### 2. State-aware via filesystem, stateless in logic

Individual skills do not maintain internal state. They read from `.measure/` on invocation and write back on completion. The filesystem is the single source of truth.

### 3. Deterministic computation in scripts, judgment in SKILL.md

Python scripts handle math: calibration scoring, EVPI calculation, Monte Carlo simulation, Bayesian updating. SKILL.md handles interpretation: what the results mean, what to do next, how to frame outputs for the user.

### 4. Decision-first framing

The entry point is always "what decision are you trying to make?" — never "what do you want to measure?" Measurement only matters in the context of a decision. This framing is load-bearing throughout the entire skill library.

---

## Storage Schemas

### `.measure/calibration.json`

```json
{
  "summary": {
    "total_questions_answered": 42,
    "interval": {
      "total": 30,
      "hit_rate": 0.73,
      "target_hit_rate": 0.90,
      "assessment": "overconfident",
      "trend": "improving"
    },
    "binary": {
      "total": 12,
      "brier_score": 0.18,
      "assessment": "slightly_overconfident",
      "trend": "stable"
    },
    "last_session": "2025-01-15T14:30:00Z"
  },
  "history": [
    {
      "session_id": "sess_001",
      "timestamp": "2025-01-15T14:30:00Z",
      "type": "interval",
      "questions": [
        {
          "question": "What is the height of the Eiffel Tower in meters?",
          "answer": 330,
          "user_low": 200,
          "user_high": 400,
          "hit": true
        }
      ],
      "session_hit_rate": 0.80
    }
  ]
}
```

### `.measure/config.json`

```json
{
  "default_decomposition_depth": 3,
  "default_simulation_iterations": 10000,
  "default_confidence_level": 0.90,
  "created_at": "2025-01-15T14:00:00Z"
}
```

### `.measure/question_bank/interval_questions.json`

```json
{
  "questions": [
    {
      "question": "What is the height of the Eiffel Tower in meters?",
      "answer": 330,
      "asked": false
    }
  ]
}
```

### `.measure/question_bank/binary_questions.json`

```json
{
  "questions": [
    {
      "statement": "The Great Wall of China is visible from space with the naked eye.",
      "answer": false,
      "asked": false
    }
  ]
}
```

### `.measure/projects/index.json`

```json
{
  "projects": [
    {
      "slug": "remote-work-policy",
      "name": "Remote Work Policy Impact",
      "decision": "Should we shift to a fully remote work policy?",
      "created_at": "2025-01-15T15:00:00Z",
      "updated_at": "2025-01-16T10:00:00Z",
      "status": "estimated"
    }
  ]
}
```

### `.measure/projects/{slug}/status.json`

Tracks the project's position in the measurement workflow state machine.

```json
{
  "current_state": "estimated",
  "steps": {
    "defined": {
      "completed": true,
      "timestamp": "2025-01-15T15:00:00Z",
      "skipped": false
    },
    "decomposed": {
      "completed": true,
      "timestamp": "2025-01-15T15:30:00Z",
      "skipped": false
    },
    "estimated": {
      "completed": true,
      "timestamp": "2025-01-15T16:00:00Z",
      "skipped": false
    },
    "voi_computed": {
      "completed": false,
      "timestamp": null,
      "skipped": false
    },
    "measurement_designed": {
      "completed": false,
      "timestamp": null,
      "skipped": false
    },
    "measured": {
      "completed": false,
      "timestamp": null,
      "skipped": false
    },
    "updated": {
      "completed": false,
      "timestamp": null,
      "skipped": false
    }
  },
  "skipped_steps": [],
  "tier_overrides": {},
  "version": 1
}
```

### `.measure/projects/{slug}/definition.json`

```json
{
  "version": 1,
  "timestamp": "2025-01-15T15:00:00Z",
  "decision": "Should we shift to a fully remote work policy?",
  "decision_context": "We're a 200-person company currently hybrid. Lease renewal in 6 months.",
  "stakeholders": ["CEO", "VP People", "CFO"],
  "measurand": {
    "label": "Productivity impact of full remote",
    "plain_language": "How much would team output change if everyone worked from home?",
    "observable_consequences": [
      "Sprint velocity changes",
      "Customer ticket resolution time",
      "Revenue per employee"
    ],
    "unit_of_measure": "Percentage change in output per employee",
    "current_assumption": "Most people assume 5-15% decrease"
  },
  "decision_threshold": {
    "description": "If productivity drops more than 10%, we stay hybrid",
    "value": -10,
    "unit": "percent"
  },
  "cost_of_being_wrong": {
    "description": "Wrong decision costs ~$2M/year in either direction (wasted lease or lost productivity)",
    "upside_value": 2000000,
    "downside_value": 2000000
  }
}
```

### `.measure/projects/{slug}/decomposition.json`

```json
{
  "version": 1,
  "timestamp": "2025-01-15T15:30:00Z",
  "tree": {
    "id": "root",
    "name": "Productivity impact of full remote",
    "description": "Net change in output per employee",
    "observable": false,
    "children": [
      {
        "id": "focus_time",
        "name": "Deep focus time change",
        "description": "Hours of uninterrupted work per day",
        "observable": true,
        "children": [],
        "estimated_range": null,
        "dependencies": [],
        "uncertainty_driver_rank": null
      },
      {
        "id": "collaboration_quality",
        "name": "Collaboration quality change",
        "description": "Effectiveness of synchronous and async collaboration",
        "observable": false,
        "children": [
          {
            "id": "meeting_effectiveness",
            "name": "Meeting effectiveness",
            "description": "Decision quality and speed from meetings",
            "observable": true,
            "children": [],
            "estimated_range": null,
            "dependencies": ["async_communication"],
            "uncertainty_driver_rank": null
          },
          {
            "id": "async_communication",
            "name": "Async communication volume",
            "description": "Messages, docs, updates produced per day",
            "observable": true,
            "children": [],
            "estimated_range": null,
            "dependencies": ["meeting_effectiveness"],
            "uncertainty_driver_rank": null
          }
        ],
        "estimated_range": null,
        "dependencies": [],
        "uncertainty_driver_rank": null
      }
    ],
    "estimated_range": null,
    "dependencies": [],
    "uncertainty_driver_rank": null
  },
  "depth": 2,
  "max_depth": 3,
  "leaf_count": 3,
  "tagged_dependencies": [
    {
      "node_a": "meeting_effectiveness",
      "node_b": "async_communication",
      "relationship": "substitutes — less effective meetings drive more async"
    }
  ]
}
```

### `.measure/projects/{slug}/priors.json`

Array of versioned snapshots. Skills always read the latest entry.

```json
{
  "snapshots": [
    {
      "version": 1,
      "timestamp": "2025-01-15T16:00:00Z",
      "calibration_session_id": "sess_001",
      "tier": "estimated",
      "estimates": [
        {
          "node_id": "focus_time",
          "label": "Deep focus time change",
          "distribution": {
            "type": "pert",
            "low": -1.0,
            "most_likely": 0.5,
            "high": 2.0,
            "unit": "hours per day"
          },
          "input_mode": "estimated",
          "reasoning": "Remote workers report fewer interruptions but may struggle with self-direction"
        }
      ]
    }
  ]
}
```

### `.measure/projects/{slug}/voi.json`

```json
{
  "snapshots": [
    {
      "version": 1,
      "timestamp": "2025-01-16T09:00:00Z",
      "tier": "estimated",
      "input_tier_details": {
        "priors_tier": "estimated",
        "decision_threshold_defined": true,
        "cost_of_being_wrong_defined": true,
        "calibration_available": false
      },
      "evpi": {
        "value": 340000,
        "interpretation": "Perfect information about productivity impact is worth up to $340K — significant relative to the cost of most measurement approaches."
      },
      "evii_estimates": [
        {
          "measurement": "2-week pilot with 30 employees",
          "estimated_cost": 15000,
          "estimated_uncertainty_reduction": 0.60,
          "estimated_value": 204000,
          "net_value": 189000,
          "recommendation": "Strongly recommended — high net value of information"
        }
      ],
      "variables_ranked_by_information_value": [
        {
          "node_id": "focus_time",
          "partial_evpi": 180000,
          "rank": 1
        }
      ]
    }
  ]
}
```

### `.measure/projects/{slug}/simulations/run_001.json`

```json
{
  "run_id": "run_001",
  "timestamp": "2025-01-16T10:00:00Z",
  "priors_version": 1,
  "seed": 42,
  "iterations": 10000,
  "inputs": [
    {
      "node_id": "focus_time",
      "distribution": {"type": "pert", "low": -1.0, "most_likely": 0.5, "high": 2.0}
    }
  ],
  "output_variable": "net_productivity_change_percent",
  "results": {
    "mean": 2.3,
    "median": 1.8,
    "p5": -8.1,
    "p25": -1.2,
    "p75": 5.4,
    "p95": 14.2,
    "std_dev": 6.8,
    "probability_below_threshold": 0.18,
    "threshold": -10
  },
  "sensitivity": [
    {
      "node_id": "focus_time",
      "rank": 1,
      "contribution_to_variance": 0.45
    }
  ],
  "seed_variability": {
    "seeds_tested": [42, 123, 456],
    "mean_range": [1.9, 2.6],
    "threshold_probability_range": [0.16, 0.20]
  },
  "output_files": ["run_001.png"]
}
```

---

## Skill Specifications

### 1. calibration-trainer

**Purpose:** Train and assess the user's ability to estimate uncertainty ranges accurately. Tracks calibration history globally across all measurement projects.

**Frontmatter:**
```yaml
name: calibration-trainer
description: >
  Train your ability to estimate uncertainty accurately using confidence interval
  and probability exercises. Use when you want to improve your estimation skills,
  check your calibration before a measurement project, or when another
  measure-anything skill suggests calibration. Tracks your calibration history
  over time in .measure/calibration.json.
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv
metadata:
  author: measure-anything
  version: "1.0"
  family: measure-anything
```

**SKILL.md body — core procedure:**

1. **Init check:** If `.measure/` doesn't exist, create it. If `.measure/question_bank/` doesn't exist, copy question banks from `assets/` into it.
2. **Mode selection:** Ask the user: interval estimation (90% confidence intervals), binary probability assessment, or both. Default to both if no preference.
3. **Question selection:** Randomly select N questions (default 10) from the unanswered pool in `.measure/question_bank/`. Mix interval and binary based on mode.
4. **Presentation:** Present questions one at a time.
   - Interval: "What is [question]? Give me your 90% confidence interval — a low and high value such that you're 90% confident the true answer falls between them."
   - Binary: "True or false: [statement]. What's your probability (0-100%) that this is true?"
5. **Scoring:** After all questions answered, run `scripts/score_calibration.py` with the user's answers. The script computes hit rate (interval) and Brier score (binary), compares to targets, and classifies calibration.
6. **Results presentation:** Show the user their scores, how they compare to ideal calibration, whether they're over/underconfident, and trend vs. previous sessions.
7. **Update storage:** Mark questions as asked in `.measure/question_bank/`, append session to `.measure/calibration.json`, update summary statistics.
8. **Guidance:** If overconfident (hit rate < 80%), suggest widening intervals. If underconfident (hit rate > 95%), suggest narrowing. Provide Hubbard's "equivalent bet" technique as a reference — read `references/scoring-methodology.md` for details.

**scripts/score_calibration.py:**

Takes a JSON file of user responses, computes:
- Interval: hit rate (% of true answers inside user's CI), average CI width, surprise index
- Binary: Brier score, calibration curve data (binned predicted probabilities vs. actual frequencies)
- Overall assessment: overconfident / well-calibrated / underconfident
- Trend: compared to previous sessions from calibration.json

Input: JSON on stdin with `responses` array and optional `history` (previous sessions).
Output: JSON to stdout with `scores`, `assessment`, `trend`.

**references/scoring-methodology.md:**

Contains:
- Hubbard's calibration training methodology (equivalent bet test, absurdity test, rephrasing technique)
- Detailed explanation of Brier score interpretation
- Calibration curve construction method
- Research-backed guidance on how many questions are needed for reliable calibration assessment (minimum 10 per type, 20+ ideal)
- The "conceptual obstacles" from Ch. 5: how anchoring, availability bias, and overconfidence manifest in estimation

**assets/interval_questions.json and binary_questions.json:**

Shipped with the skill. Immutable in git. Copied to `.measure/question_bank/` at first run. The question bank should contain at minimum 50 interval questions and 30 binary questions across diverse domains (geography, science, history, business, technology) to prevent repeat exposure. The user will supply a docx of sample questions to seed these files.

**Gotchas:**
- First-time users have no calibration data. The skill must handle cold start gracefully — no comparisons to previous sessions, no trend data, just baseline establishment.
- If the question bank runs out of unanswered questions, the skill should notify the user and offer to reset the pool (mark all as unanswered).
- The 90% CI target means ~9 of 10 questions should "hit." Users will intuitively give 50% CIs. The skill must explicitly explain the 90% target before starting.

---

### 2. measurement-definition

**Purpose:** Transform a vague concern into a precisely defined measurand tied to a specific decision.

**Frontmatter:**
```yaml
name: measurement-definition
description: >
  Define what you're trying to measure by clarifying the decision it supports,
  what you'd observe if the quantity were high or low, and the threshold that
  would change your decision. Use when someone says "we should measure X" or
  "how do we know if Y is working" or when starting a new measurement project.
  Creates a project in .measure/projects/.
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv
metadata:
  author: measure-anything
  version: "1.0"
  family: measure-anything
```

**SKILL.md body — core procedure:**

1. **Decision identification:** Start with "What decision are you trying to make?" — not "What do you want to measure?" If the user leads with a measurand ("we need to measure employee engagement"), redirect: "What decision would that measurement inform?"
2. **Clarification chain:** Walk through Hubbard's clarification sequence:
   - "If [the thing] were significantly higher/lower than you expect, what would you see? What would change?"
   - "How would you know if you saw it? What would you count, observe, or detect?"
   - "What units could you express this in, even roughly?"
   - "What's the threshold — at what level would your decision change?"
3. **Cost of being wrong:** Ask the user to estimate the cost of making the wrong decision in both directions (false positive and false negative). Accept rough estimates — this is tier 1 input.
4. **Project creation:** Generate a slug from the decision, create `.measure/projects/{slug}/`, write `definition.json` and `status.json`, add to `index.json`.
5. **Summary and next steps:** Present the structured definition back to the user for confirmation. Suggest decomposition or prior-estimation as next steps.

**references/clarification-chain.md:**

Contains:
- Hubbard's full "clarification chain" methodology
- Examples of vague-to-precise measurement transformations across business domains
- The "rule of five" introduction (you can get useful data from as few as 5 observations)
- Common failure modes: measuring what's easy instead of what matters, confusing the metric with the thing being measured

**Gotchas:**
- Users will often conflate the measurand with a metric they already have. "We measure NPS" — but NPS isn't the thing they care about, it's a proxy. The skill should probe: "What does NPS tell you that matters for this decision?"
- The decision threshold is the most commonly skipped field. Without it, VoI calculations are impossible. The skill must persist in getting at least a rough threshold.
- If a project with a similar slug already exists, prompt the user: resume existing project or create new?

---

### 3. decomposition

**Purpose:** Break a defined measurand into component parts that can be individually estimated, identifying which components drive the most uncertainty.

**Frontmatter:**
```yaml
name: decomposition
description: >
  Break down a measurement problem into observable components. Use after
  defining a measurement (measurement-definition skill) or when someone
  has a complex quantity and needs to identify what drives the uncertainty.
  Stores decomposition tree in .measure/projects/{slug}/decomposition.json.
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv
metadata:
  author: measure-anything
  version: "1.0"
  family: measure-anything
```

**SKILL.md body — core procedure:**

1. **Load context:** Read `definition.json` for the current project. If no project exists, inform the user and suggest measurement-definition first (but don't gate — accept a plain-language description at tier 1).
2. **Consequence-first decomposition:** Start with "If [measurand] were much higher/lower than expected, what would you observe?" Generate the first level of the tree from observable consequences.
3. **Component identification:** For each consequence, ask "What underlying factors drive this?" Generate second-level nodes.
4. **Observability check:** For each leaf node, ask "Could you put a range on this directly, right now?" If yes → leaf. If no → decompose one more level. Cap at 3 levels by default (configurable in `.measure/config.json`).
5. **Dependency tagging:** After the tree is built, ask "Do any of these components move together? If one goes up, does another tend to go up or down?" Record tagged dependencies as pairs with a relationship description.
6. **Write output:** Save `decomposition.json`, update `status.json`.

**references/decomposition-patterns.md:**

Contains:
- Hubbard's decomposition heuristics in detail
- "Measurement inversion" — measuring the thing by measuring its effects
- Common decomposition patterns by domain (financial, operational, human capital)
- The "what would we see?" prompt variations for different types of measurands
- Guidance on when decomposition helps vs. when direct estimation is sufficient
- Depth control rationale: why 3 levels is the default and when to override

**Gotchas:**
- Users will instinctively decompose bottom-up (taxonomies) rather than top-down (consequences). The skill must redirect.
- Components at level 2-3 tend to become abstract again ("culture," "motivation"). The skill must re-apply the observability test at every level.
- After level 3, force estimation even if the user is uncomfortable. That discomfort is signal about where measurement effort should go.
- The dependency tagging step is often skipped by users who want to move fast. The skill should not gate on it but should note when dependencies are likely present and untagged.

---

### 4. prior-estimation

**Purpose:** Guide the user through estimating their current state of uncertainty for each component in the decomposition tree.

**Frontmatter:**
```yaml
name: prior-estimation
description: >
  Estimate your current uncertainty about each component of a measurement
  problem using calibrated ranges. Use after decomposition, or standalone
  when you need to put numbers on uncertain quantities. Reads calibration
  history to adjust for known biases. Writes to .measure/projects/{slug}/priors.json.
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv
metadata:
  author: measure-anything
  version: "1.0"
  family: measure-anything
```

**SKILL.md body — core procedure:**

1. **Load context:** Read `decomposition.json` for leaf nodes. Read `calibration.json` for user's calibration profile. If no decomposition exists, accept a plain-language list of variables.
2. **Calibration adjustment:** If calibration history shows overconfidence (hit rate < 80%), preface the session with: "Your calibration history suggests you tend to give ranges that are too narrow. For this session, try to make your ranges about [X]% wider than feels natural."
3. **Estimation walk-through:** For each leaf node, accept three input modes:
   - **Rough:** "What's the range?" → user gives low and high → uniform distribution. Tier 1.
   - **Estimated:** "What's the range and most likely value?" → user gives low, most likely, high → PERT distribution. Tier 2.
   - **Calibrated:** User specifies distribution type and parameters. Tier 3.
4. **Absurdity test:** After each estimate, apply Hubbard's absurdity test: "Are you saying there's less than a 5% chance it's below [low]? Less than 5% chance it's above [high]?" If the user hesitates, widen the range.
5. **Write output:** Append new snapshot to `priors.json`, update `status.json`.

**references/estimation-heuristics.md:**

Contains:
- Hubbard's "you know more than you think" argument with supporting research
- The equivalent bet technique in detail
- Anchoring and adjustment — when it helps and when it hurts
- Research on the accuracy of calibrated subject-matter experts vs. models
- The PERT distribution: what it is, why it's the default for estimated-tier inputs

**Gotchas:**
- Users tend to anchor on the "most likely" value and set ranges too tight. The absurdity test is the countermeasure — always apply it.
- If the user has no calibration history, the skill should suggest running calibration-trainer first, framed as an upgrade ("your estimates will be more reliable with calibration data"), not a gate.
- When loading a decomposition, the skill must handle the case where the decomposition has changed since the last priors snapshot — new nodes need estimates, removed nodes should be noted.

---

### 5. value-of-information

**Purpose:** Compute whether further measurement is worth the cost, given current uncertainty and decision stakes. This is the single most valuable skill in the library.

**Frontmatter:**
```yaml
name: value-of-information
description: >
  Calculate whether further measurement is worth the cost by computing the
  Expected Value of Perfect Information (EVPI) and Expected Value of Imperfect
  Information (EVII). Use when someone asks "should we bother measuring this?",
  "is this worth investigating further?", or after estimating priors in a
  measurement project. Implements tiered computation — works with rough inputs
  but gives better results with calibrated estimates.
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv
metadata:
  author: measure-anything
  version: "1.0"
  family: measure-anything
```

**SKILL.md body — core procedure:**

1. **Load context:** Read `definition.json` (for decision threshold and cost of being wrong), `priors.json` (for current uncertainty), and `calibration.json` (for tier classification).
2. **Classify input tier:**
   - Tier 3 (Calibrated): priors from a calibrated user with ranges.
   - Tier 2 (Estimated): priors with ranges but no calibration data.
   - Tier 1 (Rough): Missing definition fields, point estimates, or no prior estimation done. If inputs are missing, ask the user to supply rough estimates inline — don't gate.
3. **Compute EVPI:** Run `scripts/compute_evpi.py`. The script takes the prior distributions, the decision threshold, and the cost asymmetry, and computes EVPI via Monte Carlo (probability of being on the wrong side of the threshold × cost of being wrong).
4. **Frame results by tier:**
   - Tier 1: "This is a directional estimate. Based on rough inputs, it [looks like / doesn't look like] further measurement would be valuable. To get a number you can act on, I'd need [specific missing inputs]."
   - Tier 2: "Based on your estimates, the value of perfect information is approximately $X. This means you should be willing to spend up to $X on measurement."
   - Tier 3: "Based on calibrated estimates, the EVPI is $X (90% CI: $Y–$Z). [Interpretation]."
5. **EVII for specific measurements:** If the user describes a potential measurement method, estimate its cost and uncertainty-reduction effect, then compute EVII = EVPI × uncertainty_reduction - cost. Rank proposed measurements by net value.
6. **Variable-level EVPI:** Compute partial EVPI for each input variable to identify which variable drives the most information value. This tells the user where to focus measurement effort.
7. **Write output:** Append snapshot to `voi.json`, update `status.json`.

**scripts/compute_evpi.py:**

Input: JSON on stdin with `priors` (distributions), `threshold`, `cost_of_wrong` (upside and downside).
Output: JSON to stdout with `evpi`, `probability_wrong_decision`, `partial_evpi_by_variable`, `tier`.

Algorithm:
1. Sample N iterations from prior distributions
2. Compute the outcome variable for each iteration
3. Count iterations on the wrong side of the threshold
4. EVPI = P(wrong side) × E[cost | wrong side]
5. Partial EVPI: for each variable, replace its distribution with a point estimate (truth), resample, compute the EVPI reduction

**references/voi-theory.md:**

Contains:
- Full derivation of EVPI and EVII
- Relationship between EVPI and the "current state of uncertainty"
- Why most organizations over-measure low-value things and under-measure high-value things
- Examples of VoI calculations across business domains
- The counterintuitive result: sometimes the value of information is zero (when you'd make the same decision regardless of the outcome)

**Gotchas:**
- If the user hasn't defined a decision threshold, EVPI is undefined. The skill must elicit at least a rough threshold before computing. Frame it as: "At what point would your decision change?"
- Users often confuse "cost of measuring" with "cost of being wrong." The skill must be clear about which is which.
- EVPI can be zero even when uncertainty is high — this happens when the user would make the same decision across the entire uncertainty range. This is a valid and important result, not an error.

---

### 6. measurement-design

**Purpose:** Given that VoI says measurement is worthwhile, design a practical measurement approach using Hubbard's toolkit.

**Frontmatter:**
```yaml
name: measurement-design
description: >
  Design a practical measurement approach after determining that measurement
  is worth the cost. Selects from sampling methods, small-n experiments,
  controlled observations, and other techniques. Use after value-of-information
  analysis, or standalone when you need a measurement plan for a specific
  question. Writes to .measure/projects/{slug}/measurements.json.
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv
metadata:
  author: measure-anything
  version: "1.0"
  family: measure-anything
```

**SKILL.md body — core procedure:**

1. **Load context:** Read VoI results to understand which variables are worth measuring and what budget is justified. Read decomposition for the variable structure.
2. **Select measurement approach:** Based on the variable type and available resources, recommend from Hubbard's toolkit:
   - **Rule of Five:** For any population, 5 random samples have a 93.75% chance of containing the median. Use for quick estimates.
   - **Small-n random sampling:** When you can observe the thing directly but have limited access.
   - **Controlled experiment / pilot:** When you can manipulate the variable.
   - **Lens model / proxy measurement:** When you can't observe the variable directly but can observe correlated proxies.
   - **Trailing indicators / existing data:** When data already exists but hasn't been analyzed.
3. **Design the specific measurement:** For each recommended approach, specify: what to observe, sample size, duration, expected cost, expected uncertainty reduction.
4. **Write output:** Save to `measurements.json`, update `status.json`.

**references/sampling-methods.md:**

Contains detailed guidance on each measurement method, including sample size calculations, bias considerations, and practical implementation advice.

**references/rule-of-five.md:**

Contains the mathematical basis for the Rule of Five, when it applies and when it doesn't, and worked examples.

---

### 7. monte-carlo-sim

**Purpose:** Run Monte Carlo simulations from defined prior distributions, producing summary statistics, visualizations, and sensitivity analysis.

**Frontmatter:**
```yaml
name: monte-carlo-sim
description: >
  Run Monte Carlo simulations using prior distributions to model decision
  outcomes under uncertainty. Produces histograms, summary statistics,
  threshold probabilities, and tornado charts showing which inputs drive
  the most variance. Use after estimating priors, or standalone when you
  have distributions and want to simulate outcomes. Generates Python code
  using numpy/scipy/matplotlib.
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv
metadata:
  author: measure-anything
  version: "1.0"
  family: measure-anything
```

**SKILL.md body — core procedure:**

1. **Load context:** Read `priors.json` for distributions. Read `definition.json` for the decision threshold. Read `decomposition.json` for tagged dependencies (used as warnings in v1).
2. **Distribution mapping:** Convert user inputs to scipy distributions:
   - Rough (low, high) → `scipy.stats.uniform(low, high - low)`
   - Estimated (low, most_likely, high) → PERT distribution (beta distribution parameterized from low/mode/high)
   - Calibrated → user-specified distribution
3. **Simulation execution:** Run `scripts/run_simulation.py`. Default 10,000 iterations. Store seed for reproducibility.
4. **Output generation:**
   - Summary statistics: mean, median, P5/P25/P75/P95, std dev
   - Threshold probability: P(outcome < threshold) or P(outcome > threshold)
   - Histogram with threshold line
   - Tornado chart: rank inputs by contribution to output variance (computed via one-at-a-time sensitivity — hold all inputs at median, vary one across its range, measure output swing)
   - Seed variability: run 3 seeds, report range of key outputs
5. **Dependency warnings:** If `decomposition.json` has tagged dependencies and the simulation treated variables as independent, note this and flag it as a potential source of understated uncertainty.
6. **Write output:** Save `simulations/run_NNN.json` and `simulations/run_NNN.png`, update `status.json`.

**scripts/run_simulation.py:**

Input: JSON on stdin with `variables` (each with distribution spec), `model` (how variables combine into the outcome — default: sum), `threshold`, `iterations`, `seed`.
Output: JSON to stdout with full results structure (see schema above). Also writes PNG to a specified output path.

The script must handle:
- PERT distribution construction (scipy doesn't have a built-in PERT — implement via beta distribution transformation)
- Tornado chart computation
- Seed variability testing
- Clean matplotlib output (histogram + tornado in a single figure or two separate files)

**references/distribution-fitting.md:**

Contains:
- How to choose distributions from different input types
- PERT distribution construction from (low, most_likely, high)
- When to use lognormal vs. normal vs. uniform
- Truncation: handling distributions that can't go below zero or above some ceiling

**Gotchas:**
- The "model" — how input variables combine into the outcome — is the biggest implicit assumption. Default to additive (sum), but the skill must ask: "How do these components combine? Do they add up, multiply, or have a more complex relationship?" This determines whether the simulation adds random draws or multiplies them.
- PERT distribution is not in scipy. The skill must implement it or use the beta distribution parameterization: alpha = 1 + 4*(mode - min)/(max - min), beta = 1 + 4*(max - mode)/(max - min), then scale to [min, max].
- Tornado chart interpretation: "this variable drives the most variance" is not the same as "this variable is most important." A variable can drive variance but have zero impact on the decision if the outcome is far from the threshold.

---

### 8. bayesian-update

**Purpose:** Incorporate new evidence to update prior distributions, feeding updated posteriors back into the simulation loop.

**Frontmatter:**
```yaml
name: bayesian-update
description: >
  Update your estimates after collecting new data. Takes prior distributions
  and new evidence, produces posterior distributions using Bayesian updating.
  Use after collecting measurement data, or when new information changes your
  beliefs about a variable. Creates a new priors version in
  .measure/projects/{slug}/priors.json that can feed into another simulation run.
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv
metadata:
  author: measure-anything
  version: "1.0"
  family: measure-anything
```

**SKILL.md body — core procedure:**

1. **Load context:** Read latest `priors.json` snapshot for current distributions. Read `measurements.json` for what was measured and how.
2. **Evidence intake:** Ask the user what data they collected. Accept:
   - Raw observations (list of values)
   - Summary statistics (mean, count, standard deviation)
   - Binary outcomes (X successes out of N trials)
3. **Update computation:** Run `scripts/update_posteriors.py`. Use conjugate priors where applicable (normal-normal for continuous data, beta-binomial for binary). For non-conjugate cases, use numerical methods (grid approximation or MCMC via scipy).
4. **Present comparison:** Show prior vs. posterior distributions side by side. Highlight how much uncertainty was reduced. Connect back to VoI: "This measurement reduced your uncertainty by approximately X%. The remaining EVPI is now $Y."
5. **Write output:** Append new snapshot to `priors.json` with incremented version number. Update `status.json`.

**scripts/update_posteriors.py:**

Input: JSON on stdin with `prior` (distribution parameters), `data` (observations or summary stats), `data_type` (raw, summary, binary).
Output: JSON to stdout with `posterior` (updated distribution parameters), `uncertainty_reduction` (ratio of posterior to prior variance), `prior_vs_posterior_summary`.

**references/conjugate-priors.md:**

Contains:
- Conjugate prior families: normal-normal, beta-binomial, gamma-Poisson
- When conjugate updating applies and when you need numerical methods
- How to convert non-conjugate situations into approximate conjugate ones
- Practical guidance on choosing prior strength (how much the prior should resist the data)

---

### 9. measure (meta-orchestrator)

**Purpose:** Guide the user through the full Applied Information Economics workflow, routing to individual skills in sequence.

**Frontmatter:**
```yaml
name: measure
description: >
  The guided measurement workflow. Walks you through the complete process of
  defining what to measure, decomposing it, estimating uncertainty, computing
  the value of information, designing measurements, running simulations, and
  updating estimates with new data. Use when you want step-by-step guidance
  through a measurement problem, or when you say "help me measure" or
  "how do I figure out if this is worth it." Routes to specialized
  measure-anything skills at each stage.
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv
metadata:
  author: measure-anything
  version: "1.0"
  family: measure-anything
```

**SKILL.md body — core procedure:**

1. **Entry point:** "What decision are you trying to make?" Never "What do you want to measure?"
2. **State check:** Look for `.measure/projects/`. If projects exist, list them and ask: resume existing or start new? If no projects, proceed to new.
3. **State machine evaluation:** Read `status.json` for the active project. Determine current state. Present: "Here's where you are: [state]. I'd recommend [next step] next. Or you can jump to any step."
4. **Route to skill:** Based on the recommended (or user-chosen) step, instruct the user to invoke the appropriate skill. Provide the project slug as context.
5. **Skip handling:** If the user wants to skip a step, allow it. Record the skip in `status.json`. Note any tier downgrades that result.
6. **Loop detection:** After bayesian-update, the workflow loops back: new posteriors → new simulation → possibly new VoI → possibly new measurement. The orchestrator manages this loop, suggesting when to stop (when EVPI drops below a practical measurement cost threshold).

**references/workflow-states.md:**

Contains the state machine definition:

```
States:
  undefined → defined → decomposed → estimated → voi_computed →
  measurement_designed → measured → updated

Transitions:
  undefined → defined:              measurement-definition completes
  defined → decomposed:             decomposition completes
  decomposed → estimated:           prior-estimation completes
  estimated → voi_computed:         value-of-information completes
  voi_computed → measurement_designed: measurement-design completes
  measurement_designed → measured:  user reports measurement results
  measured → updated:               bayesian-update completes
  updated → estimated:              loop back for re-estimation

Skip transitions:
  Any state can skip to any later state. Skips are recorded.
  Skipping defined → voi_computed is valid but produces tier 1 output.

Terminal conditions:
  - EVPI drops below minimum practical measurement cost
  - User decides they have enough information
  - All variables have been measured and updated
```

---

## Python Dependencies (pyproject.toml)

```toml
[project]
name = "measure-anything"
version = "1.0.0"
description = "Operationalized measurement framework based on How to Measure Anything"
requires-python = ">=3.11"
license = {text = "Apache-2.0"}

dependencies = [
    "numpy>=1.26",
    "scipy>=1.12",
    "matplotlib>=3.8",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

---

## Test Scenarios

### Scenario 1: Remote Work Policy (Product/People Management)

**Decision:** Should we shift our 200-person company from hybrid to fully remote?
**Vague measurand:** "Productivity impact"
**Expected flow:** Full pipeline — definition (what does "productivity" mean here?), decomposition (focus time, collaboration quality, hiring pool expansion, real estate savings), prior estimation, VoI (is it worth running a pilot?), measurement design (2-week pilot with 30 employees), simulation, pilot execution, Bayesian update with pilot data.
**Key learning moment:** VoI reveals that the real estate cost savings are *not* worth measuring further (already known with high precision), but the collaboration quality impact is worth a $15K pilot.

### Scenario 2: Feature Prioritization (Product Management)

**Decision:** Should we build feature A (AI search) or feature B (dashboard redesign) next quarter?
**Vague measurand:** "Impact on retention"
**Expected flow:** Two parallel measurement projects. Definition for each feature's expected impact. Quick decomposition. Prior estimation reveals that the team already knows enough about dashboard redesign (low uncertainty) but is highly uncertain about AI search impact. VoI shows measurement is only worthwhile for AI search. Measurement design: instrument a prototype and run an A/B test with 100 users.
**Key learning moment:** The "obvious" choice (dashboard redesign had higher estimated impact) becomes less obvious when you account for the *uncertainty* around AI search — the expected value including the upside tail favors AI search.

### Scenario 3: Churn Reduction (Business Management)

**Decision:** Should we invest $500K in a customer success program to reduce churn?
**Vague measurand:** "Customer satisfaction" and "churn reduction potential"
**Expected flow:** Definition reveals that "satisfaction" is a proxy — the real measurand is "annual revenue retained due to intervention." Decomposition: at-risk accounts, intervention success rate, average account value, time to effect. Prior estimation with wide ranges. Monte Carlo simulation. VoI identifies intervention success rate as the key uncertainty. Measurement design: run a 90-day pilot with 20 at-risk accounts.
**Key learning moment:** The Rule of Five applied to intervention success rate (observe 5 at-risk accounts through intervention) reduces uncertainty enough to make the decision with 80% confidence.

### Scenario 4: Acquisition Due Diligence (M&A)

**Decision:** Should we acquire a $15M revenue services company and automate 40% of its labor through AI?
**Vague measurand:** "AI automation potential" and "integration risk"
**Expected flow:** Definition separates two distinct measurands — automation feasibility (can the work actually be automated?) and integration execution risk (will we actually pull it off?). Decomposition of automation potential: task categorization, automation readiness by task type, accuracy requirements, regulatory constraints. Decomposition of integration risk: tech debt severity, team retention probability, client contract flexibility. Prior estimation draws on team's experience with prior acquisitions. Monte Carlo produces a distribution of post-acquisition EBITDA. VoI identifies task categorization accuracy as the highest-value measurement. Measurement design: 2-day on-site assessment with 10 sample cases.
**Key learning moment:** The acquisition looks attractive on base case, but the Monte Carlo reveals a fat left tail — 15% probability of negative ROI driven by integration risk. This changes the deal structure (earnout tied to integration milestones).

---

## Build Order

| Phase | Skill | Rationale |
|-------|-------|-----------|
| 1 | calibration-trainer | Self-contained, establishes patterns for SKILL.md, scripts, storage, question bank |
| 2 | measurement-definition | Entry point for projects, establishes project creation flow |
| 3 | decomposition, prior-estimation | Depend on definition, feed each other |
| 4 | value-of-information | Consumes priors, stress-tests the tiered computation pattern |
| 5 | monte-carlo-sim, bayesian-update | Computational core |
| 6 | measurement-design | Advisory, depends on VoI results |
| 7 | measure (orchestrator) | Needs all other skills to exist |

Within each phase, the approach should be:
1. Write SKILL.md (core procedure)
2. Write scripts (deterministic computation)
3. Write references (deeper methodology)
4. Write assets (templates, question banks) if applicable
5. Test against a scenario
6. Refine based on execution traces

---

## v2+ Considerations (see PLAN.md)

The following are explicitly deferred from v1. Track in PLAN.md with rationale.

- **Database storage:** Replace `.measure/` JSON files with SQLite or a proper database for multi-user, concurrent access, and better querying
- **Correlated variables in Monte Carlo:** Model tagged dependencies from decomposition as correlation matrices in simulation. Requires copula methods or Cholesky decomposition of correlation matrices
- **Scenario branching:** Monte Carlo with discrete scenario switches (e.g., "if regulation passes, distribution shifts from X to Y")
- **Loss functions:** Move beyond simple threshold-based decisions to custom loss/utility functions
- **Portfolio-level analysis:** Analyze multiple measurement projects simultaneously — "given a fixed measurement budget, where should we allocate effort across these 5 decisions?"
- **Calibration question bank expansion:** User-contributed question bank, difficulty scaling, domain-specific calibration sets
- **Web UI / visualization dashboard:** Interactive exploration of simulation results, calibration curves, and project status
- **Integration with external data sources:** Pull data from databases, APIs, spreadsheets to feed into priors or Bayesian updates automatically
- **Multi-user calibration:** Track calibration per-person in team settings
- **Export / reporting:** Generate PDF or slide reports summarizing a measurement project's full pipeline
- **Hubbard's advanced methods:** Lens models, signal detection theory, information theory metrics, Markov chain models
- **MCMC for non-conjugate Bayesian updates:** Replace grid approximation with proper MCMC sampling for complex posterior distributions
