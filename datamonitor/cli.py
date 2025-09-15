import argparse
from .watcher import watch_directory


def main():
    parser = argparse.ArgumentParser(
        description="Datamonitor - Watch directories and process CSV files."
    )
    parser.add_argument(
        "path",
        help="Directory path to watch for CSV files."
    )
    
    args = parser.parse_args()

    if args.path:
        watch_directory(args.path)