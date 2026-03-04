import sys

import click

from helloworld import logger
from helloworld.hello import hello


@click.command()
@click.option("--name", prompt="Enter your name", default="World", help="Name to greet")
def main(name: str) -> None:
    logger.info(hello(name))


if __name__ == "__main__":
    sys.exit(main())
