# 🛒 Automated E-Commerce Checkout Flow Tests
### Prodigy Infotech — Task-05

> Automates the full e-commerce purchase journey on [SauceDemo](https://www.saucedemo.com) using **Playwright (Python)** + **Pytest**, with Page Object Model architecture.

---

## 📁 Project Structure

```
checkout_suite/
│
├── pages/
│   └── page_objects.py         # Page Object Models for every page
│
├── tests/
│   └── test_checkout_flow.py   # All 35 test cases
│
├── reports/
│   ├── checkout_report.html    # Auto-generated HTML report
│   └── screenshots/            # Auto-captured screenshots per step
│
├── conftest.py                 # Pytest hooks and Playwright setup
├── pytest.ini                  # Pytest + Playwright configuration
├── requirements.txt            # Dependencies
└── README.md                   # This file
```

---

## ⚙️ Setup

### 1. Install Dependencies
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

---

## ▶️ Running Tests

```bash
# Run all tests
pytest

# Run only E2E tests
pytest -k "e2e"

# Run specific section
pytest -k "Auth"
pytest -k "Cart"
pytest -k "Checkout"
pytest -k "Confirmation"

# Run with visible browser (not headless)
pytest --headed

# Run with slow-mo to see steps
pytest --headed --slowmo=500

# Run in parallel
pytest -n 4

# Generate full HTML report
pytest --html=reports/checkout_report.html --self-contained-html
```

---

## 🧪 Test Case Summary (35 Tests)

### [AUTH] Authentication — 4 tests
| ID | Test | Expected |
|---|---|---|
| AUTH-01 | Valid login | Redirect to /inventory.html |
| AUTH-02 | Empty form submit | "Username is required" error |
| AUTH-03 | Invalid password | Credential mismatch error |
| AUTH-04 | Locked user | "Locked out" message |

### [INV] Inventory / Products — 7 tests
| ID | Test | Expected |
|---|---|---|
| INV-01 | Product count | Exactly 6 products shown |
| INV-02 | Price validation | All prices > $0 |
| INV-03 | Sort low→high | Prices ascending |
| INV-04 | Sort high→low | Prices descending |
| INV-05 | Add 1 item | Cart badge = 1 |
| INV-06 | Add 3 items | Cart badge = 3 |
| INV-07 | Add button → Remove | Button label changes |

### [CART] Shopping Cart — 6 tests
| ID | Test | Expected |
|---|---|---|
| CART-01 | Cart page title | "Your Cart" |
| CART-02 | Items in cart | Correct items shown |
| CART-03 | Prices match | Cart price = inventory price |
| CART-04 | Remove item | Cart empties |
| CART-05 | Continue shopping | Back to inventory |
| CART-06 | Checkout button | Advance to step 1 |

### [CHK1] Checkout Step 1 — Info Form — 6 tests
| ID | Test | Expected |
|---|---|---|
| CHK1-01 | Page title | "Checkout: Your Information" |
| CHK1-02 | Empty form | "First Name is required" |
| CHK1-03 | Missing last name | "Last Name is required" |
| CHK1-04 | Missing zip | "Postal Code is required" |
| CHK1-05 | Valid form | Advance to step 2 |
| CHK1-06 | Cancel | Return to cart |

### [CHK2] Checkout Step 2 — Overview — 7 tests
| ID | Test | Expected |
|---|---|---|
| CHK2-01 | Page title | "Checkout: Overview" |
| CHK2-02 | Items listed | Ordered items appear |
| CHK2-03 | Item total | Contains $ amount |
| CHK2-04 | Tax applied | Non-zero tax line |
| CHK2-05 | Total = subtotal + tax | Arithmetic verified |
| CHK2-06 | Cancel | Return to inventory |
| CHK2-07 | Multi-item overview | All items listed |

### [CONF] Order Confirmation — 5 tests
| ID | Test | Expected |
|---|---|---|
| CONF-01 | Confirmation URL | /checkout-complete.html |
| CONF-02 | Success header | "Thank you for your order!" |
| CONF-03 | Success image | Visible on page |
| CONF-04 | Back Home button | Returns to inventory |
| CONF-05 | Page title | "Checkout: Complete!" |

### [E2E] Full End-to-End Journeys — 4 tests
| ID | Test | Scenario |
|---|---|---|
| E2E-01 | Single item checkout | 1 product, full flow |
| E2E-02 | Multi-item checkout | 3 products, price verified |
| E2E-03 | All 6 products | Max cart checkout |
| E2E-04 | Checkout after sort | Sort → add → checkout |

---

## 🏗️ Architecture — Page Object Model

Each page is encapsulated in its own class in `pages/page_objects.py`:

```
BasePage           — shared navigation & screenshot utils
  ├── LoginPage          — /
  ├── InventoryPage      — /inventory.html
  ├── CartPage           — /cart.html
  ├── CheckoutInfoPage   — /checkout-step-one.html
  ├── CheckoutOverviewPage — /checkout-step-two.html
  └── OrderConfirmationPage — /checkout-complete.html
```

Benefits:
- **DRY**: Locators defined once, reused everywhere
- **Maintainable**: Updating a selector only requires one change
- **Readable**: Tests read like user stories

---

## 📸 Screenshots

Screenshots are auto-captured at every key step and saved to `reports/screenshots/`. Named by test ID and step:

```
e2e01_step1_login.png
e2e01_step2_add_item.png
e2e01_step3_cart.png
...
conf02_thank_you_header.png
```

---

## 🛠️ Technology Stack

| Tool | Purpose |
|---|---|
| **Playwright** | Modern browser automation (faster than Selenium) |
| **pytest-playwright** | Playwright-Pytest integration |
| **Pytest** | Test runner, assertions, fixtures |
| **Page Object Model** | Architecture pattern for maintainability |
| **pytest-html** | HTML report generation |

---

*Prodigy Infotech — QA Automation | Task-05 | Feb 2026*
