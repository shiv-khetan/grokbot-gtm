# X playbook

X publishes the code for its For You feed at **[github.com/xai-org/x-algorithm](https://github.com/xai-org/x-algorithm)** (Apache-2.0). This is the only major platform where you can read the ranker yourself, so this playbook sticks to what the repository says and marks everything else as practice.

> Checked against the README on 19 December 2026; its newest Notable Update is dated 26 October 2026. The repository changes often, so re-read the "Notable Updates" section before you rely on any detail below, and link the exact commit when you cite it.

## What the code says

**Candidates.** In-network posts come from Thunder, which keeps recent posts from accounts the viewer follows. Out-of-network posts come from Phoenix retrieval (viewer and post embeddings, nearest neighbours), SimClusters and a shared popular-posts list.

**Ranking.** A transformer model, Phoenix, predicts a probability for each action a viewer might take on a post. The README groups them like this:

| Group | Predicted actions |
| --- | --- |
| Engagement | favorite, reply, repost, quote, share, share via DM, share via copy link |
| Clicks | post, profile, link, photo expand, video open, quoted post |
| Attention | video quality view, dwell, dwell time, click dwell time, video continuation seconds, profile visit seconds |
| Author | follow author |
| Negative | not interested, mute author, block author, report, not dwelled |

**Scoring.** `Final Score = Σ (weight_i × P(action_i))`. Positive actions have positive weights, negative actions negative ones. Weights and switches live in `vm-ranker/params.rs` and `home-mixer/params/param.rs`; the shared arithmetic is in `xai-value-model/scoring.rs`. The README doesn't print weight values, so read the params files themselves for current numbers.

**A misconception the README corrects.** Weights scale each viewer's *predicted probability* of an action, not raw engagement counts. So it's wrong to say "one report cancels 468 likes". The prediction is driven largely by each viewer's own behaviour.

**Adjustments after scoring:**

- **Author diversity.** Each extra post from the same author in a session is scaled down. Posting five times in an hour competes with yourself.
- **Out-of-network discount.** Posts from accounts the viewer doesn't follow are scaled down, as are replies and reposts from accounts they do follow.
- **New-author boost.** Posts from authors whose impressions are below a threshold are lifted toward a target position. Small accounts get a deliberate chance.

**Filters before scoring** include duplicates, posts older than 48 hours (`AgeFilter`), posts the viewer has already seen, muted keywords, and blocked or muted authors. For new accounts, `NewUserMinEngagementFilter` drops out-of-network posts below an engagement threshold.

**Recent updates noted in the README (2026):** retrieval trained to surface posts people read all the way through, and ranking that estimates time spent on each post better. A content-understanding pipeline (`grox/`) classifies posts and detects spam.

## What that means for your posts (practice, not code)

| Code fact | What to do |
| --- | --- |
| Replies, quotes and shares are predicted outcomes | End with a specific question people can actually answer. Give them something worth sending to a friend. |
| Dwell time and read-through are predicted | Front-load the point. Make the first line make sense alone. Cut filler so people read to the end. |
| "Not dwelled", mute, block and report are negative predictions | No bait ("like if you agree"), no dunking, no misleading hooks. One muted viewer costs more than one like earns. |
| Link clicks are predicted, and so is dwell | A link can work if the post itself is worth reading. If a link tends to make people leave instantly, test putting it in the first reply. Measure; don't assume. |
| Author diversity scales down repeat posts | Space your posts out. One strong post beats three rushed ones. |
| Out-of-network posts, and replies and reposts from followed accounts, are scaled down | Don't count on For You ranking to carry your replies. A reply's value is in the parent post's conversation, where that post's readers see it. Reply in fresh threads where the readers are your segment. |
| New-author boost exists | A small account isn't hopeless. Specific, on-topic posts get a real test. |
| Posts older than 48 hours are filtered out | A post's For You life is about two days. Log results at 24 hours and treat 48 hours as final. Reply to fresh threads, not old ones. |
| Muted keywords filter posts | A viewer who muted a word in your post never sees it. Lead with the specific thing, not a buzzword. |

## Formats that work on X

- **Single post** with one idea and one concrete detail (a number, a screenshot, a result).
- **Short thread** (3–6 posts) when you need steps. The first post must stand alone.
- **Image or code screenshot** when the visual carries the proof.
- **Video** for demos. Keep the first two seconds self-explanatory.
- **Replies** in fresh threads (under about 60 minutes old) from accounts slightly bigger than you, adding a question, a source or a data point.

## What to measure

Goal metric per post, observed at the same age (24 hours is a good default):

| Post's job | Goal metric |
| --- | --- |
| Start a conversation | `comments` (X replies) per 1,000 views |
| Be worth saving or sharing | `saves+shares` (bookmarks + shares) per 1,000 views |
| Drive a visit | `clicks` (link clicks) per 1,000 views, plus UTM-tagged visits |
| Grow the audience | `follows` per 1,000 views |

## Automation rules

X restricts automated replies, mentions and bulk following. This template keeps a person in charge of every post, reply and follow. Read X's automation rules before you schedule anything.
