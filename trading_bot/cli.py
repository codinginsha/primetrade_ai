"""
Command Line Interface (CLI) for the Binance Futures Trading Bot.
Provides interactive prompts, validation, progress spinner, and colored panels.
"""

import sys
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.text import Text
from rich.align import Align
from rich import box

# Add root folder to sys.path if not present (helps with imports)
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot.config import Config
from bot.client import get_binance_client, verify_connection
from bot.orders import place_market_order, place_limit_order
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_quantity,
    validate_price
)
from bot.exceptions import TradingBotError, ValidationError
from bot.utils import format_timestamp, format_price, format_quantity
from bot.logging_config import logger

# Initialize Rich Console
console = Console()

def get_success_char() -> str:
    """Returns a success character, falling back to ASCII on non-UTF-8 terminals."""
    encoding = getattr(sys.stdout, "encoding", "utf-8") or "utf-8"
    if "utf" in encoding.lower() or "65001" in encoding:
        return "✔"
    return "[SUCCESS]"

def get_error_char() -> str:
    """Returns an error character, falling back to ASCII on non-UTF-8 terminals."""
    encoding = getattr(sys.stdout, "encoding", "utf-8") or "utf-8"
    if "utf" in encoding.lower() or "65001" in encoding:
        return "✗"
    return "[FAILED]"

# Initialize Typer App
app = typer.Typer(
    help="Simplified Binance Futures Testnet Trading Bot",
    no_args_is_help=False
)

def print_welcome_banner():
    """Prints a styled welcome banner for the application."""
    banner_text = Text()
    banner_text.append("BINANCE FUTURES TRADING BOT\n", style="bold cyan")
    banner_text.append("USDT-M Futures Testnet Client", style="italic yellow")
    
    console.print()
    console.print(
        Align.center(
            Panel(
                banner_text,
                border_style="bold blue",
                expand=False
            )
        )
    )
    console.print()

def ask_symbol(default: str | None = None) -> str:
    """Prompt for symbol with interactive validation."""
    while True:
        symbol = Prompt.ask(
            "[bold yellow]Enter Symbol[/bold yellow] (e.g., BTCUSDT, ETHUSDT)",
            default=default
        )
        try:
            return validate_symbol(symbol)
        except ValidationError as e:
            console.print(f"[bold red]{get_error_char()} Validation Error:[/bold red] {str(e)}")

def ask_side(default: str | None = None) -> str:
    """Prompt for side with interactive validation."""
    while True:
        side = Prompt.ask(
            "[bold yellow]Enter Side[/bold yellow] (BUY/SELL)",
            default=default,
            choices=["BUY", "SELL", "buy", "sell"]
        )
        try:
            return validate_side(side)
        except ValidationError as e:
            console.print(f"[bold red]{get_error_char()} Validation Error:[/bold red] {str(e)}")

def ask_quantity(default: float | None = None) -> float:
    """Prompt for quantity with interactive validation."""
    while True:
        qty = Prompt.ask(
            "[bold yellow]Enter Quantity[/bold yellow] (positive float)",
            default=str(default) if default else None
        )
        try:
            return validate_quantity(qty)
        except ValidationError as e:
            console.print(f"[bold red]{get_error_char()} Validation Error:[/bold red] {str(e)}")

def ask_price(default: float | None = None) -> float:
    """Prompt for price with interactive validation (for LIMIT orders)."""
    while True:
        price = Prompt.ask(
            "[bold yellow]Enter Price[/bold yellow] (positive float)",
            default=str(default) if default else None
        )
        try:
            return validate_price(price, "LIMIT")
        except ValidationError as e:
            console.print(f"[bold red]{get_error_char()} Validation Error:[/bold red] {str(e)}")

def extract_average_price(response: dict) -> str:
    """
    Extracts the average executed price from the Binance order response.
    Falls back to computed average price or the order price.
    """
    # Futures order response often returns avgPrice
    avg_price = response.get("avgPrice")
    if avg_price and float(avg_price) > 0:
        return avg_price
        
    price = response.get("price")
    if price and float(price) > 0:
        return price
        
    # Attempt to calculate from cumQty and cumQuote
    try:
        cum_qty = float(response.get("cumQty", 0))
        cum_quote = float(response.get("cumQuote", 0))
        if cum_qty > 0:
            return f"{cum_quote / cum_qty:.4f}"
    except (ValueError, TypeError, ZeroDivisionError):
        pass
        
    return "N/A"

def print_success_panel(order_type: str, response: dict):
    """Renders a success panel and detailed summary table."""
    console.print()
    console.print(
        Panel(
            f"[bold green]{get_success_char()} Success: Order Placed Successfully[/bold green]",
            border_style="green",
            expand=False
        )
    )
    
    order_id = response.get("orderId")
    status = response.get("status")
    executed_qty = response.get("executedQty", "0.0")
    avg_price = extract_average_price(response)
    client_order_id = response.get("clientOrderId")
    
    # Handle timestamp conversion (default to current system time if missing)
    time_ms = response.get("updateTime") or response.get("time")
    time_str = format_timestamp(time_ms)
    
    table = Table(
        title="[bold cyan]Order Summary[/bold cyan]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan"
    )
    table.add_column("Property", style="bold white")
    table.add_column("Value", style="green")
    
    table.add_row("Order ID", str(order_id))
    table.add_row("Status", str(status))
    table.add_row("Executed Qty", format_quantity(executed_qty))
    table.add_row("Average Price", format_price(avg_price))
    table.add_row("Client Order ID", str(client_order_id))
    table.add_row("Time", time_str)
    
    console.print(table)
    console.print()

def print_error_panel(message: str):
    """Renders an error panel."""
    console.print()
    console.print(
        Panel(
            f"[bold red]{get_error_char()} Failed[/bold red]\n\n{message}",
            border_style="red",
            expand=False
        )
    )
    console.print()

def execute_order_flow(
    order_type: str,
    symbol: str,
    side: str,
    quantity: float,
    price: float | None = None
):
    """Prints request summary, prompts for confirmation, and executes order."""
    console.print()
    
    # Request Summary
    summary_table = Table(
        title="[bold yellow]Request Summary[/bold yellow]",
        box=box.ROUNDED,
        show_header=False
    )
    summary_table.add_column("Property", style="bold white")
    summary_table.add_column("Value", style="cyan")
    
    summary_table.add_row("Symbol", symbol)
    summary_table.add_row("Side", side)
    summary_table.add_row("Order Type", order_type)
    summary_table.add_row("Quantity", format_quantity(quantity))
    if order_type == "LIMIT" and price is not None:
        summary_table.add_row("Price", format_price(price))
        
    console.print(summary_table)
    console.print()
    
    confirm = Confirm.ask("[bold yellow]Confirm order placement?[/bold yellow]")
    if not confirm:
        console.print("[yellow]Order placement cancelled.[/yellow]")
        return
        
    console.print()
    
    try:
        # Run credential loading, client setup, and connection check within status spinner
        with console.status("[bold yellow]Sending Order...[/bold yellow]", spinner="dots") as status:
            status.update("[bold yellow]Loading & validating credentials...[/bold yellow]")
            Config.validate()
            
            status.update("[bold yellow]Connecting to Binance Futures...[/bold yellow]")
            client = get_binance_client()
            
            status.update("[bold yellow]Verifying credentials & connection...[/bold yellow]")
            verify_connection(client)
            
            status.update("[bold yellow]Executing order...[/bold yellow]")
            if order_type == "MARKET":
                response = place_market_order(
                    client=client,
                    symbol=symbol,
                    side=side,
                    quantity=quantity
                )
            else:
                response = place_limit_order(
                    client=client,
                    symbol=symbol,
                    side=side,
                    quantity=quantity,
                    price=price
                )
                
        # Print success
        print_success_panel(order_type, response)
        
    except TradingBotError as e:
        logger.error("TradingBotError: %s", str(e), exc_info=True)
        print_error_panel(str(e))
    except Exception as e:
        # Prevent tracebacks from showing to user
        logger.exception("Unexpected error occurred in CLI execute_order_flow.")
        print_error_panel(
            f"An unexpected error occurred: {str(e)}\n\n"
            "Please check the log file at logs/trading_bot.log for the complete stack trace."
        )

@app.command("market")
def market_command(
    symbol: str = typer.Option(
        None,
        "--symbol", "-s",
        help="Trading pair (e.g. BTCUSDT)"
    ),
    side: str = typer.Option(
        None,
        "--side", "-d",
        help="Order side (BUY or SELL)"
    ),
    quantity: float = typer.Option(
        None,
        "--quantity", "-q",
        help="Quantity to execute"
    )
):
    """
    Execute a MARKET order on Binance Futures Testnet.
    Prompts interactively for missing arguments.
    """
    print_welcome_banner()
    
    try:
        # Resolve parameters (interactive prompt if missing, validate if provided)
        s_val = validate_symbol(symbol) if symbol is not None else ask_symbol()
        d_val = validate_side(side) if side is not None else ask_side()
        q_val = validate_quantity(quantity) if quantity is not None else ask_quantity()
        
        execute_order_flow("MARKET", s_val, d_val, q_val)
        
    except ValidationError as e:
        logger.error("ValidationError in market command: %s", str(e), exc_info=True)
        print_error_panel(f"Validation Error: {str(e)}")

@app.command("limit")
def limit_command(
    symbol: str = typer.Option(
        None,
        "--symbol", "-s",
        help="Trading pair (e.g. BTCUSDT)"
    ),
    side: str = typer.Option(
        None,
        "--side", "-d",
        help="Order side (BUY or SELL)"
    ),
    quantity: float = typer.Option(
        None,
        "--quantity", "-q",
        help="Quantity to execute"
    ),
    price: float = typer.Option(
        None,
        "--price", "-p",
        help="Limit execution price"
    )
):
    """
    Execute a LIMIT order on Binance Futures Testnet.
    Prompts interactively for missing arguments.
    """
    print_welcome_banner()
    
    try:
        # Resolve parameters (interactive prompt if missing, validate if provided)
        s_val = validate_symbol(symbol) if symbol is not None else ask_symbol()
        d_val = validate_side(side) if side is not None else ask_side()
        q_val = validate_quantity(quantity) if quantity is not None else ask_quantity()
        p_val = validate_price(price, "LIMIT") if price is not None else ask_price()
        
        execute_order_flow("LIMIT", s_val, d_val, q_val, p_val)
        
    except ValidationError as e:
        logger.error("ValidationError in limit command: %s", str(e), exc_info=True)
        print_error_panel(f"Validation Error: {str(e)}")

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """
    Binance Futures Testnet CLI.
    If run without subcommands, launches the interactive order wizard.
    """
    # If a subcommand was specified, do not run the interactive main loop
    if ctx.invoked_subcommand is not None:
        return
        
    print_welcome_banner()
    
    console.print("[bold cyan]Choose Order Type[/bold cyan]")
    console.print("  [bold white]1[/bold white]. Market Order")
    console.print("  [bold white]2[/bold white]. Limit Order")
    console.print()
    
    choice = Prompt.ask("Select option", choices=["1", "2"], default="1")
    
    try:
        if choice == "1":
            s_val = ask_symbol()
            d_val = ask_side()
            q_val = ask_quantity()
            execute_order_flow("MARKET", s_val, d_val, q_val)
        else:
            s_val = ask_symbol()
            d_val = ask_side()
            q_val = ask_quantity()
            p_val = ask_price()
            execute_order_flow("LIMIT", s_val, d_val, q_val, p_val)
            
    except ValidationError as e:
        logger.error("ValidationError in main flow: %s", str(e), exc_info=True)
        print_error_panel(f"Validation Error: {str(e)}")

if __name__ == "__main__":
    app()
