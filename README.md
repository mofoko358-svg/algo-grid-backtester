
# Algo Grid Backtester

An open-source Python research prototype for historical backtesting and systematic strategy validation.

## Features

- Offline historical simulations
- Long and short position modeling
- Historical OHLC data support
- Next-bar signal execution
- Trade duration analysis
- Adverse price excursion tracking
- Monthly activity analysis
- Profit concentration analysis
- Configurable validation rules
- JSON results
- No API credentials required

## Project Structure

| File | Description |
|---|---|
| strategy.py | Data models and validation rules |
| backtest.py | Historical simulation engine |
| main.py | Command-line interface |
| requirements.txt | Dependencies |
| .env.example | Configuration template |
| .gitignore | Git exclusion rules |
| LICENSE | MIT License |

## Requirements

Python 3.11 or newer.

No third-party dependencies are required.

## Installation

Clone this repository and open its directory.

Install dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

Run the synthetic demonstration:

```bash
python main.py --demo
```

Run a simulation with historical CSV data:

```bash
python main.py --csv data.csv --side long
```

## Security

The project operates offline.

Never publish API keys, passwords, access tokens, or private configuration files.

## Current Limitations

This is an experimental research prototype.

Grid execution, exchange-specific execution models, commissions, funding rates, liquidation simulation, and automated optimization are not implemented.

The original production strategy engine is not included.

Historical simulation results do not guarantee future performance.

## Contributing

Issues, tests, documentation improvements, and pull requests are welcome.

## License

MIT License. See LICENSE for details.
