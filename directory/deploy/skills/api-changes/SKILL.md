---
name: api-changes
description: "Compares two versions of an API and says for every change whether apps that are already installed keep working: removed or renamed fields, new required inputs, other types, new values. Use before releasing an API or when reviewing an OpenAPI file."
---

# API changes

A web page is new at the next visit. An app on a phone stays as it is for months. So judge each change with the eyes of an app that was built last year and
knows nothing about it.

## Steps

1. Get both descriptions, the old and the new one: OpenAPI files, type definitions or two example answers. If only the new one is there, ask for the old one.
2. Write down every difference: addresses, parameters, what the app sends, what it receives, and the login.
3. Ask for each field in which direction it travels. The same change can be harmless in one direction and break apps in the other.
4. Judge with the tables: **breaks**, **risk** or **fine**. For a risk look at the code of the app, or ask how careful it is.
5. Ask about changes that no description shows. The list is below.
6. For every change that breaks something offer a way out: keep the old behavior next to the new one, make the new input optional with a default, or give the
   new version an address of its own.
7. Tell the user the number of changes of each kind, those that break first.

## Fields

| Change | The app sends it | The app receives it |
|---|---|---|
| a field is gone | risk: it is ignored; breaks if unknown fields are refused | breaks |
| a new optional field | fine | fine |
| a new required field | breaks | fine |
| optional becomes required | breaks | fine |
| required becomes optional | fine | breaks: it can be missing |
| whole numbers become any numbers | fine | breaks |
| any numbers become whole numbers | breaks | fine |
| a number becomes text, or text a number | breaks | breaks |
| it can now be empty (`null`) | fine | breaks |
| it can no longer be empty (`null`) | breaks | fine |
| one more value in a fixed list | fine | risk: does the app know what to do with it? |
| one value less in a fixed list | breaks | fine |
| a stricter limit, such as a shorter text | breaks | fine |
| a wider limit | fine | fine |
| another format, such as a date with a time | risk | risk |

A new name is two changes: the old field is gone and a new one is there.

## Addresses and answers

| Change | Verdict |
|---|---|
| an address or a method is gone | breaks |
| a new address | fine |
| a new optional parameter | fine |
| a new required parameter, or an optional one becomes required | breaks |
| a parameter is gone | risk: it is ignored, so a filter may return everything |
| it needs a login now | breaks |
| success is 201 now instead of 200 | breaks |
| it no longer answers in a format, such as XML | breaks |
| marked as outdated | risk: say until when it works |

## What no description shows

Ask: is the price now with tax, in cents or in another currency? Did the time zone change, the order of a list, the number of entries on a page, or the meaning
of an empty answer? Is it slower, or limited to fewer calls? Such a change needs a new field name, because the old name would lie.

## Example

Old answer for an order: `id` (whole number), `total` (whole number, cents), `status` (`open` or `paid`), `note` (text, always there).
New answer: `id` (text), `total` (whole number), `status` (`open`, `paid` or `refunded`), `note` (text, can be missing), `currency` (text).

- `id` is text now: **breaks**. Keep `id` and add `order_id` as text.
- `note` can be missing: **breaks**. Send an empty text as before.
- `refunded` is new: **risk**. What does the app show for a value that it does not know?
- `currency` is new: **fine**.
- `total` looks the same. Ask whether it is still in cents.

Two changes break apps, one is a risk, one is fine, and one question is open.

## Limits

If the description does not say what the server really does, the verdict is wrong as well.
