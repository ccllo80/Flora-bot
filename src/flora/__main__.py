from __future__ import annotations

import logging

from .bot import FloraClient
from .config import Settings


def main() -> None:
    settings = Settings.from_env()
    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    if not settings.token:
        raise SystemExit("DISCORD_TOKEN is missing. Set it in your hosting environment.")

    client = FloraClient(settings)
    client.run(settings.token, log_handler=None)


if __name__ == "__main__":
    main()
