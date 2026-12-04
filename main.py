
import argparse
import csv
import json

from dataclasses import asdict
from datetime import datetime, timedelta, timezone

from strategy import Bar, validate_trades
from backtest import BacktestEngine


def load_csv(path: str) -> list[Bar]:

    bars = []

    with open(
        path,
        encoding="utf-8-sig",
        newline="",
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            timestamp = datetime.fromisoformat(
                row["timestamp"]
            )

            if timestamp.utcoffset() is None:
                raise ValueError(
                    "Timestamp must include a timezone"
                )

            bars.append(
                Bar(
                    timestamp=timestamp.astimezone(
                        timezone.utc
                    ),
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    signal=row["signal"].strip().lower(),
                )
            )

    return bars


def demo_data() -> list[Bar]:

    start = datetime(
        2025, 1, 1,
        tzinfo=timezone.utc,
    )

    values = [
        (100, 102, 99, 101, "enter"),
        (101, 104, 100, 103, "none"),
        (103, 105, 102, 104, "exit"),
        (104, 106, 103, 105, "none"),
    ]

    return [
        Bar(
            start + timedelta(hours=index),
            *value,
        )
        for index, value in enumerate(values)
    ]


def main():

    parser = argparse.ArgumentParser(
        description="Offline historical backtester"
    )

    source = parser.add_mutually_exclusive_group(
        required=True
    )

    source.add_argument(
        "--csv",
        help="Path to historical OHLC CSV",
    )

    source.add_argument(
        "--demo",
        action="store_true",
        help="Run synthetic demonstration",
    )

    parser.add_argument(
        "--side",
        choices=["long", "short"],
        default="long",
    )

    args = parser.parse_args()

    bars = (
        demo_data()
        if args.demo
        else load_csv(args.csv)
    )

    engine = BacktestEngine(side=args.side)

    trades, has_open_position = engine.run(bars)

    validation = validate_trades(
        trades,
        has_open_position,
    )

    result = {
        "side": args.side,
        "bars": len(bars),
        "trades": [
            asdict(trade)
            for trade in trades
        ],
        "validation": validation,
    }

    print(
        json.dumps(
            result,
            indent=2,
            default=str,
        )
    )


if __name__ == "__main__":
    main()
