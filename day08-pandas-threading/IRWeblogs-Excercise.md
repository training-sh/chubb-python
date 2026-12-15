1. Unzip the Iranian Web logs / 3 GB file
2. Write python code that break the 3 GB access.log into chunks, each appprox, not exceeding 128 MB [Hadoop block size]
3. chunk can be named as 00.access.log, 01.access.log,.. you may have approx 30 to 40 files
4. Write a reusable function log_parser.py,

```python
def parse_log(file_path, output_csv_path):
start timeit
use Pathlib, open the file
read each line,
use regex, and parse the data , ip addr, datetime, url, status code, content length, useragent, http version,....., make tuple for each line
add to list...[List/Tuple] are hint only, you may whatever data structure that finds fit]

write the parsed content into a csv file
add timeit at begining and end
end time
elaspsed time
return output_csv_path, elaspsed time
```

5. write one program, there you parse whole 3.3 GB data usign parse_log observe time
6. Write a thread pool, feature program, use chunks 00.acc...log, ..37.access.log,
    Check number of cores, create those many worker-pool. if you have 8 cores, you must create 8 thread pools
    each thread, must call parse_log, process one access log chunk file
    Find total time of execution
7. write another python, use multiprocessing Pool, use chunk files, use same parse_log, calculate timeit, total execution time
8. See whether single process, multi thread or multi pool execute the parsing, write to csv, which is faster
   
