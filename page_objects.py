"""
=============================================================================
  pages/base_page.py
  Base Page Object — shared driver utilities
  PRODIGY INFOTECH — Task-05: E-Commerce Checkout Automation
  Target: https://www.saucedemo.com
  Tool: Playwright (Python)
=============================================================================
"""

from playwright.sync_api import Page, expect
import re


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def navigate(self, url: str):
        self.page.goto(url)
        self.page.wait_for_load_state("networkidle")

    def get_title(self) -> str:
        return self.page.title()

    def get_url(self) -> str:
        return self.page.url

    def screenshot(self, name: str):
        self.page.screenshot(path=f"reports/screenshots/{name}.png", full_page=True)

    def wait_for_url(self, pattern: str, timeout: int = 10000):
        self.page.wait_for_url(re.compile(pattern), timeout=timeout)


# ─────────────────────────────────────────────────────────────
class LoginPage(BasePage):
    URL = "https://www.saucedemo.com"

    # Locators
    USERNAME    = "#user-name"
    PASSWORD    = "#password"
    BTN_LOGIN   = "#login-button"
    ERROR_MSG   = "[data-test='error']"

    def login(self, username: str, password: str):
        self.navigate(self.URL)
        self.page.fill(self.USERNAME, username)
        self.page.fill(self.PASSWORD, password)
        self.page.click(self.BTN_LOGIN)

    def get_error(self) -> str:
        el = self.page.query_selector(self.ERROR_MSG)
        return el.inner_text().strip() if el else ""

    def is_visible_error(self) -> bool:
        return self.page.is_visible(self.ERROR_MSG)


# ─────────────────────────────────────────────────────────────
class InventoryPage(BasePage):
    URL_PATTERN = "/inventory.html"

    ITEM_NAMES     = ".inventory_item_name"
    ITEM_PRICES    = ".inventory_item_price"
    ADD_TO_CART    = lambda self, name: f"[data-test='add-to-cart-{name}']"
    REMOVE_BTN     = lambda self, name: f"[data-test='remove-{name}']"
    CART_BADGE     = ".shopping_cart_badge"
    CART_ICON      = ".shopping_cart_link"
    SORT_DROPDOWN  = "[data-test='product-sort-container']"
    PAGE_TITLE     = ".title"

    def is_loaded(self) -> bool:
        return self.page.is_visible(self.PAGE_TITLE)

    def get_page_title(self) -> str:
        return self.page.inner_text(self.PAGE_TITLE)

    def get_all_product_names(self) -> list[str]:
        return [el.inner_text() for el in self.page.query_selector_all(self.ITEM_NAMES)]

    def get_all_prices(self) -> list[float]:
        raw = [el.inner_text().replace("$", "") for el in self.page.query_selector_all(self.ITEM_PRICES)]
        return [float(p) for p in raw]

    def add_item_by_name(self, item_slug: str):
        """item_slug: e.g. 'sauce-labs-backpack'"""
        self.page.click(self.ADD_TO_CART(item_slug))

    def add_item_by_index(self, index: int):
        buttons = self.page.query_selector_all("[data-test^='add-to-cart']")
        if index < len(buttons):
            buttons[index].click()

    def get_cart_count(self) -> int:
        badge = self.page.query_selector(self.CART_BADGE)
        return int(badge.inner_text()) if badge else 0

    def go_to_cart(self):
        self.page.click(self.CART_ICON)

    def sort_products(self, option: str):
        """option: 'az', 'za', 'lohi', 'hilo'"""
        self.page.select_option(self.SORT_DROPDOWN, option)


# ─────────────────────────────────────────────────────────────
class CartPage(BasePage):
    URL_PATTERN    = "/cart.html"

    CART_ITEMS      = ".cart_item"
    ITEM_NAMES      = ".inventory_item_name"
    ITEM_PRICES     = ".inventory_item_price"
    ITEM_QUANTITIES = ".cart_quantity"
    BTN_CHECKOUT    = "[data-test='checkout']"
    BTN_CONTINUE    = "[data-test='continue-shopping']"
    REMOVE_PREFIX   = "[data-test='remove-"
    PAGE_TITLE      = ".title"

    def is_loaded(self) -> bool:
        return "cart.html" in self.page.url

    def get_page_title(self) -> str:
        return self.page.inner_text(self.PAGE_TITLE)

    def get_cart_item_names(self) -> list[str]:
        return [el.inner_text() for el in self.page.query_selector_all(self.ITEM_NAMES)]

    def get_cart_item_prices(self) -> list[float]:
        raw = [el.inner_text().replace("$", "") for el in self.page.query_selector_all(self.ITEM_PRICES)]
        return [float(p) for p in raw]

    def get_item_count(self) -> int:
        return len(self.page.query_selector_all(self.CART_ITEMS))

    def remove_item(self, item_slug: str):
        self.page.click(f"{self.REMOVE_PREFIX}{item_slug}']")

    def proceed_to_checkout(self):
        self.page.click(self.BTN_CHECKOUT)

    def continue_shopping(self):
        self.page.click(self.BTN_CONTINUE)


# ─────────────────────────────────────────────────────────────
class CheckoutInfoPage(BasePage):
    URL_PATTERN = "/checkout-step-one.html"

    FIELD_FIRST_NAME = "[data-test='firstName']"
    FIELD_LAST_NAME  = "[data-test='lastName']"
    FIELD_ZIP        = "[data-test='postalCode']"
    BTN_CONTINUE     = "[data-test='continue']"
    BTN_CANCEL       = "[data-test='cancel']"
    ERROR_MSG        = "[data-test='error']"
    PAGE_TITLE       = ".title"

    def is_loaded(self) -> bool:
        return "checkout-step-one" in self.page.url

    def get_page_title(self) -> str:
        return self.page.inner_text(self.PAGE_TITLE)

    def fill_info(self, first: str, last: str, zip_code: str):
        self.page.fill(self.FIELD_FIRST_NAME, first)
        self.page.fill(self.FIELD_LAST_NAME, last)
        self.page.fill(self.FIELD_ZIP, zip_code)

    def continue_checkout(self):
        self.page.click(self.BTN_CONTINUE)

    def cancel(self):
        self.page.click(self.BTN_CANCEL)

    def get_error(self) -> str:
        el = self.page.query_selector(self.ERROR_MSG)
        return el.inner_text().strip() if el else ""

    def is_error_visible(self) -> bool:
        return self.page.is_visible(self.ERROR_MSG)


# ─────────────────────────────────────────────────────────────
class CheckoutOverviewPage(BasePage):
    URL_PATTERN = "/checkout-step-two.html"

    ITEM_NAMES    = ".inventory_item_name"
    ITEM_PRICES   = ".inventory_item_price"
    ITEM_TOTAL    = ".summary_subtotal_label"
    TAX_LABEL     = ".summary_tax_label"
    TOTAL_LABEL   = ".summary_total_label"
    BTN_FINISH    = "[data-test='finish']"
    BTN_CANCEL    = "[data-test='cancel']"
    PAYMENT_INFO  = ".summary_value_label"
    PAGE_TITLE    = ".title"

    def is_loaded(self) -> bool:
        return "checkout-step-two" in self.page.url

    def get_page_title(self) -> str:
        return self.page.inner_text(self.PAGE_TITLE)

    def get_item_total(self) -> str:
        return self.page.inner_text(self.ITEM_TOTAL)

    def get_tax(self) -> str:
        return self.page.inner_text(self.TAX_LABEL)

    def get_total(self) -> str:
        return self.page.inner_text(self.TOTAL_LABEL)

    def get_item_names(self) -> list[str]:
        return [el.inner_text() for el in self.page.query_selector_all(self.ITEM_NAMES)]

    def get_item_prices(self) -> list[float]:
        raw = [el.inner_text().replace("$", "") for el in self.page.query_selector_all(self.ITEM_PRICES)]
        return [float(p) for p in raw]

    def finish_order(self):
        self.page.click(self.BTN_FINISH)

    def cancel_order(self):
        self.page.click(self.BTN_CANCEL)


# ─────────────────────────────────────────────────────────────
class OrderConfirmationPage(BasePage):
    URL_PATTERN = "/checkout-complete.html"

    SUCCESS_HEADER  = ".complete-header"
    SUCCESS_TEXT    = ".complete-text"
    SUCCESS_IMAGE   = ".pony_express"
    BTN_BACK_HOME   = "[data-test='back-to-products']"
    PAGE_TITLE      = ".title"

    EXPECTED_HEADER = "Thank you for your order!"

    def is_loaded(self) -> bool:
        return "checkout-complete" in self.page.url

    def get_page_title(self) -> str:
        return self.page.inner_text(self.PAGE_TITLE)

    def get_success_header(self) -> str:
        return self.page.inner_text(self.SUCCESS_HEADER)

    def get_success_text(self) -> str:
        return self.page.inner_text(self.SUCCESS_TEXT)

    def is_success_image_visible(self) -> bool:
        return self.page.is_visible(self.SUCCESS_IMAGE)

    def back_to_products(self):
        self.page.click(self.BTN_BACK_HOME)

    def is_order_confirmed(self) -> bool:
        return self.EXPECTED_HEADER in self.get_success_header()
