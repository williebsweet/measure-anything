# Estimation Heuristics

This reference provides the methodology behind prior estimation. Load this
when the user needs deeper guidance on estimation technique, wants to
understand the distribution choices, or is struggling with calibration.

---

## "You Know More Than You Think"

One of Hubbard's core claims: when people say "we have no data" or "it's
impossible to estimate," they almost always know enough to produce a
useful range. The problem is not lack of knowledge — it's lack of
structured thinking about uncertainty.

Research evidence:
- **Subject matter experts beat pure models** on novel estimation tasks
  when properly calibrated (Tetlock's "Superforecasting" work).
- **Even non-experts** improve dramatically with 30 minutes of calibration
  training (Hubbard's own research shows 50% → 90% hit rates).
- **Prior beliefs contain information.** Bayesian updating works because
  even a rough prior is better than a uniform "I have no idea" stance.

The practical implication: push through user resistance. If someone says
"I can't possibly estimate that," ask narrower questions until they can:
"Would it be more than zero? More than 100? More than 1,000?" The answer
is always yes or no at some point, and that gives you bounds.

---

## The Equivalent Bet Technique

The most powerful calibration tool. Instead of asking "what's your 90%
confidence interval," ask:

> Imagine you could bet $1,000 at 9:1 odds that the true answer is
> inside your range. Would you take that bet?

If the user would rather bet on a fair spinner (90% green, 10% red) than
on their range, the range is too narrow — they're saying they have less
than 90% confidence.

If the user would rather bet on their range than the spinner, the range
is wider than necessary.

When these two bets feel equivalent, the range represents true 90%
confidence.

**Apply this at every estimate.** Especially when the user hesitates or
seems to be anchoring on a central value.

---

## Anchoring and Adjustment

Anchoring is the tendency to rely too heavily on an initial estimate
and adjust too little from it. It's one of the most robust findings in
behavioral research.

**How it hurts:** You think of your best guess first (the anchor), then
add ranges outward. The outward adjustment is almost always too small —
people settle on ranges that feel "roughly right" when they're actually
50% intervals, not 90%.

**How it helps:** Anchors from related data can reduce variance when
used deliberately. If you know that similar projects have historically
come in at X, that's a legitimate anchor for a new estimate — just
don't forget to widen the range.

**Countermeasure: start from extremes, not the middle.**

Instead of:
1. "My best guess is 50."
2. "The range is 40 to 60."

Do:
1. "What's the absolute lowest this could possibly be? 10."
2. "What's the absolute highest? 200."
3. "What's my 90% interval inside those extremes? Maybe 30 to 150."

This produces wider, better-calibrated ranges.

---

## The Absurdity Test

Hubbard's standard check. After the user gives a range, probe both tails:

> You said the low end is [X]. Is there really less than a 5% chance
> the answer is below [X]? What would have to be true for the answer
> to be below [X]?
>
> And you said the high end is [Y]. Less than 5% chance it's above [Y]?
> What scenarios would push it above [Y]?

If the user can easily imagine scenarios where the answer is outside the
range, the range is too narrow. Widen it.

**Apply this to every estimate.** It's cheap and catches the most common
calibration failure.

---

## The PERT Distribution

When the user gives three numbers (low, most_likely, high), we fit a PERT
distribution. PERT is a special case of the beta distribution parameterized
as:

```
alpha = 1 + 4 * (mode - min) / (max - min)
beta  = 1 + 4 * (max - mode) / (max - min)
```

scaled to `[min, max]`.

**Why PERT is the default for estimated-tier inputs:**
- Bounded (no infinite tails — matches how people actually think)
- Peaked around the mode (matches the "most likely" intuition)
- Asymmetric when min-mode distance ≠ mode-max distance (common in practice)
- Smooth — no step functions or discontinuities

**When NOT to use PERT:**
- The variable is unbounded on one side (use lognormal or normal)
- The user has calibrated specific distribution parameters (use those)
- The data is fundamentally discrete (use binomial, Poisson, etc.)
- The user only knows bounds, not a mode (use uniform)

**The `lambda=4` parameter** controls peakedness. Higher lambda = more
peaked around the mode, lower = flatter. 4 is the standard Hubbard value
and matches most people's intuition about "most likely" strength.

---

## Distribution Choice Cheat Sheet

| Input | Distribution | Tier |
|-------|-------------|------|
| Low, high only | Uniform | Rough |
| Low, most likely, high | PERT | Estimated |
| Mean ± std (symmetric) | Normal | Calibrated |
| Count of successes in trials | Beta | Calibrated |
| Count of events in period | Gamma-Poisson | Calibrated |
| Log-scale quantities | Lognormal | Calibrated |

For tier 1 and tier 2, always default to uniform and PERT respectively.
Calibrated-tier inputs let the user specify any of the above, but most
users will not go there — and that's fine.

---

## Calibration Adjustment

If the user has calibration history in `.measure/calibration.json`, use it
to adjust estimation advice.

**If hit_rate < 0.80 (overconfident):**

> Your calibration history shows a hit rate of [X]%. Your ranges tend to
> be too narrow. For this session, consciously widen each range by about
> 30-50% beyond what feels natural.

Also apply the equivalent bet test more aggressively on every estimate.

**If hit_rate > 0.95 (underconfident):**

> Your calibration history shows a hit rate of [X]%. Your ranges are
> wider than necessary — you can tighten them a bit.

**If no calibration history:**

Suggest (but don't gate):

> You don't have calibration history yet. Your estimates will be more
> reliable if you run 10-20 calibration questions first via the
> **calibration-trainer** skill. Want to do that, or proceed with
> uncalibrated estimates?

---

## Handling Resistance

Common user objections and responses:

**"I have no data on this."**
> You don't need data — you need your best current belief with an
> appropriate level of uncertainty. What's the range you'd be willing
> to bet against?

**"It depends on too many factors."**
> That's exactly why we decomposed it. For this specific sub-component,
> what's your range — assuming the other factors are whatever they end
> up being?

**"I'm not qualified to estimate this."**
> You're the person making the decision — your beliefs about this are
> what matter. Who would you trust to estimate this? Would they be within
> an order of magnitude of your guess?

**"The true answer could be anything."**
> Could it be negative? Could it be a trillion? Probably not. You already
> have bounds — let's find them.

Push through. The point is to surface beliefs, not to fabricate data.
