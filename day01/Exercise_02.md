# Exercise 2 — Operators, binary values, casting, and console I/O

**Classwork · 30 minutes**

References: [04 Python Operators](04_python_operators.ipynb), [05 Bits, Bytes, Binary Notation, and Number Types](05_bits_bytes_and_number_types.ipynb), [06 Python Type Casting](06_python_type_casting.ipynb), and [07 Python Input and Output Operations](07_python_input_output_operations.ipynb).

Work in a Python script or notebook. Run each problem with the supplied inputs.

## 1. Calculate batch sizes

A job loads at most 128 records per batch. For each record count in `[0, 127, 128, 129, 1025]`, use integer division and modulo to report the number of full batches, leftover records, and total batches required. A partial batch counts as one batch.

Example input: `260` records

```text
Full batches: 2
Leftover records: 4
Total batches: 3
```

## 2. Decide whether to load a file

Each tuple gives the file extension, total rows, and rows with errors. Load a file only if all three rules pass.

- The extension is `.csv` or `.json`.
- The file has between 1 and 5,000 rows, including both limits.
- Fewer than 2% of its rows have errors.

Use one Boolean expression with `in`, a chained comparison, and `and`. Check the row count before dividing by it.

```python
files = [
    (".csv", 100, 1),
    (".json", 100, 2),
    (".csv", 0, 0),
    (".txt", 100, 0),
    (".json", 5000, 0),
    (".csv", 5001, 0),
]
```

Print `LOAD` or `SKIP` for each tuple.

## 3. Update job status flags

Use bit masks `VALIDATED = 0b001`, `LOADED = 0b010`, and `RETRY = 0b100`. Start with `status = 0b101` and use bitwise operators for each step.

1. Print whether the retry flag is set.
2. Set the loaded flag and print the new status.
3. Clear the retry flag and print the new status.

Keep the other flags as they are during each update. Show each status as three binary digits.

## 4. Decode a device counter

A device sends an unsigned 16-bit counter as `bytes([0x01, 0xF4])` in big-endian order. Use `struct.unpack()` to read the counter as big-endian and then as little-endian. Print each value in decimal and as 16 binary digits. For each value, simulate storing it in an unsigned 8-bit counter using modulo and print the result.

## 5. Cast incoming settings

Use the pairs `[(" 250 ", "YES"), ("abc", "no"), ("0", "false"), ("10", "maybe")]`. Remove any spaces at the start or end of both values.

- Convert the first value to an integer row limit. Zero is valid.
- Convert the second value to a Boolean. Accept `yes` and `true` as `True`, and `no` and `false` as `False`. Ignore letter case.

Print the converted values for each valid pair. If a conversion fails, print the original pair and identify the field that failed, then move to the next pair.

## 6. Build a console cost report

Ask for a job name, a row count, and a cost per row. Convert the row count to `int` and the cost directly from text to `Decimal`. If either number is invalid, print a short error and end the program.

For valid input, multiply the row count by the cost per row. Print a header and one row of results. Align the job name to the left and both numbers to the right. Show the total cost with two decimal places.

Test with `daily_orders`, `1250` rows, and a cost of `0.03` per row. Then run it again with `abc` as the row count.

Example input: job name `sync_users`, row count `40`, cost per row `0.05`

```text
Job             Rows    Total
sync_users        40     2.00
```
