---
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
---

## Overview

This skill walks each leaf of a decomposition and collects uncertainty
distributions. It supports three input modes reflecting progressively
more calibrated input:

- **Rough (Tier 1):** Just low and high → uniform distribution
- **Estimated (Tier 2):** Low, most likely, high → PERT distribution (default)
- **Calibrated (Tier 3):** User specifies distribution type and parameters

Output is a versioned snapshot in `priors.json`. Re-running the skill
appends new versions so historical estimates are preserved.

## Procedure

### Step 1: Load Context

1. Read `.measure/projects/index.json`.
2. Ask the user which project:
   > **Which project?**
   > 1. [name] — [decision] (status: [status])
3. After selection, read:
   - `.measure/projects/{slug}/definition.json` — decision context
   - `.measure/projects/{slug}/decomposition.json` — leaf nodes (may not exist)
   - `.measure/projects/{slug}/priors.json` — previous snapshot (may not exist)
   - `.measure/calibration.json` — calibration profile

**If no decomposition exists:** Offer tier 1 fallback:
> I don't see a decomposition for this project. I can either:
> 1. Run **decomposition** first for better estimates (recommended)
> 2. Accept a plain-language list of variables and estimate each directly

### Step 2: Calibration Adjustment

Read the calibration summary. Apply one of these prefaces:

**If interval hit_rate < 0.80 (overconfident):**
> Your calibration history shows a [X]% hit rate on interval questions
> — you tend to give ranges that are too narrow. For this session, try
> to make each range about 30-50% wider than feels natural. After each
> estimate, I'll ask you to double-check with the absurdity test.

**If interval hit_rate > 0.95 (underconfident):**
> Your calibration history shows a [X]% hit rate — your ranges are
> wider than needed. You can tighten them this session.

**If hit_rate is 80-95%:**
> Your calibration is well-tuned. Trust your instincts.

**If no calibration history:**
> You don't have calibration history yet. Your estimates will be more
> reliable with 10-20 calibration questions first via the **calibration-trainer**
> skill. Want to do that, or proceed without calibration?

Don't gate on calibration — proceed if the user wants to.

### Step 3: Explain the Input Modes

Before starting, briefly explain the three modes:

> **For each variable, you can choose how detailed to be:**
>
> - **Rough:** Just give me a low and high (90% confidence interval).
>   I'll use a uniform distribution.
> - **Estimated:** Low, most likely, and high. I'll use a PERT distribution.
>   This is the default and usually the best choice.
> - **Calibrated:** If you have strong knowledge of the distribution shape
>   (e.g., normal with known mean and std), specify it directly.
>
> Which mode would you like to use? (default: Estimated)

### Step 4: Walk Each Leaf

**IMPORTANT: Present ONE leaf at a time, then STOP and wait for the user's
response before moving on.**

For each leaf node in the decomposition (or each variable in the plain-
language list):

> **Variable N of M:** [node name] — [description]
>
> Unit: [unit from definition.json or ask]
>
> What's your 90% confidence interval?
> - **Low** (5% chance below):
> - **High** (5% chance above):
> - **Most likely** (if using Estimated mode):

Collect the response.

### Step 5: Absurdity Test

After each estimate, apply Hubbard's absurdity test:

> Let me double-check:
> - Is there really less than a 5% chance the answer is below [low]?
>   Can you imagine a scenario where it's lower?
> - Is there really less than a 5% chance the answer is above [high]?
>   Can you imagine a scenario where it's higher?

If the user hesitates on either tail, widen the range on that side.

Then ask for reasoning:

> Briefly — what's driving your estimate? (1-2 sentences)

Move to the next leaf.

For deeper methodology, read `references/estimation-heuristics.md`.

### Step 6: Change Detection

If `priors.json` already exists for this project, compare the current set
of leaf nodes against the previous snapshot's estimates:

- **New nodes** (in decomposition but not in previous snapshot): need
  fresh estimates
- **Removed nodes** (in previous snapshot but not in decomposition): note
  them but don't include in new snapshot
- **Unchanged nodes:** offer to keep the previous estimate or revise

> Since the last snapshot:
> - New: [list] — these need estimates
> - Removed: [list] — dropped from decomposition
> - Unchanged: [list] — keep previous estimates, or revise?

### Step 7: Confirm and Save

Present the collected estimates for confirmation:

> **Here are your estimates:**
>
> 1. **[node name]:** [distribution type] — low=[X], most_likely=[Y], high=[Z] [unit]
>    *Reasoning:* [reasoning]
> 2. ...
>
> Tier: **[rough/estimated/calibrated]**
>
> Does this look right? Any changes?

After confirmation, build the JSON payload:

```json
{
  "slug": "<project-slug>",
  "tier": "estimated",
  "calibration_session_id": "<latest session ID from calibration.json, or null>",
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
```

Run the save script:

```bash
echo '<json_payload>' | uv run python .claude/skills/prior-estimation/scripts/save_priors.py
```

Parse the output — it confirms version, snapshot count, and path.

### Step 8: Summary and Next Steps

> **Priors saved.**
> - **Version:** [version] (snapshot [snapshot_count] of this project)
> - **Estimates:** [estimate_count] across [tier] tier
> - **File:** [priors_path]
>
> Your project is now in the **estimated** state.

Suggest next steps:

> **What to do next:**
> - To compute whether further measurement is worth the cost, use the
>   **value-of-information** skill.
> - To simulate the combined distribution and see the range of outcomes,
>   use the **monte-carlo-sim** skill.
> - To run the full guided workflow, use the **measure** skill.

## Edge Cases

### No Decomposition Exists

Accept a plain-language list of variables. Estimate each the same way,
but note in the reasoning field that this is a tier-1 estimate (no
structured decomposition backing it).

### User Gives Point Estimates Instead of Ranges

Redirect:
> A point estimate assumes zero uncertainty — that's almost never the
> case. What's your 90% confidence interval? Give me a low and high
> that you're 90% sure the true answer falls between.

### User Gives a Very Narrow Range

Apply the equivalent bet test aggressively:
> Would you bet $1,000 at 9:1 odds that the true answer is inside that
> range? If you'd rather bet on a 90% green spinner, your range is too
> narrow.

Also apply the absurdity test — imagine scenarios where the answer is
outside the range.

### User Wants Uniform for a Variable Where PERT Would Be Better

If they have a sense of where the "most likely" value is, push gently
for PERT:
> You sound like you have a rough most-likely value — what is it? PERT
> captures that shape better than uniform.

If they genuinely don't, accept uniform (tier 1).

### Decomposition Changed Since Last Snapshot

Handle in Step 6. Don't overwrite old snapshots — append a new one. The
version linkage preserves history.

### No Calibration History

Suggest but don't gate. Uncalibrated estimates are still better than no
estimates. Flag this in the output:
> Snapshot saved without calibration data. Your uncertainty bounds may
> be understated — consider running **calibration-trainer** and
> re-estimating when you have history.

## Next Steps

- To compute whether further measurement is worth the cost, use the **value-of-information** skill.
- To simulate the combined outcome distribution, use the **monte-carlo-sim** skill.
- To check your calibration first, use the **calibration-trainer** skill.
- To run the full guided workflow, use the **measure** skill.
