
from math import isfinite

from strategy import Bar, Trade


class BacktestEngine:

    def __init__(self, side: str = "long"):
        if side not in ("long", "short"):
            raise ValueError(
                "Side must be long or short"
            )

        self.side = side

    def run(
        self,
        bars: list[Bar],
    ) -> tuple[list[Trade], bool]:

        self._validate_bars(bars)

        trades = []
        position = None
        pending_signal = "none"

        for bar in bars:

            # Execute the previous bar's signal.
            if (
                pending_signal == "exit"
                and position is not None
            ):
                entry_price = position["price"]

                direction = (
                    1 if self.side == "long" else -1
                )

                pnl = (
                    bar.open - entry_price
                ) * direction

                trades.append(
                    Trade(
                        side=self.side,
                        entry_time=position["time"],
                        exit_time=bar.timestamp,
                        entry_price=entry_price,
                        exit_price=bar.open,
                        pnl=pnl,
                        adverse_pct=max(
                            position["adverse"],
                            self._adverse(
                                entry_price,
                                bar.open,
                            ),
                        ),
                    )
                )

                position = None

            elif (
                pending_signal == "enter"
                and position is None
            ):
                position = {
                    "price": bar.open,
                    "time": bar.timestamp,
                    "adverse": 0.0,
                }

            # Measure adverse price movement.
            if position is not None:

                adverse_price = (
                    bar.low
                    if self.side == "long"
                    else bar.high
                )

                adverse = self._adverse(
                    position["price"],
                    adverse_price,
                )

                position["adverse"] = max(
                    position["adverse"],
                    adverse,
                )

            # Signal is available after bar close.
            pending_signal = bar.signal

        return trades, position is not None

    def _adverse(
        self,
        entry: float,
        price: float,
    ) -> float:

        if self.side == "long":
            movement = entry - price
        else:
            movement = price - entry

        return max(
            0.0,
            movement / entry * 100,
        )

    @staticmethod
    def _validate_bars(
        bars: list[Bar],
    ) -> None:

        if not bars:
            raise ValueError("No historical data")

        previous_time = None

        for bar in bars:

            prices = (
                bar.open,
                bar.high,
                bar.low,
                bar.close,
            )

            if not all(
                isfinite(p) and p > 0
                for p in prices
            ):
                raise ValueError("Invalid price")

            if (
                bar.high < max(bar.open, bar.close)
                or bar.low > min(bar.open, bar.close)
                or bar.high < bar.low
            ):
                raise ValueError("Invalid OHLC bar")

            if bar.timestamp.utcoffset() is None:
                raise ValueError(
                    "Timezone-aware timestamp required"
                )

            if (
                previous_time is not None
                and bar.timestamp <= previous_time
            ):
                raise ValueError(
                    "Timestamps must be unique "
                    "and strictly increasing"
                )

            if bar.signal not in (
                "enter",
                "exit",
                "none",
            ):
                raise ValueError("Unknown signal")

            previous_time = bar.timestamp
