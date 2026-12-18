# The self-learning loop

A tactic you learn from a tutorial is often already fading: by the time everyone knows it, the feed has adjusted and everyone is copying it. A one-week snapshot goes stale for the same reason. So this template doesn't store "what works". It stores **hypotheses with evidence, a status and an expiry**, and updates them every week from your own results.

```text
   OBSERVE ──→ HYPOTHESISE ──→ TEST ──→ MEASURE ──→ DECIDE
      ↑                                               │
      └──────────── update foundation & patterns ←────┘
```

| Step | What happens | Command | File |
| --- | --- | --- | --- |
| Observe | Compare winners and weaker posts **from the same creator**, so audience size cancels out | `SCOUT` | `work/watchlist.csv` |
| Hypothesise | Turn one difference into a testable pattern ("a number in the first line gets more replies") | `SCOUT` | `work/patterns.md` |
| Test | Use the pattern on a few of your own posts, changing one thing at a time | `PLAN`, `DRAFT` | `work/experiments.csv` |
| Measure | Log every post at the same age and compare per 1,000 views with your baseline | `LOG`, `REVIEW` | `work/results.csv` |
| Decide | Promote, keep testing or retire the pattern; propose one change to the foundation | `LEARN` | `work/patterns.md`, `work/decisions.md` |

## Pattern lifecycle

`scripts/metrics.py patterns` computes each pattern's status from your results. Exact rules:

- **Snapshot.** For each post it uses the observation closest to the window (24 hours by default), within a tolerance of a quarter of the window (±6 hours). A 2-hour check never stands in for 24 hours; skipped posts are listed.
- **Baseline.** The median rate of your **control posts** (no `pattern_id`) on the same platform and metric. If you have no control posts yet, it falls back to all posts on that platform and says so. A zero baseline gives no uplift.
- **Uplift.** For each post, `post rate ÷ baseline`; the pattern's uplift is the median of those. 1.3 means 30% better than your typical post.

Statuses are checked **in this order**, and the first match wins:

| Status | Rule | Meaning |
| --- | --- | --- |
| testing | fewer than 3 posts | Too early to say anything |
| retire | uplift < 0.8 | Stop using it |
| fading | the last two posts both below baseline | It worked; it may be wearing off. Re-test or retire. |
| proven | 5+ posts, uplift ≥ 1.2 | A default, until it fades |
| promising | 3–4 posts, uplift ≥ 1.2 | Keep using; keep measuring |
| neutral | anything else | No clear effect |
| … (stale) | added when its newest post is 30+ days older than your newest post | Re-test before trusting it |

A pattern you've written down but never logged is **untested**; mark that yourself in `patterns.md`.

Proven is never permanent. Because fading is checked before proven, a proven pattern whose last two posts fall below baseline drops to fading on the next review. That's the "self-adapting" part: the loop notices decay without you having to.

Metrics can be a single column (`comments`) or a sum (`saves+shares`). `avg_watch_s` is used as-is, not per 1,000 views. The thresholds are constants at the top of `scripts/metrics.py`.

## Rules that stop you fooling yourself

1. **Same age.** Compare posts observed at the same time after publishing (24 hours by default).
2. **Same platform, same metric.** Don't compare LinkedIn comments with X replies.
3. **One change at a time.** If you change the hook and the format, you won't know which mattered.
4. **Three before believing.** One good post is a reason to test again, not a rule.
5. **Keep a control.** Post your usual format some of the time so the baseline stays honest.
6. **Blank isn't zero.** A missing metric is blank, not 0.
7. **Structures, not stories.** Learn how other creators build posts. Never copy their words, numbers or experiences.

## Cadence

| When | What | Time |
| --- | --- | --- |
| Daily | Draft and approve, reply in fresh threads, log yesterday's posts at 24 hours | 15–20 min |
| Weekly | `REVIEW`, then `LEARN`: update patterns and experiments, propose one foundation edit | 20 min |
| Monthly | Re-read the foundation, check each channel's playbook and the X repo's Notable Updates, refresh the watchlist | 30 min |

## Running it with Grok Bot

Grok Bot can run SCOUT, REVIEW and LEARN on a schedule as routines, because they only read data and propose changes. Approvals and publishing are never part of a scheduled run. See [START_HERE.md](../START_HERE.md).
