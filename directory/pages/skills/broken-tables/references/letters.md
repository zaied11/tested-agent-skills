# Damaged letters and what they were

## The file is UTF-8 and was read as an old Western encoding

Nothing is lost as long as nobody saved it: open it again as UTF-8. Otherwise each group can be put back with this list.

| Letter | What is shown | Letter | What is shown |
|---|---|---|---|
| á | Ã¡ | ł | Å‚ |
| à | Ã and a space | ń | Å„ |
| â | Ã¢ | ś | Å› |
| ä | Ã¤ | ź | Åº |
| ã | Ã£ | ż | Å¼ |
| å | Ã¥ | č | Ä and a sign that is not shown |
| æ | Ã¦ | ď | Ä and a sign that is not shown |
| ç | Ã§ | ě | Ä› |
| é | Ã© | ň | Åˆ |
| è | Ã¨ | ř | Å™ |
| ê | Ãª | š | Å¡ |
| ë | Ã« | ť | Å¥ |
| í | Ã and a sign that is not shown | ů | Å¯ |
| ì | Ã¬ | ž | Å¾ |
| î | Ã® | ő | Å‘ |
| ï | Ã¯ | ű | Å± |
| ñ | Ã± | ă | Äƒ |
| ó | Ã³ | ș | È™ |
| ò | Ã² | ț | È› |
| ô | Ã´ | ş | ÅŸ |
| ö | Ã¶ | ğ | ÄŸ |
| õ | Ãµ | ı | Ä± |
| ø | Ã¸ | Å | Ã… |
| ú | Ãº | Ä | Ã„ |
| ù | Ã¹ | Ö | Ã– |
| û | Ã» | Ü | Ãœ |
| ü | Ã¼ | Ø | Ã˜ |
| ý | Ã½ | É | Ã‰ |
| ß | ÃŸ | Ç | Ã‡ |
| œ | Å“ | Ñ | Ã‘ |
| ą | Ä… | Š | Å and a space |
| ć | Ä‡ | Ž | Å½ |
| ę | Ä™ | Ł | Å and a sign that is not shown |

| Mark | What is shown | Mark | What is shown |
|---|---|---|---|
| ’ | â€™ | £ | Â£ |
| ‘ | â€˜ | ° | Â° |
| “ | â€œ | ½ | Â½ |
| „ | â€ž | « | Â« |
| – | â€“ | » | Â» |
| — | â€” | × | Ã— |
| … | â€¦ | ™ | â„¢ |
| • | â€¢ | © | Â© |
| € | â‚¬ | ® | Â® |

Three signs at the very beginning of the file, ï»¿, are only its mark for UTF-8.

Many of these in a row mean another script:

| Signs that come again and again | The text is |
|---|---|
| Ø Ù Ú Û | Arabic, Persian, Urdu |
| Ð Ñ | Russian, Ukrainian and other Cyrillic |
| Î Ï | Greek |
| × | Hebrew |
| à¤ à¥ | Hindi, Marathi, Nepali |
| à¦ à§ | Bengali |
| à¸ à¹ | Thai |
| ã with a second sign and a third | Japanese kana |
| ä å æ ç è é with a second sign and a third | Chinese, also Japanese kanji |
| ê ë ì í with a second sign and a third | Korean |
| áº á» | Vietnamese |
| ðŸ | emoji |

## The file is in an old encoding

Read as UTF-8 it shows � for each letter that is not English. Read as Western it shows the letters of the last column. Open it again with the number of its language.

| Language of the text | Number in the list of Excel | Written | Shown as Western |
|---|---|---|---|
| Western Europe | 1252 |  |  |
| Central Europe: Polish, Czech, Slovak, Hungarian, Romanian, Croatian | 1250 | ł ą ę ś ż č ř ě ő ű | ³ ¹ ê œ ¿ è ø ì õ û |
| Cyrillic: Russian, Ukrainian, Bulgarian, Serbian | 1251 | Привет | Ïðèâåò |
| Greek | 1253 | Καλημέρα | ÊáëçìÝñá |
| Turkish | 1254 | ş ğ ı İ | þ ð ý Ý |
| Hebrew | 1255 | שלום | ùìåí |
| Arabic, Persian, Urdu | 1256 | مرحبا | ãÑÍÈÇ |
| Baltic: Lithuanian, Latvian, Estonian | 1257 | ą č ė į ų ā ē ī | à è ë á ø â ç î |
| Vietnamese | 1258 | đ ơ ư | ð õ ý |
| Thai | 874 | สวัสดี | ÊÇÑÊ´Õ |
| Japanese | 932 (Shift-JIS) | 日本 | “ú–{ |
| Chinese, simplified | 54936 (GB18030), also 936 (GB2312) | 中文 | ÖÐÎÄ |
| Korean | 949 | 한국 | ÇÑ±¹ |
| Chinese, traditional | 950 (Big5) | 中文 | ¤¤¤å |

In very old files from DOS the number can also be 437 (United States) or 850 (Western Europe): then ä is shown as „ and é as ‚.
