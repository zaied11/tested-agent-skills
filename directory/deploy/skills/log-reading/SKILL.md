---
name: log-reading
description: "Reads a log as an experienced colleague does: puts lines together that differ only in numbers, finds the first new message instead of the loudest one, and keeps facts apart from guesses. Use when something broke and the log of a server or app is long."
---

# Log reading

The message that comes a thousand times is usually a consequence. The cause stands a little above it, often once and often only as a warning.

## Steps

1. Ask three things: since when is it wrong, what was changed before that, and which time zone does the log use? It is often UTC and not the user's own.
2. If the log is too long for the conversation, ask for the part from ten minutes before the trouble to ten minutes after it began.
3. In your mind take out what changes from line to line: times, numbers, IDs, addresses. Lines that are the same after that are one message. Note for each
   message how often it comes, when first and when last.
4. Mark every message that never appeared before the trouble began. Begin with the **first** of them, not with the most frequent.
5. For a stack trace use the first table: it says which line holds the error and where your own code comes in.
6. Look up known words and numbers in the second table.
7. Answer in three parts: what the log shows, with time and line; what is only a guess; and the next check that would confirm or refute the guess.

A log can hold names, email addresses and keys. Quote the short form of a message, not whole lines. If a key turns up, name the line and not the key.

## Stack traces

| Language | The error stands | Begin reading at |
|---|---|---|
| Python | in the last line | the lowest `File` line that belongs to your own code |
| JavaScript | in the first line | the first `at` line below it that is not in `node_modules` |
| Java, Kotlin | after the last `Caused by:` | the first `at` line below it with your own package |
| C# | after the last `--->` | the first `at` line below it with your own names |
| Go | after `panic:` | the first of your own files below the word `goroutine` |
| PHP, Ruby | in the first line | the first line with a file of your own |

## Known messages

| In the log | It means | Look next at |
|---|---|---|
| `ECONNREFUSED`, "connection refused" | nobody listens at this address and port | is the other service up, is the port right? |
| `ETIMEDOUT`, "timed out" | no answer came in time | firewall, wrong address, or the other side is too busy |
| `ENOTFOUND`, `EAI_AGAIN`, "could not resolve host" | the name of the computer was not found | the spelling, then the name server |
| `EADDRINUSE`, "address already in use" | another program has the port | an older copy that is still working |
| `EACCES`, "permission denied" | this user may not do that | the owner of the file; on Linux also ports below 1024 |
| `ENOSPC`, "no space left on device" | the disk is full, or on Linux too many files are watched | free space, old logs and images |
| `EMFILE`, "too many open files" | more files or connections are open than allowed | something that is opened and never closed |
| ended with 137, `OOMKilled` | stopped from outside: 128 + 9, mostly for lack of memory | the memory limit, and the use in the minutes before |
| ended with 139 | 128 + 11: a fault in the memory | a library that was built for another system |
| ended with 143 | 128 + 15: asked to stop, for example by a new release | usually no fault |
| 401 | not signed in, or the key is no longer valid | the key and its end date |
| 403 | signed in, but not allowed | the rights of this account |
| 429 | too many requests | how often it is asked, and a pause between the tries |
| 502 | the server behind the gateway gave no proper answer | the log of that server at the same second |
| 503 | not ready, or overloaded | was it just started? |
| 504 | the server behind the gateway took too long | slow queries at that time |
| "certificate has expired" | the certificate is too old, or a clock is wrong | the date in the certificate, the clock of the computer |
| "deadlock detected" | two changes in the database wait for each other | the order in which the tables are changed |

## Example

"Since 10:00 all orders fail. We switched on the new report at 10:00."

```
2026-12-28 09:58:11 INFO  order 4410 paid in 120 ms
2026-12-28 09:59:40 INFO  order 4411 paid in 131 ms
2026-12-28 10:02:07 WARN  pool: 20 of 20 connections in use
2026-12-28 10:02:31 ERROR pool: no free connection after 5000 ms
2026-12-28 10:02:31 ERROR order 4412 failed: timeout
2026-12-28 10:02:33 ERROR order 4413 failed: timeout
2026-12-28 10:02:35 ERROR order 4414 failed: timeout
2026-12-28 10:02:36 ERROR order 4415 failed: timeout
```

| Message | Count | First |
|---|---|---|
| order # paid in # ms | 2 | 09:58:11 |
| pool: # of # connections in use | 1 | 10:02:07 |
| pool: no free connection after # ms | 1 | 10:02:31 |
| order # failed: timeout | 4 | 10:02:31 |

- **The log shows:** at 10:02:07 all 20 connections to the database were taken. The first order failed 24 seconds later.
- **A guess:** the new report holds the connections. The log does not say who holds them.
- **Next check:** the list of open queries in the database, or switch the report off and see whether the message stops.

The four failed orders are the loudest message and only the consequence.

## Limits

A log shows what somebody decided to write down. If nothing is there, that is no proof that nothing happened.
