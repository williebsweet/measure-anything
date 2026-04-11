# Decomposition Patterns

This reference covers the methodology for breaking complex measurands into
observable components. Load this when the user needs deeper guidance on
how to decompose, or when decomposition isn't yielding useful components.

---

## Why Decompose?

Most "hard to measure" problems become tractable once you break them into
smaller pieces. The goal is not exhaustive taxonomy — it's to find pieces
you can actually put ranges on.

Decomposition is useful when:
- The measurand is too abstract to estimate directly ("brand value," "culture")
- Different stakeholders would estimate the whole very differently
- You suspect a few components dominate the uncertainty

Decomposition is NOT useful when:
- You can already give a reasonable direct estimate
- The components are less observable than the whole
- You'd just be adding estimation noise

Rule of thumb: if decomposition doesn't increase your confidence in the
answer, stop decomposing.

---

## Consequence-First Decomposition

The most common mistake is decomposing top-down by taxonomy: "customer
satisfaction has these 5 dimensions." This produces categories, not
measurables.

**Consequence-first decomposition** starts from the opposite direction:
what would we *observe* if the thing were different from what we expect?

Example — decomposing "product quality":

**Bad (taxonomy):**
- Product quality
  - Reliability
  - Usability
  - Performance
  - Aesthetics

These are still abstract. You'd have to decompose each one again.

**Good (consequences):**
- Product quality
  - If quality were higher, support tickets per user would drop
  - If quality were higher, 30-day retention would be higher
  - If quality were higher, NPS detractor count would fall
  - If quality were higher, time spent in feature would increase

These are observable. Each has a number you can estimate.

---

## Measurement Inversion

A powerful heuristic from Hubbard: measure the thing by measuring its
effects, not the thing itself.

Examples:
- **Employee morale** — instead of surveying, measure voluntary turnover,
  internal referral rate, sick days, discretionary effort
- **Brand strength** — instead of brand surveys, measure price premium
  over commodity alternatives, unpaid mention rate, search volume
- **Security posture** — instead of security audits, measure incident
  frequency, time-to-detection, time-to-remediation
- **Code quality** — instead of subjective reviews, measure bug reopen
  rate, time to onboard new engineers, hotfix frequency

The effects are almost always more observable than the cause. And if
the effects change when you think the cause has changed, that's strong
evidence you're measuring the right thing.

---

## Domain Patterns

### Financial Measurands

Typical decomposition:
- Revenue changes → price, volume, customer mix
- Cost changes → fixed, variable (labor, materials, overhead)
- Profitability → revenue - costs, with sensitivity to each

Watch for: confusing accounting categories with economic drivers. "Marketing
spend" is a category; "cost per acquired customer" is a driver.

### Operational Measurands

Typical decomposition:
- Throughput → cycle time, batch size, utilization, yield
- Quality → defect rate, rework rate, customer-reported issues
- Efficiency → output per input unit (labor-hour, machine-hour, dollar)

Watch for: decomposing into things you already measure. If you already
track cycle time and it's not informative for this decision, don't
decompose into it.

### Human Capital Measurands

Typical decomposition:
- Engagement → voluntary turnover, referral rate, discretionary effort,
  tenure distribution
- Productivity → output per FTE, billable hours, completion rate
- Skill → time-to-competency, project success rate, peer rating

Watch for: measuring surveys instead of behavior. Surveys are cheap but
noisy proxies; behavior is the signal.

---

## "What Would You See?" Variations

When the user gets stuck, try these prompts:

- "If this were 10x better than you think, what would be different?"
- "If this were half as good as you hope, what would you notice?"
- "What would a competitor see that would tell them we're winning/losing here?"
- "What would a customer's behavior look like if this were high/low?"
- "If a new employee joined tomorrow, what would they observe about this?"
- "What's the earliest warning sign you'd see if this changed direction?"

Different framings unstick different users. Try multiple.

---

## Depth Control

The default is 3 levels deep. Why?

- **Level 1 (root):** The measurand itself
- **Level 2:** Observable consequences
- **Level 3:** Underlying drivers of each consequence

Most problems bottom out here. Going deeper usually means either:
- You're decomposing into things that are no more observable than the parent
- You're starting to measure causes of causes (which is its own problem)

**Override the default** when:
- A level-3 node is clearly non-observable and has an obvious sub-structure
- The decision is complex enough that level-3 estimates would be too rough
- The uncertainty is concentrated in one subtree that deserves more detail

**Don't override** just because the user is uncomfortable estimating. That
discomfort is signal — it tells you where measurement effort should go.

---

## When Decomposition Fails

Signs you're not decomposing well:
- Components are still abstract ("culture," "motivation," "synergy")
- Components are correlated (estimating one tells you the other)
- Components aren't observable in the timeframe that matters
- Components sum to more than 100% of the thing you're trying to measure

Fixes:
- **Abstract components:** re-apply the "what would you see?" test
- **Correlated components:** tag the dependency, consider collapsing into one
- **Not observable in time:** look for leading indicators
- **Over-summing:** you probably have a taxonomy, not a decomposition. Start over from consequences.
