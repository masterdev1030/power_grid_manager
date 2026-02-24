import logging
import sys


def setup_logging(level="INFO"):
    fmt = "%(asctime)s [%(levelname)-7s] %(name)-20s: %(message)s"
    datefmt = "%H:%M:%S"

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(fmt, datefmt=datefmt))

    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    root.handlers.clear()
    root.addHandler(handler)

    # tone down matplotlib noise
    logging.getLogger("matplotlib").setLevel(logging.WARNING)

    return root
