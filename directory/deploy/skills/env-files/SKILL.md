---
name: env-files
description: "Compares the names of settings in .env, in .env.example and in the code: missing, unused, doubled or misspelled ones, and secrets in the wrong place. Never asks for a value. Use when an app fails on another computer or before a deploy."
---

# Env files

A setting that is missing on the new computer is one of the most common reasons why an app does not start there. Compare three lists of names. The values are
secrets, and nobody needs them for this.

## Steps

1. Never open `.env` and never ask for its content. Ask the user for the names only, the part before the `=`. The user gets them with `cut -d= -f1 .env` in a
   terminal, or with `(Get-Content .env) -replace '=.*'` in PowerShell. If a value is pasted anyway, do not repeat it, and say that this key has to be
   replaced at its provider.
2. Read `.env.example` or the file that takes its place. It should hold every name with a harmless sample value.
3. Collect the names that the code reads. The first table shows what to look for.
4. Put the three lists side by side and judge every name with the second table.
5. Look for the faults in the third table.
6. Report in this order: secrets in the wrong place, names that the code needs and nobody has set, misspelled names, then names that nobody reads. Say for each
   missing name what it is for and where the user gets the value. Never invent a value.

## How code reads a setting

| Language | Looks like |
|---|---|
| JavaScript, TypeScript | `env.NAME`, after `process`, `import.meta` or `Bun`; `Deno.env.get("NAME")` |
| Python | `os.getenv("NAME")`, `environ["NAME"]`, `environ.get("NAME")`, `env("NAME")`, `config("NAME")` |
| Dart | `String.fromEnvironment("NAME")`, `dotenv.env["NAME"]`, `Platform.environment["NAME"]` |
| Go | `os.Getenv("NAME")`, `os.LookupEnv("NAME")` |
| PHP | `env("NAME")`, `getenv("NAME")`, and the array _ENV |
| Ruby | `ENV["NAME"]`, `ENV.fetch("NAME")` |
| Java, Kotlin | `System.getenv("NAME")` |
| C# | `Environment.GetEnvironmentVariable("NAME")` |
| Rust | `std::env::var("NAME")`, `env!("NAME")` |
| Docker Compose, shell, workflows | the name in curly brackets after a dollar sign |
| Prisma | `env("NAME")` |

## Which list has the name?

| Code | `.env` | Example | What it means |
|---|---|---|---|
| yes | no | either | the app fails or takes a default: the name has to be set |
| yes | yes | no | the next person will miss it: add it to the example with a harmless value and a short comment |
| no | yes | either | old, or put together while the program works: ask before it goes |
| no | no | yes | left over: take it out of the example |

## Faults to look for

| Fault | Why it matters |
|---|---|
| two names that differ in a letter, such as `SMTP_PASS` and `SMTP_PASSWORD` | the code reads one, the file sets the other |
| a name twice in one file | in most programs the last one counts |
| a sample that was never replaced, such as `changeme` or `your-key-here` | the app starts and fails later; ask the user by name |
| a name that begins with `VITE_`, `NEXT_PUBLIC_`, `REACT_APP_`, `EXPO_PUBLIC_` or `PUBLIC_` | the value ends up in the page that every visitor gets, so it must not be a secret |
| spaces around the `=`, or a `#` inside a value without quotes | some programs read it, others cut it off |
| a long value with letters and digits in the example | probably a real key in a file that is meant for sharing |
| `.env` is in git, or is missing in `.gitignore` | everybody with the repository can read it |

If a real key was ever committed, taking the file out is not enough: the old version stays in the history. The key has to be replaced at its provider.

## Example

The code reads `DATABASE_URL`, `SMTP_HOST`, `SMTP_PASS` and `VITE_MAP_KEY`. In `.env` are `DATABASE_URL`, `SMTP_HOST`, `SMTP_PASSWORD` and `VITE_MAP_KEY`. In the
example are `DATABASE_URL`, `SMTP_HOST` and `OLD_CACHE`.

- `SMTP_PASS` is not set. `SMTP_PASSWORD` is set and nobody reads it: most likely the same setting. One of the two names has to change.
- `VITE_MAP_KEY` ends up in the page. Is this key made for that, and limited to your site?
- The example lacks `SMTP_PASS` and `VITE_MAP_KEY`. Nobody reads `OLD_CACHE`: take it out.

## Limits

Names that the code puts together while it works cannot be found by reading. Whether a value is right is not checked here.
