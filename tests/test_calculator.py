import os
import unittest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from pages.calculator_page import CalculatorPage

screenshots_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "screenshots")
os.makedirs(screenshots_dir, exist_ok=True)

def _build_chrome_options() -> Options:
    options = Options()
    if os.getenv("HEADLESS", "0") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    return options


class TestSimpleCalculator(unittest.TestCase):
    """UI tests for the Simple Calculator web app using Page Object Model."""    
    def setUp(self) -> None:
        self.driver = webdriver.Chrome(options=_build_chrome_options())
        self.page = CalculatorPage(self.driver).open()

    def tearDown(self) -> None:
        self.driver.quit()

    def test_initial_state(self) -> None:
        self.assertEqual(self.page.get_heading_text(), "AngularJS calculator")
        self.assertEqual(self.page.get_first_number(), "0")
        self.assertEqual(self.page.get_second_number(), "0")
        self.assertEqual(self.page.get_selected_operation(), "+")
        self.assertEqual(self.page.get_available_operations(), ["+", "-", "*", "/"])
        self.assertNotIn("**", self.page.get_available_operations())
        self.assertEqual(self.page.get_full_result_text(), "0 + 0 = 0")
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))

    def test_addition(self) -> None:
        cases = [
            (12, 8, "20"),
            (-5, 3, "-2"),
            (-7, -3, "-10"),
            (0, 15, "15"),
        ]
        for first, second, expected in cases:
            with self.subTest(first=first, second=second):
                self.assertEqual(self.page.calculate(first, second, "+"), expected)
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))

    def test_subtraction(self) -> None:
        cases = [
            (15, 7, "8"),
            (3, 10, "-7"),
            (5, -3, "8"),
            (0, 0, "0"),
        ]
        for first, second, expected in cases:
            with self.subTest(first=first, second=second):
                self.assertEqual(self.page.calculate(first, second, "-"), expected)
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))

    def test_multiplication(self) -> None:
        cases = [
            (6, 7, "42"),
            (99, 0, "0"),
            (-4, -5, "20"),
            (-4, 5, "-20"),
        ]
        for first, second, expected in cases:
            with self.subTest(first=first, second=second):
                self.assertEqual(self.page.calculate(first, second, "*"), expected)
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))

    def test_division(self) -> None:
        cases = [
            (20, 4, "5"),
            (5, 2, "2.5"),
            (-9, 3, "-3"),
            (0, 5, "0"),
        ]
        for first, second, expected in cases:
            with self.subTest(first=first, second=second):
                self.assertEqual(self.page.calculate(first, second, "/"), expected)
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))

    def test_increment_and_decrement_buttons(self) -> None:
        self.page.increment_first().increment_first()
        self.assertEqual(self.page.get_first_number(), "2")
        self.assertEqual(self.page.get_result_value(), "2")

        self.page.decrement_first()
        self.assertEqual(self.page.get_first_number(), "1")
        self.assertEqual(self.page.get_result_value(), "1")

        self.page.increment_second().increment_second().increment_second()
        self.page.decrement_second()
        self.assertEqual(self.page.get_second_number(), "2")
        self.assertEqual(self.page.get_full_result_text(), "1 + 2 = 3")

        self.page.enter_first_number(0).decrement_first()
        self.assertEqual(self.page.get_first_number(), "-1")
        self.assertEqual(self.page.get_full_result_text(), "-1 + 2 = 1")
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))

    def test_floating_point_numbers(self) -> None:
        cases = [
            (1.5, 2.25, "+", "3.75"),
            (5.5, 2.2, "-", "3.3"),
            (0.5, 0.2, "*", "0.1"),
            (7.5, 2.5, "/", "3"),
        ]
        for first, second, op, expected in cases:
            with self.subTest(first=first, second=second, op=op):
                self.assertEqual(self.page.calculate(first, second, op), expected)
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))

    def test_boundary_values(self) -> None:
        self.assertEqual(
            self.page.calculate(1000000, 1000000, "*"), "1000000000000"
        )
        self.assertEqual(
            self.page.calculate(-999999, 999999, "+"), "0"
        )
        self.assertEqual(self.page.calculate("", 5, "+"), "5")
        self.assertEqual(self.page.get_full_result_text(), "0 + 5 = 5")
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))

    def test_division_by_zero(self) -> None:
        cases = [
            (5, "5 / 0 = null"),
            (-5, "-5 / 0 = null"),
            (0, "0 / 0 = null"),
        ]
        for first, expected_full_text in cases:
            with self.subTest(first=first):
                self.page.calculate(first, 0, "/")
                self.assertEqual(self.page.get_full_result_text(), expected_full_text)
                self.assertEqual(self.page.get_result_value(), "null")
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))

    def test_invalid_non_numeric_input(self) -> None:
        self.page.calculate("abc", 2, "+")
        self.assertEqual(self.page.get_full_result_text(), "null + 2 = null")
        self.assertEqual(self.page.get_result_value(), "null")
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))

    def test_full_expression_display(self) -> None:
        self.page.enter_first_number(8).enter_second_number(3).select_operation("*")
        self.assertEqual(self.page.get_full_result_text(), "8 * 3 = 24")
        self.driver.save_screenshot(os.path.join(screenshots_dir, f"{self._testMethodName}.png"))


if __name__ == "__main__":
    unittest.main()
