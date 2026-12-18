# JWT Token Creation, Decoding and Expiration

## Learning Objectives

- Generate a JWT token using PyJWT.
- Understand JWT claims.
- Decode a JWT with and without signature verification.
- Validate the issuer, audience and expiration time.
- Handle JWT exceptions.

Run each code block in a separate Jupyter Notebook cell.

## 1. Install PyJWT

```python
%pip install PyJWT
```

## 2. Import Required Libraries

```python
import jwt
from datetime import datetime, timedelta, UTC
import time
```

## 3. Configure JWT Settings

```python
JWT_SECRET = "my-demo-secret-key-for-jwt-testing-123"
ALGORITHM = "HS256"

ISSUER = "insurance-api"
AUDIENCE = "insurance-client"

LIFETIME = 30  # Token validity in seconds
```

Change `LIFETIME` to configure the token expiration time.

## 4. Generate a JWT Token

```python
role = "admin"

now = datetime.now(UTC)

claims = {
    "sub": f"{role}-client",
    "role": role,
    "iss": ISSUER,
    "aud": AUDIENCE,
    "iat": now,
    "exp": now + timedelta(seconds=LIFETIME),
}

token = jwt.encode(
    claims,
    JWT_SECRET,
    algorithm=ALGORITHM
)

print(token)
```

### Understanding JWT Claims

| Claim | Description |
|-------|-------------|
| sub | Subject or identity |
| role | Custom claim representing the user role |
| iss | Token issuer |
| aud | Intended audience |
| iat | Issued-at timestamp |
| exp | Expiration timestamp |

## 5. Decode Without Signature Verification

```python
decoded = jwt.decode(
    token,
    options={"verify_signature": False}
)

print(decoded)
```

Observe that you can read the JWT payload without knowing
the secret key.

JWT payloads are normally encoded, not encrypted.

**Warning:** Never disable signature verification for
authentication or authorization.

## 6. Decode With Signature Verification

```python
decoded = jwt.decode(
    token,
    JWT_SECRET,
    algorithms=[ALGORITHM],
    issuer=ISSUER,
    audience=AUDIENCE
)

print(decoded)
```

The decoder validates:

- Signature
- Expiration time
- Issuer
- Audience

## 7. Display Token Timestamps

```python
print("Issued at :", datetime.fromtimestamp(decoded["iat"], UTC))
print("Expires at:", datetime.fromtimestamp(decoded["exp"], UTC))
print("Current   :", datetime.now(UTC))
```

## 8. Wait Until the Token Expires

```python
print(f"Waiting for {LIFETIME + 1} seconds...")

time.sleep(LIFETIME + 1)

print("Token has expired")
```

## 9. Decode an Expired Token

```python
decoded = jwt.decode(
    token,
    JWT_SECRET,
    algorithms=[ALGORITHM],
    issuer=ISSUER,
    audience=AUDIENCE
)

print(decoded)
```

### Expected Exception

```text
ExpiredSignatureError: Signature has expired
```

## 10. Handle JWT Exceptions

```python
try:
    decoded = jwt.decode(
        token,
        JWT_SECRET,
        algorithms=[ALGORITHM],
        issuer=ISSUER,
        audience=AUDIENCE
    )

    print("Valid token:", decoded)

except jwt.ExpiredSignatureError:
    print("Token has expired")

except jwt.InvalidSignatureError:
    print("Invalid signature")

except jwt.InvalidIssuerError:
    print("Invalid issuer")

except jwt.InvalidAudienceError:
    print("Invalid audience")

except jwt.InvalidTokenError as e:
    print("Invalid token:", e)
```

## DIY Exercises — 10 Minutes

Perform the following experiments and observe the results.

Generate a fresh token before each experiment.

| No. | Experiment | Expected Exception |
|-----|------------|--------------------|
| 1 | Set `LIFETIME = 5` and decode after 5 seconds | `ExpiredSignatureError` |
| 2 | Use a different secret key during decoding | `InvalidSignatureError` |
| 3 | Use a different issuer during decoding | `InvalidIssuerError` |
| 4 | Use a different audience during decoding | `InvalidAudienceError` |
| 5 | Replace the token with `abc123` | `DecodeError` |
| 6 | Decode an expired token without verification | No exception |

## Discussion Questions

1. Can anyone read the contents of a signed JWT?
2. Why is a secret key required for signature verification?
3. What happens if someone modifies the JWT payload?
4. Can an expired token still be decoded without verification?
5. What is the difference between encoding, signing and encryption?
6. Should passwords be stored inside JWT claims?

## Important Security Considerations

- Never store passwords or confidential information in JWT payloads.
- Always verify the signature during authentication.
- Always validate the expiration time.
- Use an appropriate token lifetime.
- Explicitly specify permitted algorithms during decoding.
- Never hardcode production secret keys.
- Use environment variables or a secret manager to store secrets.
