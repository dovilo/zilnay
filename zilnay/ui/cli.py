"""Async CLI interface for the Zilnay agent with ANSI colors and commands."""

import asyncio
import sys

from zilnay.agent.base import Agent
from zilnay.tools.calculator import CalculatorTool
from zilnay.tools.datetime_tool import DateTimeTool
from zilnay.tools.notes import NotesTool


# ANSI color codes
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    CYAN = "\033[36m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    RED = "\033[31m"
    MAGENTA = "\033[35m"
    DIM = "\033[2m"


def _create_agent() -> Agent:
    """Create and configure an agent with default tools."""
    agent = Agent()
    agent.register_tool(CalculatorTool())
    agent.register_tool(DateTimeTool())
    agent.register_tool(NotesTool())
    return agent


def _print_banner():
    """Print the welcome banner."""
    print(f"\n{Colors.CYAN}{Colors.BOLD}{'=' * 50}")
    print(f"  Zilnay AI Agent Chat")
    print(f"{'=' * 50}{Colors.RESET}")
    print(f"{Colors.DIM}Type /help for commands, /quit to exit{Colors.RESET}\n")


def _print_help():
    """Print available commands."""
    commands = [
        ("/help", "Show this help message"),
        ("/tools", "List available tools"),
        ("/history", "Show conversation history"),
        ("/clear", "Clear conversation history"),
        ("/quit", "Exit the application"),
    ]
    print(f"\n{Colors.YELLOW}{Colors.BOLD}Available Commands:{Colors.RESET}")
    for cmd, desc in commands:
        print(f"  {Colors.GREEN}{cmd:<12}{Colors.RESET} {desc}")
    print()


def _handle_command(command: str, agent: Agent) -> bool:
    """Handle a slash command. Returns True if should continue, False to quit."""
    cmd = command.strip().lower()

    if cmd == "/quit" or cmd == "/exit":
        print(f"\n{Colors.CYAN}Goodbye! Thanks for chatting.{Colors.RESET}")
        return False

    elif cmd == "/help":
        _print_help()

    elif cmd == "/tools":
        tools = agent.tool_registry.list_tools()
        if tools:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}Available Tools:{Colors.RESET}")
            for tool in tools:
                print(f"  {Colors.GREEN}{tool['name']:<15}{Colors.RESET} {tool['description']}")
            print()
        else:
            print(f"{Colors.DIM}No tools registered.{Colors.RESET}")

    elif cmd == "/history":
        messages = agent.memory.get_messages()
        if messages:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}Conversation History:{Colors.RESET}")
            for msg in messages:
                role_color = Colors.GREEN if msg.role == "user" else Colors.CYAN
                print(f"  {role_color}[{msg.role}]{Colors.RESET} {msg.content}")
            print()
        else:
            print(f"{Colors.DIM}No conversation history yet.{Colors.RESET}")

    elif cmd == "/clear":
        agent.memory.clear()
        print(f"{Colors.YELLOW}Conversation history cleared.{Colors.RESET}")

    else:
        print(f"{Colors.RED}Unknown command: {command}. Type /help for available commands.{Colors.RESET}")

    return True


async def _async_chat_loop():
    """Main async chat loop."""
    agent = _create_agent()
    _print_banner()

    while True:
        try:
            # Use asyncio-compatible input
            user_input = await asyncio.get_event_loop().run_in_executor(
                None, lambda: input(f"{Colors.GREEN}{Colors.BOLD}You: {Colors.RESET}")
            )
        except (EOFError, KeyboardInterrupt):
            print(f"\n{Colors.CYAN}Goodbye!{Colors.RESET}")
            break

        user_input = user_input.strip()
        if not user_input:
            continue

        # Handle commands
        if user_input.startswith("/"):
            should_continue = _handle_command(user_input, agent)
            if not should_continue:
                break
            continue

        # Process message
        response = agent.process_message(user_input)
        print(f"{Colors.CYAN}{Colors.BOLD}Zilnay: {Colors.RESET}{response}\n")


def run_cli():
    """Run the CLI chat interface."""
    try:
        asyncio.run(_async_chat_loop())
    except KeyboardInterrupt:
        print(f"\n{Colors.CYAN}Goodbye!{Colors.RESET}")
        sys.exit(0)
