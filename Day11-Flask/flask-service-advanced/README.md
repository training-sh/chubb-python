# Advanced Flask customer service

## Start the service

Open this folder in Bash. Use Python 3.12. The setup script generates two client keys and a separate signing secret in .env. It preserves an existing file. Keep this file private and use synthetic data throughout the exercise.

```bash
python3 -m pip install -r requirements.txt
python3 setup_lab.py
python3 -m flask --app app:create_app run --host 127.0.0.1 --port 5001
```

The default SQLite database is customers.db in the working directory. For MySQL, set DATABASE_URL to a SQLAlchemy mysql+pymysql URL pointing to a dedicated lab database before starting Flask. Existing environment variables take precedence over .env.

Open [Swagger UI](http://127.0.0.1:5001/openapi/swagger) or the [OpenAPI document](http://127.0.0.1:5001/openapi/openapi.json). Documentation is public. Customer records require a bearer token.

## Authentication and authorization

Authentication answers “Which client made this request?” Authorization answers “May that client perform this operation?” The lab has two client identities. The server determines the role from a key, so the caller cannot request a role in a JSON field.

| Operation | Credential | Result |
|---|---|---|
| POST /auth/token | X-API-Key | Signed JWT |
| GET /auth/me | Reader or admin JWT | Client identity and role |
| GET /customers and GET /customers/{id} | Reader or admin JWT | Public customer data |
| POST /customers | Admin JWT | 201 on creation |
| PUT /customers/{id} | Admin JWT | Full replacement |
| DELETE /customers/{id} | Admin JWT | 204 on deletion |

In a second Bash terminal in this folder, load just the client keys. Keep JWT_SECRET on the server. Run the remaining examples in this same terminal.

```bash
BASE=http://127.0.0.1:5001
ADMIN_KEY=$(python3 -c 'from dotenv import dotenv_values; print(dotenv_values(".env")["ADMIN_API_KEY"])')
READER_KEY=$(python3 -c 'from dotenv import dotenv_values; print(dotenv_values(".env")["READER_API_KEY"])')

get_token() {
    curl -fsS -X POST "$BASE/auth/token" -H "X-API-Key: $1" |
        python3 -c 'import sys,json; print(json.load(sys.stdin)["access_token"])'
}
ADMIN=$(get_token "$ADMIN_KEY")
READER=$(get_token "$READER_KEY")
curl -i "$BASE/customers"
curl -i "$BASE/auth/me" -H "Authorization: Bearer $READER"
curl -i -X DELETE "$BASE/customers/999" -H "Authorization: Bearer $READER"
```

Expect 401 for missing credentials, 200 for the reader identity and 403 for an authenticated reader attempting deletion. The permission check runs before the customer lookup.

### JWT fundamentals

A signed JWT contains a header, payload and signature separated by dots. The payload is readable. Never include PAN, Aadhaar, API keys or the signing secret in it. The server signs with HS256 and verifies the signature, expected algorithm, issuer (iss), audience (aud), issued-at time (iat) and expiry (exp). The subject (sub) identifies a client. The role controls access. After 900 seconds repeat the get_token commands.

In Swagger UI, use **Authorize → ApiKey** with a client key from .env. Execute POST /auth/token. Copy only the access_token value into **Authorize → Bearer**. Run GET /auth/me before trying the customer operations.

## Register, filter and paginate

Use the admin token for writes. The quoted numbers below are synthetic formatting examples. On a fresh database both requests return 201. Repeating them returns 409 because both document numbers must be unique.

```bash
create_customer() {
    curl -i "$BASE/customers" -H "Authorization: Bearer $ADMIN" \
        -H 'Content-Type: application/json' -d "$1"
}
create_customer '{"name":"Asha","age":24,"pan":{"number":"TESTP1234Z"},"aadhaar":{"number":"234567890123"}}'
create_customer '{"name":"Asha R","age":31,"pan":{"number":"TESTP1235Z"},"aadhaar":{"number":"234567890124"}}'
curl -sS "$BASE/customers?name=asha&min_age=20&max_age=35&page=2&page_size=1" \
    -H "Authorization: Bearer $READER" | python3 -m json.tool
```

Expected result on a fresh database

```json
{"items":[{"id":2,"name":"Asha R","age":31}],"page":2,"page_size":1,"total":2,"pages":2}
```

The repository applies an inclusive age range and a case-insensitive name substring filter. It counts matching rows before applying offset and limit in ascending ID order. Page numbers start at 1. Page size defaults to 10 and allows 1 through 100. A page beyond the results has an empty items array. Existing clients that previously expected a bare array should now read items.

## Validation and exception handling

```bash
curl -i "$BASE/customers?min_age=50&max_age=20" -H "Authorization: Bearer $READER"
curl -i "$BASE/customers/999" -H "Authorization: Bearer $READER"
create_customer '{"name":" ","age":"18"}'
```

Expect 422, 404 and 422 respectively. Registration requires a nonblank name, an integer age from 18 through 120 and nested PAN and Aadhaar objects. The patterns check format only. Responses exclude both document numbers. A duplicate write rolls back the transaction. Unhandled failures return a generic 500. Use the X-Request-ID header to identify a request.

## Follow a request through the code

1. app.py creates the application and calls add_auth_routes, add_customer_routes, add_middleware and add_error_handlers.
2. middleware.py assigns a request ID, checks protected requests and opens a database session. After the response it adds headers. Teardown closes the session even after an error.
3. routes/auth.py and routes/customers.py declare endpoints and OpenAPI security requirements. services/auth.py performs authentication and authorization.
4. schemas/customer.py groups registration, document, path and public models. schemas/customer_query.py groups filters and page responses. schemas/auth.py defines token and identity responses. schemas/common.py holds shared errors.
5. services/customer_service.py prepares public results. repositories/customer_repository.py performs SQL operations. errors.py maps failures to JSON responses.

## Verify your changes

Run these commands from the flask-service-advanced folder. The tests create an in-memory SQLite database and supply their own credentials. No running server or .env file is required. Pytest reads pyproject.toml and discovers tests in tests/test_app.py and tests/test_safeguards.py.

```bash
python3 -m pytest --collect-only -q
python3 -m pytest -q
python3 -m pytest tests/test_app.py::test_authorization -v
python3 -m pytest --cov --cov-report=term-missing
python3 -m ruff check .
python3 -m ruff format --check .
```

The first command lists the tests. The second runs the full suite. The third runs one authorization test. The coverage report lists untested lines in the service. The last two commands check code style without editing files.

Stop Flask with Ctrl+C. This is a local teaching service with shared role keys and no token revocation. It stores synthetic identifiers in plain text. Keep it on localhost and never enter real identity documents.

For further reading see the [PyJWT API reference](https://pyjwt.readthedocs.io/en/stable/api.html) and [OWASP REST security guidance](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html).

