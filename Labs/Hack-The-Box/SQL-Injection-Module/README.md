# HTB Academy — SQL Injection Module

**Platform:** Hack The Box Academy
**Module:** SQL Injection
**Status:** 🟡 In Progress — updated as new questions are solved

## Environment

**Target:** `154.57.164.71:31293` (MariaDB 10.7.3)

Connecting with the standard `mysql` CLI against this target initially failed:

```
ERROR 2026 (HY000): TLS/SSL error: SSL is required, but the server does not support it
```

Modern `mysql`/MariaDB clients default to requiring an encrypted connection.
This target's database server doesn't support TLS at all, so the client
refuses to connect before authentication even happens. Adding `--skip-ssl`
tells the client not to require encryption, which resolves it:

```bash
mysql -u root -h 154.57.164.71 -P 31293 -ppassword --skip-ssl
```

## Questions Solved

### 1. Connect to the database and list the databases in the DBMS. What is the name of the first database?

```sql
SHOW DATABASES;
```

**Answer:** `employees`

### 2. What is the department number for the 'Development' department?

Since the question concerns departments, the `employees` database was the
logical place to look. Switching into it and inspecting the table directly
confirmed a `departments` table existed:

```sql
USE employees;
SELECT * FROM departments;
```

With the table and its columns confirmed, the query was narrowed to pull
just the row needed:

```sql
SELECT * FROM departments WHERE dept_name = 'Development';
```

**Answer:** `d005`

### 3. What is the last name of the employee whose first name starts with "Bar" AND who was hired on 1990-01-01?

This combines a pattern match (`LIKE` with a wildcard) and an exact-value
filter in a single `WHERE` clause:

```sql
SELECT last_name FROM employees WHERE first_name LIKE 'Bar%' AND hire_date = '1990-01-01';
```

**Answer:** `Mitchel`

### 4. In the 'titles' table, what is the number of records WHERE the employee number is greater than 10000 OR their title does NOT contain 'engineer'?

Since this question involved a new, unfamiliar table, the columns were
checked first before writing the real query:

```sql
SELECT * FROM titles;          -- confirm column names (emp_no, title, ...)
SELECT * FROM titles WHERE emp_no > 10000 OR title != 'engineer';
```

**Answer:** `654`

> Note: the question's wording ("does NOT contain") suggests a substring
> match (`NOT LIKE '%engineer%'`), while the query above uses an exact
> inequality (`!=`). The lab validated `654` as correct, which means every
> non-matching title in this dataset is either exactly `'engineer'` or
> entirely unrelated to it — there are no compound titles like "Senior
> Engineer" in this particular table. Worth remembering as a general
> principle for future labs, though: "contains" and "equals" aren't always
> interchangeable, so it's worth testing both forms against the actual data
> if a `!=`/`LIKE` choice is ever unclear.

## What I Learned

- A client-side TLS/SSL error isn't always about credentials — it can simply
  mean the client's default security requirements are stricter than what the
  target server supports, and needs to be explicitly relaxed (`--skip-ssl` /
  `--ssl-mode=DISABLED` depending on the client).
- `SHOW DATABASES;` and `USE <database>;` are the first two commands to reach
  for when exploring an unfamiliar DBMS — you can't query a table until
  you've told the server which database to look in.
- Querying `SELECT *` first to see a table's real columns before narrowing
  the query with a `WHERE` clause avoids guessing column names blind.

---

*More questions from this module will be added here as they're solved.*
