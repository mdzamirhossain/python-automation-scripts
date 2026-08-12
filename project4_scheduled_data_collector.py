"""
Scheduled data collector — fetches cryptocurrency prices on a timer and
appends them to a CSV.

A small demonstration of the scheduled-task pattern: a job runs at a fixed
interval, calls an external API, and persists the result for later
analysis. The same structure applies to any recurring extract job.

    python3 project4_scheduled_data_collector.py
    python3 project4_scheduled_data_collector.py --interval 15 --once

Requires: pip install requests schedule

Data source: CoinGecko public API (no key required).
"""

import argparse
import csv
import logging
import os
import sys
import time
from datetime import datetime

import requests
import schedule

API_URL = "https://api.coingecko.com/api/v3/coins/markets"
CSV_FILE = "crypto_prices.csv"
CSV_HEADERS = ["timestamp", "coin", "symbol", "price_usd", "market_cap_usd",
               "change_24h_pct"]

REQUEST_TIMEOUT_SECONDS = 15
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 5

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def fetch_crypto_data(coin_count):
    """Fetch the top coins by market cap. Returns a list, or None on failure.

    Retries on transient network errors with a linear backoff. Note that
    the API expects the string "false", not Python's False, which would be
    serialised as "False" and rejected.
    """
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": coin_count,
        "page": 1,
        "sparkline": "false",
    }

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(
                API_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            logger.warning("Attempt %d/%d: request timed out",
                           attempt, MAX_RETRIES)
        except requests.exceptions.HTTPError as error:
            # A Response carrying an error status is falsy, so this must be
            # an explicit None check rather than a truthiness test.
            status = (error.response.status_code
                      if error.response is not None else "unknown")
            logger.warning("Attempt %d/%d: HTTP %s", attempt, MAX_RETRIES, status)
        except requests.exceptions.RequestException as error:
            logger.warning("Attempt %d/%d: %s", attempt, MAX_RETRIES, error)
        except ValueError:
            logger.warning("Attempt %d/%d: response was not valid JSON",
                           attempt, MAX_RETRIES)

        if attempt < MAX_RETRIES:
            time.sleep(RETRY_BACKOFF_SECONDS * attempt)

    logger.error("All %d attempts failed. Skipping this run.", MAX_RETRIES)
    return None


def save_to_csv(data, csv_file=CSV_FILE):
    """Append each coin as a row. Writes the header only on first run.

    Returns the number of rows written.
    """
    file_exists = os.path.isfile(csv_file) and os.path.getsize(csv_file) > 0
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows_written = 0

    try:
        with open(csv_file, "a", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            if not file_exists:
                writer.writerow(CSV_HEADERS)

            for coin in data:
                writer.writerow([
                    timestamp,
                    coin.get("id", ""),
                    coin.get("symbol", "").upper(),
                    coin.get("current_price", ""),
                    coin.get("market_cap", ""),
                    coin.get("price_change_percentage_24h", ""),
                ])
                rows_written += 1
    except OSError as error:
        logger.error("Could not write to %s: %s", csv_file, error)
        return 0

    return rows_written


def job(coin_count):
    """One collection cycle: fetch, then persist."""
    logger.info("Fetching top %d coins...", coin_count)

    data = fetch_crypto_data(coin_count)
    if data is None:
        return

    rows = save_to_csv(data)
    if rows:
        logger.info("Wrote %d row(s) to %s", rows, CSV_FILE)


def main():
    parser = argparse.ArgumentParser(
        description="Collect cryptocurrency prices on a schedule.")
    parser.add_argument(
        "--interval", type=int, default=60,
        help="minutes between collections (default: 60)")
    parser.add_argument(
        "--coins", type=int, default=10,
        help="number of coins to track (default: 10)")
    parser.add_argument(
        "--once", action="store_true",
        help="run a single collection and exit")
    arguments = parser.parse_args()

    if arguments.interval < 1:
        logger.error("Interval must be at least 1 minute.")
        sys.exit(1)

    # Run immediately so the first data point is not an interval away.
    job(arguments.coins)

    if arguments.once:
        return

    schedule.every(arguments.interval).minutes.do(job, arguments.coins)
    logger.info("Scheduled every %d minute(s) — press Ctrl+C to stop",
                arguments.interval)

    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping.")


if __name__ == "__main__":
    main()
