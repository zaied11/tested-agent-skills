# Signs that nobody sees

The first column is what `=UNICODE()` gives. **odd** signs break lookups, searches and passwords. **danger** signs can show something other than what is
really there: a person looks at the place before they are taken out.

## Odd: spaces that are not the normal space

The normal space is 32.

| Number | Code | Name | Put in its place |
|---|---|---|---|
| 160 | U+00A0 | no-break space | a normal space |
| 5760 | U+1680 | ogham space mark | a normal space |
| 8192 | U+2000 | en quad | a normal space |
| 8193 | U+2001 | em quad | a normal space |
| 8194 | U+2002 | en space | a normal space |
| 8195 | U+2003 | em space | a normal space |
| 8196 | U+2004 | three-per-em space | a normal space |
| 8197 | U+2005 | four-per-em space | a normal space |
| 8198 | U+2006 | six-per-em space | a normal space |
| 8199 | U+2007 | figure space | a normal space |
| 8200 | U+2008 | punctuation space | a normal space |
| 8201 | U+2009 | thin space | a normal space |
| 8202 | U+200A | hair space | a normal space |
| 8239 | U+202F | narrow no-break space | a normal space |
| 8287 | U+205F | medium mathematical space | a normal space |
| 12288 | U+3000 | ideographic space | a normal space |
| 8232 | U+2028 | line separator | a line break |
| 8233 | U+2029 | paragraph separator | a line break |
| 133 | U+0085 | next line | a line break |

## Odd: signs without width

| Number | Code | Name | Put in its place |
|---|---|---|---|
| 8203 | U+200B | zero width space | nothing |
| 8288 | U+2060 | word joiner | nothing |
| 173 | U+00AD | soft hyphen | nothing |
| 6158 | U+180E | mongolian vowel separator | nothing |
| 8289 | U+2061 | function application | nothing |
| 8290 | U+2062 | invisible times | nothing |
| 8291 | U+2063 | invisible separator | nothing |
| 8292 | U+2064 | invisible plus | nothing |
| 65279 | U+FEFF | zero width no-break space | nothing |
| 8204 | U+200C | zero width non-joiner | nothing |
| 8205 | U+200D | zero width joiner | nothing |
| 8206 | U+200E | left-to-right mark | nothing |
| 8207 | U+200F | right-to-left mark | nothing |
| 1564 | U+061C | arabic letter mark | nothing |

The two joiners and the three marks belong to Persian, Urdu, Arabic, Hebrew and Indian languages, and the joiner 8205 also into emoji. 65279 is normal as
the very first sign of a file.

Control characters are odd as well: 0 to 8, 11, 12, 14 to 31 and 127. Put nothing in their place.

## Danger: signs that turn the order of the text

| Number | Code | Name | What it does |
|---|---|---|---|
| 8234 | U+202A | left-to-right embedding | the text on the screen stands in another order than in the file |
| 8235 | U+202B | right-to-left embedding | the text on the screen stands in another order than in the file |
| 8236 | U+202C | pop directional formatting | the text on the screen stands in another order than in the file |
| 8237 | U+202D | left-to-right override | the text on the screen stands in another order than in the file |
| 8238 | U+202E | right-to-left override | the text on the screen stands in another order than in the file |
| 8294 | U+2066 | left-to-right isolate | the text on the screen stands in another order than in the file |
| 8295 | U+2067 | right-to-left isolate | the text on the screen stands in another order than in the file |
| 8296 | U+2068 | first strong isolate | the text on the screen stands in another order than in the file |
| 8297 | U+2069 | pop directional isolate | the text on the screen stands in another order than in the file |

## Danger: empty places that count as letters

| Number | Code | Name | What it does |
|---|---|---|---|
| 4447 | U+115F | hangul choseong filler | code can hide a name in it |
| 4448 | U+1160 | hangul jungseong filler | code can hide a name in it |
| 12644 | U+3164 | hangul filler | code can hide a name in it |
| 65440 | U+FFA0 | halfwidth hangul filler | code can hide a name in it |

## Danger: tags

917504 to 917631 (U+E0000 to U+E007F). Whole sentences can be written with them that nobody sees. They belong only into the flags of England, Scotland and
Wales.

## Danger: letters of another alphabet

One of these inside a word with English letters makes another word out of it, for example in the address of a bank.

| Looks like | Normal number | Cyrillic | Greek |
|---|---|---|---|
| a | 97 | 1072 | 945 |
| c | 99 | 1089 |  |
| d | 100 | 1281 |  |
| e | 101 | 1077 |  |
| h | 104 | 1211 |  |
| i | 105 | 1110 | 953 |
| j | 106 | 1112 |  |
| k | 107 |  | 954 |
| o | 111 | 1086 | 959 |
| p | 112 | 1088 | 961 |
| q | 113 | 1307 |  |
| s | 115 | 1109 |  |
| u | 117 |  | 965 |
| v | 118 |  | 957 |
| w | 119 | 1309 |  |
| x | 120 | 1093 | 967 |
| y | 121 | 1091 |  |
| A | 65 | 1040 | 913 |
| B | 66 | 1042 | 914 |
| C | 67 | 1057 |  |
| E | 69 | 1045 | 917 |
| G | 71 | 1292 |  |
| H | 72 | 1053 | 919 |
| I | 73 | 1030 | 921 |
| J | 74 | 1032 |  |
| K | 75 | 1050 | 922 |
| M | 77 | 1052 | 924 |
| N | 78 |  | 925 |
| O | 79 | 1054 | 927 |
| P | 80 | 1056 | 929 |
| Q | 81 | 1306 |  |
| S | 83 | 1029 |  |
| T | 84 | 1058 | 932 |
| W | 87 | 1308 |  |
| X | 88 | 1061 | 935 |
| Y | 89 | 1059, 1198 | 933 |
| Z | 90 |  | 918 |
