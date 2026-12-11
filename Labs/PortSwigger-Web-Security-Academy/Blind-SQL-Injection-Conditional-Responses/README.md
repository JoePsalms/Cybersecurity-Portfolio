# Blind SQL Injection with Conditional Responses (Apprentice)

**Platform:** PortSwigger Web Security Academy
**Category:** SQL Injection — Blind
**Status:** ✅ Solved

## Objective

The application has a login function, and the tracking cookie sent with every
request is concatenated directly into a SQL query on the back end. The
application is vulnerable to blind SQL injection, but the response never
reveals database errors or query output directly — the only observable signal
is whether a particular piece of text ("Welcome back") appears in the response
or not. The goal is to use that true/false signal to extract the
administrator's password one character at a time, then log in as
administrator.

## Approach

### 1. Confirming the injection point

The `TrackingId` cookie is the injection point. Sending a boolean condition
inside it and comparing the two possible outcomes confirms the query is
exploitable, even with no visible error or data in the response:

```
Cookie: TrackingId=xyz' AND '1'='1
Cookie: TrackingId=xyz' AND '1'='2
```

The first (always true) causes "Welcome back" to appear in the response; the
second (always false) does not. That difference is the entire oracle this
attack relies on.

### 2. Building the character-extraction payload

With the oracle confirmed, the same idea extends to pulling data out of the
database one character at a time using `SUBSTRING`:

```
GET /filter?category=Gifts HTTP/1.1
Host: 0a830029042114f281d1b11e00ad00c2.web-security-academy.net
Cookie: TrackingId=FwAVqYrGBo6AtFXq' AND (SELECT SUBSTRING(password,1,1) FROM users WHERE username='administrator') = 'a; session=...
```

`SUBSTRING(password, 1, 1) = 'a'` asks the database: *"Is the first character
of the administrator's password the letter 'a'?"* If true, "Welcome back"
appears in the response; if false, it doesn't.

### 3. Automating the extraction with Burp Intruder

Doing this one guess at a time by hand would take forever, so the whole
attack was run through Intruder instead of Repeater:

- **Payload position:** only the single guessed character (`a`) was marked
  with `§...§`, leaving the rest of the injected clause — including the
  `SUBSTRING(password, N, 1) = '` part — untouched by the attack.
- **Payload type:** Simple list, loaded with the full `a–z` / `0–9` character
  set (via "Add from list").
- **Grep - Match (Settings tab):** cleared the default entries and added a
  single value — `Welcome back`. This turns Intruder's results grid into a
  pass/fail column: any request whose response contains that string gets
  flagged, instantly showing which character guess was correct without
  reading every response by hand.
- The attack was run once per character **position** in the password
  (incrementing the `N` in `SUBSTRING(password, N, 1)` each time), repeating
  the full a–z/0–9 attack 20 times — once per position — until every
  character of the password had been recovered.

### 4. Logging in

With the full password reconstructed from the 20 extraction rounds, logging
in as `administrator` with the recovered password solved the lab.

## Key Takeaway

This lab is a step up from error-based and UNION-based injection: there's no
error message and no extra column to read data from — just a single
observable difference in the application's behavior (whether a string
appears in the response). That's enough to extract an entire password,
character by character, as long as you can automate the guessing and have a
reliable way (Grep-Match) to tell true from false across hundreds of
requests. It's also a good illustration of why blind SQL injection is just
as dangerous as the more "visible" kinds — the attacker doesn't need to see
the data to still be able to steal it.
