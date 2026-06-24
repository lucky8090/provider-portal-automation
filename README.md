# Detego Health Provider Portal - Test Automation

Playwright-based end-to-end tests for the Detego Health Provider Portal.

## Prerequisites

- Python 3.10+
- pip

## Installation

```bash
pip install playwright reportlab
playwright install chromium
```

## Running Tests

### Run all tests (generates a PDF report)

```bash
python run_all_tests.py
```

This runs every test module in sequence and produces `test_report.pdf` in the project directory.

### Run an individual test

```bash
python test_claim_status.py
python test_member_eligibility.py
python test_navigation.py
python test_dashboard_ui.py
python test_dashboard_contact_us.py
python test_sign_out.py
python test_registration_with_contact.py
python test_incomplete_registration.py
```

### Save a login session for manual exploration

```bash
python save_session.py
```

## What to Expect

Tests run in a **visible browser window** (not headless). During execution you will be prompted in the terminal to:

1. **Enter an email address** (or it will use the one captured during registration).
2. **Enter an OTP** sent to that email.

Keep an eye on the terminal and your inbox. The OTP prompt will pause execution until you respond.
