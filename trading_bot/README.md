# Simplified Binance Futures Testnet Trading Bot

A modular Python CLI application for placing Binance Futures Testnet market and limit orders using the `python-binance` SDK. The project is designed to be easy to understand, easy to run, and easy to extend while still showing good engineering habits such as modular structure, validation, logging, and a polished Rich/Typer terminal interface.

This repository is intentionally focused on the core trading flow:
- collect the order input
- validate it
- connect to Binance Futures Testnet
- verify authentication
- place the order
- log the outcome

---

## What this project does

The bot supports:
- `BUY` and `SELL` orders
- `MARKET` and `LIMIT` orders
- interactive CLI prompts
- command-line options for faster usage
- rotating file logs for debugging and auditing
- clear error handling for configuration, validation, network, and Binance API issues

The bot is built for Binance Futures Testnet, not production/mainnet trading.

---

## Project goals

This project was built to demonstrate:
- clean Python project structure
- modular backend-style code organization
- CLI UX using Typer and Rich
- proper validation before sending requests
- safe API credential loading from environment variables
- logging and exception handling for real-world systems

---

## Requirements

- Python 3.10+
- Internet access to reach Binance Futures Testnet
- Binance Futures Testnet API key and secret
- A working system clock (time sync is important for signed Binance requests)

---

## Folder structure

```text
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py            # Binance client initialization and connection verification
│   ├── config.py            # .env loading, normalization, and credential validation
│   ├── exceptions.py        # Custom exception hierarchy
│   ├── logging_config.py    # Rotating log configuration
│   ├── orders.py            # Market/limit order execution logic
│   ├── validators.py        # Input validation for symbol, side, quantity, and price
│   └── utils.py             # Formatting and masking helpers
├── logs/
│   └── trading_bot.log      # Rotating application logs
├── screenshots/
│   ├── limit-order.png
│   └── market-order.png
├── .env.example             # Example environment file
├── .gitignore               # Ignored files such as secrets and virtualenv data
├── cli.py                   # Main Typer/Rich CLI entrypoint
├── requirements.txt         # Python dependencies
└── README.md                # Project documentation
```

---

## Installation

### 1. Create a virtual environment

On Windows (Command Prompt):

```bash
python -m venv venv
venv\Scripts\activate
```

On Windows (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

On macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create your environment file

Create a file named `.env` in the project root.

You can copy the template from [./.env.example](./.env.example):

```env
API_KEY=your_api_key_here
API_SECRET=your_api_secret_here
```

Replace the placeholders with your actual Binance Futures Testnet credentials.

> Important: the keys must be created on the Binance Futures Testnet platform and must be valid for the testnet environment. Live Binance keys will not work here.

---

## How the application works

The execution flow is straightforward:

1. The CLI collects order details.
2. Validation checks ensure the symbol, side, quantity, and price are acceptable.
3. The app loads credentials from `.env`.
4. A Binance Futures client is created for testnet.
5. The app verifies the connection and authentication.
6. The selected order is sent to Binance.
7. The result is displayed in the terminal and logged to a file.

### Main modules

- [trading_bot/cli.py](trading_bot/cli.py)
  - Entry point for the Rich/Typer CLI
  - Handles interactive prompts and command subcommands

- [trading_bot/bot/config.py](trading_bot/bot/config.py)
  - Loads credentials from the environment
  - Normalizes values and rejects placeholder secrets

- [trading_bot/bot/client.py](trading_bot/bot/client.py)
  - Initializes the Binance client
  - Verifies connection and authentication

- [trading_bot/bot/orders.py](trading_bot/bot/orders.py)
  - Places market and limit orders

- [trading_bot/bot/validators.py](trading_bot/bot/validators.py)
  - Validates user input before sending transactions

- [trading_bot/bot/logging_config.py](trading_bot/bot/logging_config.py)
  - Configures rotating file logs for debugging

---

## Running the bot

### Interactive mode

Run the bot without arguments to enter the guided prompt flow:

```bash
python cli.py
```

This will ask you to choose between:
- market order
- limit order

and then prompt for the remaining details.

### Market order

```bash
python cli.py market
```

You can also provide arguments directly:

```bash
python cli.py market --symbol BTCUSDT --side BUY --quantity 0.01
```

### Limit order

```bash
python cli.py limit
```

Or provide the full options:

```bash
python cli.py limit --symbol BTCUSDT --side BUY --quantity 0.01 --price 95000
```

### Short option examples

```bash
python cli.py market -s BTCUSDT -d BUY -q 0.01
python cli.py limit -s BTCUSDT -d BUY -q 0.01 -p 95000
```

---

## Example CLI flow

The application uses Rich panels and tables for a more polished interface.

Example flow:

```text
Choose Order Type
  1. Market Order
  2. Limit Order

Enter Symbol (e.g., BTCUSDT, ETHUSDT): BTCUSDT
Enter Side (BUY/SELL): BUY
Enter Quantity (positive float): 0.01
Confirm order placement? [y/n]: y
```

After execution, the CLI shows an order summary panel with the response details.

---

## Validation rules

The bot validates these inputs before sending orders:
- symbol must not be empty
- side must be `BUY` or `SELL`
- quantity must be a positive number
- price must be a positive number for limit orders
- placeholder credentials are rejected

This helps reduce accidental bad requests before they hit Binance.

---

## Logging

The project writes logs to:

```text
logs/trading_bot.log
```

The logging setup uses a rotating file handler so the log file grows safely and older logs are archived automatically.

### What is logged
- timestamps
- order requests
- execution timing
- API errors
- stack traces for debugging
- connection/authentication failures

### What is not logged
- the API secret
- full secrets in plain text

The API key is masked in logs for safety.

---

## Troubleshooting

### 1. `API credentials not found`
This usually means:
- `.env` does not exist
- the file is named incorrectly
- the values are empty
- the placeholders were not replaced

Fix:
- create or edit `.env`
- ensure both `API_KEY` and `API_SECRET` are present

### 2. `Authentication failed`
This is usually caused by one of the following:
- wrong API key/secret
- keys created for the wrong environment
- missing Futures permissions
- IP restrictions blocking the request
- the system clock is out of sync

A common Binance-specific error is:
- `Timestamp for this request was ahead of the server's time`

That usually means your local machine clock is not synchronized correctly.

### 3. `Timestamp for this request was ahead of the server's time`
Fix this by:
- enabling automatic Windows time sync
- syncing the clock
- restarting the bot after the time is corrected

### 4. Network or timeout issues
If Binance is unreachable, the bot will raise a connection error and log the detail. Check:
- internet connectivity
- DNS settings
- firewall or VPN interference

---

## Security notes

This project uses environment variables for secrets and avoids printing them in logs.

Recommended practices:
- do not commit real API keys to Git
- keep `.env` local and untracked
- rotate keys if they were ever exposed
- avoid sharing screenshots that include sensitive values

The repository is set up to ignore `.env` and local virtual environment files.

---

## Assumptions and limitations

The current version is intentionally simple and assumes:
- you are trading on Binance Futures Testnet
- the quote currency is USDT
- the symbols are standard USDT-margined pairs such as `BTCUSDT` or `ETHUSDT`
- leverage and margin settings are already configured on the testnet account
- limit orders use `GTC` time-in-force

This is a learning/demo-oriented bot, not a fully production-hardened trading engine.

---

## Future improvements

The following improvements would make the bot stronger:
- add automated tests for validation and order logic
- support retry/backoff for transient API issues
- validate against exchange info rules such as tick size and min notional
- support more order types such as stop-limit and take-profit
- add order status and open-order query commands
- introduce a cleaner service layer for long-term maintainability

---

## Notes for reviewers and hiring managers

This project is meant to show that the author can:
- build a small but realistic Python application
- structure code into modules
- create a polished CLI experience
- integrate with an external API responsibly
- handle errors and logs in a user-friendly way

It is a solid foundation for further growth into a more advanced trading backend or automation system.
