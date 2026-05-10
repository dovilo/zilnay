"""Entry point for the Zilnay AI Agent Chat application."""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(
        prog="zilnay",
        description="Zilnay AI Agent Chat - A modular AI agent with CLI and web interfaces.",
    )
    parser.add_argument(
        "--mode",
        choices=["cli", "web"],
        default="cli",
        help="Interface mode: cli (default) or web",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8080,
        help="Port for web mode (default: 8080)",
    )

    args = parser.parse_args()

    if args.mode == "cli":
        from zilnay.ui.cli import run_cli

        run_cli()
    elif args.mode == "web":
        from zilnay.ui.web import run_web

        run_web(port=args.port)


if __name__ == "__main__":
    main()
