---
name: cv-job-match
description: "Compares a CV with a job ad in the same language, in about 50 languages, and lists the requirements and words of the ad that the CV does not show yet, without inventing anything. Use before applying for a job."
---

# CV and job match

`scripts/match.py` finds what the ad asks for and what the CV already shows. It reads Word, OpenDocument, PDF, saved web pages
and text. Python 3.9+, no packages except for Chinese (`pip install jieba`), Japanese (`janome`) and Thai (`pythainlp`).

## Steps

1. Save the full job ad as a text file. Run `python scripts/match.py cv.docx job.txt`. If the ad and the CV are in
   different languages, translate the ad first and compare then.
2. Go through the missing words with the user, starting with the ones in the ad's list of requirements. Ask for each: "Have
   you done this? Where?" There are three cases:
   - done, but the CV does not say it: add one honest line with a result, in the words of the ad
   - done under another name: use the ad's word next to the user's own
   - not done: leave it out. Name it in the cover letter only as something they are learning, if that is true
3. Rewrite only the lines this affects. Put the most relevant experience first. Follow the custom of the country the job is
   in: whether a photo, a birth date or two pages are usual differs; ask or look it up.
4. Fix what it names under "form of the CV", such as a phone number in the header or text in boxes, because the programs of
   employers often lose it. Then run it again and show what changed.

**Never add a skill, job, date, degree or number the user did not confirm.** Do not hide keywords in the document; software
and people notice, and it ends applications.

## Limits

It compares words. It cannot judge experience, and there is no magic percentage that gets a CV through. In languages with
many word endings a word can be listed as missing although another form of it is there.
