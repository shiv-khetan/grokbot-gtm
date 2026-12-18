# GTM foundation

Go-to-market (GTM) is the plan for how the right people find out about your work, decide it's for them and act. Companies answer it with sales and marketing teams. One builder can answer it with a few files and a weekly habit. The questions are the same.

Fill in [template/foundation.md](../template/foundation.md) (your copy lives in `work/foundation.md`) with these answers. Grok Bot reads that file before every draft, reply and review, so everything it writes stays tied to one strategy instead of chasing whatever is trending.

## 1. Who? Your ideal reader

The ideal customer profile (ICP) in B2B is the company most likely to buy. For a personal brand or a small product, it's the reader most likely to care, act and come back.

Describe two or three segments. For each one, answer:

| Field | Ask yourself | Example |
| --- | --- | --- |
| Who they are | Role, level, context | Backend engineers at startups |
| Job to be done | What are they trying to get done? | Keep a few Linux servers healthy without a full DevOps team |
| Pain | What's hard today? | SSH-ing into each box to check services |
| Trigger | What makes them look for help now? | A 2 a.m. outage |
| Where they gather | Which platforms, communities, newsletters? | X, Hacker News, r/selfhosted |
| What they reward | What earns their attention? | Real numbers, honest trade-offs, demos |
| What they punish | What makes them scroll past or mute? | Hype, vague claims, engagement bait |

One segment is primary. The others get packaged versions of the same work (see step 4).

## 2. Why you? Positioning

Positioning is the one sentence that explains why someone should pick you over the alternatives, including "do nothing".

> For **[segment]** who **[job or pain]**, **[you or your product]** is the **[category]** that **[key benefit]**. Unlike **[alternative]**, **[proof-backed difference]**.

Rules:

- Every claim in that sentence must be backed by a row in your evidence table. No proof, no claim.
- Pick two or three **topics** (content pillars) you'll be known for. Anything outside them is off-topic. Off-topic posts confuse both readers and recommendation systems about who you're for.
- Write down what you will **not** talk about. A clear "no" list makes the "yes" list believable.

## 3. Where? Channels

Each platform does a different job. Pick one **primary** channel, where you show up most, and at most one or two **secondary** channels. Give each one a role:

| Role | What it does | Typical channels |
| --- | --- | --- |
| Discovery | Strangers find you | X, TikTok, Instagram Reels, YouTube Shorts, Reddit |
| Depth | People learn how you think | YouTube long-form, LinkedIn posts, newsletters, blogs |
| Conversation | You join where your readers already talk | X replies, Reddit, LinkedIn comments, Discord |
| Conversion | People take the action you want | Your site, waitlist, repo, store page |

Read the playbook for each channel you pick in [docs/channels/](channels/). Each covers what the platform has said publicly about ranking, formats, limits and what to measure.

## 4. How? Messaging

Messaging turns positioning into words for each segment. Same work, different packaging.

For every idea, decide per segment:

| | Segment A | Segment B | Segment C |
| --- | --- | --- | --- |
| Hook | The tension they recognise | | |
| Proof | The evidence they trust (numbers, demo, quote) | | |
| Format | What they consume (thread, short video, carousel) | | |
| Call to action | One next step | | |
| Signal you want | Replies, saves, shares, clicks, follows | | |

A good hook makes sense on its own in a feed. A good post earns one specific action. Never stack three asks.

## 5. Did it work? Analytics and attribution

Decide the metric before you post, not after. See [docs/analytics.md](analytics.md).

- **One goal metric per post**, chosen from its job: replies for conversation, saves or sends for usefulness, clicks for conversion, follows for growth.
- **Rates, not raw counts.** Compare per 1,000 views so a big week doesn't fool you.
- **Your own baseline.** Compare a post with your own typical post on the same platform, at the same age.
- **Attribution.** Tag every link with UTM parameters, ask "how did you hear about us?" where people sign up, and note follower changes around each post.

## 6. Guardrails

- Only claims you can prove. Every fact traces to the evidence table.
- A person approves every word before it's published. Grok Bot never posts, replies, likes, follows or messages.
- No engagement bait, no dunking, no fake urgency. These trigger mutes, blocks and reports, which every major platform treats as strong negative signals.
- Respect each platform's rules on automation and self-promotion.

## How the pieces connect

```text
foundation.md  →  PLAN  →  DRAFT / REPLY  →  you post  →  LOG  →  results.csv
      ↑                                                   │
      └──── LEARN (patterns.md, experiments.csv) ←── REVIEW
```

The foundation is not written once. The weekly loop in [docs/learning-loop.md](learning-loop.md) proposes evidence-backed edits to it, and you approve or reject each one.
