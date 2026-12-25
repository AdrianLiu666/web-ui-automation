"""为本次执行创建一个 UTF-8 日志文件。"""

import logging

from config.settings import run_directory


def get_logger() -> logging.Logger:
    logger = logging.getLogger("web_ui")
    if not logger.handlers:
        # 每个进程只注册一次，避免后续用例出现多份相同的日志。
        folder = run_directory() / "logs"
        folder.mkdir(exist_ok=True)
        handler = logging.FileHandler(folder / "ui.log", encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger
