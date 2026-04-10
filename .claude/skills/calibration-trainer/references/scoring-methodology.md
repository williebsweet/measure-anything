# Calibration Scoring Methodology

This reference provides the theoretical foundation for calibration training.
Load this when the user asks for deeper methodology or when calibration
results indicate persistent over/underconfidence.

---

## Hubbard's Calibration Training Methodology

Calibration is the ability to assess your own uncertainty accurately. A
well-calibrated person who says "I'm 90% confident" is right about 90% of
the time — not 50%, not 100%.

Research consistently shows that untrained estimators are overconfident:
their stated 90% confidence intervals contain the true answer only 50-60%
of the time. The good news is that calibration improves with training.

### The Equivalent Bet Technique

The most powerful calibration tool. Before finalizing your confidence
interval, translate the range into a bet:

> "Would I rather bet $1,000 that the true answer is inside my range
> (at 9:1 odds), or bet $1,000 on a spinner with a 90% green zone?"

If you'd prefer the spinner, your range is too narrow — widen it until the
bet feels equivalent. This forces you to confront your actual confidence
level rather than an anchored estimate.

### The Absurdity Test

After setting your range, check both tails:

> "Is there really less than a 5% chance the answer is below [my lower
> bound]? Less than a 5% chance it's above [my upper bound]?"

If you can easily imagine scenarios where the answer is outside your range,
your range is too narrow. This test catches the most common calibration
failure: anchoring on a central estimate and adding too little spread.

### The Rephrasing Technique

State the range in multiple ways to check consistency:

- "I'm 90% sure it's between X and Y"
- "I'd be surprised if it were below X" (should feel true)
- "I'd be surprised if it were above Y" (should feel true)
- "There's a 1-in-10 chance the answer is outside this range" (should feel true)

If any phrasing creates discomfort, adjust the range.

### Anchoring Countermeasures

When estimating, most people:
1. Start with an initial anchor (a guess at the center)
2. Adjust outward (but not far enough)

To counter this:
- Start from the extremes, not the center: "What's the absolute lowest
  this could possibly be? What's the absolute highest?"
- Then narrow inward to your 90% range
- This produces wider (more accurate) intervals than starting from the center

---

## Brier Score

The Brier score measures the accuracy of probability assessments for
binary (true/false) questions.

### Formula

```
Brier Score = (1/N) * Σ(forecast_i - outcome_i)²
```

Where:
- `forecast_i` is the stated probability (0 to 1)
- `outcome_i` is 1 if the statement is true, 0 if false
- N is the number of questions

### Interpretation

| Score | Interpretation |
|-------|---------------|
| 0.00 | Perfect — every probability matched the outcome exactly |
| 0.10 | Excellent calibration |
| 0.15 | Good — better than random, room for improvement |
| 0.25 | No skill — equivalent to saying 50% for everything |
| 0.50 | Bad — systematically wrong (confidently incorrect) |
| 1.00 | Perfectly wrong — said 100% on every false statement |

### Why Brier Score is Strictly Proper

A "strictly proper" scoring rule means you maximize your score by reporting
your true beliefs. There is no incentive to strategically misreport:

- If you believe something is 70% likely and report 70%, your expected
  score is better than if you report 60% or 80%.
- This means the Brier score rewards honesty, not gaming.

### Decomposition

The Brier score decomposes into three components:
- **Reliability:** How close your stated probabilities are to observed
  frequencies (lower = better calibration)
- **Resolution:** How much your probabilities vary from the base rate
  (higher = better discrimination)
- **Uncertainty:** The inherent unpredictability of the outcomes (not
  under your control)

---

## Calibration Curve Construction

A calibration curve plots stated probabilities against observed frequencies.

### Method

1. Bin all predictions into groups by stated probability:
   - Bin 1: 0-10%, Bin 2: 10-20%, ..., Bin 10: 90-100%
2. For each bin, compute:
   - Average stated probability (x-axis)
   - Fraction of outcomes that were actually true (y-axis)
3. Plot these points. Add a 45-degree diagonal reference line.

### Reading the Curve

- **Perfect calibration:** Points fall on the 45-degree line. When you
  say 70%, the outcome is true 70% of the time.
- **Overconfidence:** Points are closer to 50% than stated. When you say
  90%, the outcome is true only 70% of the time. The curve is "flatter"
  than the diagonal.
- **Underconfidence:** Points are further from 50% than stated. When you
  say 70%, the outcome is true 85% of the time. The curve is "steeper"
  than the diagonal.

### Small Sample Warning

With fewer than 20 binary questions, calibration curves are unreliable.
A bin may have 0-2 observations, making the frequency estimate meaningless.
The Brier score is more stable with small samples.

---

## Minimum Questions for Reliable Assessment

### Interval Questions

- **5 questions:** Barely useful. A hit rate of 60% vs 100% is only 2
  questions difference. Sampling noise dominates.
- **10 questions:** Minimum for a rough baseline. An 80% hit rate (8/10)
  vs a 90% hit rate (9/10) is distinguishable but marginal.
- **20+ questions:** Reliable assessment. The 95% confidence interval on
  hit rate narrows to approximately ±10%.

### Binary Questions

- **5 questions:** Too few for Brier score to be meaningful.
- **10 questions:** Minimum for a rough assessment.
- **20+ questions:** Reliable Brier score and enough data points for a
  basic calibration curve.

### Sessions for Trend Detection

- **1 session:** Baseline only. No trend possible.
- **2 sessions:** Direction can be observed but could be noise.
- **3+ sessions:** Trends become meaningful. This is the minimum for
  the scoring script to report a trend.

---

## Conceptual Obstacles to Good Calibration (from Chapter 5)

These are the cognitive biases that make calibration difficult. Being
aware of them is the first step to countering them.

### Anchoring Bias

The tendency to rely too heavily on the first piece of information
encountered. In calibration:
- You think of a central estimate first (the anchor)
- You adjust your range outward, but not far enough
- Result: ranges that are 40-60% as wide as they should be

**Counter:** Start from the extremes, then narrow.

### Availability Bias

The tendency to overweight information that comes to mind easily. In
calibration:
- Recent or vivid examples feel more probable
- Rare but memorable events get overweighted
- Common but unremarkable events get underweighted

**Counter:** Ask "Am I thinking of this because it's likely, or because
it's memorable?"

### Overconfidence

The most universal finding in calibration research. Virtually everyone
is overconfident when first tested:
- People given 90% CI tasks typically achieve 40-60% hit rates
- After training, hit rates improve to 80-95%
- Complete elimination of overconfidence is rare but significant
  improvement is typical

**Counter:** All of the techniques above (equivalent bet, absurdity test,
rephrasing, anchoring countermeasures).

### Confirmation Bias

The tendency to seek and interpret information in ways that confirm
existing beliefs. In calibration:
- You set a range, then rationalize why it's correct
- You ignore evidence that your range might be wrong
- You remember hits and forget misses

**Counter:** Actively seek reasons your range might be wrong before
finalizing it. "What would make this answer much higher/lower than I
expect?"
