import argparse
import logging as logger

from processors.generator import Generator
from processors.utils import Config

logger.basicConfig(
    level="INFO",
    format="%(levelname).1s %(asctime)s %(filename)s:%(lineno)s [%(funcName)s] %(message)s",
)


def main():
    config = Config()
    years = list(config.get('generator'))  # type: ignore
    default_year = max(years)

    parser = argparse.ArgumentParser(
        prog="qpp-eu-data Crosswalk Generator",
        description=(
            "Combines the files configured in `config.yaml` into a crosswalk "
            "file for the given year."
        ),
        epilog="Example: python main.py --year 2024",
    )
    parser.add_argument(
        "-y",
        "--year",
        default=default_year,
        help="year used by the processor, default: most recent configured year",
    )

    args = parser.parse_args()
    Generator(config, args.year).generate()


if __name__ == '__main__':
    main()
