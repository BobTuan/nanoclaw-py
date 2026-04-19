import asyncio
import logging

from nanoclaw.agent import clear_session_id, run_agent
from nanoclaw.config import ASSISTANT_NAME, CLI_CHAT_ID, DB_PATH
from nanoclaw.conversations import archive_exchange
from nanoclaw.scheduler import setup_scheduler

logger = logging.getLogger(__name__)


class CliMessenger:
    async def send_message(self, chat_id: int, text: str) -> None:
        _ = chat_id
        print(f"\n{ASSISTANT_NAME} (task)> {text}\n")


def _print_help() -> None:
    print(
        f"{ASSISTANT_NAME} CLI is ready.\n"
        "Commands:\n"
        "/clear - Reset conversation session\n"
        "/exit  - Exit CLI\n"
    )


async def run_cli() -> None:
    messenger = CliMessenger()
    scheduler = setup_scheduler(messenger, str(DB_PATH))
    scheduler.start()

    _print_help()

    try:
        while True:
            try:
                user_text = (await asyncio.to_thread(input, "You> ")).strip()
            except EOFError:
                print()
                break

            if not user_text:
                continue

            if user_text in {"/exit", "/quit"}:
                break

            if user_text == "/clear":
                clear_session_id()
                print("Session cleared. Starting fresh!\n")
                continue

            response = await run_agent(user_text, messenger, CLI_CHAT_ID, str(DB_PATH))
            await archive_exchange(user_text, response, CLI_CHAT_ID)
            print(f"{ASSISTANT_NAME}> {response}\n")
    finally:
        try:
            scheduler.shutdown(wait=False)
        except Exception:
            logger.debug("Failed to shutdown scheduler cleanly", exc_info=True)
