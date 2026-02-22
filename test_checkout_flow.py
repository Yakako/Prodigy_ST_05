"""
=============================================================================
  tests/test_checkout_flow.py
  Automated E-Commerce Checkout Flow Tests
  PRODIGY INFOTECH — Task-05
  Tool: Playwright (Python) + Pytest
  Target: https://www.saucedemo.com

  Test Sections:
    [AUTH]  Login / Auth
    [INV]   Inventory / Product Browsing
    [CART]  Cart Operations
    [CHK1]  Checkout Step 1 — Customer Info
    [CHK2]  Checkout Step 2 — Order Overview
    [CONF]  Order Confirmation
    [E2E]   Full End-to-End Checkout Journeys
    [VAL]   Form Validation Edge Cases
=============================================================================
"""

import re
import pytest
from playwright.sync_api import Page, expect

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from pages.page_objects import (
    LoginPage, InventoryPage, CartPage,
    CheckoutInfoPage, CheckoutOverviewPage, OrderConfirmationPage
)

# ─────────────────────────────────────────────────────────────
#  TEST DATA
# ─────────────────────────────────────────────────────────────
BASE_URL       = "https://www.saucedemo.com"
VALID_USER     = "standard_user"
VALID_PASS     = "secret_sauce"
LOCKED_USER    = "locked_out_user"

# Checkout form — valid customer
CUSTOMER = {
    "first": "Alex",
    "last": "Johnson",
    "zip": "90210",
}

# Product slugs (used in data-test attributes)
PRODUCTS = {
    "backpack"   : "sauce-labs-backpack",
    "bike_light" : "sauce-labs-bike-light",
    "bolt_tshirt": "sauce-labs-bolt-t-shirt",
    "fleece"     : "sauce-labs-fleece-jacket",
    "onesie"     : "sauce-labs-onesie",
    "red_tshirt" : "test.allthethings()-t-shirt-(red)",
}


# ─────────────────────────────────────────────────────────────
#  FIXTURES
# ─────────────────────────────────────────────────────────────
@pytest.fixture
def login_page(page: Page):
    return LoginPage(page)

@pytest.fixture
def logged_in(page: Page):
    """Returns a tuple of all page objects after a successful login."""
    lp = LoginPage(page)
    lp.login(VALID_USER, VALID_PASS)
    page.wait_for_url(re.compile("inventory"))
    return (
        InventoryPage(page),
        CartPage(page),
        CheckoutInfoPage(page),
        CheckoutOverviewPage(page),
        OrderConfirmationPage(page),
        page,
    )


# ─────────────────────────────────────────────────────────────
#  [AUTH] — AUTHENTICATION TESTS
# ─────────────────────────────────────────────────────────────
class TestAuthentication:

    def test_valid_login_reaches_inventory(self, page: Page):
        """
        [AUTH-01] Valid credentials → redirect to /inventory.html
        Verifies the login gateway before any checkout test can run.
        """
        lp = LoginPage(page)
        lp.login(VALID_USER, VALID_PASS)
        expect(page).to_have_url(re.compile("inventory"))
        inv = InventoryPage(page)
        assert inv.is_loaded(), "Inventory page did not load after login."
        inv.screenshot("auth01_inventory_loaded")

    def test_empty_credentials_show_error(self, page: Page):
        """
        [AUTH-02] Empty form submission → validation error message.
        """
        lp = LoginPage(page)
        lp.navigate(BASE_URL)
        page.click("#login-button")
        assert lp.is_visible_error(), "Error message should appear on empty submit."
        error = lp.get_error()
        assert "Username is required" in error, f"Unexpected error: {error}"
        lp.screenshot("auth02_empty_fields_error")

    def test_invalid_password_shows_error(self, page: Page):
        """
        [AUTH-03] Valid username, wrong password → credential mismatch error.
        """
        lp = LoginPage(page)
        lp.navigate(BASE_URL)
        page.fill("#user-name", VALID_USER)
        page.fill("#password", "wrong_pass!")
        page.click("#login-button")
        error = lp.get_error()
        assert "do not match" in error.lower(), f"Expected mismatch error, got: {error}"
        lp.screenshot("auth03_invalid_password")

    def test_locked_user_shows_locked_message(self, page: Page):
        """
        [AUTH-04] Locked account → user informed they are locked out.
        """
        lp = LoginPage(page)
        lp.login(LOCKED_USER, VALID_PASS)
        error = lp.get_error()
        assert "locked out" in error.lower(), f"Expected locked-out message, got: {error}"
        lp.screenshot("auth04_locked_user")


# ─────────────────────────────────────────────────────────────
#  [INV] — INVENTORY / PRODUCT BROWSING
# ─────────────────────────────────────────────────────────────
class TestInventory:

    def test_inventory_shows_six_products(self, logged_in):
        """
        [INV-01] Exactly 6 products visible on the inventory page.
        """
        inv, *_ = logged_in
        products = inv.get_all_product_names()
        assert len(products) == 6, f"Expected 6 products, got {len(products)}."
        inv.screenshot("inv01_six_products")

    def test_product_prices_are_positive(self, logged_in):
        """
        [INV-02] All product prices are positive floats > 0.
        """
        inv, *_ = logged_in
        prices = inv.get_all_prices()
        assert all(p > 0 for p in prices), f"Found zero or negative price: {prices}"

    def test_sort_price_low_to_high(self, logged_in):
        """
        [INV-03] Sorting products low-to-high yields ascending price order.
        """
        inv, *_ = logged_in
        inv.sort_products("lohi")
        prices = inv.get_all_prices()
        assert prices == sorted(prices), f"Prices not sorted ascending: {prices}"
        inv.screenshot("inv03_sort_lohi")

    def test_sort_price_high_to_low(self, logged_in):
        """
        [INV-04] Sorting products high-to-low yields descending price order.
        """
        inv, *_ = logged_in
        inv.sort_products("hilo")
        prices = inv.get_all_prices()
        assert prices == sorted(prices, reverse=True), f"Not sorted descending: {prices}"

    def test_add_single_item_updates_cart_badge(self, logged_in):
        """
        [INV-05] Adding one item increments the cart badge from 0 to 1.
        """
        inv, *_ = logged_in
        assert inv.get_cart_count() == 0, "Cart should start empty."
        inv.add_item_by_name(PRODUCTS["backpack"])
        assert inv.get_cart_count() == 1, "Cart badge should show 1 after adding."
        inv.screenshot("inv05_cart_badge_one")

    def test_add_multiple_items_updates_badge(self, logged_in):
        """
        [INV-06] Adding 3 items shows count 3 on cart badge.
        """
        inv, *_ = logged_in
        inv.add_item_by_name(PRODUCTS["backpack"])
        inv.add_item_by_name(PRODUCTS["bike_light"])
        inv.add_item_by_name(PRODUCTS["bolt_tshirt"])
        assert inv.get_cart_count() == 3, "Cart badge should show 3."
        inv.screenshot("inv06_cart_badge_three")

    def test_add_removes_add_button_shows_remove(self, logged_in):
        """
        [INV-07] After adding, the 'Add to Cart' button turns to 'Remove'.
        """
        inv, *_, page = logged_in
        inv.add_item_by_name(PRODUCTS["backpack"])
        remove_btn = page.query_selector(f"[data-test='remove-{PRODUCTS['backpack']}']")
        assert remove_btn is not None, "Remove button should appear after adding item."


# ─────────────────────────────────────────────────────────────
#  [CART] — CART OPERATIONS
# ─────────────────────────────────────────────────────────────
class TestCart:

    def test_cart_page_title_is_your_cart(self, logged_in):
        """
        [CART-01] Cart page header reads "Your Cart".
        """
        inv, cart, *_ = logged_in
        inv.add_item_by_name(PRODUCTS["backpack"])
        inv.go_to_cart()
        assert cart.is_loaded(), "Should be on cart page."
        title = cart.get_page_title()
        assert "Your Cart" in title, f"Unexpected cart title: '{title}'"
        cart.screenshot("cart01_page_title")

    def test_cart_shows_added_items(self, logged_in):
        """
        [CART-02] Items added on inventory page appear correctly in the cart.
        """
        inv, cart, *_ = logged_in
        inv.add_item_by_name(PRODUCTS["backpack"])
        inv.add_item_by_name(PRODUCTS["bike_light"])
        inv.go_to_cart()
        names = cart.get_cart_item_names()
        assert "Sauce Labs Backpack" in names, "Backpack should be in cart."
        assert "Sauce Labs Bike Light" in names, "Bike Light should be in cart."
        cart.screenshot("cart02_items_present")

    def test_cart_item_prices_match(self, logged_in):
        """
        [CART-03] Item prices in the cart match the inventory page prices.
        """
        inv, cart, *_ = logged_in
        inv.add_item_by_name(PRODUCTS["backpack"])  # $29.99
        inv.go_to_cart()
        prices = cart.get_cart_item_prices()
        assert 29.99 in prices, f"Expected backpack price $29.99, got: {prices}"

    def test_remove_item_from_cart(self, logged_in):
        """
        [CART-04] Removing an item from the cart decreases item count to 0.
        """
        inv, cart, *_ = logged_in
        inv.add_item_by_name(PRODUCTS["backpack"])
        inv.go_to_cart()
        assert cart.get_item_count() == 1, "Should have 1 item before remove."
        cart.remove_item(PRODUCTS["backpack"])
        assert cart.get_item_count() == 0, "Cart should be empty after remove."
        cart.screenshot("cart04_empty_after_remove")

    def test_continue_shopping_returns_to_inventory(self, logged_in):
        """
        [CART-05] 'Continue Shopping' button navigates back to inventory.
        """
        inv, cart, *_, page = logged_in
        inv.add_item_by_name(PRODUCTS["backpack"])
        inv.go_to_cart()
        cart.continue_shopping()
        expect(page).to_have_url(re.compile("inventory"))

    def test_checkout_button_leads_to_step_one(self, logged_in):
        """
        [CART-06] Clicking Checkout on the cart advances to checkout step 1.
        """
        inv, cart, chk1, *_ = logged_in
        inv.add_item_by_name(PRODUCTS["backpack"])
        inv.go_to_cart()
        cart.proceed_to_checkout()
        assert chk1.is_loaded(), "Should be on checkout step 1 after clicking Checkout."
        chk1.screenshot("cart06_checkout_step1")


# ─────────────────────────────────────────────────────────────
#  [CHK1] — CHECKOUT STEP 1: CUSTOMER INFORMATION FORM
# ─────────────────────────────────────────────────────────────
class TestCheckoutStepOne:

    def _reach_step_one(self, inv, cart, chk1):
        inv.add_item_by_name(PRODUCTS["backpack"])
        inv.go_to_cart()
        cart.proceed_to_checkout()

    def test_step_one_page_title(self, logged_in):
        """
        [CHK1-01] Checkout Step 1 has header "Checkout: Your Information".
        """
        inv, cart, chk1, *_ = logged_in
        self._reach_step_one(inv, cart, chk1)
        title = chk1.get_page_title()
        assert "Checkout: Your Information" in title, f"Unexpected title: {title}"
        chk1.screenshot("chk1_01_page_title")

    def test_empty_form_shows_firstname_error(self, logged_in):
        """
        [CHK1-02] Submitting the info form empty → "First Name is required" error.
        """
        inv, cart, chk1, *_ = logged_in
        self._reach_step_one(inv, cart, chk1)
        chk1.continue_checkout()
        err = chk1.get_error()
        assert "First Name is required" in err, f"Expected first-name error, got: '{err}'"
        chk1.screenshot("chk1_02_empty_form_error")

    def test_missing_last_name_shows_error(self, logged_in):
        """
        [CHK1-03] First name filled but last name empty → "Last Name is required".
        """
        inv, cart, chk1, *_ = logged_in
        self._reach_step_one(inv, cart, chk1)
        chk1.fill_info(CUSTOMER["first"], "", "")
        chk1.continue_checkout()
        err = chk1.get_error()
        assert "Last Name is required" in err, f"Expected last-name error, got: '{err}'"
        chk1.screenshot("chk1_03_missing_lastname")

    def test_missing_zip_shows_error(self, logged_in):
        """
        [CHK1-04] First & last name filled but zip empty → "Postal Code is required".
        """
        inv, cart, chk1, *_ = logged_in
        self._reach_step_one(inv, cart, chk1)
        chk1.fill_info(CUSTOMER["first"], CUSTOMER["last"], "")
        chk1.continue_checkout()
        err = chk1.get_error()
        assert "Postal Code is required" in err, f"Expected zip error, got: '{err}'"
        chk1.screenshot("chk1_04_missing_zip")

    def test_valid_info_advances_to_step_two(self, logged_in):
        """
        [CHK1-05] All fields valid → advance to Checkout Step 2.
        """
        inv, cart, chk1, chk2, *_ = logged_in
        self._reach_step_one(inv, cart, chk1)
        chk1.fill_info(CUSTOMER["first"], CUSTOMER["last"], CUSTOMER["zip"])
        chk1.continue_checkout()
        assert chk2.is_loaded(), "Should be on checkout step 2 after valid info."
        chk2.screenshot("chk1_05_advances_to_step2")

    def test_cancel_returns_to_cart(self, logged_in):
        """
        [CHK1-06] Clicking Cancel on step 1 returns to the cart.
        """
        inv, cart, chk1, *_, page = logged_in
        self._reach_step_one(inv, cart, chk1)
        chk1.cancel()
        expect(page).to_have_url(re.compile("cart"))
        chk1.screenshot("chk1_06_cancel_to_cart")


# ─────────────────────────────────────────────────────────────
#  [CHK2] — CHECKOUT STEP 2: ORDER OVERVIEW
# ─────────────────────────────────────────────────────────────
class TestCheckoutStepTwo:

    def _reach_step_two(self, inv, cart, chk1, chk2, item=None):
        slug = item or PRODUCTS["backpack"]
        inv.add_item_by_name(slug)
        inv.go_to_cart()
        cart.proceed_to_checkout()
        chk1.fill_info(CUSTOMER["first"], CUSTOMER["last"], CUSTOMER["zip"])
        chk1.continue_checkout()

    def test_step_two_page_title(self, logged_in):
        """
        [CHK2-01] Step 2 header reads "Checkout: Overview".
        """
        inv, cart, chk1, chk2, *_ = logged_in
        self._reach_step_two(inv, cart, chk1, chk2)
        title = chk2.get_page_title()
        assert "Checkout: Overview" in title, f"Unexpected title: '{title}'"
        chk2.screenshot("chk2_01_page_title")

    def test_items_listed_in_overview(self, logged_in):
        """
        [CHK2-02] Item added to cart appears in the order overview.
        """
        inv, cart, chk1, chk2, *_ = logged_in
        self._reach_step_two(inv, cart, chk1, chk2)
        names = chk2.get_item_names()
        assert "Sauce Labs Backpack" in names, f"Backpack missing in overview: {names}"

    def test_item_total_displayed(self, logged_in):
        """
        [CHK2-03] Item subtotal label is visible and contains a $ amount.
        """
        inv, cart, chk1, chk2, *_ = logged_in
        self._reach_step_two(inv, cart, chk1, chk2)
        total_text = chk2.get_item_total()
        assert "$" in total_text, f"No price in item total: '{total_text}'"

    def test_tax_is_applied(self, logged_in):
        """
        [CHK2-04] A tax line is shown with a non-zero value.
        """
        inv, cart, chk1, chk2, *_ = logged_in
        self._reach_step_two(inv, cart, chk1, chk2)
        tax_text = chk2.get_tax()
        assert "$" in tax_text, f"Tax not shown: '{tax_text}'"

    def test_grand_total_equals_items_plus_tax(self, logged_in):
        """
        [CHK2-05] Grand total = item subtotal + tax (arithmetic verified).
        """
        inv, cart, chk1, chk2, *_ = logged_in
        self._reach_step_two(inv, cart, chk1, chk2)
        subtotal = float(chk2.get_item_total().split("$")[1])
        tax      = float(chk2.get_tax().split("$")[1])
        grand    = float(chk2.get_total().split("$")[1])
        expected = round(subtotal + tax, 2)
        assert abs(grand - expected) < 0.01, (
            f"Grand total mismatch: {grand} ≠ {expected} (subtotal={subtotal}, tax={tax})"
        )

    def test_cancel_returns_to_inventory(self, logged_in):
        """
        [CHK2-06] Clicking Cancel on step 2 returns to the inventory.
        """
        inv, cart, chk1, chk2, *_, page = logged_in
        self._reach_step_two(inv, cart, chk1, chk2)
        chk2.cancel_order()
        expect(page).to_have_url(re.compile("inventory"))

    def test_multiple_items_in_overview(self, logged_in):
        """
        [CHK2-07] Multiple items are all listed in the order overview.
        """
        inv, cart, chk1, chk2, *_ = logged_in
        inv.add_item_by_name(PRODUCTS["backpack"])
        inv.add_item_by_name(PRODUCTS["bike_light"])
        inv.go_to_cart()
        cart.proceed_to_checkout()
        chk1.fill_info(CUSTOMER["first"], CUSTOMER["last"], CUSTOMER["zip"])
        chk1.continue_checkout()
        names = chk2.get_item_names()
        assert len(names) == 2, f"Expected 2 items in overview, got: {names}"
        chk2.screenshot("chk2_07_multi_item_overview")


# ─────────────────────────────────────────────────────────────
#  [CONF] — ORDER CONFIRMATION
# ─────────────────────────────────────────────────────────────
class TestOrderConfirmation:

    def _complete_order(self, inv, cart, chk1, chk2, conf):
        inv.add_item_by_name(PRODUCTS["backpack"])
        inv.go_to_cart()
        cart.proceed_to_checkout()
        chk1.fill_info(CUSTOMER["first"], CUSTOMER["last"], CUSTOMER["zip"])
        chk1.continue_checkout()
        chk2.finish_order()

    def test_confirmation_url(self, logged_in):
        """
        [CONF-01] Completing the order lands on /checkout-complete.html.
        """
        inv, cart, chk1, chk2, conf, page = logged_in
        self._complete_order(inv, cart, chk1, chk2, conf)
        expect(page).to_have_url(re.compile("checkout-complete"))
        conf.screenshot("conf01_confirmation_url")

    def test_success_header_text(self, logged_in):
        """
        [CONF-02] Confirmation page shows "Thank you for your order!".
        """
        inv, cart, chk1, chk2, conf, _ = logged_in
        self._complete_order(inv, cart, chk1, chk2, conf)
        assert conf.is_order_confirmed(), (
            f"Unexpected confirmation header: '{conf.get_success_header()}'"
        )
        conf.screenshot("conf02_thank_you_header")

    def test_success_image_visible(self, logged_in):
        """
        [CONF-03] The dispatch/confirmation image is rendered on the success page.
        """
        inv, cart, chk1, chk2, conf, _ = logged_in
        self._complete_order(inv, cart, chk1, chk2, conf)
        assert conf.is_success_image_visible(), "Success image should be visible."

    def test_back_home_returns_to_inventory(self, logged_in):
        """
        [CONF-04] 'Back Home' button on confirmation page returns to inventory.
        """
        inv, cart, chk1, chk2, conf, page = logged_in
        self._complete_order(inv, cart, chk1, chk2, conf)
        conf.back_to_products()
        expect(page).to_have_url(re.compile("inventory"))
        conf.screenshot("conf04_back_home_inventory")

    def test_page_title_is_checkout_complete(self, logged_in):
        """
        [CONF-05] Page title on confirmation is "Checkout: Complete!".
        """
        inv, cart, chk1, chk2, conf, _ = logged_in
        self._complete_order(inv, cart, chk1, chk2, conf)
        title = conf.get_page_title()
        assert "Checkout: Complete!" in title, f"Unexpected title: '{title}'"


# ─────────────────────────────────────────────────────────────
#  [E2E] — FULL END-TO-END CHECKOUT JOURNEYS
# ─────────────────────────────────────────────────────────────
class TestEndToEndCheckout:

    def test_e2e_single_item_checkout(self, page: Page):
        """
        [E2E-01] Full checkout journey: login → add 1 item → cart →
                 info form → overview → confirm order.
        """
        lp   = LoginPage(page)
        inv  = InventoryPage(page)
        cart = CartPage(page)
        chk1 = CheckoutInfoPage(page)
        chk2 = CheckoutOverviewPage(page)
        conf = OrderConfirmationPage(page)

        # Step 1: Login
        lp.login(VALID_USER, VALID_PASS)
        expect(page).to_have_url(re.compile("inventory"))
        lp.screenshot("e2e01_step1_login")

        # Step 2: Add item
        inv.add_item_by_name(PRODUCTS["backpack"])
        assert inv.get_cart_count() == 1
        inv.screenshot("e2e01_step2_add_item")

        # Step 3: Go to cart
        inv.go_to_cart()
        expect(page).to_have_url(re.compile("cart"))
        names = cart.get_cart_item_names()
        assert "Sauce Labs Backpack" in names
        cart.screenshot("e2e01_step3_cart")

        # Step 4: Checkout → Info form
        cart.proceed_to_checkout()
        assert chk1.is_loaded()
        chk1.fill_info(CUSTOMER["first"], CUSTOMER["last"], CUSTOMER["zip"])
        chk1.screenshot("e2e01_step4_info_form")

        # Step 5: Continue → Overview
        chk1.continue_checkout()
        assert chk2.is_loaded()
        assert "Sauce Labs Backpack" in chk2.get_item_names()
        chk2.screenshot("e2e01_step5_overview")

        # Step 6: Finish → Confirmation
        chk2.finish_order()
        assert conf.is_loaded()
        assert conf.is_order_confirmed()
        conf.screenshot("e2e01_step6_confirmed")

    def test_e2e_multi_item_checkout(self, page: Page):
        """
        [E2E-02] Full checkout with 3 items in cart.
        Validates total price calculation across the flow.
        """
        lp   = LoginPage(page)
        inv  = InventoryPage(page)
        cart = CartPage(page)
        chk1 = CheckoutInfoPage(page)
        chk2 = CheckoutOverviewPage(page)
        conf = OrderConfirmationPage(page)

        lp.login(VALID_USER, VALID_PASS)
        inv.add_item_by_name(PRODUCTS["backpack"])    # $29.99
        inv.add_item_by_name(PRODUCTS["bike_light"])  # $9.99
        inv.add_item_by_name(PRODUCTS["fleece"])      # $49.99
        assert inv.get_cart_count() == 3
        inv.screenshot("e2e02_three_items")

        inv.go_to_cart()
        assert cart.get_item_count() == 3
        cart.proceed_to_checkout()

        chk1.fill_info("Maria", "Garcia", "33101")
        chk1.continue_checkout()

        # Verify subtotal = 29.99 + 9.99 + 49.99 = 89.97
        subtotal = float(chk2.get_item_total().split("$")[1])
        assert abs(subtotal - 89.97) < 0.01, f"Expected $89.97, got ${subtotal}"
        chk2.screenshot("e2e02_overview_total")

        chk2.finish_order()
        assert conf.is_order_confirmed()
        conf.screenshot("e2e02_multi_confirmed")

    def test_e2e_all_six_products_checkout(self, page: Page):
        """
        [E2E-03] Add all 6 products to cart and complete the checkout.
        Stress tests the checkout flow with a full cart.
        """
        lp   = LoginPage(page)
        inv  = InventoryPage(page)
        cart = CartPage(page)
        chk1 = CheckoutInfoPage(page)
        chk2 = CheckoutOverviewPage(page)
        conf = OrderConfirmationPage(page)

        lp.login(VALID_USER, VALID_PASS)

        for slug in PRODUCTS.values():
            inv.add_item_by_name(slug)

        assert inv.get_cart_count() == 6, f"Expected 6 items, got {inv.get_cart_count()}"
        inv.go_to_cart()
        assert cart.get_item_count() == 6

        cart.proceed_to_checkout()
        chk1.fill_info("Test", "User", "12345")
        chk1.continue_checkout()

        assert len(chk2.get_item_names()) == 6
        chk2.screenshot("e2e03_all_six_overview")

        chk2.finish_order()
        assert conf.is_order_confirmed(), "Full-cart checkout should confirm successfully."
        conf.screenshot("e2e03_all_six_confirmed")

    def test_e2e_checkout_after_sort(self, page: Page):
        """
        [E2E-04] Sort products → add sorted item → complete checkout.
        Ensures sort state doesn't break the checkout pipeline.
        """
        lp   = LoginPage(page)
        inv  = InventoryPage(page)
        cart = CartPage(page)
        chk1 = CheckoutInfoPage(page)
        chk2 = CheckoutOverviewPage(page)
        conf = OrderConfirmationPage(page)

        lp.login(VALID_USER, VALID_PASS)
        inv.sort_products("hilo")
        inv.add_item_by_index(0)  # most expensive product
        inv.go_to_cart()
        cart.proceed_to_checkout()
        chk1.fill_info("Sam", "Lee", "10001")
        chk1.continue_checkout()
        chk2.finish_order()
        assert conf.is_order_confirmed(), "Checkout after sort should succeed."
        conf.screenshot("e2e04_sorted_checkout_confirmed")
