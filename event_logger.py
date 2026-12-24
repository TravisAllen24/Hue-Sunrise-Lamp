import os
import logging


def get_logger(name, file_name, level=logging.DEBUG):
    log_dir = "logs"
    log_file = os.path.join(log_dir, file_name)

    os.makedirs(log_dir, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(level)
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    log_path = os.path.normcase(os.path.abspath(log_file))
    if not any(
        isinstance(handler, logging.FileHandler)
        and os.path.normcase(handler.baseFilename) == log_path
        for handler in logger.handlers
    ):
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    if not any(
        handler.get_name() == "hue_sunrise_console"
        for handler in logger.handlers
    ):
        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(level)
        stream_handler.setFormatter(formatter)
        stream_handler.set_name("hue_sunrise_console")
        logger.addHandler(stream_handler)

    return logger