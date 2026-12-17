# Day 10 · Build a customer API

for sawager

http://127.0.0.1:5000/openapi/swagger



On Linux, use Python 3.12, Docker Engine with the Compose plugin, and VS Code. Open `Day10-Flask` as your workspace and start in its Bash terminal.

## Standalone routing lessons (02 and 03)

These lessons use two hardcoded customers. You can start here without Docker, MySQL or the Flask microservice.

```bash
python3 -m pip install flask fastapi uvicorn ipykernel
```

Run the Python cells in order in Jupyter. The final cell launches a local server. Leave the kernel running while you test. Alternatively, paste the Python cells in order into the indicated file and run it from Bash. Use one launch method per lesson.

| Notebook | Run a copied script | Browser |
|---|---|---|
| 02 | `python3 flask_demo.py` | [Customers](http://127.0.0.1:5001/customers) and [registration page](http://127.0.0.1:5001/demo) |
| 03 | `python3 fastapi_demo.py` | [Customers](http://127.0.0.1:8000/customers) and [Swagger UI](http://127.0.0.1:8000/docs) |

Once the server starts, try the curl examples beside each cell in a second terminal. Postman can import each curl command directly. Stop the server with Ctrl+C in Bash or restart the Jupyter kernel. Each restart resets the data.

## Prepare the full lab (including MySQL for 01 and 04)

```bash
docker compose up -d mysql
python3 -m pip install -r flask-service/requirements.txt
docker compose exec mysql mysql -u team -p customer_lab -e "SELECT DATABASE();"
```

If MySQL is still initializing, wait a few seconds and repeat the last command.

MySQL 8.4 listens on 127.0.0.1 port 3310. Both team and root use the classroom password `team1234`. The API uses team. The Docker volume keeps records between restarts. Run `docker compose stop mysql` here after class.

Run each notebook from the first cell down.

| Order | Lab | Goal |
|---|---|---|
| 1 | [SQLAlchemy](01_SQLAlchemy_MySQL.ipynb) | Create customers and practice ORM operations without Flask |
| 2 | [Flask](02_Flask_Routing.ipynb) | Trace the architecture and test routes locally |
| 3 | [FastAPI](03_FastAPI_Pydantic.ipynb) | Explore dependency injection, parameters and validation |
| 4 | [Customer API](04_Customer_API_Lab.ipynb) | Start Flask below first, then exercise MySQL over HTTP |
| 5 | [Home insurance exercise](05_Home_Insurance_Exercise.ipynb) | Build a Python package with three related models, Flask, FastAPI and pytest |

The first notebook and service each define their own Customer class for the same table. Either can create it first. If you change the layout later, update both definitions. create_all does not alter existing tables.

## Explore flask-service

```text
flask-service/
  app.py                              Flask routes and dependency injection
  config/
    __init__.py
    database.py                       Load DATABASE_URL from .env
  models/
    __init__.py
    base.py                           Shared SQLAlchemy base
    customer.py                       Customer table mapping
  repositories/
    __init__.py
    customer_repository.py            Queries and commits
  services/
    __init__.py
    customer_service.py               Registration and public responses
  schemas.py                          Pydantic request and response models
  test_app.py                         Pytest cases
  pyproject.toml                      Ruff rules
  requirements.txt                    Python dependencies
  .env                                Local database settings
```

Each package exports its public names through `__init__.py`. For example, `from services import CustomerService` loads the class from `services/customer_service.py`. The models package imports each mapped class before Flask creates tables.

## Lint Python in VS Code

1. Open **Day10-Flask** as the VS Code folder to load the included workspace settings.
2. Open Extensions with Ctrl+Shift+X. Install **Python** (Microsoft), **Jupyter** (Microsoft) and **Ruff** (Astral, `charliermarsh.ruff`). These are listed under workspace recommendations.
3. The requirements file includes Ruff. If you installed the dependencies before Ruff was added, rerun the pip command above from `Day10-Flask`.
4. Open a Python file. Ruff reports diagnostics in **Problems** (Ctrl+Shift+M). Saving formats Python code and an explicit save also sorts imports.

From a terminal inside `flask-service`, run

```bash
python3 -m ruff check .
python3 -m ruff format --check .
```

The first command flags issues such as unused imports, undefined names and common bugs. The second checks formatting. To apply automatic fixes and formatting, run `python3 -m ruff check --fix .` followed by `python3 -m ruff format .`. Review the diff and rerun pytest.

## Run Flask

From `Day10-Flask`, run

```bash
cd flask-service
python3 -m flask --app app run
```

config/database.py reads .env. If missing after cloning, create it in flask-service with the following line. This is also the classroom default. An existing shell variable takes priority.

```dotenv
DATABASE_URL=mysql+pymysql://team:team1234@127.0.0.1:3310/customer_lab
```

Open [Swagger UI](http://127.0.0.1:5000/openapi/swagger). In POST /customers choose **Try it out**, paste this example and click **Execute**. Copy the returned ID. In Postman use **Import** with the [OpenAPI JSON](http://127.0.0.1:5000/openapi/openapi.json) URL or download and import that file. Set the collection base URL to `http://127.0.0.1:5000`. Use **Body → raw → JSON** for POST and PUT.

```json
{
    "name": "Demo Student",
    "age": 18,
    "pan": {"number": "TESTP1234Z"},
    "aadhaar": {"number": "234567890123"}
}
```

| Method and path | Expected result |
|---|---|
| POST /customers | 201 with id, name and age |
| GET /customers?min_age=18 | 200 with matching rows |
| GET /customers/{customer_id} | 200 with one row |
| PUT /customers/{customer_id} | 200 after replacing the full body with age changed to 25 |
| DELETE /customers/{customer_id} | 204 with no body |

Replace the placeholder with your ID. Repeat POST before deleting for 409, try age 17 for 422 and read after deletion for 404.

**Use invented data only.** The classroom app has no login and stores both identifiers in plain text. The patterns check formatting only. They cannot verify an identity or Aadhaar checksum. Keep the service local.

## Run pytest and coverage

Stop Flask with Ctrl+C or use a second terminal in `flask-service`.

```bash
python3 -m pytest -q
python3 -m pytest --cov=. --cov-report=term-missing --cov-report=html
```

Open htmlcov/index.html to see which statements ran. Each test uses fresh in-memory SQLite. Notebook 04 checks the live MySQL path separately.

## Copilot exercise · Insurance products

Attach [.github/copilot-instructions.md](.github/copilot-instructions.md) and the service files to Copilot Chat. Send one prompt at a time. Read each diff and explain it to a partner before accepting it.

1. “Trace POST /customers from app.py to MySQL. Identify the files needed for insurance products. Explain each change without editing yet.”
2. “Create models/insurance_product.py and import InsuranceProduct in models/__init__.py so create_all sees it. Define InsuranceProduct on the existing Base with table insurance_products, integer id, unique code up to 16 characters, name up to 80 characters, annual_premium as Numeric(10,2) and term_years as integer. Show how app startup creates the new table.”
3. “In schemas.py add product input and output models. Require nonblank code and name, positive Decimal premium with at most two decimal places and term 1 to 40 years. Include id only in output.”
4. “Add product repository and service classes in repositories/product_repository.py and services/product_service.py and export them in each package __init__.py. Inject them using the existing request session. Add POST and GET /products routes in app.py with Swagger schemas. Handle duplicate codes with a product-specific 409. Keep all customer behavior.”
5. “Add pytest cases for successful creation, listing, duplicate code, zero premium and invalid term. Run the whole suite and explain any failures.”

Restart Flask. Create a sample product in Swagger and verify the table from Day10-Flask with `docker compose exec mysql mysql -u team -p customer_lab -e "SHOW TABLES;"`. Check both tables remain and the customer tests still pass.
