"""ShopEase terminal interface (entry point).

STATUS: NOT IMPLEMENTED YET. Student Prompt 1 implements the terminal interface.

Run from the repository root:
    python -m app.main
"""

import sys


def main() -> int:
    """Run the ShopEase assistant in the terminal. Returns an exit code."""
    # TODO (Student Prompt 1):
    # - ask the user for a question: input("Ask ShopEase: ")
    # - reject an empty question with a friendly message
    # - call app.llm.ask_shopease(question) and print the answer
    # - on a missing API key or an API error, print a clear message
    #   (no traceback) and return 1
    print("ShopEase assistant is not implemented yet (Student Prompt 1).")
    return 1


if __name__ == "__main__":
    sys.exit(main())
