import time
import argparse
import logging
from rich.console import Console
from rich.logging import RichHandler

from src.predictor.engine import CryptoPredictorEngine
from src.exceptions import CryptoPredictorError
from src.config import Config

console = Console()

def setup_logging(verbose: bool):
    level = logging.DEBUG if verbose else logging.CRITICAL
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True, markup=True)]
    )
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("selenium").setLevel(logging.WARNING)


def display_results(result: dict):
    """Handles all console formatting and printing."""
    pct = result['change_pct']
    
    if pct > 0:
        color = "green"
        sign = "+"
    elif pct < 0:
        color = "red"
        sign = ""
    else:
        color = "white"
        sign = ""
    

    console.print(f"\n[bold green]=== {result['coin'].upper()} ===[/bold green]")
    console.print(f"Price:      [white]${result['current_price']:,.2f}[/white]")
    console.print(f"Prediction: [bold]${result['predicted_price']:,.2f}[/bold] ([{color}]{sign}{pct:.2f}%[/{color}])")

def main():
    parser = argparse.ArgumentParser(description="Crypto Predictor")
    parser.add_argument("--coin", type=str, default=Config.DEFAULT_COIN, help="Coin slug")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose logs")
    
    args = parser.parse_args()
    setup_logging(args.verbose)

    console.print(f"[bold blue]Starting Scraper Engine for: {args.coin}[/bold blue]")

    try:
        engine = CryptoPredictorEngine()
        
        while True:
            try:
                result = engine.run_prediction_pipeline(args.coin)
                
                display_results(result)
                
            except CryptoPredictorError as e:
                console.print(f"[red]Pipeline Error:[/red] {e}")
            except Exception as e:
                console.print(f"[red]Unexpected Error:[/red] {e}")
                if args.verbose:
                    logging.exception("Traceback")
                    

            console.print(f"[blue]Waiting {Config.UPDATE_INTERVAL} seconds...[/blue]")
            time.sleep(Config.UPDATE_INTERVAL)
           

    except KeyboardInterrupt:
        console.print("\n[yellow]Stopped by user.[/yellow]")
    except Exception as e:
        console.print(f"[bold red]Critical Crash:[/bold red] {e}")
        logging.exception("Traceback")

if __name__ == "__main__":
    main()