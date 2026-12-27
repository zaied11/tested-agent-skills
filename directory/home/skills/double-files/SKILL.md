---
name: double-files
description: "Plans the cleaning of a folder full of copies: which files are probably the same, how to prove it, which one stays, and a safe order in which nothing is lost. Use for photos, downloads and documents with names such as copy, final or (1)."
---

# Double files

The name says little: "report final (2)" can be the newest version or a useless copy. Prove it first, then set aside, and delete last.

## Steps

1. Ask for a list of the files with name, size, date and folder. In Windows and on a Mac the user sorts the folder by size: equal files then stand together.
2. Ask which folders must not be touched: folders of programs, a folder that is synchronized with a cloud or with other people, a backup.
3. Make groups with the table. Only a proof makes two files the same.
4. In each group choose the one that stays: in the folder where the user looks first, with the clearest name, and the oldest date when nothing else decides,
   because the oldest date is mostly the real one.
5. Files with the same name and other content are **versions**, not copies. Both stay until the user has looked. Propose clear names: `report 2027-01-15.docx`.
6. Show the plan as a table: stays, goes, why, and how much space that frees. Wait for the yes of the user.
7. The user moves the copies into a new folder "to delete" and leaves it there for some weeks. If nothing is missing, the user empties it. Do not propose to
   delete at once.

| Two files have | Same content? | Proof |
|---|---|---|
| another size | no | none needed |
| the same size and the same kind | maybe | the check number below |
| the same check number | yes | done |
| the same picture in another size or as another kind, such as HEIC and JPG | no: the larger one holds more | look at both |
| the same name in two folders | maybe | size first, then the check number |

The check number is a long number that is made from the whole content. The user gets it on Windows with `certutil -hashfile "name.jpg" SHA256`, on a Mac or
Linux with `shasum -a 256 "name.jpg"`. Two files with the same number are the same, whatever they are called.

## Example

| Name | Folder | Size | Date |
|---|---|---|---|
| IMG_2041.jpg | Photos/2026 | 3,812,455 | 2026-07-04 |
| IMG_2041 (1).jpg | Downloads | 3,812,455 | 2026-09-12 |
| IMG_2041_small.jpg | Downloads | 214,300 | 2026-09-12 |
| contract final.docx | Desktop | 48,120 | 2026-10-02 |
| contract final (1).docx | Desktop | 48,744 | 2026-10-05 |

- `IMG_2041.jpg` and `IMG_2041 (1).jpg` have the same size: probably a copy. Compare the check numbers. If they are equal, the one in Photos stays, and 3.8 MB
  are free.
- `IMG_2041_small.jpg` is another file: the same picture, but smaller. It can go if nobody needs it for a web page.
- The two contracts have other sizes: these are two versions. Open both. The one of 5 October is newer, but that does not say which one was signed.

## Limits

This works with a list that the user gives. Folders with thousands of files need a program. The recycle bin of a cloud folder is often emptied after 30 days.
