# MovieLens pipeline exercise with pandas, MySQL and MongoDB

Build a pipeline that identifies popular movies using pandas, MySQL and MongoDB. Complete each task in a separate Python script. Each stage must run independently using the files or database records produced by earlier stages.

## Input files

- `/dataset/movielens/movies.csv`
- `/dataset/movielens/ratings.csv`

## Before you begin

Write four standalone Python programs and a fifth program to run them using subprocess. Test each stage independently.

- Check that MySQL and MongoDB are running and that you can connect to each one. Use a dedicated practice database. Keep passwords out of submitted files.
- Useful packages include `pandas`, `SQLAlchemy`, `PyMySQL` and `pymongo`. Python includes `subprocess` and `json`.
- Inspect the first few rows of each CSV. What does one row represent in each file? Which column connects the two files?
- Keep a small log of input rows, output rows and distinct movie IDs for each stage. Predict when these numbers should change.

## Files to create

Keep all five Python files in the same project folder. Run the full pipeline with `run_pipeline.py`.

| Task | Python program | What the file does |
|---|---|---|
| 1 | `01_load_movies.py` | Read `movies.csv`, create the MySQL database and save the original movie details in `movies`. |
| 2 | `02_aggregate_ratings.py` | Read `ratings.csv` and save statistics for every rated movie in MySQL `ratings_aggregated`. |
| 3 | `03_publish_popular.py` | Read both MySQL tables, join them, apply the popularity criteria and write qualifying movies to MongoDB. |
| 4 | `04_export_json.py` | Read MongoDB's `popular_movies` collection and write the requested JSON file. |
| 5 | `run_pipeline.py` | Run files 01 through 04 using `subprocess`. Report failures and stop at the failed stage. |

**Planning hint** — At the top of each file, write a short comment describing its input, its output and one check you will perform. For example, how will you know that file 02 kept movies with fewer than 100 reviewers?

## Database settings from environment variables

Set these variables in the environment that launches Python. Each stage must read its own connection settings from the environment. Keep credentials out of source files, command-line arguments, logs and submissions.

| Setting | MySQL (stages 1, 2, 3) | MongoDB (stages 3, 4) |
|---|---|---|
| Host | `MYSQL_HOST` | `MONGODB_HOST` |
| Port | `MYSQL_PORT` | `MONGODB_PORT` |
| Username | `MYSQL_USERNAME` | `MONGODB_USERNAME` |
| Password | `MYSQL_PASSWORD` | `MONGODB_PASSWORD` |
| Database | `MYSQL_DATABASE` | `MONGODB_DATABASE` |
| Authentication database | N/A | `MONGODB_AUTH_SOURCE` |
| Collection | N/A | `MONGODB_COLLECTION` |

Set both database names to `movielens` and the collection to `popular_movies`. For MongoDB, use the authentication database where your account was created. Ask your instructor for the connection values if needed.

**Hint** - Explore `os.environ` and `os.getenv()`. Environment values are strings, so check the port types. If a required value is missing, stop before connecting and report only the variable name. Let child processes inherit the environment.

## File paths from command-line arguments

Use Python's built-in `argparse` module. All three file paths must come from the command line. The paths in this exercise are examples.

| File | Required options | Help text |
|---|---|---|
| `01_load_movies.py` | `--movies PATH` | Path to the movies CSV file. |
| `02_aggregate_ratings.py` | `--ratings PATH` | Path to the ratings CSV file. |
| `03_publish_popular.py` | None | Read from MySQL and publish to MongoDB using environment settings. |
| `04_export_json.py` | `--output PATH` | Destination path for the JSON file. |
| `run_pipeline.py` | `--movies PATH`, `--ratings PATH`, `--output PATH` | Pass each path to its corresponding stage. |

**Hint** - Explore `ArgumentParser`, `add_argument()` and `parse_args()`. Give each parser a description and each required option a short help message. See [add.py](../D44_DAG/programs/add.py) for a simple example.

Run the scripts individually from your project folder.

```powershell
python 01_load_movies.py --movies "/dataset/movielens/movies.csv"
python 02_aggregate_ratings.py --ratings "/dataset/movielens/ratings.csv"
python 03_publish_popular.py
python 04_export_json.py --output "popular_movies.json"
```

Run the full pipeline with the same paths.

```powershell
python run_pipeline.py --movies "/dataset/movielens/movies.csv" --ratings "/dataset/movielens/ratings.csv" --output "popular_movies.json"
```

**Checkpoint** - Test `python run_pipeline.py --help`. Omit a required path and verify the runner stops before starting any stage. Then change only `--output` and check that the export appears at the new location.

## Task 1 — Load movies into MySQL

Read `movies.csv` with pandas. Create the MySQL database `movielens` and load every row into a table named `movies`. Preserve the original columns and values.

### Hints for loading movies

- Explore `read_csv()`, `head()`, `shape` and `dtypes`. Some titles contain commas. Check how the CSV reader handles quoted fields.
- Look for missing or repeated values in `movieId`. Would it make a good primary key?
- If the database does not exist yet, connect to the MySQL server first. After creating the database, check which database your connection selects.
- Explore pandas `to_sql()` and its `index` option. Decide how to handle a second run without duplicating rows or overwriting unrelated data.

**Checkpoint** — Compare the CSV and MySQL row counts and column names. Pick a title containing punctuation and compare its full text in both places.

## Task 2 — Summarize all ratings

Read `ratings.csv` with pandas. For each movie, calculate the average rating, total number of ratings and number of distinct users who rated it. Save one row per rated movie in the MySQL table `movielens.ratings_aggregated`. Keep every rated movie at this stage.

### Hints for aggregating ratings

- Identify the column that tells you which movie was rated, the one that identifies the reviewer and the one that contains the score.
- Explore `groupby()` and `agg()`. Compare `mean()`, `size()`, `count()` and `nunique()`. Which count includes missing values? Which ignores repeated IDs?
- Give each statistic a descriptive column name. Check whether `movieId` is a regular column or the DataFrame index before saving.
- Keep the full precision of the average for the next task. Round only for display.

**Try this on paper** — One movie has three ratings. User 7 gives it 4.0 and later 5.0. User 9 gives it 3.0. Calculate the three statistics by hand, then test your aggregation with those rows in a separate practice DataFrame.

**Checkpoint** — Compare the number of summary rows with the number of distinct movie IDs in the ratings file. Add up the rating counts and compare the sum with the input row count. Investigate any difference.

## Task 3 — Identify and publish popular movies

Read both tables back from MySQL into pandas. Join them on `movieId`. After the join, select movies that meet both conditions.

- At least 100 distinct users rated the movie.
- The average rating is at least 4.0.

Write the qualifying movie details and rating statistics to the `popular_movies` collection in the MongoDB database `movielens`.

### Hints for joining and publishing

- Start with a fresh Python process. Explore `read_sql_table()` or `read_sql_query()` to retrieve the saved tables.
- Check the data type and uniqueness of `movieId` on both sides. Explore `merge()`, especially `on`, `how` and `validate`. What should happen to a movie with no ratings?
- Build and inspect each condition separately. For pandas Boolean masks, look up `&` and how parentheses affect the comparison order.
- A MongoDB document represents one movie. Explore `to_dict()` with the records orientation, then look at PyMongo's `insert_many()`. Decide what to do if no movies qualify or if the collection already contains a previous run.

**Boundary test** — Predict which of these fictional movies qualify before testing your filter. Use a separate practice DataFrame.

| Movie | Total ratings | Distinct users | Average score | Your prediction |
|---|---:|---:|---:|---|
| A | 100 | 100 | 4.0 | |
| B | 120 | 99 | 4.5 | |
| C | 125 | 125 | 3.999 | |
| D | 101 | 101 | 4.1 | |

**Checkpoint** — Compare the filtered DataFrame with the MongoDB collection using both the document count and the set of movie IDs. Can matching counts alone hide an error?

## Task 4 — Export from MongoDB

Read the `popular_movies` collection from MongoDB and export its documents to the path supplied through `--output`. Verify that the file contains valid JSON and matches the collection.

### Hints for exporting JSON

- Use a fresh connection and explore `find()`. It returns a cursor, which lets you read the matching documents.
- Inspect one document. MongoDB usually adds an `_id` field of type `ObjectId`. If the JSON writer cannot serialize it, investigate excluding that field using a projection or converting it to text.
- Explore `json.dump()` for writing one JSON array and `json.load()` for reading it back. Use UTF-8 so movie titles retain accented characters.

**Checkpoint** — Reopen the exported file. Compare its movie IDs and a few titles and scores with the stored documents. What should the file contain if no movies qualify?

## Task 5 — Chain the stages

Write `run_pipeline.py` using the Python `subprocess` module. Run tasks 1 through 4 in order. Stop if any stage fails and identify the failed stage.

### Hints for orchestration

- Explore `subprocess.run()`, `sys.executable` and the `check` argument. Why might the runner and a child script use different Python environments?
- Resolve file paths consistently. Log each stage's name when it starts and finishes. Pass the CSV paths to stages 1 and 2 and the JSON path to stage 4. Stage 3 reads its settings from the environment.

**Checkpoint** — Run the pipeline twice with unchanged inputs and compare counts. Then test a missing input by pointing a practice run at a nonexistent CSV path. Which stage reports the problem? How can you tell that later stages did not run?

## What to submit

Submit all five `.py` files, the exported JSON file and brief instructions for running the pipeline. Include your own record counts at each stage and explain how you verified that the popularity thresholds are inclusive and that repeated ratings from one user do not inflate the user count.
