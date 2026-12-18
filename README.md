# Grok Bot GTM starter

Turn one source you trust into an X post for a specific reader. Grok Bot drafts options, flags claims to check and waits for your decision. You publish the wording you approved. At the end of the week, compare results and choose one thing to try next.

This is a file-based template. You can run the prompts by hand in a chat. File access makes it easier to keep a history. No X credentials, Python packages or scheduling service are required.

## Run the meetup demo in two minutes

1. Choose **Use this template** on GitHub to create a private copy, or use **Code → Download ZIP** and unzip it. You can also clone the folder locally.
2. Open the folder in a Grok Bot workspace that can read files. If you only have chat, paste [START_HERE.md](START_HERE.md) and [examples/demo.md](examples/demo.md) into a new conversation.
3. Send this message.

   > Read START_HERE.md and run DEMO with examples/demo.md. Show me the evidence for each draft and stop for review.

4. Compare the drafts. The example deliberately includes a time-saving claim with no evidence. The bot should flag it and leave it out. Ask for a change, then review the updated wording.
5. Reply with the exact approval line shown under the version you want. The bot should return the approved copy and stop. The demo is fictional. Keep it off X.

## Use your own work

Copy the three files in [template/](template/) into a new folder named `work/`. Keep that folder private. Fill in at least one reader, one verifiable fact, a source and a topic to avoid. Start small. A release note, event page or published case study is enough.

On macOS or Linux, from the repository root, use the following commands once.

```sh
mkdir work && cp template/* work/
```

On Windows, use PowerShell.

```powershell
Copy-Item -Path template -Destination work -Recurse -ErrorAction Stop
```

In a fresh chat, start with the contents of [START_HERE.md](START_HERE.md) or ask the bot to read it. Attach the relevant work files when the bot cannot access your folder. Use a fresh ID for each idea.

| When | Message to send | What to expect |
| --- | --- | --- |
| First run | `SETUP. Check work/brief.md and ask what is missing.` | A short list of gaps |
| You have a source | `DRAFT launch-01 from work/brief.md. Compare two audiences.` | Source-backed options and a recommendation |
| You want a revision | `REVISE launch-01-A-v1. Lead with the customer problem.` | A new version that needs fresh approval |
| You have public examples | `SCOUT using work/watchlist.md. Compare two posts by the same account.` | One observation and a testable idea |
| You want to respond | `REPLY reply-01 to this public thread.` followed by the thread and source | One answer to review, or a reason to skip |
| You posted manually | `LOG this snapshot in work/results.csv.` followed by your numbers | A dated row for the published post |
| Weekly | `REVIEW work/results.csv. What would you try next?` | One comparison, caveats and a proposed change |

If you have no file access, keep the approved copy and CSV rows yourself and provide them in the next chat. For a recurring routine, give it START_HERE.md, one command and only the files it needs. Start with a weekly REVIEW. Leave approvals and publishing out of scheduled runs.

## Check the draft

Use [the review checklist](START_HERE.md#review-and-approval) on every version. You can also run a small, optional offline check with Python 3.9 or newer. On Windows, use `python` in place of `python3`.

```sh
python3 scripts/check.py --self-test
python3 scripts/check.py "Like if you agree"
python3 scripts/check.py --file work/draft.txt
```

The second command deliberately fails. For the third, save only the proposed post in `work/draft.txt` first. Exit code 2 means a phrase needs work. Exit code 0 means the phrase checks passed. The script lists numbers to verify. It cannot check facts, predict reach or grant approval. Edit its short phrase lists to match your voice.

## Learn from a comparison

Record the same metric at the same age for each post. For example, 12 saves on 2,000 views gives 6 saves per 1,000 views. A second post with 8 saves on 1,000 views gives 8 per 1,000. Compare both counts and rates. A single pair is a reason to test an idea again.

Use [examples/review.md](examples/review.md) for a worked example. Keep a blank field when a metric is unavailable. A blank and a measured zero mean different things.

## Keep private material local

The sample files are fictional. Put real material in `work/`, which Git ignores by default. Check `git status` before sharing a copy. Use public or approved sources only. Do not put passwords, API keys, customer records, private messages or confidential release details into a prompt. If browsing is unavailable, supply the relevant excerpt and its source yourself.

To reset the demo, open a new chat and run DEMO again. This template never needs permission to post to X.
