# TOTP Authenticator

[![Tests](https://github.com/Ykpern/totp-authenticator/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/totp-authenticator/actions/workflows/tests.yml)

Time-based one-time passwords illustrate that a short-lived code needs both a time policy and a replay policy. This repository studies those two mechanisms with local test inputs.

## How it works

The OTP engine derives time-step-based codes and checks a permitted time window. The scenario reports known synthetic verification cases. The clock-policy module models accepted time-step counters per demonstration account to distinguish expired, invalid and previously consumed steps; it is separate from a production authentication store.

### Replay-policy decisions

The chart follows the synthetic replay-policy guard, not a deployment authentication flow. The core TOTP check is a separate verification experiment.

```mermaid
flowchart TD
    START["Initialize replay guard"] --> A
    A["Synthetic issued/check timestamps"] --> B["Map timestamps to time-step counters"]
    B --> C{"Validation flag accepted?"}
    C -->|No| D["Invalid"]
    C -->|Yes| E{"Outside permitted clock window?"}
    E -->|Yes| F["Expired"]
    E -->|No| G{"Issued step already consumed?"}
    G -->|Yes| H["Replay"]
    G -->|No| I["Mark time step consumed"]
    I --> J["Accepted"]
    D --> K["Store status and clock difference"]
    F --> K
    H --> K
    J --> K
    K --> L{"More synthetic cases?"}
    L -->|Yes| A
    L -->|No| M["Replay-policy totals"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/totp-authenticator.git
cd totp-authenticator
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`cases` carries issued/check times and a demonstration invalid flag. No live authentication accounts are needed.

| Field | Shape in the fixture |
| --- | --- |
| `cases` | array (4 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "cases": [
    {
      "issued": 60,
      "checked": 60
    },
    {
      "issued": 60,
      "checked": 90
    },
    {
      "issued": 60,
      "checked": 180
    },
    {
      "issued": 60,
      "checked": 60,
      "invalid": true
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `accepted` | Core code verification accept count | `2` |
| `engineering_analysis.accepted` | Accepted synthetic time steps with replay protection | `1` |
| `engineering_analysis.checks` | Clock deltas and lifecycle outcomes | 4 items; first: `{"status": "accepted", "clock_delta_seconds": 0}` |

The `engineering_analysis` section comes from `clock_policy.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change synthetic check times and repeat an accepted step to observe the two models' different policies.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`otp_engine.py`](otp_engine.py) | Generate and verify time codes. |
| [`otp_validation.py`](otp_validation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`clock_policy.py`](clock_policy.py) | Model replay and clock policy. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `clock_policy.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_clock_policy.py`](test_clock_policy.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['accepted'], 1)
self.assertEqual(report['checks'][1]['status'], 'replay')
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_otp_engine.py
python test_otp_validation.py
python test_server.py
python test_clock_policy.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No enrollment, secure secret provisioning or durable replay protection is provided. Do not place real OTP secrets in source control.
