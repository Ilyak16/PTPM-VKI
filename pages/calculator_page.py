import sys
from typing import Union

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

NumberLike = Union[int, float, str]


class CalculatorPage:
    """Page Object for the Simple Calculator web application."""

    URL = "https://zub.formake.ru/"

    _PAGE_HEADING = (By.TAG_NAME, "h1")
    _FIRST_NUMBER_INPUT = (By.CSS_SELECTOR, "input[ng-model='a']")
    _SECOND_NUMBER_INPUT = (By.CSS_SELECTOR, "input[ng-model='b']")
    _INCREMENT_FIRST_BUTTON = (By.CSS_SELECTOR, "button[ng-click='inca()']")
    _DECREMENT_FIRST_BUTTON = (By.CSS_SELECTOR, "button[ng-click='deca()']")
    _INCREMENT_SECOND_BUTTON = (By.CSS_SELECTOR, "button[ng-click='incb()']")
    _DECREMENT_SECOND_BUTTON = (By.CSS_SELECTOR, "button[ng-click='decb()']")
    _OPERATION_SELECT = (By.CSS_SELECTOR, "select[ng-model='operation']")
    _RESULT_LABEL = (By.CSS_SELECTOR, "b.result")

    def __init__(self, driver: WebDriver, timeout: int = 10) -> None:
        """Initialize the page object with a WebDriver instance."""
        self._driver = driver
        self._wait = WebDriverWait(driver, timeout)

    def _find_visible(self, locator: tuple[str, str]) -> WebElement:
        """Wait until the element is visible and return it."""
        return self._wait.until(EC.visibility_of_element_located(locator))

    def _find_clickable(self, locator: tuple[str, str]) -> WebElement:
        """Wait until the element is clickable and return it."""
        return self._wait.until(EC.element_to_be_clickable(locator))

    def _set_input_value(self, locator: tuple[str, str], value: NumberLike) -> None:
        """Clear an AngularJS input using keyboard events and enter a new value."""
        element = self._find_visible(locator)
        select_all_key = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL
        element.send_keys(select_all_key, "a")
        element.send_keys(Keys.BACK_SPACE)
        text = str(value)
        if text:
            element.send_keys(text)

    def _click(self, locator: tuple[str, str]) -> None:
        """Wait for an element to be clickable and click it."""
        self._find_clickable(locator).click()

    def open(self) -> "CalculatorPage":
        """Open the calculator page and wait until it finishes rendering."""
        self._driver.get(self.URL)
        self._find_visible(self._RESULT_LABEL)
        return self

    def get_heading_text(self) -> str:
        """Return the main heading text of the page."""
        return self._find_visible(self._PAGE_HEADING).text

    def enter_first_number(self, value: NumberLike) -> "CalculatorPage":
        """Enter a value into the first operand field (a)."""
        self._set_input_value(self._FIRST_NUMBER_INPUT, value)
        return self

    def enter_second_number(self, value: NumberLike) -> "CalculatorPage":
        """Enter a value into the second operand field (b)."""
        self._set_input_value(self._SECOND_NUMBER_INPUT, value)
        return self

    def get_first_number(self) -> str:
        """Return the current string value of the first operand field (a)."""
        return self._find_visible(self._FIRST_NUMBER_INPUT).get_attribute("value") or ""

    def get_second_number(self) -> str:
        """Return the current string value of the second operand field (b)."""
        return self._find_visible(self._SECOND_NUMBER_INPUT).get_attribute("value") or ""

    def increment_first(self) -> "CalculatorPage":
        """Click the +1 button for the first operand."""
        self._click(self._INCREMENT_FIRST_BUTTON)
        return self

    def decrement_first(self) -> "CalculatorPage":
        """Click the -1 button for the first operand."""
        self._click(self._DECREMENT_FIRST_BUTTON)
        return self

    def increment_second(self) -> "CalculatorPage":
        """Click the +1 button for the second operand."""
        self._click(self._INCREMENT_SECOND_BUTTON)
        return self

    def decrement_second(self) -> "CalculatorPage":
        """Click the -1 button for the second operand."""
        self._click(self._DECREMENT_SECOND_BUTTON)
        return self

    def select_operation(self, operation: str) -> "CalculatorPage":
        """Select an arithmetic operation from the dropdown (+, -, *, /)."""
        select_element = self._find_visible(self._OPERATION_SELECT)
        Select(select_element).select_by_value(operation)
        return self

    def get_selected_operation(self) -> str:
        """Return the currently selected arithmetic operation symbol."""
        select_element = self._find_visible(self._OPERATION_SELECT)
        return Select(select_element).first_selected_option.get_attribute("value") or ""

    def get_available_operations(self) -> list[str]:
        """Return all operation values available in the dropdown."""
        select_element = self._find_visible(self._OPERATION_SELECT)
        return [
            option.get_attribute("value") or ""
            for option in Select(select_element).options
        ]

    def get_full_result_text(self) -> str:
        """Return the full formatted expression and result text."""
        return self._find_visible(self._RESULT_LABEL).text.strip()

    def get_result_value(self) -> str:
        """Return only the calculated result portion after '='."""
        full_text = self.get_full_result_text()
        if "=" not in full_text:
            return full_text
        return full_text.split("=", 1)[1].strip()

    def calculate(
        self, first: NumberLike, second: NumberLike, operation: str
    ) -> str:
        """Enter both operands, select the operation, and return the result value."""
        self.enter_first_number(first)
        self.enter_second_number(second)
        self.select_operation(operation)
        return self.get_result_value()
