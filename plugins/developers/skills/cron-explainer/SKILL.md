---
name: cron-explainer
description: "Explains a cron expression in plain words, lists the next runs in any time zone and warns about classic traps such as days combined with OR and clock changes. Use to write or check a schedule for a server or a workflow."
---

# Cron explainer

`scripts/cron.py` computes the real run times instead of guessing them. Python 3.9+, no packages (on Windows, `pip install
tzdata`).

## Steps

1. Run `python scripts/cron.py "*/15 9-17 * * 1-5" --tz Europe/Berlin` with the zone of the server. Without `--tz` it uses
   UTC, which most servers, GitHub Actions and Kubernetes use too.
2. Read the next runs to the user in their own time. That catches more mistakes than any explanation.
3. To write a new expression, propose one, run it and check that the first five runs are what the user meant. Ask which
   days are working days: 1-5 is Monday to Friday, 0-4 is Sunday to Thursday.
4. Pass on every warning. The most common trap: when both the day of the month and the weekday are set, cron runs when
   **either** fits, so `0 9 13 * 5` is not "Friday the 13th".

## Limits

Standard five fields plus names such as `mon`, `jan` and `@daily`. Quartz and AWS expressions with six fields, `L`, `W` or `#`
follow other rules; the script says so instead of guessing.
