# Fictional weekly review

Both posts invited readers to save the event details. Counts were recorded 24 hours after publication.

| Format | Views | Saves | Saves per 1,000 views |
| --- | ---: | ---: | ---: |
| Event announcement | 2,000 | 12 | 6 |
| Checklist of what to bring | 1,000 | 8 | 8 |

The announcement got more saves overall. The checklist got more saves per view. The two events happened on different days, so timing might explain some of the difference.

For the next comparable event, try a checklist at the usual posting time. Record the results after 24 hours. Aim for more than 6 saves per 1,000 views. Compare several events before changing the default format.

## The same idea, three weeks later

[results.csv](results.csv) holds a fictional month for the same café on X, LinkedIn and Instagram. The checklist idea became pattern P1 and was tested five times against plain control posts:

```sh
python scripts/metrics.py patterns examples/results.csv --metric saves+shares
```

P1 lands at about 1.5× the baseline across five posts, so it's **proven**. P2, a question hook, sits well below the baseline after three posts, so it's **retired**. P3 has only two posts and is still **testing**. A sound LEARN response proposes making the checklist the default for event posts, keeps a third of posts as controls so the baseline stays honest, and schedules a re-check in a month.
