# Grok Bot GTM starter

An open-source go-to-market (GTM) system you run with Grok Bot. Write down who you're for and why, draft native posts for any platform, keep a person in charge of every word, and let a weekly loop learn what actually works for *your* readers.

It's a set of plain files: Markdown, CSV and two small Python scripts with no dependencies. No platform credentials, no scheduling service, no autoposting.

```text
   FOUNDATION ──→ PLAN ──→ DRAFT / REPLY ──→ you approve & post ──→ LOG
       ↑                                                              │
       └──── LEARN: patterns promoted, faded or retired ←── REVIEW ←──┘
```

## What's inside

| Part | What it gives you |
| --- | --- |
| [GTM foundation](docs/gtm-foundation.md) | Ideal readers, positioning, channels, messaging, analytics and guardrails, in one file Grok Bot reads first |
| [Channel playbooks](docs/channels/README.md) | X, LinkedIn, YouTube, Instagram, TikTok, Reddit, Threads and Bluesky: what each platform has said about ranking, and what to measure |
| [X playbook](docs/channels/x.md) | Grounded in X's open-source ranker, [xai-org/x-algorithm](https://github.com/xai-org/x-algorithm): predicted actions, negative signals, filters and adjustments |
| [Self-learning loop](docs/learning-loop.md) | Observe, hypothesise, test, measure, decide. Patterns earn their status from your data and lose it when they fade. |
| [Analytics](docs/analytics.md) | One CSV schema for every platform, rates per 1,000 views, baselines, UTM attribution |
| [START_HERE.md](START_HERE.md) | The prompt: commands and the human approval gate |
| [scripts/](scripts/) | `check.py` lints drafts per platform; `metrics.py` computes rates, baselines, pattern status and experiment verdicts |

## Try the demo in two minutes

1. Choose **Use this template** on GitHub, or **Code → Download ZIP**.
2. Open the folder in a Grok Bot workspace that can read files. With chat only, paste [START_HERE.md](START_HERE.md) and [examples/demo.md](examples/demo.md).
3. Send: `Read START_HERE.md and run DEMO with examples/demo.md. Show me the evidence for each draft and stop for review.`
4. The example includes a claim nobody measured. The bot should flag it and leave it out. Ask for a revision, then approve with the exact line it shows. The demo is fictional; keep it off social media.

Then try the analytics on the fictional example data:

```sh
python scripts/metrics.py report examples/results.csv --metric saves+shares --platform x
python scripts/metrics.py patterns examples/results.csv --metric saves+shares
python scripts/metrics.py experiments examples/results.csv --experiments examples/experiments.csv
```

You'll see one pattern proven, one retired, one still testing, and a post skipped because it was only checked after 2 hours.

## Use it for your own work

Copy the templates into a private `work/` folder, which Git ignores.

```sh
mkdir work && cp template/* work/
```

```powershell
Copy-Item -Path template -Destination work -Recurse -ErrorAction Stop
```

Then, in a fresh Grok Bot chat:

| When | Send | You get |
| --- | --- | --- |
| Once | `SETUP` | The biggest gaps in your foundation, as questions |
| Weekly | `PLAN x 2` | A two-week plan and one experiment to approve |
| You have a source | `DRAFT launch-01 x from <link>` | Two source-backed options, each tied to a pattern or marked control |
| Another platform | `REPACK launch-01-A-v1 linkedin` | The same facts, re-cut natively |
| You want a change | `REVISE launch-01-A-v1. Lead with the problem.` | A new version that needs fresh approval |
| Daily | `REPLY reply-07 x` plus a fresh thread | One reply worth posting, or a reason to skip |
| Research | `SCOUT x` | One structural difference and a testable pattern |
| You posted | `LOG` plus the URL and numbers | A validated row in results.csv |
| Weekly | `REVIEW x comments`, then `LEARN` | Rates against your baseline, pattern status changes, one proposed edit |

Grok Bot can run SCOUT, REVIEW and LEARN as scheduled routines, because they only read data and propose changes. Approval and publishing are never scheduled.

## Scripts

Python 3.9+, standard library only. On Windows use `python`; on macOS and Linux, `python3`.

```sh
python scripts/check.py --self-test
python scripts/check.py --platform x "Like if you agree"        # exit 2: engagement bait
python scripts/check.py --platform linkedin --file work/draft.txt
python scripts/metrics.py self-test
python scripts/metrics.py validate work/results.csv
```

`check.py` flags filler, engagement bait, hype, over-length posts and too many hashtags, and lists every number, link and mention to verify. X length uses an approximation of X's weighting (links count 23, CJK and emoji count 2). Edit limits and phrase lists in [scripts/rules.json](scripts/rules.json). Exit 0 means no flags, not approval.

`metrics.py` turns `results.csv` into decisions: rates per 1,000 views at a fixed age, a baseline from your control posts, and a status for every pattern and experiment. Add `--json` for output Grok Bot can read.

## Principles

- **Evidence or nothing.** Every public claim traces to a source in your evidence table.
- **A person approves every word.** The bot drafts, checks and waits. You publish.
- **Rates, baselines, same age.** Never compare a viral week with a quiet one by raw counts.
- **Patterns expire.** What worked last quarter is re-tested, not assumed.
- **Native per platform.** One idea, re-cut for each feed, never pasted everywhere.
- **Private stays local.** Real material lives in `work/`. Don't put passwords, API keys, customer records or private messages into a prompt. Check `git status` before you share a copy.

## Sources

Platform claims link to their sources in each playbook. Platforms change their systems often; each playbook says when it was checked. Corrections are welcome as pull requests.

## License

[MIT](LICENSE) © 2026 Shivam Khetan. Use it, fork it, adapt it.
