"""Compare UTF-8 caption CSVs without sending text to a service."""
import argparse
import csv
import json
import sys
import unicodedata
from collections import Counter


def load(path):
    with open(path, encoding="utf-8-sig", newline=None) as stream:
        rows = csv.reader(stream, strict=True)
        header = next(rows, [])
        if header.count("id") != 1 or header.count("caption") != 1:
            raise ValueError("Expected unique id and caption columns")
        result = []
        for row in rows:
            if len(row) != len(header):
                raise ValueError(f"Wrong column count at physical line {rows.line_num}")
            result.append((row[header.index("id")], row[header.index("caption")]))
        if not result:
            raise ValueError("No caption records")
        return result


def compare(before, after):
    issues = []
    counts = [Counter(k for k, _ in rows) for rows in (before, after)]
    for side, rows, count in zip(("original", "reopened"), (before, after), counts):
        for n, (key, text) in enumerate(rows, 1):
            if not key.strip() or count[key] > 1:
                issues.append([side, n, "duplicate_id" if key.strip() else "blank_id"])
            if not text.strip():
                issues.append([side, n, "empty_caption"])
    for n, ((a, _), (b, _)) in enumerate(zip(before, after), 1):
        if (a.isdigit() and b.isdigit() and len(a) > len(b)
                and a.lstrip("0") == b.lstrip("0") and a not in counts[1]):
            issues.append(["reopened", n, "possible_zero_loss"])
    right = {k: (i, v) for i, (k, v) in enumerate(after, 1)}
    for i, (key, old) in enumerate(before, 1):
        if key not in right:
            issues.append(["original", i, "missing_id"])
        elif key.strip() and counts[0][key] == counts[1][key] == 1:
            j, new = right[key]
            if i != j:
                issues.append(["reopened", j, "position_changed"])
            if old != new:
                same = unicodedata.normalize("NFC", old) == unicodedata.normalize("NFC", new)
                issues.append(["reopened", j, "nfc_equivalent" if same else "text_changed"])
    for i, (key, _) in enumerate(after, 1):
        if key not in counts[0]:
            issues.append(["reopened", i, "added_id"])
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original")
    parser.add_argument("reopened")
    args = parser.parse_args()
    try:
        report = compare(load(args.original), load(args.reopened))
    except (OSError, ValueError, csv.Error) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
    print(json.dumps(report, indent=2))
    sys.exit(int(bool(report)))
