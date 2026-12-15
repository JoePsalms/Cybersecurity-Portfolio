# Visible Error-Based SQL Injection (Apprentice)

**Platform:** PortSwigger Web Security Academy
**Category:** SQL Injection — Error-Based
**Status:** ✅ Solved

## Objective

The application returns verbose, detailed SQL error messages. Rather than
using an error purely as a true/false signal (as in the blind SQLi labs),
this technique forces the database to leak actual data *inside* the text of
its own error message — turning an otherwise blind injection point into a
fully visible one.

## Approach

### 1. Confirming the injection point

The `TrackingId` cookie was the injection point. Appending a single quote
broke the query and triggered a verbose error that revealed the full
underlying SQL statement, including where the injected value landed inside
a quoted string:

```
Cookie: TrackingId=ZPu5ARhpzBaBymQe'
```

### 2. Repairing the query and confirming control

Adding a trailing SQL comment (`--`) closed off the rest of the original
query, confirming the syntax was valid again:

```
Cookie: TrackingId=ZPu5ARhpzBaBymQe'--
```

### 3. Using `CAST()` to force a type-mismatch error

The core trick in this lab: `CAST()` converts a value to a different data
type. Casting a **string** result (like a username) to an **integer**
causes the database to throw an error that includes the exact string value
it failed to convert — effectively printing the data for you:

```sql
' AND 1=CAST((SELECT username FROM users LIMIT 1) AS int)--
```

- `SELECT username FROM users LIMIT 1` — pulls the first username from the
  table (`LIMIT 1` is required, since `CAST()` can only operate on a single
  value — without it, the database complains about the subquery returning
  more than one row).
- `CAST(... AS int)` — tries to force that username into an integer.
  Usernames are text, so this fails, and the resulting error message
  contains the actual username that caused the failure.

### 4. Hitting and fixing a character-limit truncation issue

The first full attempt returned a different error than expected — an
"unterminated string literal," with the query visibly cut off mid-payload
(`...FROM users LIM`). The `TrackingId` cookie has a maximum length, and the
original random tracking value left too little room for the full payload,
including the closing `--`.

**Fix:** remove the original random `TrackingId` value entirely, so the
cookie starts directly with the injected `'`, freeing up enough characters
for the full payload to reach the database intact:

```
Cookie: TrackingId=' AND 1=CAST((SELECT username FROM users LIMIT 1) AS int)--
```

This produced the expected error, leaking the first username directly in
the response:

```
ERROR: invalid input syntax for type integer: "administrator"
```

### 5. Leaking the password the same way

With `administrator` confirmed as the first row, the same technique was
reused, swapping `username` for `password`:

```
Cookie: TrackingId=' AND 1=CAST((SELECT password FROM users LIMIT 1) AS int)--
```

**Extracted password:** `a1r5pwv6ma0dgrf9zb5q`

### 6. Logging in

Logging in as `administrator` with the extracted password solved the lab.

## Key Takeaway

This lab sits between the two blind SQLi labs and full UNION-based
extraction: there's no extra column to read data from, but the database's
own verbose error messages become the data channel instead. The character-
limit truncation issue was a good reminder that an injection point can have
real-world constraints (cookie length, field size) that have nothing to do
with the SQL logic itself — when a payload doesn't behave as expected, it's
worth checking whether the *request* actually delivered the full payload
before assuming the technique or syntax is wrong.
