# Blind SQL Injection with Conditional Errors (Practitioner)

**Platform:** PortSwigger Web Security Academy
**Category:** SQL Injection — Blind
**Status:** ✅ Solved

## Objective

Like the previous blind SQLi lab, this application gives no visible error
messages or extra data in its responses — but unlike that lab, there's also
no observable text difference (like "Welcome back") to grep for between a
true and false condition. The only usable signal here is whether the
application throws an **HTTP 500 Internal Server Error**, which means the
injected condition has to be built so that a *true* result deliberately
causes a database error, while a *false* result causes none.

## Approach

### 1. Confirming the injection point

The `TrackingId` cookie was again the injection point. Breaking the
surrounding query syntax with a single quote confirmed it:

```
Cookie: TrackingId=rxnUqWRWbEJTQ610'
```

This produced a visible error. Adding a second quote to close the broken
string (`rxnUqWRWbEJTQ610''`) made the error disappear, confirming the input
lands directly inside a SQL string literal.

### 2. Building a conditional-error oracle

Since there's no text-based oracle available in this lab, the condition has
to be rigged to throw a database error only when it's true. This uses
Oracle's `TO_CHAR(1/0)` — a divide-by-zero — wrapped in a `CASE WHEN`:

```sql
'||(SELECT CASE WHEN (1=1) THEN TO_CHAR(1/0) ELSE '' END FROM dual)||'
```

- If the `WHEN` condition is true, `TO_CHAR(1/0)` is evaluated and throws a
  divide-by-zero error → the app returns a 500.
- If false, the `ELSE ''` branch runs instead, nothing breaks, and the app
  responds normally.

That 500-vs-200 response code becomes the new true/false oracle, replacing
the "Welcome back" text match used in the conditional-*response* version of
this attack.

### 3. Finding the password length first

Before extracting characters, the password's length needs to be known so the
extraction loop knows how many positions to check. The same conditional-error
technique answers that, just testing `LENGTH(password)` instead of a
character:

```
Cookie: TrackingId=rxnUqWRWbEJTQ610'||(SELECT CASE WHEN LENGTH(password)=20 THEN to_char(1/0) ELSE '' END FROM users WHERE username='administrator')||'
```

Run through Intruder with a Numbers payload incrementing the guessed length,
the attack flags a 500 error only on the one length value that's correct —
confirmed at **20 characters**.

### 4. Extracting the password character by character

With the length known, the same approach as the previous lab's
`SUBSTRING`-based extraction was repeated here using the conditional-error
oracle instead of a Grep-Match on page text — cycling through `a–z`/`0–9` for
each of the 20 positions in Intruder, with a 500 response marking the correct
character at that position.

**Extracted password:** `51rnqu40xbe1aqb2h5c4`

### 5. Logging in

Logging in as `administrator` with the extracted password solved the lab.

## Key Takeaway

This lab is the natural next step after conditional-*response* blind SQLi:
when there's no visible text difference to grep for, you can often still
manufacture a difference yourself by making the *true* branch of a condition
deliberately break something (like a divide-by-zero) that the *false* branch
never triggers. The extraction technique itself — binary search on length,
then character-by-character guessing — is identical to the conditional-
response version; only the oracle (status code vs. page content) changes.
That's a useful pattern to recognize: blind SQLi variants mostly differ in
*how* you detect true/false, not in the underlying extraction logic.
