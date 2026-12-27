---
name: skill-doctor
description: "Checks an agent skill you wrote: fields that keep it from loading, a description that never triggers, missing files, wrong options, packages nobody mentions, two skills that compete. Use before sharing a skill or when one does not start."
---

# Skill doctor

Most broken skills fail silently: the agent just never uses them. `scripts/skill_doctor.py` names the line and the reason. Python 3.9+, no packages.

## Steps

1. Run `python scripts/skill_doctor.py FOLDER_OR_ZIP` on one skill, or on the folder with all of them, such as `~/.claude/skills`.
2. Correct every `ERROR` first: with these the skill does not load, is refused by the upload, or stops while it works.
3. Then `WARN`. Rewrite a weak description like this: first what the skill does, in words people really type, then "Use when …" with two or three
   situations. Keep it under 260 characters. Do not praise the skill.
4. `NOTE` lines are choices, not faults: a field that only Claude Code knows is fine in a skill made for Claude Code.
5. If two skills answer to the same words, say in both descriptions when the other one is right, or merge them.
6. For your own skill only, never for one you do not trust: `python scripts/skill_doctor.py FOLDER_OR_ZIP --run` starts each script with `--help`.
7. Then prove that it helps. Write three requests a user would really send and two that the skill must leave alone. Let the user try them in a new
   conversation, once with and once without the skill, and compare the results. A skill that changes nothing costs only tokens: advise to delete it.

## Writing one from the beginning

Ask for one real example of the task and its good result. Write only what the agent does not know already: the order of the steps, the traps, the
decision that is easy to get wrong. Give exact work, such as counting, dates or file formats, to a small script. Then start at step 1.

## Limits

It cannot measure whether the advice in a skill is good. The rules are those of agentskills.io and of Claude Code and Claude on the web in December 2026.
