"""AuditPath runtime entry point."""
import argparse
import asyncio
import logging
import os
from dotenv import load_dotenv

from auditpath.bus import EventBus

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s | %(name)-22s | %(levelname)-7s | %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)


async def main(mode: str) -> None:
    load_dotenv()
    bus = EventBus()
    logging.info("AuditPath starting in %s mode", mode)
    # Agent wiring is implemented per-deployment; see deploy/ for examples.
    await asyncio.sleep(0.1)


def cli() -> None:
    pa = argparse.ArgumentParser(prog="auditpath")
    pa.add_argument("--mode", default="audit")
    args = pa.parse_args()
    asyncio.run(main(args.mode))


if __name__ == "__main__":
    cli()
