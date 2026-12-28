---
name: page-in-search
description: "Checks the HTML of a web page for what search engines and link previews need: title, description, one main heading, image texts, language, preview picture, language versions. Gives the finished head to copy. Use before a page goes online."
---

# Page in search

Search engines read a page without seeing it. This list goes through what they need, in the order in which it hurts when it is missing.

## Steps

1. Ask for the HTML as it arrives: "View page source" in the browser, not the code of the app. If there is hardly any text in it because JavaScript fills it in
   later, that is the first finding.
2. Ask for whom the page is, and which words these people would type.
3. Go through the list. Write down for each point: fine, missing, or wrong.
4. For everything that is missing write a real text from the content of the page, in the language of the page. Do not stuff it with words.
5. Give the finished head to copy, and after it the changes in the page.
6. Say at the end what no list can see: whether the page answers what people are looking for.

## The list

**Hurts most**

- `noindex` in a robots tag: the page asks to be left out. Often forgotten from the time of building.
- No `title`, or the same one on every page. Good: 15 to 65 letters, the most important words first. A Chinese, Japanese or Korean sign is as wide as two letters.
- No main heading, or several: one `h1` that says what the page is about.
- Language missing: `lang="en"` in the `html` element. For Arabic, Hebrew, Persian and Urdu also `dir="rtl"`.
- No `meta name="viewport"` with `width=device-width, initial-scale=1`: phones show a tiny page.
- Pictures without `alt`. It says what can be seen, in a few words. For mere decoration `alt=""`.

**Costs clicks**

- No description. Good: 50 to 165 letters that say what one gets here. Search engines may show another text.
- Links that say nothing: "here", "read more". Write where they lead.
- Headings that jump, such as from `h2` to `h4`.
- No preview for chats and social networks: `og:title`, `og:description`, `og:image`. The picture needs its full address with `https://` and is about 1200 × 630
  pixels large.

**For larger sites**

- One page under several addresses: `link rel="canonical"` with the full address of the right one. There is only one of these on a page.
- Several languages: each version has its own address, title and description. With `hreflang` each version names all versions, itself included, and they name
  each other back. `x-default` is for everybody else.
- Data for search engines (JSON-LD): valid JSON, and only what can be seen on the page. No invented stars or reviews.

## The finished head

A bakery with a page in Spanish and in English:

| Element | What stands in it |
|---|---|
| `html` | `lang="es"` |
| `meta charset` | `utf-8` |
| `meta name="viewport"` | `width=device-width, initial-scale=1` |
| `title` | Pan de masa madre en Valencia: Panadería El Horno |
| `meta name="description"` | Pan de masa madre horneado cada mañana en Ruzafa. Encarga por teléfono hasta las 20:00 y recógelo al día siguiente desde las 7:30. |
| `link rel="canonical"` | `https://elhorno.example/` |
| `link rel="alternate" hreflang="es"` | `https://elhorno.example/` |
| `link rel="alternate" hreflang="en"` | `https://elhorno.example/en/` |
| `link rel="alternate" hreflang="x-default"` | `https://elhorno.example/` |
| `meta property="og:title"` | Pan de masa madre en Valencia |
| `meta property="og:description"` | Horneado cada mañana en Ruzafa. Encarga hoy, recoge mañana. |
| `meta property="og:image"` | `https://elhorno.example/preview/pan` |

The address in `og:image` leads to a picture of 1200 × 630 pixels. The user gets it as HTML in this order: in the `meta` lines the text goes into `content`, in the `link` lines the address goes into `href`.

The title has 49 letters and the description 130. The English page gets the same three `hreflang` lines, `lang="en"` and its own canonical address.

## Limits

Nobody can promise a place in the results. Speed, links from other sites and age count too, and cannot be seen in the HTML. After going online the user can see
in the Search Console of Google or in Bing Webmaster Tools whether the page is there.
