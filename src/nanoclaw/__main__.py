import asyncio
import logging

from nanoclaw.cli import run_cli
from nanoclaw.config import ASSISTANT_NAME, DATA_DIR, DB_PATH, STORE_DIR, WORKSPACE_DIR
from nanoclaw.db import init_db
from nanoclaw.memory import ensure_workspace

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def _prepare_runtime() -> None:
    # Create directories
    for d in (WORKSPACE_DIR, STORE_DIR, DATA_DIR):
        d.mkdir(parents=True, exist_ok=True)

    # Initialize database
    await init_db(str(DB_PATH))
    logger.info("Database initialized at %s", DB_PATH)

    # Ensure CLAUDE.md exists
    ensure_workspace()
    logger.info("Workspace ready at %s", WORKSPACE_DIR)


async def _run() -> None:
    await _prepare_runtime()
    logger.info("%s is starting in CLI mode...", ASSISTANT_NAME)
    await run_cli()


def main() -> None:
    asyncio.run(_run())


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
