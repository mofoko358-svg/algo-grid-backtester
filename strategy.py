
from dataclasses import dataclass
from datetime import datetime
from collections import defaultdict


@dataclass(frozen=True)
class Bar:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    signal: str = "none"


@dataclass(frozen=True)
class Trade:
    side: str
    entry_time: datetime
    exit_time: datetime
    entry_price: float
    exit_price: float
    pnl: float
    adverse_pct: float

    @property
    def duration_hours(self) -> float:
        seconds = (
            self.exit_time - self.entry_time
        ).total_seconds()
        return seconds / 3600


@dataclass(frozen=True)
class ValidationRules:
    min_trades: int = 30
    min_active_months: int = 10
    max_duration_hours: float = 48.0
    max_adverse_pct: float = 16.0
    max_daily_profit_share: float = 25.0
    reject_losing_trades: bool = True


def validate_trades(
    trades: list[Trade],
    has_open_position: bool,
    rules: ValidationRules | None = None,
) -> dict:

    rules = rules or ValidationRules()

    daily_profit = defaultdict(float)
    active_months = set()

    total_profit = sum(
        trade.pnl for trade in trades
    )

    for trade in trades:
        day = trade.exit_time.date()
        daily_profit[day] += trade.pnl

        active_months.add(
            (
                trade.exit_time.year,
                trade.exit_time.month,
            )
        )

    max_duration = max(
        (t.duration_hours for t in trades),
        default=0.0,
    )

    max_adverse = max(
        (t.adverse_pct for t in trades),
        default=0.0,
    )

    losing_trades = sum(
        t.pnl < 0 for t in trades
    )

    best_day = max(
        daily_profit.values(),
        default=0.0,
    )

    profit_share = (
        best_day / total_profit * 100
        if total_profit > 0
        else None
    )

    checks = {
        "minimum_trades":
            len(trades) >= rules.min_trades,

        "active_months":
            len(active_months)
            >= rules.min_active_months,

        "trade_duration":
            max_duration
            <= rules.max_duration_hours,

        "adverse_excursion":
            max_adverse
            <= rules.max_adverse_pct,

        "profit_concentration":
            profit_share is not None
            and profit_share
            <= rules.max_daily_profit_share,

        "losing_trades":
            not rules.reject_losing_trades
            or losing_trades == 0,

        "all_positions_closed":
            not has_open_position,
    }

    return {
        "passed": all(checks.values()),
        "checks": checks,
        "metrics": {
            "total_trades": len(trades),
            "total_profit": total_profit,
            "active_months": len(active_months),
            "max_duration_hours": max_duration,
            "max_adverse_pct": max_adverse,
            "best_day_profit_share": profit_share,
            "losing_trades": losing_trades,
            "has_open_position": has_open_position,
        },
    }
