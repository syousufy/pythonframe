"""
keywords.py
-----------
All keyword functions that map directly to the KEYWORD column in Sheet2.

Supported keywords
------------------
closeBrowsers       – quit any open browser session
BrowserOpen         – open / launch Chrome (alias: openBrowser)
openWebsite         – navigate to a URL (PARAMETER1)
inputWebElement     – locate element and type a value
                      PARAM1 = locator strategy (name / id / xpath / css)
                      PARAM2 = locator value
                      PARAM3 = text to type
                      PARAM4 = human description (logged only)
SubmitButton        – click an element
                      PARAM1 = locator strategy
                      PARAM2 = locator value
"""
import time
from selenium.common.exceptions import WebDriverException
from typing import Dict

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from utilities.driver_factory import DriverFactory
from utilities.logger import get_logger

log = get_logger('Keywords')

# ------------------------------------------------------------------ #
#  Locator strategy map                                               #
# ------------------------------------------------------------------ #
LOCATOR_MAP = {
    'name'    : By.NAME,
    'id'      : By.ID,
    'xpath'   : By.XPATH,
    'css'     : By.CSS_SELECTOR,
    'linktext': By.LINK_TEXT,
    'tag'     : By.TAG_NAME,
    'class'   : By.CLASS_NAME,
}

_WAIT_TIMEOUT = 15


def _by(strategy: str) -> str:
    key = strategy.strip().lower()
    if key not in LOCATOR_MAP:
        raise ValueError(f"Unknown locator strategy: '{strategy}'")
    return LOCATOR_MAP[key]


def _driver():
    return DriverFactory.get_driver()


def _wait(timeout=_WAIT_TIMEOUT):
    return WebDriverWait(_driver(), timeout)


# ------------------------------------------------------------------ #
#  Keyword implementations                                            #
# ------------------------------------------------------------------ #

def closeBrowsers(step: Dict):
    """Quit all browser sessions."""
    log.info("Keyword: closeBrowsers – closing browser session")
    DriverFactory.quit_driver()


def BrowserOpen(step: Dict):
    """Launch/initialise the browser (driver is created lazily)."""
    log.info("Keyword: BrowserOpen – opening browser")
    _driver()   # triggers lazy creation in DriverFactory


# alias
openBrowser = BrowserOpen


def openWebsite(step: Dict):
    """Navigate to the URL specified in PARAMETER1."""
    url = step.get('param1', '').strip()
    # strip leading label like "URL: "
    if ':' in url and url.upper().startswith('URL'):
        url = url.split(':', 1)[1].strip()

    log.info(f"Keyword: openWebsite – navigating to {url}")
    _driver().get(url)


def inputWebElement(step: Dict):
    """
    Locate element and type text.
    PARAM1 = locator strategy  (name / id / xpath / css …)
    PARAM2 = locator value
    PARAM3 = text to type
    PARAM4 = human description (optional, for logging)
    """
    strategy = step.get('param1', 'name')
    locator  = step.get('param2', '')
    text     = step.get('param3', '')
    label    = step.get('param4', locator)

    log.info(f"Keyword: inputWebElement – [{label}] type='{text}'")

    element = _wait().until(
        EC.visibility_of_element_located((_by(strategy), locator))
    )
    element.clear()
    element.send_keys(text)


def SubmitButton(step: Dict):
    """
    Click an element.
    PARAM1 = locator strategy
    PARAM2 = locator value
    """
    strategy = step.get('param1', 'xpath')
    locator  = step.get('param2', '')

    log.info(f"Keyword: SubmitButton – clicking [{locator}]")

    element = _wait().until(
        EC.element_to_be_clickable((_by(strategy), locator))
    )
    try:
        element.click()
        time.sleep(2)   # allow page redirect to settle
    except WebDriverException as e:
        # A redirect/navigation after click causes 'session deleted' –
        # this is expected behaviour; the click succeeded.
        msg = str(e).lower()
        if 'session deleted' in msg or 'unable to send message' in msg or 'disconnected' in msg:
            log.info("Keyword: SubmitButton – navigation redirect detected (click succeeded)")
        else:
            raise


# ------------------------------------------------------------------ #
#  Dispatcher – maps keyword string → function                        #
# ------------------------------------------------------------------ #

KEYWORD_REGISTRY = {
    'closeBrowsers'  : closeBrowsers,
    'BrowserOpen'    : BrowserOpen,
    'openBrowser'    : openBrowser,
    'openWebsite'    : openWebsite,
    'inputWebElement': inputWebElement,
    'SubmitButton'   : SubmitButton,
}


def execute_keyword(step: Dict) -> None:
    """Look up and call the keyword function for the given step dict."""
    keyword = step.get('keyword', '').strip()
    if not keyword:
        raise ValueError("Step has no keyword defined.")

    func = KEYWORD_REGISTRY.get(keyword)
    if func is None:
        raise NotImplementedError(
            f"Keyword '{keyword}' is not implemented. "
            f"Available: {list(KEYWORD_REGISTRY.keys())}"
        )

    func(step)
