import logging
import os

LOG_PATH = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "etl.log")
)

# Only configure once — prevents duplicate handlers on Streamlit reruns
if not logging.getLogger().handlers:
    logging.basicConfig(
        filename=LOG_PATH,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )


def log_info(message: str):
    logging.info(message)


def log_error(message: str):
    logging.error(message)