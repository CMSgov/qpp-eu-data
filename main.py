import argparse
import logging

from processors.generator import Generator
from processors.utils import Config

logger = logging.getLogger(__name__)


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(filename)s:%(lineno)s %(message)s",
    )

    config = Config()
    years = list(config.get('generator'))  # type: ignore
    default_year = max(years)

    parser = argparse.ArgumentParser(
        prog="Crosswalk Generator",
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
    logger.info("Starting crosswalk generation for year %s", args.year)
    Generator(config, args.year).generate()
    logger.info("Crosswalk generation completed for year %s", args.year)


if __name__ == '__main__':
    main()
