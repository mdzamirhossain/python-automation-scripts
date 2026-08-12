# Python Automation Scripts

Eight standalone Python tools covering the patterns behind rule-based
process automation: **scheduled execution**, **event-driven triggers**,
**file handling**, and **applied machine learning**.

Every script runs from the command line and handles its own errors. None
require configuration beyond installing dependencies.

```bash
pip install -r requirements.txt
```

---

## Process & File Automation

The three core automation triggers — scheduled, event-driven, and manual —
are the same primitives that underpin RPA and iPaaS platforms.

### `project4_scheduled_data_collector.py` — scheduled execution

Fetches cryptocurrency market data from the CoinGecko API at a fixed
interval and appends it to a CSV for later analysis.

```bash
python3 project4_scheduled_data_collector.py                    # hourly
python3 project4_scheduled_data_collector.py --interval 15      # every 15 min
python3 project4_scheduled_data_collector.py --once --coins 25  # single run
```

Retries failed requests with linear backoff, enforces a request timeout so
a hung connection cannot stall the scheduler, and writes the CSV header
only on first run. A network failure logs a warning and skips that cycle
rather than killing the process.

### `project8_watchdog_to_monitor_events.py` — event-driven trigger

Watches a folder and files each new arrival into a subfolder by type.

```bash
python3 project8_watchdog_to_monitor_events.py            # watches ~/Downloads
python3 project8_watchdog_to_monitor_events.py ~/Desktop
```

Three problems this handles that a naive implementation does not:

- **Partial downloads.** Browsers create a placeholder the instant a
  download begins (`.crdownload` in Chrome, `.download` in Safari). Acting
  on that event moves an incomplete file and corrupts it, so those
  extensions are ignored and the completed file is caught on the rename
  event instead.
- **Files still being written.** Even a normal file may not be finished
  when the event fires, so its size is polled until it stops changing.
- **Name collisions.** Moving onto an existing filename destroys the
  original, so collisions are renamed `file_1.pdf`, `file_2.pdf` and so on.

### `project5_file_organiser.py` — batch processing

Sorts an entire folder into subfolders by file type in one pass.

```bash
python3 project5_file_organiser.py ~/Downloads --dry-run  # preview only
python3 project5_file_organiser.py ~/Downloads
```

`--dry-run` prints what would move without touching anything. Skips hidden
files, incomplete downloads, and the script itself; reports a summary of
moved, skipped, and failed files.

---

## Machine Learning

### `project6_salary_predictor.py` — regression with a web interface

A Streamlit app fitting a linear regression of salary on years of
experience, with live prediction and a plotted regression line.

```bash
streamlit run project6_salary_predictor.py
```

Reports R² and mean absolute error rather than presenting a prediction
without any indication of fit quality, and warns when an input falls
outside the training range, since a linear model extrapolates without
signalling that it is doing so. Ships with `experience_salary.csv`
(60 synthetic observations) so it runs immediately; replace that file to
use your own data.

---

## Utilities

### `project1_password_generator_checker.py`

Checks a password against five criteria, reports every rule it fails, and
generates a compliant alternative.

Uses `secrets` rather than `random`. `random` is a Mersenne Twister — its
output is predictable from prior values, and the standard library
documents it as unsuitable for security. Generated passwords are also
verified against the same rules the checker applies, so the suggestion
always passes its own test.

### `project3_offline_password_vault.py`

A local credential store with add, view, update and reveal operations.
Passwords are masked in the listing by default.

**This is not a secure password manager.** It uses base64, which is
encoding, not encryption — anyone can decode the file trivially. It is
included as an exercise in file handling and CLI design, and the
limitation is stated in the script itself. For real use, see the
`cryptography` library's Fernet, or KeePassXC.

### `project7_daily_learning_journal_logger.py`

Appends timestamped entries with an optional productivity rating to a
running plain-text log.

```bash
python3 project7_daily_learning_journal_logger.py           # add an entry
python3 project7_daily_learning_journal_logger.py --view 5  # last 5 entries
```

### `project2_countdown_timer.py`

A countdown timer that updates a single terminal line rather than
printing one line per second.

```bash
python3 project2_countdown_timer.py 90
```

---

## Notes

Runtime output — `vault.txt`, `learning_journal.txt`, `crypto_prices.csv` —
is excluded via `.gitignore` and generated locally on first use.

Tested on Python 3.11.

---

## Related work

- **[KPI Anomaly Detection Dashboard](https://github.com/mdzamirhossain/kpi-anomaly-dashboard)** — Flask application applying OPTICS clustering, rolling-median control limits and Isolation Forest to manufacturing KPI data
- **[Business Process Automation Portfolio](https://github.com/mdzamirhossain/business-process-automation)** — BPMN 2.0 process models and their Make.com implementations

## Context

Built during an M.Sc. in AI-Driven Supply Chain Management at Hof
University of Applied Sciences.
