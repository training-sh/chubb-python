# Hands-on Exercise: Web Log Processing – Performance Comparison

Polished with AI

## Objective

Process a large web access log dataset using Python and compare
the performance of sequential processing, multithreading, and
multiprocessing.

## 1. Dataset Preparation

- Extract the compressed Iranian Web Logs dataset.
- Identify the `access.log` file, approximately 3–3.3 GB in size.

## 2. File Chunking

Write a Python program named `file_chunker.py` to split the
`access.log` file into smaller files.

- Each chunk must not exceed 128 MB (a commonly used Hadoop block size).
- Ensure that no log entry is split across two files.
- Name the chunk files sequentially.

```text
00.access.log
01.access.log
02.access.log
03.access.log
...
```

- Display the total number of chunks generated.
- Display the size of each chunk.

## 3. Develop a Reusable Log Parser

Create a Python module named `log_parser.py` with the following
function signature:

```python
def parse_log(file_path, output_csv_path):
    ...
    return output_csv_path, elapsed_time
```

### Function Requirements

1. Start the execution timer using `time.perf_counter()` or
   `timeit.default_timer()`.
2. Use `pathlib` for file path operations.
3. Open the input log file.
4. Read the file line by line.
5. Use regular expressions to extract relevant fields, such as:
   - IP address
   - Date and time
   - HTTP method
   - URL
   - HTTP version
   - Status code
   - Content length
   - Referrer
   - User agent
6. Store the parsed records using an appropriate data structure
   or write them incrementally.
7. Write the parsed records into a CSV file with appropriate
   column headers.
8. Stop the execution timer.
9. Calculate the elapsed execution time.
10. Return the output CSV file path and elapsed execution time.

> **Note:** Lists and tuples are only suggestions. You may choose
> any suitable data structure. Consider memory efficiency when
> processing large files.

## 4. Sequential Processing

Create a Python program named `sequential_parser.py`.

- Import the reusable `parse_log()` function.
- Process the entire 3.3 GB `access.log` file using a single
  process and a single thread.
- Generate the corresponding CSV file.
- Calculate and display the total execution time.
- Verify the generated CSV file.

## 5. Multithreaded Processing

Create a Python program named `threaded_parser.py` using
`concurrent.futures.ThreadPoolExecutor`.

### Requirements

- Identify the number of available logical CPU cores.
- Create a thread pool with an equivalent number of worker threads.
- For example, if the system has eight logical CPU cores,
  configure the thread pool with eight worker threads.
- Identify all the generated access log chunks.
- Submit each chunk as an individual task to the thread pool.
- Each worker must invoke the same reusable `parse_log()` function.
- Generate a separate CSV file for each chunk.
- Wait for all tasks to complete.
- Calculate and display the total execution time.

## 6. Multiprocessing

Create a Python program named `multiprocess_parser.py` using
`multiprocessing.Pool`.

### Requirements

- Identify the number of available logical CPU cores.
- Create a process pool with an equivalent number of worker processes.
- For example, if the system has eight logical CPU cores,
  configure the process pool with eight worker processes.
- Distribute the log chunks across the worker processes.
- Each worker must invoke the same reusable `parse_log()` function.
- Generate a separate CSV file for each chunk.
- Wait for all processes to complete.
- Calculate and display the total execution time.

## 7. Suggested Project Structure

```text
web-log-processing/
├── data/
│   ├── access.log
│   └── chunks/
│       ├── 00.access.log
│       ├── 01.access.log
│       └── ...
├── output/
│   ├── sequential/
│   ├── threaded/
│   └── multiprocessing/
├── file_chunker.py
├── log_parser.py
├── sequential_parser.py
├── threaded_parser.py
├── multiprocess_parser.py
└── README.md
```

## 8. Performance Comparison

Record the experimental results in the following table.

| Metric | Sequential | Multithreading | Multiprocessing |
|---|---|---|---|
| Number of workers | 1 | N | N |
| Input size | 3.3 GB | 3.3 GB | 3.3 GB |
| Total records processed | | | |
| Execution time (seconds) | | | |
| Throughput (MB/s) | | | |
| Speedup | 1x | | |
| Peak memory usage (optional) | | | |

### Throughput

```text
Throughput = Input Size in MB / Execution Time in Seconds
```

### Speedup

```text
Speedup = Sequential Execution Time / Parallel Execution Time
```

## 9. Observations and Analysis

Answer the following questions based on your experimental results.

1. Which processing approach is the fastest?
2. Does multithreading improve performance compared to
   sequential processing?
3. Does multiprocessing improve performance compared to
   multithreading?
4. How does Python's Global Interpreter Lock (GIL) influence
   multithreading performance?
5. Is log parsing primarily CPU-bound, I/O-bound, or a combination
   of both?
6. Does increasing the number of workers always improve performance?
7. How does disk throughput influence execution time?
8. How does memory consumption differ across the three approaches?
9. What happens when the number of workers exceeds the number
   of available CPU cores?
10. Why might multiprocessing introduce additional overhead?

## 10. Guidelines

- Reuse the same `parse_log()` function across all three implementations.
- Do not duplicate the log parsing logic.
- Exclude file chunking time from the performance benchmark.
- Include both file reading and CSV writing time.
- Measure the total elapsed execution time, not the sum of
  individual worker execution times.
- Ensure that all three approaches produce equivalent records.
- For a fairer comparison, also process the chunk files sequentially.
- Execute each experiment at least three times and calculate
  the average execution time.
- Document your observations and conclusions in `README.md`.

## Expected Learning Outcomes

- Large file handling
- File chunking
- Regular expressions
- CSV processing
- Reusable Python modules
- Memory-efficient programming
- Thread pools
- Process pools
- Concurrent and parallel processing
- Python Global Interpreter Lock (GIL)
- CPU-bound and I/O-bound workloads
- Performance benchmarking
- Throughput and speedup calculations
