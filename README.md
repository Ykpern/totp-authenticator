# TOTP Authenticator

Time-based one-time passwords illustrate that a short-lived code needs both a time policy and a replay policy. This repository studies those two mechanisms with local test inputs.

[![Tests](https://github.com/Ykpern/totp-authenticator/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/totp-authenticator/actions/workflows/tests.yml)

## A second verification is not necessarily a new login

The base verifier accepts two of four synthetic timing cases. The clock-policy model accepts only the first and marks the next use of the same step as replay; an older code is expired.

| Evidence in report | Observed value |
| --- | --- |
| Core code verification accept count (`accepted`) | `2` |
| Accepted synthetic time steps with replay protection (`engineering_analysis.accepted`) | `1` |
| Clock deltas and lifecycle outcomes (`engineering_analysis.checks`) | 4 items; first: `{"status": "accepted", "clock_delta_seconds": 0}` |

`cases` carries issued/check times and a demonstration invalid flag. No live authentication accounts are needed.

Input from [`examples/scenario.json`](examples/scenario.json):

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

## Why time tolerance and replay are separate

The OTP engine derives time-step-based codes and checks a permitted time window. The scenario reports known synthetic verification cases. The clock-policy module models accepted time-step counters per demonstration account to distinguish expired, invalid and previously consumed steps; it is separate from a production authentication store.

Permitted clock skew makes a code valid across candidate counters, but replay protection needs consumed-counter state. The demonstration records that distinction without implementing a real account store.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`otp_engine.py`](otp_engine.py) | Generate and verify time codes | `totp`, `verify` |
| [`otp_validation.py`](otp_validation.py) | Verification outcomes (scenario orchestration) | `base_run`, `run` |
| [`clock_policy.py`](clock_policy.py) | Model replay and clock policy | `ReplayGuard`, `analyze` |

## Boundaries of the checks

No enrollment, secure secret provisioning or durable replay protection is provided. Do not place real OTP secrets in source control.

## Reproduce this review

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/totp-authenticator.git
cd totp-authenticator
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Verification and regression cases

[`test_clock_policy.py`](test_clock_policy.py) checks the sample invariants, including:

```python
self.assertEqual(report['accepted'], 1)
self.assertEqual(report['checks'][1]['status'], 'replay')
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_otp_engine.py
python test_otp_validation.py
python test_server.py
python test_clock_policy.py
python test_client.py
python test_batch_runner.py
```

## Change a validation case

Change synthetic check times and repeat an accepted step to observe the two models' different policies.

<details>
<summary>Inspect a scenario locally — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
