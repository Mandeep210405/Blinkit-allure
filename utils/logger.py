import logging
import os
from datetime import datetime

def get_logger(test_name: str):

    ts_d = datetime.now().strftime("%d_%m_%Y")
    ts_h = datetime.now().strftime("%H_%M_%S")

    log_dir = f"Results/{ts_d}/{ts_h}/WEB"
    os.makedirs(log_dir, exist_ok=True)

    logger = logging.getLogger(f"{test_name}_{ts_d}_{ts_h}")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )

        file_handler = logging.FileHandler(f"{log_dir}/{test_name}.log")
        console_handler = logging.StreamHandler()

        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger, log_dir

if __name__ == "__main__":
    get_logger("Blinkit_Execution")