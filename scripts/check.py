"""Check one draft locally before human review. Never uses the network or publishes.

Flags filler, engagement bait, hype, posts over the platform limit and too many
hashtags; lists every number, link and @mention for you to verify.
Exit codes: 0 = no flags (still needs human review), 2 = needs work, 1 = usage error.
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

RULES_PATH = Path(__file__).with_name("rules.json")
URL_RE = re.compile(r"https?://\S+|(?<![\w@])(?:[a-z0-9-]+\.)+(?:com|dev|io|ai|org|net|app|co)(?:/\S*)?", re.I)
NUMBER_RE = re.compile(r"(?<![\w.])[$₹€£]?\d+(?:[.,]\d+)*(?:%|×|x\b|[kKmMbB]\b)?")
HASHTAG_RE = re.compile(r"(?<![\w&])#\w+")
MENTION_RE = re.compile(r"(?<![\w])@\w{1,30}")

# twitter-text v3: these code point ranges weigh 1, everything else weighs 2; URLs weigh 23.
X_LIGHT_RANGES = ((0, 4351), (8192, 8205), (8208, 8223), (8242, 8247))
INVISIBLE = {0x200D, 0xFE0E, 0xFE0F}  # joiners and variation selectors inside emoji sequences


def load_rules(path=RULES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def x_length(text):
    """Approximate X weighted length. ponytail: flags and keycaps may count high; use twitter-text if you need exact."""
    units = 0
    for part in re.split(f"({URL_RE.pattern})", text, flags=re.I):
        if not part:
            continue
        if URL_RE.fullmatch(part):
            units += 23
            continue
        after_zwj = False
        for ch in part:
            cp = ord(ch)
            if cp == 0x200D:
                after_zwj = True
                continue
            if after_zwj or cp in INVISIBLE or 0x1F3FB <= cp <= 0x1F3FF:  # joined parts and skin tones
                after_zwj = False
                continue
            units += 1 if any(lo <= cp <= hi for lo, hi in X_LIGHT_RANGES) else 2
    return units


def grapheme_length(text):
    """Approximate user-perceived characters: skips combining marks, joiners and the char after a ZWJ."""
    count, after_zwj = 0, False
    for ch in text:
        cp = ord(ch)
        if cp == 0x200D:
            after_zwj = True
            continue
        if after_zwj or unicodedata.combining(ch) or cp in INVISIBLE or 0x1F3FB <= cp <= 0x1F3FF:
            after_zwj = False
            continue
        count += 1
    return count


def measure(text, counting):
    if counting == "x":
        return x_length(text)
    if counting == "graphemes":
        return grapheme_length(text)
    return len(text)


def check(text, platform="x", rules=None):
    """Return {'flags': [...], 'numbers': [...], 'links': [...], 'mentions': [...], 'length': n, 'limit': n}."""
    rules = rules or load_rules()
    if platform not in rules["platforms"]:
        raise ValueError(f"Unknown platform '{platform}'. Known: {', '.join(rules['platforms'])}")
    spec = rules["platforms"][platform]
    normalized = " ".join(text.lower().replace("\u2019", "'").split())
    flags = [] if normalized else ["Empty draft"]
    for category, phrases in rules["phrases"].items():
        for phrase in phrases:
            if re.search(r"(?<!\w)" + re.escape(phrase.lower()) + r"(?!\w)", normalized):
                flags.append(f"{category}: '{phrase}'")
    length = measure(text.strip(), spec["counting"])
    if length > spec["limit"]:
        flags.append(f"Too long: {length} > {spec['limit']} for {platform}")
    hashtags = HASHTAG_RE.findall(text)
    if len(hashtags) > spec.get("max_hashtags", 99):
        flags.append(f"Too many hashtags: {len(hashtags)} > {spec['max_hashtags']}")
    links = URL_RE.findall(text)
    without_links = URL_RE.sub(" ", text)
    return {
        "flags": flags,
        "numbers": NUMBER_RE.findall(without_links),
        "links": links,
        "mentions": MENTION_RE.findall(without_links),
        "length": length,
        "limit": spec["limit"],
        "counting": spec["counting"],
    }


def self_test():
    failures = []

    def expect(name, got, want):
        if got != want:
            failures.append(f"{name}: got {got!r}, want {want!r}")

    bad = "In today\u2019s fast-paced world, AI is a game-changer. Like if you agree"
    expect("bait and filler", len(check(bad)["flags"]), 3)
    expect("clean post", check("Doors open at 10 am at Oak Hall.")["flags"], [])
    expect("numbers", check("50% off for 1,200 members")["numbers"], ["50%", "1,200"])
    expect("empty", check("   ")["flags"], ["Empty draft"])
    expect("x url weight", x_length("see https://example.com/a/very/long/path/that/is/long"), 4 + 23)
    expect("x cjk weight", x_length("日本"), 4)
    expect("x emoji zwj", x_length("\U0001F469\u200D\U0001F4BB"), 2)
    expect("x 280 ok", check("a" * 280)["flags"], [])
    expect("x 281 flagged", check("a" * 281)["flags"], ["Too long: 281 > 280 for x"])
    expect("linkedin longer", check("a" * 1000, "linkedin")["flags"], [])
    expect("bluesky grapheme", grapheme_length("e\u0301"), 1)
    expect("hashtags", check("#a #b #c ship it")["flags"], ["Too many hashtags: 3 > 2"])
    expect("mentions", check("thanks @rasbt for 3 notes")["mentions"], ["@rasbt"])
    expect("url digits ignored", check("2 fixes at https://x.com/a/status/123")["numbers"], ["2"])
    try:
        check("hi", "myspace")
        failures.append("unknown platform should raise")
    except ValueError:
        pass
    for f in failures:
        print("FAIL", f)
    print("Checks passed" if not failures else f"{len(failures)} check(s) failed")
    return 1 if failures else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("text", nargs="?", help="the draft text")
    source.add_argument("--file", type=Path, help="read the draft from a UTF-8 file")
    source.add_argument("--self-test", action="store_true")
    parser.add_argument("--platform", default="x", help="x, linkedin, threads, bluesky, instagram, tiktok, youtube, reddit")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    try:
        draft = args.file.read_text(encoding="utf-8-sig") if args.file else args.text
        result = check(draft, args.platform)
    except (OSError, UnicodeError, ValueError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        approx = " (approximate)" if result["counting"] != "chars" else ""
        print(f"Length {result['length']}/{result['limit']} {args.platform}{approx}")
        print("Numbers to verify:", ", ".join(result["numbers"]) or "none")
        print("Links to verify:", ", ".join(result["links"]) or "none")
        print("Mentions to verify:", ", ".join(result["mentions"]) or "none")
        for flag in result["flags"]:
            print("FLAG", flag)
        print("REVISE" if result["flags"] else "WAITING FOR HUMAN REVIEW (a clean check is not approval)")
    return 2 if result["flags"] else 0


if __name__ == "__main__":
    sys.exit(main())
