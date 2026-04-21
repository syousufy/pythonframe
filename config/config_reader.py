"""
config_reader.py
----------------
Reads config.ini and exposes typed helpers.
"""
import configparser
import os

_CONFIG_FILE = os.path.join(os.path.dirname(__file__), 'config.ini')

_config = configparser.ConfigParser()
_config.read(_CONFIG_FILE)


def get(section: str, key: str, fallback=None):
    return _config.get(section, key, fallback=fallback)


def get_browser() -> str:
    return get('browser', 'browser_name', 'chrome')


def get_implicit_wait() -> int:
    return int(get('browser', 'implicit_wait', 10))


def get_page_load_timeout() -> int:
    return int(get('browser', 'page_load_timeout', 30))


def get_base_url() -> str:
    return get('urls', 'base_url', '')


def get_test_data_path() -> str:
    root = os.path.dirname(os.path.dirname(__file__))
    return os.path.join(root, get('paths', 'test_data', 'testdata/test_cases.xlsx'))


def get_reports_dir() -> str:
    root = os.path.dirname(os.path.dirname(__file__))
    path = os.path.join(root, get('paths', 'reports', 'reports/'))
    os.makedirs(path, exist_ok=True)
    return path


def get_logs_dir() -> str:
    root = os.path.dirname(os.path.dirname(__file__))
    path = os.path.join(root, get('paths', 'logs', 'logs/'))
    os.makedirs(path, exist_ok=True)
    return path


def get_master_sheet() -> str:
    return get('sheet', 'master_sheet', 'Sheet1')


def get_steps_sheet() -> str:
    return get('sheet', 'steps_sheet', 'Sheet2')
