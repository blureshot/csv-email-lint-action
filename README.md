# CSV email lint

Check mailing lists for syntax errors, duplicates, role accounts, common typos and disposable domains.

## Input and scope

Use a UTF-8 CSV with an email header. The RFC 5322 subset accepts ASCII dot atoms and quoted local parts with dotted DNS names. Comments, address literals and internationalized mailboxes are outside this profile. Matching ignores case. Small built-in lists are heuristics. Every finding fails the job. Addresses stay out of logs.

## Workflow

Set path to one file in the checkout. The errors output counts findings. Exit code 0 means success, 1 means findings or unreadable input. Requires Bash and Python 3.10+ on the runner. No packages or network access required for validation.

```yaml
name: Validate
on: [push, pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: blureshot/csv-email-lint-action@v1
        id: audit
        with:
          path: data/input.csv
```

## Local check

```sh
python3 check.py tests/sample.csv
python3 -m unittest discover -s tests -v
```

## Reference

[VeriBulk](https://veribulk.com/) | [Usage guide](https://blureshot.github.io/csv-email-lint-action/)

MIT license. See [LICENSE](LICENSE).
