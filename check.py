"""Check mailing lists for syntax errors, duplicates, role accounts, common typos and disposable domains."""

import argparse
import csv
import json
import os
import re
import sys
from pathlib import Path

FIELDS = ["email"]
ALLOW_JSON = False
ATOM = r"[a-zA-Z0-9!#$%&'*+/=?^_~{|}~-]+"
LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"


def validate(field, value, seen):
    local, sep, domain = value.rpartition("@")
    domain = domain.lower()
    if (
        not sep
        or len(value) > 254
        or len(local) > 64
        or not re.fullmatch(
            ATOM + r"(?:\." + ATOM + r")*" + r'|"(?:[ !#-\[\]-~]|\\[ -~])*"', local
        )
        or not re.fullmatch(LABEL + r"(?:\." + LABEL + r")+", domain)
    ):
        yield "invalid mailbox"
        return
    key = value.lower()
    if key in seen:
        yield "duplicate"
    seen.add(key)
    if local.lower().split("+")[0] in [
        "admin",
        "postmaster",
        "abuse",
        "noreply",
        "no-reply",
        "sales",
        "info",
        "support",
        "contact",
        "webmaster",
        "billing",
    ]:
        yield "role address"
    if domain in [
        "gmial.com",
        "gmal.com",
        "gmail.con",
        "gmai.com",
        "hotmial.com",
        "yaho.com",
        "yahoo.con",
        "outlok.com",
    ]:
        yield "possible domain typo"
    if domain in [
        "mailinator.com",
        "yopmail.com",
        "guerrillamail.com",
        "tempmail.com",
        "10minutemail.com",
    ]:
        yield "disposable domain"


def check(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        if path.suffix.lower() == ".json" and ALLOW_JSON:
            data = json.load(stream)
            rows = [data] if isinstance(data, dict) else data
            if not isinstance(rows, list):
                raise ValueError("expected records")
        elif path.suffix.lower() == ".csv":
            rows = csv.DictReader(stream, strict=True)
            if not rows.fieldnames or len(set(rows.fieldnames)) != len(rows.fieldnames):
                raise ValueError("invalid header")
        else:
            raise ValueError("unsupported format")
        seen = set()
        count = 0
        for count, row in enumerate(rows, 1):
            if (
                not isinstance(row, dict)
                or None in row
                or not set(FIELDS).intersection(row)
            ):
                yield f"record {count}: missing field or invalid row"
                continue
            for field in FIELDS:
                if field in row:
                    value = row[field]
                    if not isinstance(value, (str, int)):
                        yield f"record {count}: invalid {field}"
                    else:
                        for reason in validate(field, str(value).strip(), seen):
                            yield f"record {count}: {reason}"
        if not count:
            yield "empty table"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)

    args = parser.parse_args()
    errors = 0
    try:
        for issue in check(args.path):
            errors += 1
            print("Error:", issue)
    except (OSError, ValueError, csv.Error, KeyError, RecursionError) as error:
        print("Cannot process input:", type(error).__name__)
        errors += 1
    print(f"Findings: {errors}")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"errors={errors}", file=output)
    sys.exit(int(bool(errors)))
