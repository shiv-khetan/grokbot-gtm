# Channel playbooks

Each platform ranks content differently, but the ones below share a pattern: a model predicts how each viewer will react, and the feed shows what it expects that viewer to value. You can't see the model, but you can see its outcomes. That's why the template measures rates against your own baseline instead of copying "algorithm hacks".

| Playbook | Best role | What the platform has said matters |
| --- | --- | --- |
| [X](x.md) | Discovery, conversation | Predicted replies, reposts, quotes, shares, dwell time, follows; negative signals like mute, block, report. The ranker is open source. |
| [LinkedIn](linkedin.md) | Depth, B2B credibility | Feed models predict likes, comments, shares, long dwell and clicks; time spent is a key metric |
| [YouTube and Shorts](youtube.md) | Depth (long-form), discovery (Shorts) | Viewer satisfaction: surveys, "valued watch time", likes, dislikes, "not interested" |
| [Instagram](instagram.md) | Discovery, community | Watch time, likes per reach, sends per reach (Instagram's head, Adam Mosseri) |
| [TikTok](tiktok.md) | Discovery | User interactions (likes, shares, comments, completion), video information, device settings. Follower count is not a direct factor. |
| [Reddit](reddit.md) | Conversation, niche discovery | Community votes and each subreddit's rules |
| [Threads and Bluesky](threads-bluesky.md) | Conversation | Replies and follows. Bluesky lets users pick open, custom feeds. |

## Rules that hold everywhere

1. **Rates beat counts.** Likes per 1,000 views tells you more than likes.
2. **The first viewers decide.** Most systems test a post on a small audience first, then widen it if that audience reacts well. Be around to reply in the first hour.
3. **Negative signals are expensive.** Mutes, blocks, reports, "not interested" and fast scroll-pasts hurt more than a like helps.
4. **Native beats cross-posted.** Re-cut each idea for the format, length and tone of the platform. Don't paste the same text everywhere.
5. **Consistency of topic.** Recommendation systems learn who to show you to. Random topics make that harder.

## Character limits and editable rules

`scripts/rules.json` holds the limits and phrase lists that `scripts/check.py` uses. Limits change, so verify them in each platform's help pages and edit the file.

| Field | Limit in rules.json |
| --- | --- |
| X post (standard accounts) | 280 weighted characters; links count as 23 |
| LinkedIn post | 3,000 |
| Threads post | 500 |
| Bluesky post | 300 |
| Instagram caption | 2,200 |
| TikTok caption | 4,000 |
| YouTube title | 100 |
| Reddit post title | 300 |
