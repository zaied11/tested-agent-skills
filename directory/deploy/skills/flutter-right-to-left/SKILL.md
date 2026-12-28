---
name: flutter-right-to-left
description: "Finds Flutter code that looks wrong in Arabic, Hebrew, Persian or Urdu and gives the replacement for each line: padding, alignment, corners, pictures, swipes, phone numbers. Use before adding such a language or when a screen is mirrored wrongly."
---

# Flutter from right to left

Hundreds of millions of people read from right to left. Flutter mirrors a screen by itself, except where the code says "left" or "right". So look for these two
words and replace them with "start" and "end". Languages that read from left to right look exactly as before.

## Steps

1. Look at the settings of the app first. The language has to be in `supportedLocales`, and `localizationsDelegates` needs `GlobalMaterialLocalizations.delegate`,
   `GlobalWidgetsLocalizations.delegate` and `GlobalCupertinoLocalizations.delegate`. Without them the direction never changes.
2. Go through the screens that the user names, or through the shared widgets first: one repair there counts everywhere.
3. Compare each line with the table and propose the replacement. Change files only when the user has asked for the repair.
4. Leave everything alone that points at a place on a photo, a map or a drawing. These places do not mirror. Leave code alone that asks for the direction
   already.
5. Tell the user how many places there are, which screens hold most of them, and what to look at: start the app in Arabic and in English, and compare the same
   screens.

## What to replace

| Found | Write |
|---|---|
| `EdgeInsets.only(left: 8)` | `EdgeInsetsDirectional.only(start: 8)` |
| `EdgeInsets.only(right: 8)` | `EdgeInsetsDirectional.only(end: 8)` |
| `EdgeInsets.only(left: 8, right: 8)` | `EdgeInsets.symmetric(horizontal: 8)` |
| `EdgeInsets.fromLTRB(1, 2, 3, 4)` | `EdgeInsetsDirectional.fromSTEB(1, 2, 3, 4)` |
| `Alignment.centerLeft` | `AlignmentDirectional.centerStart` |
| `Alignment.topRight` | `AlignmentDirectional.topEnd` |
| `TextAlign.left` | `TextAlign.start` |
| `TextAlign.right` | `TextAlign.end` |
| `Positioned(left: 8)` | `PositionedDirectional(start: 8)` |
| `BorderRadius.only(topLeft: r)` | `BorderRadiusDirectional.only(topStart: r)` |
| `Border(left: side)` | `BorderDirectional(start: side)` |
| an `Image.asset` of an arrow that points somewhere | add `matchTextDirection: true` |
| `Offset(20, 0)` in a movement | turn the sign when `Directionality.of(context)` is `TextDirection.rtl` |
| a sideways swipe where `velocity > 0` means "back" | the opposite in these languages |
| `Text(phone)` | `Text(phone, textDirection: TextDirection.ltr)` |

Fine as they are: `EdgeInsets.all`, `EdgeInsets.symmetric`, `Alignment.center`, `Row`, `ListTile`, and the arrows of Material such as `Icons.arrow_back`, which
turn by themselves.

A few parameters take only the plain type, for example `minimum` of `SafeArea`. There end the new value with `.resolve(Directionality.of(context))` and take
the word `const` away.

## Example

```dart
Container(
  padding: const EdgeInsets.only(left: 16, top: 8),
  alignment: Alignment.centerLeft,
  child: Text(order.phone, textAlign: TextAlign.left),
)
```

Three places. The new code:

```dart
Container(
  padding: const EdgeInsetsDirectional.only(start: 16, top: 8),
  alignment: AlignmentDirectional.centerStart,
  child: Text(order.phone, textAlign: TextAlign.start, textDirection: TextDirection.ltr),
)
```

The fourth change is for the phone number: without it the groups of +964 770 000 0000 appear in the wrong order.

## Limits

Reading finds what the code says, not how it looks. Long words, a font without Arabic letters and texts inside pictures show only on the screen.
