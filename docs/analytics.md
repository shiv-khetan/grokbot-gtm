# Analytics and attribution

Good analytics for one person is small: a few columns, logged the same way every time, compared fairly. `scripts/metrics.py` does the arithmetic so you spend the weekly review deciding, not calculating.

## What to record

One row per **observation** in `work/results.csv`. Log the same post again at a later age as a new row; the script picks the observation closest to the window you ask for.

| Column | Meaning |
| --- | --- |
| post_id | Your ID for the post, e.g. `launch-01-A-v2` |
| platform | `x`, `linkedin`, `youtube`, `instagram`, `tiktok`, `reddit`, `threads`, `bluesky` |
| url | Public URL |
| published_at, observed_at | ISO 8601 with time zone, e.g. `2026-12-18T08:30:00+05:30` |
| audience | Which segment it was written for |
| format | `post`, `thread`, `reply`, `video`, `short`, `carousel`, `article` |
| pattern_id | The pattern it tests (from `patterns.md`), or blank |
| experiment_id | The experiment it belongs to, or blank |
| goal | The one metric this post was meant to move |
| views | Impressions, reach or views. Note which in `notes` if a platform differs. |
| likes, comments, reposts, shares, saves, clicks, follows | Counts as shown. Leave blank if unavailable. |
| avg_watch_s | Average watch time in seconds, for video |
| notes | Anything unusual: a big account shared it, posted at 3 a.m., and so on |

## Platform names to columns

Platforms name the same action differently. Log it in the column on the right.

| Platform calls it | Column |
| --- | --- |
| Impressions, reach, views, plays | views |
| Replies (X, Threads, Bluesky) | comments |
| Bookmarks (X), saves (Instagram, LinkedIn) | saves |
| Sends, shares via DM, copy link | shares |
| Retweets, reposts, quotes, remixes | reposts |
| Upvotes, likes, hearts | likes |
| Subscribers gained, new followers | follows |
| Link clicks, URL clicks, profile link taps | clicks |
| Average view duration, average watch time (seconds) | avg_watch_s |

Platform values are lowercase: `x`, `linkedin`, `youtube`, `instagram`, `tiktok`, `reddit`, `threads`, `bluesky`. `validate` rejects anything else, so "X" and "Twitter" never split your baseline.

## Metrics by goal

| Goal | Metric | Why |
| --- | --- | --- |
| Conversation | comments per 1,000 views | Replies and comments are predicted and rewarded on X, LinkedIn and Threads |
| Usefulness | (saves + shares) per 1,000 views | People keep and send what's useful |
| Attention | avg_watch_s, completion | YouTube, Instagram and TikTok all lean on watch time |
| Growth | follows per 1,000 views | The audience you keep |
| Conversion | clicks per 1,000 views, then UTM visits and sign-ups | What actually moves the business |

Rate per 1,000 views = 1,000 × count ÷ views. The script skips a rate when views or the count is missing.

## Commands

```sh
python scripts/metrics.py validate work/results.csv
python scripts/metrics.py report work/results.csv --metric comments --window 24
python scripts/metrics.py patterns work/results.csv --metric saves --window 24
python scripts/metrics.py experiments work/results.csv --experiments work/experiments.csv
```

Add `--json` to any command for machine-readable output Grok Bot can read.

- **validate** finds bad timestamps, negative counts, duplicate observations and observations before publishing.
- **report** shows each post's rate at the chosen age and how it compares with your baseline (median) on that platform.
- **patterns** computes each pattern's uplift and lifecycle status (see [learning-loop.md](learning-loop.md)).
- **experiments** checks each experiment against its target and says whether it has enough posts to judge.

## Attribution

Platforms show you views and clicks. They don't show who signed up, starred the repo or bought. Close the gap with three habits:

1. **UTM tags on every link.**
   `https://example.com/?utm_source=x&utm_medium=social&utm_campaign=launch-01-A-v2`
   Use the platform as `utm_source` and the post ID as `utm_campaign`. Your site analytics then shows which post brought each visit.
2. **Ask.** Add "How did you hear about this?" to sign-up forms and waitlists.
3. **Watch follower changes** in the hours after a post, and note them in `notes`.

Attribution is never perfect. Someone might see five posts and click the sixth. Use it to spot direction, not to award credit to a single post.
