---
name: cv-job-match
description: "Compares a CV with a job ad and lists the requirements and words of the ad that the CV does not show yet, without inventing anything. Use before applying for a job, or لمطابقة السيرة الذاتية مع إعلان الوظيفة."
---

# CV and job match

`scripts/match.py` finds what the ad asks for and what the CV already shows. It reads `.docx`, `.txt` and `.md`.
Python 3.9+, no packages.

## Steps

1. Save the full job ad as a text file. Run `python scripts/match.py cv.docx job.txt`.
2. Go through the missing words with the user, starting with the ones in the ad's list of requirements. Ask for each: "Have
   you done this? Where?" There are three cases:
   - done, but the CV does not say it: add one honest line with a result, in the words of the ad
   - done under another name: use the ad's word next to the user's own
   - not done: leave it out. Name it in the cover letter only as something they are learning, if that is true
3. Rewrite only the lines this affects. Put the most relevant experience first.
4. Run it again and show what changed.

**Never add a skill, job, date, degree or number the user did not confirm.** Do not hide keywords in the document; software
and people notice, and it ends applications.

## Limits

It compares words. It cannot judge experience, and there is no magic percentage that gets a CV through.
