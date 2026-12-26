# TOTP Authenticator

Implement time-based one-time password generation and verification using HMAC.

## Overview

- Base32 secret decoding
- Time-step calculation
- Constant-time verification with tolerance

## Architecture

The counter is derived from epoch seconds. HMAC-SHA1 and dynamic truncation produce a numeric code compatible with the standard TOTP algorithm.

The project is an independent, locally runnable engineering prototype. Its core logic is deliberately separated from the command-line demonstration to make it reusable from other Python code.

## Getting started

Requires Python 3.10+; uses the Python standard library unless otherwise noted. From the repository root:

```sh
python app.py
```

## Project layout

| File | Responsibility |
|---|---|
| `app.py` | Implementation and runnable demonstration |
| `test_app.py` | Deterministic behavior and edge-case checks |
| `README.md` | Documentation and usage |
| `.github/workflows/tests.yml` | Automated validation |

## Tests

```sh
python test_app.py
```

The tests check expected behavior against known inputs and do not require access to external services.

## Engineering considerations

Educational implementation. Enrollment, secure secret storage, throttling and recovery are out of scope.

## Extensions

Potential next steps include larger datasets, stronger validation, observability and integration tests appropriate for a production deployment.
