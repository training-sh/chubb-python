# Exercise 1 — Python foundations, types, and objects

**Classwork · 30 minutes**

References: [01 Python Foundations](01_python_foundations.ipynb), [02 Python Data Types, Objects, and Duck Typing](02_python_datatypes_and_typing.ipynb), and [03 Python Data Type Internals in CPython](03_python_datatype_internals_cpython.ipynb).

Work in a Python script or notebook. For prediction tasks, write down your prediction before running the code.

## 1. Clean up a load summary

Fix the indentation so the summary prints only when `active` is `True` and `row_count` is greater than zero. Use a multiline string so the source and row count appear on separate lines. Put each argument to `format()` on its own line inside the parentheses. Test with the given values, then set `row_count` to `0` and run it again.

```python
active = True
source = "orders"
row_count = 240
if active:
    if row_count > 0:
    print("Source: {} | Rows: {}".format(source, row_count))
```

## 2. Validate event counts

Check each value in `[120, "45", True, None, "unknown", "-3", 0]`.

- Add integers of zero or greater to the accepted list. If a string represents an integer of zero or greater, add the converted integer.
- Add all other values to the rejected list in their original form. Treat booleans as rejected values.

Print both lists.

Example input: `["8", 2, False, "oops"]`

```text
Accepted: [8, 2]
Rejected: [False, 'oops']
```

## 3. Track shared references

```python
original = [["orders", 12], ["returns", 3]]
alias = original
snapshot = original.copy()
alias[0][1] = 20
alias.append(["payments", 7])
```

Predict the contents of all three variables after the edits. Also predict the results of `original == snapshot`, `original is snapshot`, and `original[0] is snapshot[0]`. Run the code and explain which edit is visible in the snapshot and why.

## 4. Write to two kinds of destinations

Write a function called `write_summary(destination, source, rows)`. Use `destination.write()` to write the source and row count, separated by a comma and followed by a newline. Call the same function once with an `io.StringIO` object and once with a text file opened in write mode. Check what was written in each case.

For example, given source `"returns"` and row count `18`, the destination should contain `"returns,18\n"`. Use `"orders"` and `240` for your own run.

## 5. Measure integer size

In CPython, use `sys.getsizeof()` and `bit_length()` to compare `42`, `2**32`, `2**128`, and `2**512`. Print the bit length and object size in bytes for each value. Describe what changes as the integers grow and what the two measurements count.

## 6. Compare decimal totals

Add `"0.10"` and `"0.20"` twice. First, convert both strings to `float` and add them. Then convert both strings directly to `Decimal` and add them. Print each total using `repr()`. Compare the float total with `float("0.30")` and the Decimal total with `Decimal("0.30")` using `==`. Explain the results and say which type you would use for exact cents.
