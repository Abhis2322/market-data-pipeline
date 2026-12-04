"""Batch command line interface."""
import argparse
import logging
from market_data.providers import fetch_yahoo
from market_data.calendars import align_sessions
from market_data.engine import process
from market_data.storage import persist


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tickers", nargs="+")
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True, help="Exclusive end date")
    p.add_argument("--calendar", default="XNYS")
    p.add_argument("--output", default="runs")
    p.add_argument("--threshold", type=float, default=.95)
    p.add_argument("--outlier-window", type=int, default=63)
    p.add_argument("--outlier-threshold", type=float, default=3.5)
    p.add_argument("--max-gap", type=int, default=5)
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    failed = False
    for ticker in a.tickers:
        try:
            feed = fetch_yahoo(ticker, a.start, a.end)
            aligned = align_sessions(feed.bars, a.start, a.end, a.calendar)
            result = process(aligned, dividends=feed.dividends, split_adjusted=True,
                             threshold=a.threshold, outlier_window=a.outlier_window,
                             outlier_threshold=a.outlier_threshold, max_gap=a.max_gap)
            path = persist(a.output, ticker, feed.bars, result,
                           {"provider": feed.provider, "split_adjusted": True,
                            "dividends": feed.dividends, "start": a.start, "end": a.end,
                            "calendar": a.calendar, "threshold": a.threshold,
                            "outlier_window": a.outlier_window, "outlier_threshold": a.outlier_threshold,
                            "max_gap": a.max_gap})
            logging.info("%s score %.4f accepted=%s saved=%s", ticker, result["quality_score"], result["accepted"], path)
            failed |= not result["accepted"]
        except Exception:
            logging.exception("Processing failed for %s", ticker)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
