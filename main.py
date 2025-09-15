import click
import logging
from datamonitor.watcher import watch_directory
from datamonitor.utils import setup_logging
from datamonitor.config import DATA_DIR

logger = setup_logging()


@click.command()
@click.option("--path", default=DATA_DIR, help="Directory to monitor")
def main(path):
    """CLI entry point for dataset watcher"""
    logger.info(f"Running dataset watcher on {path}")
    watch_directory(path)

if __name__ == "__main__":
    main()
