# Hands-on Exercise: Home Insurance Claims Management

## Objective

Extend the existing Home Insurance application by introducing a Claims Management
feature and integrating it with the existing Home, Homeowner, and Policy classes.

## Instructions

- Do not use AI tools such as ChatGPT, GitHub Copilot, or Cursor AI.
- Write the code manually.
- Reuse existing classes, database connections, and project structure.
- Refer to official documentation if required.

## Task 1: Create a Claim Class

Create a new class called `Claim` with the following attributes.

| Attribute | Data Type |
|---|---|
| claim_id | int |
| policy_id | int |
| claim_date | date |
| claim_type | str |
| claim_amount | float |
| description | str |
| status | str |

Supported claim types:

- Fire
- Flood
- Theft
- Property Damage

Supported claim statuses:

- Pending
- Approved
- Rejected

## Task 2: Implement Business Rules

Implement the following validations:

1. The policy must exist.
2. The policy must be active.
3. The claim date must fall within the policy coverage period.
4. The claim amount must be greater than zero.
5. The claim amount must not exceed the policy coverage limit.
6. Every newly submitted claim must have the status `Pending`.
7. Only pending claims can be approved or rejected.
8. An approved or rejected claim cannot be modified again.

## Task 3: Database Integration

1. Create a table called `claims`.
2. Define appropriate column names, data types, and constraints.
3. Define `claim_id` as the primary key.
4. Define `policy_id` as a foreign key referencing the policies table.
5. Insert at least five sample claim records using SQL.
6. Implement Python functions to insert, retrieve, and update claim records.
7. Verify that records submitted through the REST API are persisted in the database.

## Task 4: Implement REST APIs

Extend the existing Flask and FastAPI applications with the following endpoints.

| HTTP Method | Endpoint | Description |
|---|---|---|
| POST | /claims | Submit a new claim |
| GET | /claims | Retrieve all claims |
| GET | /claims/{claim_id} | Retrieve a specific claim |
| GET | /policies/{policy_id}/claims | Retrieve claims associated with a policy |
| PATCH | /claims/{claim_id}/status | Approve or reject a claim |

Return appropriate HTTP status codes and meaningful error messages.

## Task 5: Test Using cURL

Test all the implemented REST API endpoints using cURL from the terminal.

Test both successful and unsuccessful scenarios.

Example:

```bash
curl -X GET http://localhost:8000/claims
```

After submitting a new claim, verify the corresponding record directly
in the database using SQL.

## Task 6: Test Using Swagger UI

1. Open the FastAPI Swagger UI.
2. Verify that all newly implemented endpoints are available.
3. Submit a new claim.
4. Retrieve the submitted claim.
5. Update the claim status.
6. Verify the response body and HTTP status codes.
7. Verify the changes directly in the database.

## Task 7: Test Using Postman

1. Create a Postman collection named `Home Insurance Claims`.
2. Create requests for all five REST API endpoints.
3. Create an environment variable called `base_url`.
4. Test valid and invalid requests.
5. Verify response bodies and HTTP status codes.
6. Export the Postman collection as a JSON file.

## Task 8: Unit Testing Using Pytest

Write test cases for the following scenarios:

- Submit a valid claim.
- Submit a claim against a nonexistent policy.
- Submit a claim against an expired policy.
- Submit a claim with a negative amount.
- Submit a claim exceeding the policy coverage limit.
- Retrieve a nonexistent claim.
- Approve a pending claim.
- Attempt to approve an already rejected claim.

Ensure all test cases pass.

## Deliverables

- Claim class and business logic.
- Database schema and sample SQL records.
- Flask API implementation.
- FastAPI implementation.
- cURL commands used for testing.
- Exported Postman collection.
- Pytest test cases.
- Updated README.md with setup and execution instructions.

Commit and push all changes to your GitHub repository.
