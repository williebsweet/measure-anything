# The Clarification Chain

This reference provides the detailed methodology for transforming vague
concerns into precisely defined measurands. Load this when the user is
struggling to define what they want to measure, or when the agent needs
deeper examples of the clarification process.

---

## Hubbard's Clarification Chain

Every measurement starts with a decision, not a metric. The clarification
chain is a sequence of questions that moves from "we should measure X" to
a precise, observable, decision-relevant quantity.

### The Core Sequence

1. **What decision does this inform?**
   The measurement only matters if it changes a decision. If no decision
   would change regardless of the measurement result, the measurement has
   zero value — stop here.

2. **What do you mean by [the thing]?**
   Vague terms like "quality," "engagement," or "risk" mean different things
   to different people. Clarify until the concept is specific enough that
   two people would agree on whether it went up or down.

3. **What would you see if it were high? If it were low?**
   This is the key question. Observable consequences make the abstract
   concrete. "Employee engagement is high" might mean: fewer sick days,
   more voluntary contributions, higher referral rates, longer tenure.

4. **How would you detect it?**
   Move from "what you'd see" to "what you'd count." Every observable
   consequence has a measurable proxy: days, counts, rates, durations,
   amounts.

5. **What units could you express this in?**
   Force a unit — even a rough one. "Percentage change," "count per month,"
   "dollars per year," "days until." Units make estimation possible.

6. **What's the threshold?**
   At what level would your decision change? This is the most important
   number in the entire process. Without it, value-of-information
   calculations are impossible.

7. **What's the cost of being wrong?**
   Estimate in both directions:
   - False positive: you act when you shouldn't have
   - False negative: you don't act when you should have
   
   These don't need to be precise — rough estimates drive VoI calculations.

---

## Examples: Vague to Precise

### Example 1: "Employee Engagement"

**Vague:** "We need to measure employee engagement."

**Clarification:**
- Decision: Should we invest $200K in a new employee experience program?
- Observable consequences of high engagement: lower voluntary turnover,
  higher internal referral rate, more discretionary effort (measured by
  code commits outside core hours, voluntary participation in initiatives)
- Units: Annual voluntary turnover rate (percentage)
- Threshold: If turnover would drop by more than 3 percentage points,
  the program pays for itself
- Cost of wrong: $200K wasted if program doesn't work; $400K/year in
  replacement costs if turnover stays high and we don't act

**Measurand:** "Expected reduction in annual voluntary turnover rate
attributable to the proposed employee experience program"

### Example 2: "Product-Market Fit"

**Vague:** "Do we have product-market fit?"

**Clarification:**
- Decision: Should we raise a Series A and scale sales, or pivot?
- Observable consequences of high PMF: users return without prompting,
  organic growth exceeds paid, customer cohorts show retention
- Units: 30-day retention rate for unpaid signups
- Threshold: If 30-day retention exceeds 40%, raise and scale
- Cost of wrong: $2M+ raised and burned on scaling a product nobody
  wants; or missing a market window by pivoting unnecessarily

**Measurand:** "30-day retention rate for organic (unpaid) signups
as a proxy for product-market fit"

### Example 3: "Cybersecurity Risk"

**Vague:** "We need to assess our cybersecurity risk."

**Clarification:**
- Decision: Should we hire a dedicated security team ($500K/year) or
  continue with the current part-time approach?
- Observable consequences of high risk: more vulnerabilities in scans,
  longer time-to-patch, more incidents, more data exposed
- Units: Expected annual cost of security incidents (dollars)
- Threshold: If expected annual incident cost exceeds $300K, the dedicated
  team pays for itself
- Cost of wrong: $500K/year on a team we don't need; or a $2M breach
  we could have prevented

**Measurand:** "Expected annual cost of security incidents under the
current security posture"

---

## The Rule of Five

A powerful insight from Hubbard: if you randomly sample 5 items from
any population, there is a 93.75% chance that the median of the
population falls between the smallest and largest values in your sample.

This means you can learn something useful about almost anything with
just 5 observations. It demolishes the excuse "we can't measure that —
we'd need thousands of data points."

The math: each random sample has a 50% chance of being above the median
and 50% chance of being below. The probability that all 5 are above (or
all 5 are below) the median is (0.5)^5 = 3.125%. So the probability that
at least one is above and at least one is below — meaning the median is
bracketed — is 1 - 2(3.125%) = 93.75%.

---

## Common Failure Modes

### 1. Measuring what's easy instead of what matters

Organizations gravitate toward metrics they already collect (NPS, page
views, lines of code) even when those metrics are poor proxies for the
decision at hand. The clarification chain forces the question: "Does
this metric actually inform the decision?"

### 2. Confusing the metric with the thing

"We measure customer satisfaction with a 1-5 survey." But the survey
score is not satisfaction — it's a proxy. The question is what
satisfaction means in observable terms (repeat purchases, referrals,
support ticket volume) and whether the survey score tracks those.

### 3. Skipping the decision threshold

Without a threshold, you can measure forever without knowing when you
have enough information. The threshold converts a measurement into a
decision rule: "If X is above Y, we do A; otherwise, we do B."

### 4. Symmetric cost assumptions

People often assume the cost of being wrong is the same in both
directions. It rarely is. Acting when you shouldn't (wasting the
investment) usually has a different cost than not acting when you
should (missing the opportunity or suffering the loss).

### 5. Anchoring on existing beliefs

"Everyone knows productivity drops when you go remote." This kind of
premature certainty is the enemy of good measurement. The clarification
chain should surface what people believe *and* how much evidence supports
that belief.
