"""ShopEase terminal interface (entry point).

Run from the repository root:
    python -m app.main
"""

import sys

from app.llm import ConfigError, LLMError, ask_shopease, get_api_key

EXIT_COMMANDS = {"exit", "quit", "q"}


def main() -> int:
    """Run the ShopEase assistant in the terminal. Returns an exit code."""
    try:
        get_api_key()  # fail fast, before the first question
    except ConfigError as exc:
        print(f"Configuration error: {exc}")
        return 1

    print("=" * 50)
    print("Welcome to ShopEase Customer Support!")
    print("Ask me about returns, refunds, cancellations or delivery.")
    print("Type 'exit' to quit.")
    print("=" * 50)

    while True:
        try:
            question = input("\nAsk ShopEase: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nThank you for visiting ShopEase. Goodbye!")
            return 0

        if question.lower() in EXIT_COMMANDS:
            print("Thank you for visiting ShopEase. Goodbye!")
            return 0
        if not question:
            print("Please type a question, or 'exit' to quit.")
            continue

        try:
            answer = ask_shopease(question)
        except (ConfigError, LLMError) as exc:
            print(f"Error: {exc}")
            continue
        print(f"\nShopEase: {answer}")


if __name__ == "__main__":
    sys.exit(main())
