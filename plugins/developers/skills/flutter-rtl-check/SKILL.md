---
name: flutter-rtl-check
description: "Lists left/right padding, margins, alignment and text alignment that will be wrong when a Flutter app runs in a right-to-left language such as Arabic, Hebrew, Persian or Urdu. Use before adding such a language."
---

# Flutter RTL check

`scripts/flutter_rtl_check.py` reads Dart code and lists what will look wrong in a right-to-left language. Hundreds of
millions of people read one. It needs Python 3.9+ and nothing else, and never changes a file.

## Steps

1. Run `python scripts/flutter_rtl_check.py PROJECT` from this skill's folder. Add `--json` to process the result.
2. Tell the user how many problems there are and which screens hold most of them.
3. If the user wants them fixed, edit the lines yourself:

   | Found | Write |
   |---|---|
   | `EdgeInsets.only(left: 8)` | `EdgeInsetsDirectional.only(start: 8)` |
   | `EdgeInsets.fromLTRB(1, 2, 3, 4)` | `EdgeInsetsDirectional.fromSTEB(1, 2, 3, 4)` |
   | `Alignment.centerLeft` | `AlignmentDirectional.centerStart` |
   | `TextAlign.left` | `TextAlign.start` |

   A few parameters accept only the plain type, for example `SafeArea.minimum` and `PopupMenuItem.padding`. There, end
   the directional value with `.resolve(Directionality.of(context))` and drop `const`.
4. Run `dart analyze`, then the check again, and open the screens in one of these languages. The left-to-right languages
   look exactly as before.

Leave anything alone that points at a place on a photo, a map or a drawing. Those positions do not mirror.

## Limits

It covers the four kinds above. Look yourself at icons that point somewhere, swipes, rounded corners, borders, phone
numbers inside right-to-left text, and the project's language settings.
