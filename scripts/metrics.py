"""Analytics for the learning loop. Stdlib only, offline, read-only.

  validate     find bad rows in results.csv
  report       each post's rate at the chosen age vs your baseline
  patterns     uplift and lifecycle status for every pattern_id
  experiments  each experiment against its target

Rate = 1,000 x metric / views. Metric can be a column or a sum such as saves+shares.
avg_watch_s is used as-is (not per 1,000 views). Rules: docs/learning-loop.md.
"""
import argparse
import csv
import json
import statistics
import sys
from datetime import datetime, timedelta

COUNT_COLS = ("views", "likes", "comments", "reposts", "shares", "saves", "clicks", "follows")
PLATFORMS = ("x", "linkedin", "youtube", "instagram", "tiktok", "reddit", "threads", "bluesky")
REQUIRED = ("post_id", "platform", "published_at", "observed_at") + COUNT_COLS
RAW_METRICS = {"avg_watch_s"}  # already a per-viewer number, not divided by views
MIN_POSTS, PROVEN_POSTS = 3, 5
UP, DOWN = 1.2, 0.8
STALE_DAYS = 30


def parse_time(value):
    """ISO 8601 with a time zone. Accepts a trailing Z (Python 3.9's fromisoformat does not)."""
    dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("missing time zone")
    return dt


def parse_number(value):
    value = (value or "").strip().replace(",", "")
    if value == "":
        return None  # blank means unavailable, never zero
    number = float(value)
    if number < 0:
        raise ValueError("negative")
    return number


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def validate(rows):
    """Return a list of human-readable problems. Empty list = clean."""
    problems, seen = [], set()
    if rows:
        missing = [c for c in REQUIRED if c not in rows[0]]
        if missing:
            return [f"Missing columns: {', '.join(missing)}"]
    for i, row in enumerate(rows, start=2):  # row 1 is the header
        where = f"row {i} ({row.get('post_id') or 'no post_id'})"
        if not (row.get("post_id") or "").strip():
            problems.append(f"{where}: post_id is blank")
        if row.get("platform") not in PLATFORMS:
            problems.append(f"{where}: platform '{row.get('platform')}' must be one of {', '.join(PLATFORMS)}")
        times = {}
        for col in ("published_at", "observed_at"):
            try:
                times[col] = parse_time(row.get(col) or "")
            except ValueError as e:
                problems.append(f"{where}: {col} '{row.get(col)}' is not ISO 8601 with time zone ({e})")
        if len(times) == 2 and times["observed_at"] < times["published_at"]:
            problems.append(f"{where}: observed before published")
        for col in COUNT_COLS + ("avg_watch_s",):
            try:
                parse_number(row.get(col))
            except ValueError:
                problems.append(f"{where}: {col} '{row.get(col)}' must be a nonnegative number or blank")
        key = (row.get("post_id"), row.get("observed_at"))
        if key in seen:
            problems.append(f"{where}: duplicate observation of the same post at the same time")
        seen.add(key)
    return problems


def check_metric(metric):
    unknown = [c.strip() for c in metric.split("+") if c.strip() not in COUNT_COLS + tuple(RAW_METRICS)]
    if unknown:
        raise ValueError(f"Unknown metric column(s): {', '.join(unknown)}. Use: {', '.join(COUNT_COLS[1:])}, avg_watch_s "
                         "(see docs/analytics.md for platform names, e.g. replies -> comments)")


def metric_value(row, metric):
    """Sum of the named columns; None if any part is blank."""
    total = 0.0
    for col in metric.split("+"):
        value = parse_number(row.get(col.strip()))
        if value is None:
            return None
        total += value
    return total


def rate(row, metric):
    value = metric_value(row, metric)
    if value is None:
        return None
    if metric in RAW_METRICS:
        return value
    views = parse_number(row.get("views"))
    if not views:
        return None  # missing or zero denominator
    return 1000 * value / views


def snapshots(rows, window_h, tolerance_h):
    """One observation per post: the one closest to window_h hours old, within tolerance. Returns (kept, skipped)."""
    best = {}
    for row in rows:
        try:
            age = (parse_time(row["observed_at"]) - parse_time(row["published_at"])) / timedelta(hours=1)
        except (ValueError, KeyError):
            continue  # validate reports these
        gap = abs(age - window_h)
        pid = row["post_id"]
        if pid not in best or gap < best[pid][0]:
            best[pid] = (gap, age, row)
    kept, skipped = [], []
    for pid, (gap, age, row) in best.items():
        if gap <= tolerance_h:
            kept.append(row)
        else:
            skipped.append(f"{pid}: closest observation is {age:.1f}h old, need {window_h:g}h +/- {tolerance_h:g}h")
    kept.sort(key=lambda r: r["published_at"])
    return kept, skipped


def baselines(posts, metric):
    """Median rate per platform from control posts (no pattern_id). Falls back to all posts, flagged."""
    out = {}
    for platform in {p["platform"] for p in posts}:
        on_platform = [p for p in posts if p["platform"] == platform]
        control = [r for r in (rate(p, metric) for p in on_platform if not p.get("pattern_id")) if r is not None]
        source = "control posts"
        if not control:
            control = [r for r in (rate(p, metric) for p in on_platform) if r is not None]
            source = "all posts (no control posts yet; log some posts without a pattern)"
        out[platform] = (statistics.median(control) if control else None, len(control), source)
    return out


def uplift(post, metric, base):
    r, (b, _, _) = rate(post, metric), base.get(post["platform"], (None, 0, ""))
    if r is None or not b:
        return None  # no rate, or a zero/missing baseline
    return r / b


def pattern_status(ratios):
    """ratios: uplift per post, oldest first. Precedence: testing, retire, fading, proven, promising, neutral."""
    n = len(ratios)
    med = statistics.median(ratios) if ratios else None
    if n < MIN_POSTS:
        return "testing", med
    if med < DOWN:
        return "retire", med
    if ratios[-1] < 1 and ratios[-2] < 1:
        return "fading", med
    if med >= UP:
        return ("proven" if n >= PROVEN_POSTS else "promising"), med
    return "neutral", med


def analyse_patterns(posts, metric):
    base = baselines(posts, metric)
    newest = max((parse_time(p["published_at"]) for p in posts), default=None)
    out = []
    for pid in sorted({p["pattern_id"] for p in posts if p.get("pattern_id")}):
        mine = [p for p in posts if p.get("pattern_id") == pid]
        ratios = [u for u in (uplift(p, metric, base) for p in mine) if u is not None]
        status, med = pattern_status(ratios)
        last = max(parse_time(p["published_at"]) for p in mine)
        stale = newest is not None and (newest - last).days >= STALE_DAYS
        out.append({"pattern_id": pid, "posts": len(ratios), "median_uplift": med,
                    "status": status + (" (stale)" if stale else ""), "last_tested": last.date().isoformat()})
    return out, base


def analyse_experiments(posts, experiments, default_metric, today):
    out = []
    for exp in experiments:
        metric = (exp.get("metric") or default_metric).strip()
        platform = (exp.get("platform") or "").strip()
        scoped = [p for p in posts if not platform or p["platform"] == platform]
        base = baselines(scoped, metric)
        mine = [p for p in scoped if p.get("experiment_id") == exp["experiment_id"]]
        ratios = [u for u in (uplift(p, metric, base) for p in mine) if u is not None]
        need = int(exp.get("min_posts") or MIN_POSTS)
        target = float(exp.get("target_uplift") or UP)
        med = statistics.median(ratios) if ratios else None
        if len(ratios) < need:
            verdict = f"need {need - len(ratios)} more post(s)"
        else:
            verdict = "hit target" if med >= target else "missed target"
        review = (exp.get("review_date") or "").strip()
        if review and review <= today and len(ratios) < need:
            verdict += "; review date passed"
        out.append({"experiment_id": exp["experiment_id"], "metric": metric, "platform": platform or "all",
                    "posts": len(ratios), "median_uplift": med, "target": target, "verdict": verdict})
    return out


def fmt(x, digits=2):
    return "-" if x is None else f"{x:.{digits}f}"


def self_test():
    failures = []

    def expect(name, got, want):
        if got != want:
            failures.append(f"{name}: got {got!r}, want {want!r}")

    expect("testing", pattern_status([2, 2])[0], "testing")
    expect("retire", pattern_status([0.5, 0.7, 0.6])[0], "retire")
    expect("fading beats promising", pattern_status([2, 2, 2, 0.9, 0.9])[0], "fading")
    expect("proven", pattern_status([1.3, 1.5, 1.2, 1.4, 1.3])[0], "proven")
    expect("promising", pattern_status([1.3, 1.5, 1.2])[0], "promising")
    expect("neutral", pattern_status([1.0, 1.1, 0.95])[0], "neutral")
    row = {"post_id": "a", "platform": "x", "views": "2000", "saves": "12", "shares": "", "comments": "0"}
    expect("rate", rate(row, "saves"), 6.0)
    expect("blank is not zero", rate(row, "saves+shares"), None)
    expect("measured zero", rate(row, "comments"), 0.0)
    expect("zero views", rate(dict(row, views="0"), "saves"), None)
    expect("z suffix", parse_time("2026-12-18T08:00:00Z").utcoffset(), timedelta(0))
    base_rows = [
        {"post_id": "c1", "platform": "x", "views": "1000", "saves": "5", "pattern_id": ""},
        {"post_id": "p1", "platform": "x", "views": "1000", "saves": "50", "pattern_id": "P1"},
    ]
    expect("baseline ignores pattern posts", baselines(base_rows, "saves")["x"][0], 5.0)
    expect("zero baseline gives no uplift", uplift(base_rows[1], "saves", {"x": (0.0, 1, "")}), None)
    obs = [
        {"post_id": "a", "published_at": "2026-12-01T08:00:00+05:30", "observed_at": "2026-12-01T10:00:00+05:30"},
        {"post_id": "b", "published_at": "2026-12-01T08:00:00+05:30", "observed_at": "2026-12-02T09:00:00+05:30"},
        {"post_id": "b", "published_at": "2026-12-01T08:00:00+05:30", "observed_at": "2026-12-01T09:00:00+05:30"},
    ]
    kept, skipped = snapshots(obs, 24, 6)
    expect("2h snapshot is not 24h", [r["post_id"] for r in kept], ["b"])
    expect("closest observation kept", kept[0]["observed_at"], "2026-12-02T09:00:00+05:30")
    expect("skip reported", len(skipped), 1)
    bad = [dict(post_id="a", platform="x", published_at="2026-12-02T00:00:00+00:00",
                observed_at="2026-12-01T00:00:00+00:00", **{c: "" for c in COUNT_COLS})]
    bad[0]["likes"] = "-3"
    expect("validate catches both", len(validate(bad)), 2)
    expect("platform must be lowercase name", len(validate([dict(bad[0], platform="X", likes="",
                                                           published_at="2026-12-01T00:00:00+00:00")])), 1)
    try:
        check_metric("replies")
        failures.append("unknown metric should raise")
    except ValueError:
        pass
    check_metric("saves+shares")
    for f in failures:
        print("FAIL", f)
    print("Checks passed" if not failures else f"{len(failures)} check(s) failed")
    return 1 if failures else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("validate", "report", "patterns", "experiments", "self-test"))
    parser.add_argument("results", nargs="?", default="work/results.csv")
    parser.add_argument("--metric", default="comments", help="column or sum, e.g. saves+shares (default: comments)")
    parser.add_argument("--window", type=float, default=24, help="hours after publishing (default: 24)")
    parser.add_argument("--tolerance", type=float, help="hours either side of the window (default: 25%% of it, min 1)")
    parser.add_argument("--platform", help="only this platform")
    parser.add_argument("--experiments", default="work/experiments.csv")
    parser.add_argument("--today", default=datetime.now().date().isoformat(), help=argparse.SUPPRESS)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "self-test":
        return self_test()
    try:
        check_metric(args.metric)
    except ValueError as e:
        parser.error(str(e))

    try:
        rows = load(args.results)
    except OSError as e:
        parser.error(str(e))
    problems = validate(rows)
    if args.command == "validate":
        if args.json:
            print(json.dumps({"rows": len(rows), "problems": problems}, indent=2))
        else:
            print(f"{len(rows)} row(s), {len(problems)} problem(s)")
            for p in problems:
                print(" -", p)
        return 2 if problems else 0
    if problems:
        print(f"{len(problems)} problem(s) in {args.results}; run 'validate' and fix them first.", file=sys.stderr)
        return 2

    if args.platform:
        rows = [r for r in rows if r["platform"] == args.platform]
    tolerance = args.tolerance if args.tolerance is not None else max(1.0, args.window / 4)
    posts, skipped = snapshots(rows, args.window, tolerance)
    header = f"Metric {args.metric}{'' if args.metric in RAW_METRICS else ' per 1,000 views'} at {args.window:g}h +/- {tolerance:g}h"

    if args.command == "report":
        base = baselines(posts, args.metric)
        table = [{"post_id": p["post_id"], "platform": p["platform"], "format": p.get("format", ""),
                  "pattern_id": p.get("pattern_id", ""), "rate": rate(p, args.metric),
                  "vs_baseline": uplift(p, args.metric, base)} for p in posts]
        data = {"metric": args.metric, "window_h": args.window, "posts": table, "skipped": skipped,
                "baselines": {k: {"median": v[0], "n": v[1], "source": v[2]} for k, v in base.items()}}
        if args.json:
            print(json.dumps(data, indent=2))
            return 0
        print(header)
        for k, (median, n, src) in sorted(base.items()):
            print(f"Baseline {k}: {fmt(median)} (median of {n}, from {src})")
        print(f"{'post_id':<22}{'platform':<11}{'format':<10}{'pattern':<9}{'rate':>8}{'vs base':>9}")
        for t in table:
            print(f"{t['post_id']:<22}{t['platform']:<11}{t['format']:<10}{t['pattern_id'] or '-':<9}"
                  f"{fmt(t['rate']):>8}{fmt(t['vs_baseline']) + ('x' if t['vs_baseline'] else ''):>9}")
    elif args.command == "patterns":
        table, base = analyse_patterns(posts, args.metric)
        if args.json:
            print(json.dumps({"metric": args.metric, "patterns": table, "skipped": skipped}, indent=2))
            return 0
        print(header)
        for k, (median, n, src) in sorted(base.items()):
            print(f"Baseline {k}: {fmt(median)} (median of {n}, from {src})")
        print(f"{'pattern':<10}{'posts':>6}{'uplift':>9}  {'status':<20}last tested")
        for t in table:
            print(f"{t['pattern_id']:<10}{t['posts']:>6}{fmt(t['median_uplift']):>9}  {t['status']:<20}{t['last_tested']}")
        if not table:
            print("No posts with a pattern_id yet.")
    else:
        try:
            experiments = load(args.experiments)
        except OSError as e:
            parser.error(str(e))
        table = analyse_experiments(posts, experiments, args.metric, args.today)
        if args.json:
            print(json.dumps({"experiments": table, "skipped": skipped}, indent=2))
            return 0
        print(f"Observed at {args.window:g}h +/- {tolerance:g}h")
        for t in table:
            print(f"{t['experiment_id']}: {t['platform']} {t['metric']}, {t['posts']} post(s), "
                  f"uplift {fmt(t['median_uplift'])} vs target {t['target']:g} -> {t['verdict']}")
    if skipped and not args.json:
        print(f"\nSkipped {len(skipped)} post(s) without an observation near {args.window:g}h:")
        for s in skipped:
            print(" -", s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
