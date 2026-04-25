#!/usr/bin/env python3
"""
日志工具模块
提供统一的日志输出格式和日志级别控制
"""

import os
import sys
import logging
from datetime import datetime
from typing import Optional


class Logger:
    _instance: Optional['Logger'] = None
    _logger: Optional[logging.Logger] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._logger is None:
            self._setup_logger()

    def _setup_logger(self):
        self._logger = logging.getLogger('code-learning-doc')
        self._logger.setLevel(logging.DEBUG)

        if not self._logger.handlers:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)

            file_handler = logging.FileHandler(
                self._get_log_file(),
                mode='a',
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)

            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)
            file_handler.setFormatter(formatter)

            self._logger.addHandler(console_handler)
            self._logger.addHandler(file_handler)

    def _get_log_file(self) -> str:
        log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
        os.makedirs(log_dir, exist_ok=True)

        today = datetime.now().strftime('%Y%m%d')
        return os.path.join(log_dir, f'code-learning-doc_{today}.log')

    def debug(self, message: str):
        if self._logger:
            self._logger.debug(message)

    def info(self, message: str):
        if self._logger:
            self._logger.info(message)

    def warning(self, message: str):
        if self._logger:
            self._logger.warning(message)

    def error(self, message: str):
        if self._logger:
            self._logger.error(message)

    def critical(self, message: str):
        if self._logger:
            self._logger.critical(message)


def get_logger() -> Logger:
    return Logger()


def log_step(step: str, message: str):
    logger = get_logger()
    logger.info(f"[{step}] {message}")


def log_error(step: str, error: Exception):
    logger = get_logger()
    logger.error(f"[{step}] Error: {type(error).__name__}: {str(error)}")


def log_success(step: str, message: str):
    logger = get_logger()
    logger.info(f"[{step}] Success: {message}")


def log_warning(step: str, message: str):
    logger = get_logger()
    logger.warning(f"[{step}] Warning: {message}")