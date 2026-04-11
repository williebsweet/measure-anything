---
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
---

## Overview

Most "hard to measure" quantities become tractable once you break them
into smaller pieces. This skill builds a tree of observable components
starting from the measurand's consequences (what would you see if it
were higher/lower than expected?), not from an abstract taxonomy.

The output is a `decomposition.json` with a tree structure. Leaf nodes
are things the user believes they could directly estimate. This sets up
the **prior-estimation** skill to walk each leaf and collect uncertainty
ranges.

## Procedure

### Step 1: Load Context

1. Read `.measure/projects/index.json`.
2. If no projects exist, say: "No measurement projects found. Start with
   the **measurement-definition** skill to define what you're measuring."
   Then ask if the user wants to proceed with a plain-language description
   (tier 1 fallback) or exit.
3. If projects exist, list them and ask which one to decompose:
   > **Which project?**
   > 1. [name] — [decision] (status: [status])
4. After the user picks, read `.measure/projects/{slug}/definition.json`
   for the measurand and decision context.

### Step 2: Frame the Consequence-First Approach

Explain briefly:

> We're going to break "[measurand]" into observable pieces — things
> you could directly put a range on. We'll start from what you'd *observe*
> if this were different, not from a taxonomy.

If the user starts listing abstract dimensions ("quality has reliability,
usability..."), redirect:

> Those are categories, not observables. Let me ask differently: **If
> [measurand] were much higher than you expect, what would you actually
> see in the business?**

### Step 3: Build Level 1 — Observable Consequences

**IMPORTANT: Ask ONE question at a time, then STOP and wait for the user's
response before the next one.**

First question:

> **If [measurand] were much higher than expected, what would you observe?**
> What would change — in customers, operations, finances, people?

Collect 2-5 consequences. After each, probe: "What else?" or "Anything
else that would look different?"

Then ask the mirror:

> **And if [measurand] were much lower than expected, what would you see?**

Consolidate into 3-7 top-level children of the root.

### Step 4: Component Identification (Level 2)

For each level-1 consequence, ask:

> **What drives [consequence]? What underlying factors determine whether
> it moves up or down?**

This produces level-2 nodes. One consequence at a time.

### Step 5: Observability Check

For each leaf node at the current level, ask:

> **[node name]: Could you put a rough range on this right now?**
> If yes, we'll leave it as a leaf. If no, we'll decompose it one more level.

**If the user says yes:** Leave as a leaf. Mark `observable: true`.

**If the user says no:** Ask "What drives this?" and go one more level deeper.

**Cap at 3 levels** (configurable in `.measure/config.json` as
`default_decomposition_depth`). After level 3, push the user to estimate
anyway:

> We're at the depth limit. Even a wide range is useful — what's the
> widest range you'd be willing to bet against?

For deeper methodology, read `references/decomposition-patterns.md`.

### Step 6: Dependency Tagging

Once the tree is built, ask:

> **Do any of these components move together?** When one goes up, does
> another tend to go up or down? For example, "more meetings" might mean
> "less async communication."

Record each identified pair as a `tagged_dependency` with:
- `node_a`: first node ID
- `node_b`: second node ID
- `relationship`: short description ("substitutes," "complements," "causes," etc.)

Don't gate on this — the user can skip if they're not sure. Note that
untagged correlations will cause the Monte Carlo simulation to understate
uncertainty.

### Step 7: Confirm the Tree

Before saving, present the tree back to the user:

> **Decomposition tree for [measurand]:**
>
> - **[measurand]** (root)
>   - [level 1 node]
>     - [level 2 node] *(leaf)*
>     - [level 2 node] *(leaf)*
>   - [level 1 node] *(leaf)*
>
> **Tagged dependencies:** [list]
>
> Does this look right? Anything to add, remove, or restructure?

Apply any adjustments and re-confirm.

### Step 8: Save

Assign stable IDs to each node. Use short, descriptive snake_case strings
(e.g., `focus_time`, `meeting_effectiveness`) — not UUIDs. These IDs
connect to `priors.json` later.

Construct the JSON payload:

```json
{
  "slug": "<project-slug>",
  "tree": {
    "id": "root",
    "name": "<measurand label>",
    "description": "<what this measures>",
    "observable": false,
    "children": [
      {
        "id": "<node_id>",
        "name": "<node name>",
        "description": "<what this component represents>",
        "observable": true,
        "children": [],
        "estimated_range": null,
        "dependencies": [],
        "uncertainty_driver_rank": null
      }
    ],
    "estimated_range": null,
    "dependencies": [],
    "uncertainty_driver_rank": null
  },
  "tagged_dependencies": [
    {"node_a": "id1", "node_b": "id2", "relationship": "substitutes"}
  ],
  "max_depth": 3
}
```

Run the save script:

```bash
echo '<json_payload>' | uv run python .claude/skills/decomposition/scripts/save_decomposition.py
```

Parse the output — it confirms `depth`, `leaf_count`, `node_count`, and
the path to the saved file.

### Step 9: Summary and Next Steps

> **Decomposition saved.**
> - **Nodes:** [node_count] total, [leaf_count] leaves
> - **Depth:** [depth] levels
> - **File:** [decomposition_path]
>
> Your project is now in the **decomposed** state.

Suggest next steps:

> **What to do next:**
> - To put uncertainty ranges on each leaf, use the **prior-estimation** skill.
> - To run the full guided workflow, use the **measure** skill.

## Edge Cases

### User Gives a Taxonomy Instead of Consequences

If the user lists dimensions or categories ("quality has 5 aspects"),
redirect firmly:

> Those are abstract categories — we can't put numbers on them directly.
> Let me ask differently: if [measurand] went up 20%, what would you
> *observe* in the next 90 days? In customer behavior, in operations,
> in the P&L?

### Leaf Nodes Still Feel Abstract at Level 3

If a level-3 node still can't be estimated directly, you have two options:

1. **Push the user to estimate anyway** with a very wide range. Often this
   works — people know more than they think.
2. **Let it stay abstract** and note it as a weakness of this decomposition.
   Future iterations can refine it.

Do NOT decompose to level 4+. That almost always adds noise without insight.

### User Wants to Skip Dependency Tagging

This is fine. Note it:

> Skipping dependency tagging. Be aware that if these components are
> actually correlated, the Monte Carlo simulation will understate
> uncertainty. You can come back and tag dependencies later.

### Project Doesn't Exist (Tier 1 Fallback)

If the user hasn't run measurement-definition, offer:

> I can do a quick decomposition from a plain-language description, but
> the output will be rough (Tier 1). For better results, use the
> **measurement-definition** skill first to set up the project.
>
> If you want to proceed anyway, just describe what you're trying to
> measure in a sentence or two.

Work from their description but note in the output that no project exists.
Don't write files in this case — just present the tree for discussion.

## Next Steps

- To put uncertainty ranges on each component, use the **prior-estimation** skill.
- To check your calibration before estimating, use the **calibration-trainer** skill.
- To run the full guided workflow, use the **measure** skill.
