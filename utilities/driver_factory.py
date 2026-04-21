"""
driver_factory.py
-----------------
Creates and returns a configured WebDriver instance.
Uses Selenium's built-in selenium-manager (Selenium >= 4.6) to automatically
resolve the correct ChromeDriver for the installed Chrome version on Windows.
"""
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService

from config.config_reader import get_browser, get_implicit_wait, get_page_load_timeout
from utilities.logger import get_logger

log = get_logger('DriverFactory')


class DriverFactory:
    """Singleton-style factory that holds one driver per thread."""

    _driver = None

    @classmethod
    def get_driver(cls):
        if cls._driver is None:
            cls._driver = cls._create_driver()
        return cls._driver

    @classmethod
    def _create_driver(cls):
        browser = get_browser().lower()
        log.info(f"Launching browser: {browser}")

        if browser == 'chrome':
            options = webdriver.ChromeOptions()
            options.add_argument('--start-maximized')
            options.add_argument('--disable-extensions')
            # Selenium >= 4.6 auto-manages chromedriver via selenium-manager
            driver = webdriver.Chrome(options=options)

        elif browser == 'firefox':
            options = webdriver.FirefoxOptions()
            driver = webdriver.Firefox(options=options)

        else:
            raise ValueError(f"Unsupported browser: {browser}")

        driver.implicitly_wait(get_implicit_wait())
        driver.set_page_load_timeout(get_page_load_timeout())
        driver.maximize_window()
        return driver

    @classmethod
    def quit_driver(cls):
        if cls._driver:
            log.info("Closing browser.")
            cls._driver.quit()
            cls._driver = None
