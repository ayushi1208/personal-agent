"""
AI News Digest Agent — entry point.

Usage:
    # Run once immediately:
    python main.py --now

    # Run on a daily schedule (default: 08:00):
    python main.py

    # Run on a custom schedule:
    SCHEDULE_TIME=07:30 python main.py
"""
import argparse
import os
import sys
import time

import schedule
from dotenv import load_dotenv

from src.workflow import run_digest

load_dotenv()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AI News Digest Agent — fetches AI news and emails a daily summary."
    )
    parser.add_argument(
        "--now",
        action="store_true",
        help="Run the digest immediately and exit (ignores the schedule).",
    )
    args = parser.parse_args()

    if args.now:
        print("Running AI News Digest now...\n")
        run_digest()
        return

    schedule_time = os.getenv("SCHEDULE_TIME", "08:00")
    print(f"AI News Digest Agent started.")
    print(f"  Digest will be sent daily at {schedule_time}.")
    print(f"  Set SCHEDULE_TIME in .env to change the time.")
    print(f"  Run with --now to send a digest immediately.")
    print(f"  Press Ctrl+C to stop.\n")

    schedule.every().day.at(schedule_time).do(run_digest)

    # Optionally run once on startup
    if os.getenv("RUN_ON_STARTUP", "false").lower() == "true":
        print("RUN_ON_STARTUP=true — running initial digest now...\n")
        run_digest()

    try:
        while True:
            schedule.run_pending()
            time.sleep(30)
    except KeyboardInterrupt:
        print("\nAgent stopped.")
        sys.exit(0)


if __name__ == "__main__":
    main()
