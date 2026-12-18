"""Check one X draft locally. Never calls a network or publishes."""
import argparse
import re
from pathlib import Path


PHRASES = {
    "Filler": ("in today's fast-paced world", "game-changer", "game changer",
               "unlock the power", "let's dive in", "revolutionize"),
    "Engagement bait": ("like if you agree", "follow for more", "repost if",
                        "tag a friend", "smash that like"),
}


def check(text):
    normalized = " ".join(text.lower().replace("’", "'").split())
    flags = [] if normalized else ["Empty draft"]
    for category, phrases in PHRASES.items():
        for phrase in phrases:
            if re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", normalized):
                flags.append(f"{category} - {phrase}")
    numbers = re.findall(r"\d+(?:[.,]\d+)*(?:%|×|[kKmM]\b)?", text)
    return flags, numbers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("text", nargs="?")
    source.add_argument("--file", type=Path)
    source.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        bad = "In today’s fast-paced world, AI is a game-changer. Like if you agree"
        assert len(check(bad)[0]) == 3
        assert check("Doors open at 10 am.")[0] == []
        assert check("50% off for 1,200 members")[1] == ["50%", "1,200"]
        assert check("   ")[0]
        print("Checks passed")
        return 0
    try:
        draft = args.file.read_text(encoding="utf-8-sig") if args.file else args.text
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    flags, numbers = check(draft)
    print("Numbers to verify", ", ".join(numbers) or "none")
    for flag in flags:
        print(flag)
    print("REVISE" if flags else "WAITING FOR HUMAN REVIEW")
    return 2 if flags else 0


if __name__ == "__main__":
    raise SystemExit(main())
