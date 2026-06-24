
import os
import re
import json
from playwright.sync_api import Playwright, sync_playwright
from config import BASE_URL
from utils import login_helper

DASHBOARD_URL = BASE_URL + "/dashboard"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_DATA_FILE = os.path.join(BASE_DIR, "dashboard_ui_test_data.json")
CAPTURED_USER_FILE = os.path.join(BASE_DIR, "captured_user_data.json")

INVALID_VALUES = ["", "null", "undefined", "none", "fn"]


def is_valid_text(text):
    """Check that text is not empty or a known bad placeholder."""
    if not text:
        return False
    return text.strip().lower() not in INVALID_VALUES


def load_captured_user():
    """Load captured user data from registration test, if available."""
    if os.path.exists(CAPTURED_USER_FILE):
        try:
            with open(CAPTURED_USER_FILE, "r") as f:
                data = json.load(f)
            print(f"  Loaded captured user data: {data}")
            return data
        except Exception:
            pass
    print(f"  No captured_user_data.json found - will only verify non-empty values")
    return None


def read_dashboard_values(page):
    """Read specific dashboard element values using targeted locators."""
    values = {
        "header_email": "",
        "welcome_name": "",
        "provider_name": "",
        "last_login": "",
    }

    # --- Header email: extract from header/nav area only ---
    # Header elements concatenate without spaces: "Provider Portaluser@email.comSign Out"
    # Best approach: find the element that contains @ (the email span/text node)
    try:
        # Try to find a specific element containing @ in the header
        header = page.locator("header").first
        email_el = header.locator("*:has-text('@')").last
        email_text = (email_el.text_content() or "").strip()
        # If we got just the email element, it should be clean
        email_match = re.search(r'[\w.+-]+@[\w.-]+\.\w{2,}', email_text)
        if email_match:
            values["header_email"] = email_match.group(0).lower().strip()
            print(f"  Found header email: {values['header_email']}")
    except Exception:
        pass

    # Fallback: if above didn't work, use innerText (preserves spacing better than textContent)
    if not values["header_email"]:
        try:
            header = page.locator("header").first
            header_inner = header.inner_text() or ""
            email_match = re.search(r'[\w.+-]+@[\w.-]+\.\w{2,}', header_inner)
            if email_match:
                values["header_email"] = email_match.group(0).lower().strip()
                print(f"  Found header email (fallback): {values['header_email']}")
        except Exception as e:
            print(f"  Could not read header email: {e}")

    # --- Welcome name: find heading with "Welcome back" and extract the name ---
    try:
        welcome_heading = page.locator("h1, h2, h3").filter(has_text="Welcome back").first
        welcome_text = welcome_heading.text_content() or ""
        # Extract name after "Welcome back, " or "Welcome back,"
        name_match = re.search(r'Welcome back,?\s*(.+)', welcome_text)
        if name_match:
            values["welcome_name"] = name_match.group(1).strip().rstrip("!")
            print(f"  Found welcome name: {values['welcome_name']}")
    except Exception as e:
        print(f"  Could not read welcome name: {e}")

    # --- Provider name and Last login ---
    # Welcome card line 2 format: "ALLINA HEALTH SYSTEM · Last login: Apr 9, 2026, 8:03 PM"
    # Provider name = text before ·, Last login = text after "Last login:"
    try:
        # Get the element containing "Last login:" - this is the second line of welcome card
        last_login_el = page.get_by_text("Last login:").first
        line2_text = (last_login_el.text_content() or "").strip()
        print(f"  Welcome card line 2: '{line2_text}'")

        # Split on · to get provider name (left side) and last login info (right side)
        if "\u00b7" in line2_text:
            parts = line2_text.split("\u00b7", 1)
            values["provider_name"] = parts[0].strip()
            print(f"  Found provider name: {values['provider_name']}")

            # Extract last login date from right side
            login_match = re.search(r'Last login:\s*(.+)', parts[1])
            if login_match:
                values["last_login"] = login_match.group(1).strip()
                print(f"  Found last login: {values['last_login']}")
        elif "·" in line2_text:
            # Try regular dot as separator
            parts = line2_text.split("·", 1)
            values["provider_name"] = parts[0].strip()
            print(f"  Found provider name: {values['provider_name']}")

            login_match = re.search(r'Last login:\s*(.+)', parts[1])
            if login_match:
                values["last_login"] = login_match.group(1).strip()
                print(f"  Found last login: {values['last_login']}")
        else:
            # No separator - try to extract last login directly
            login_match = re.search(r'Last login:\s*(.+)', line2_text)
            if login_match:
                values["last_login"] = login_match.group(1).strip()
                # Everything before "Last login:" is the provider name
                before_login = line2_text[:line2_text.index("Last login:")].strip()
                if before_login:
                    values["provider_name"] = before_login
                    print(f"  Found provider name: {values['provider_name']}")
                print(f"  Found last login: {values['last_login']}")
    except Exception as e:
        print(f"  Could not read provider/last login: {e}")

    return values


def run_test(page, test_case, dashboard_values, login_email, captured_user):
    """Run a single UI verification test case."""
    test_id = test_case["test_id"]
    description = test_case["description"]

    print(f"\n  [{test_id}] {description}")
    print("-" * 60)

    if test_id == "TC01":
        # Welcome message contains "Welcome back," followed by a valid name
        name = dashboard_values["welcome_name"]
        if not is_valid_text(name):
            print(f"  FAILED: Welcome name is invalid: '{name}'")
            return False
        if captured_user and captured_user.get("first_name"):
            expected = captured_user["first_name"]
            if expected.lower() not in name.lower():
                print(f"  FAILED: Welcome name '{name}' does not contain expected '{expected}'")
                return False
            print(f"  PASSED: Welcome name '{name}' matches captured first_name '{expected}'")
        else:
            print(f"  PASSED: Welcome message shows valid name: '{name}'")
        return True

    elif test_id == "TC02":
        # Provider name is visible (can't compare - comes from backend)
        provider = dashboard_values["provider_name"]
        if not is_valid_text(provider):
            print(f"  FAILED: Provider name is invalid: '{provider}'")
            return False
        print(f"  PASSED: Provider name visible: '{provider}'")
        return True

    elif test_id == "TC03":
        # Last login info visible with date/time
        last_login = dashboard_values["last_login"]
        if not last_login:
            print(f"  FAILED: 'Last login:' text not found")
            return False
        if not re.search(r'\d', last_login):
            print(f"  FAILED: Last login value has no date/time: '{last_login}'")
            return False
        print(f"  PASSED: Last login visible: '{last_login}'")
        return True

    elif test_id == "TC04":
        # Sign Out button visible in header
        try:
            sign_out = page.get_by_role("button", name="Sign Out")
            if sign_out.is_visible():
                print(f"  PASSED: Sign Out button is visible")
                return True
        except Exception:
            pass
        try:
            sign_out = page.get_by_role("link", name="Sign Out")
            if sign_out.is_visible():
                print(f"  PASSED: Sign Out link is visible")
                return True
        except Exception:
            pass
        try:
            sign_out = page.get_by_text("Sign Out").first
            if sign_out.is_visible():
                print(f"  PASSED: Sign Out text is visible")
                return True
        except Exception:
            pass
        print(f"  FAILED: Sign Out button/link not found")
        return False

    elif test_id == "TC05":
        # Email in header has valid format
        email = dashboard_values["header_email"]
        if not email or "@" not in email:
            print(f"  FAILED: Header email is invalid or empty: '{email}'")
            return False
        print(f"  PASSED: Valid email in header: '{email}'")
        return True

    elif test_id == "TC06":
        # Email in header matches the email entered during login
        actual_email = dashboard_values["header_email"].lower().strip()
        expected_email = login_email.lower().strip()
        if actual_email != expected_email:
            print(f"  FAILED: Header email '{actual_email}' does not match login email '{expected_email}'")
            return False
        # Also verify against captured registration email if available
        if captured_user and captured_user.get("email"):
            cap_email = captured_user["email"].lower().strip()
            if actual_email != cap_email:
                print(f"  FAILED: Header email '{actual_email}' does not match captured email '{cap_email}'")
                return False
            print(f"  PASSED: Header email matches login and captured email: '{actual_email}'")
        else:
            print(f"  PASSED: Header email matches login email: '{actual_email}'")
        return True

    elif test_id == "TC07":
        # Detego Health logo visible and clickable
        try:
            logo = page.get_by_role("button", name="Go to dashboard")
            if logo.is_visible():
                print(f"  PASSED: Detego Health logo is visible and clickable")
                return True
        except Exception:
            pass
        try:
            logo = page.get_by_role("link", name="Go to dashboard")
            if logo.is_visible():
                print(f"  PASSED: Detego Health logo link is visible")
                return True
        except Exception:
            pass
        try:
            logo = page.get_by_alt_text("Detego Health")
            if logo.first.is_visible():
                print(f"  PASSED: Detego Health logo image is visible")
                return True
        except Exception:
            pass
        print(f"  FAILED: Detego Health logo not found")
        return False

    elif test_id == "TC08":
        # Claim Status card with button
        try:
            btn = page.get_by_role("button", name="Check Claim Status")
            if btn.is_visible():
                print(f"  PASSED: 'Check Claim Status' button is visible")
                return True
        except Exception:
            pass
        try:
            card = page.get_by_text("Claim Status")
            if card.first.is_visible():
                print(f"  PASSED: Claim Status card is visible")
                return True
        except Exception:
            pass
        print(f"  FAILED: Claim Status card/button not found")
        return False

    elif test_id == "TC09":
        # Member Eligibility card with button
        try:
            btn = page.get_by_role("button", name="Check Eligibility")
            if btn.is_visible():
                print(f"  PASSED: 'Check Eligibility' button is visible")
                return True
        except Exception:
            pass
        try:
            card = page.get_by_text("Member Eligibility")
            if card.first.is_visible():
                print(f"  PASSED: Member Eligibility card is visible")
                return True
        except Exception:
            pass
        print(f"  FAILED: Member Eligibility card/button not found")
        return False

    elif test_id == "TC10":
        # Footer copyright text
        try:
            footer = page.locator("footer").first
            footer_text = (footer.text_content() or "").lower()
            if "detego health" in footer_text:
                print(f"  PASSED: Footer copyright text found")
                return True
        except Exception:
            pass
        print(f"  FAILED: Footer copyright text not found")
        return False

    elif test_id == "TC11":
        # Privacy Policy link
        try:
            link = page.get_by_role("link", name="Privacy Policy")
            if link.is_visible():
                print(f"  PASSED: Privacy Policy link is visible")
                return True
        except Exception:
            pass
        print(f"  FAILED: Privacy Policy link not found")
        return False

    elif test_id == "TC12":
        # Terms of Use link
        try:
            link = page.get_by_role("link", name="Terms of Use")
            if link.is_visible():
                print(f"  PASSED: Terms of Use link is visible")
                return True
        except Exception:
            pass
        print(f"  FAILED: Terms of Use link not found")
        return False

    elif test_id == "TC13":
        # Contact Us button
        try:
            btn = page.get_by_role("button", name="Contact us")
            if btn.is_visible():
                print(f"  PASSED: Contact Us button is visible")
                return True
        except Exception:
            pass
        try:
            btn = page.get_by_role("button", name="Contact Us")
            if btn.is_visible():
                print(f"  PASSED: Contact Us button is visible")
                return True
        except Exception:
            pass
        print(f"  FAILED: Contact Us button not found")
        return False

    else:
        print(f"  SKIPPED: Unknown test_id '{test_id}'")
        return False


def run(page, login_email="") -> dict:
    """Run all dashboard UI tests using an already logged-in page."""
    if not os.path.exists(TEST_DATA_FILE):
        print(f"Test data file not found: {TEST_DATA_FILE}")
        return {}

    with open(TEST_DATA_FILE, "r") as f:
        test_data = json.load(f)

    test_cases = test_data["test_cases"]
    print(f"Loaded {len(test_cases)} test case(s) from {TEST_DATA_FILE}")

    # Load captured user data from registration (if available)
    captured_user = load_captured_user()

    # Navigate to dashboard and read values
    page.goto(DASHBOARD_URL)
    page.wait_for_timeout(5000)

    print("\nReading dashboard values...")
    dashboard_values = read_dashboard_values(page)
    print(f"\nDashboard values captured:")
    for key, val in dashboard_values.items():
        print(f"  {key}: '{val}'")
    print(f"  login_email: '{login_email}'")

    # Run each test case
    results = {}
    for tc in test_cases:
        test_id = tc["test_id"]
        try:
            results[test_id] = run_test(page, tc, dashboard_values, login_email, captured_user)
        except Exception as e:
            print(f"  FAILED: {test_id} crashed - {e}")
            results[test_id] = False

    # Print summary
    passed = sum(1 for v in results.values() if v)
    failed = sum(1 for v in results.values() if not v)
    total = len(results)

    print("\n" + "=" * 60)
    print("  DASHBOARD UI VERIFICATION TEST REPORT")
    print("=" * 60)
    for tc in test_cases:
        tid = tc["test_id"]
        status = "PASSED" if results.get(tid) else "FAILED"
        print(f"  {tid}: {tc['description'][:45]:.<48} {status}")
    print("-" * 60)
    print(f"  Total: {total}  |  Passed: {passed}  |  Failed: {failed}")
    print("=" * 60)

    return results


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False, slow_mo=500, args=["--start-maximized"])
        context = browser.new_context(no_viewport=True)
        page = context.new_page()
        login_email = login_helper(page)
        run(page, login_email)
        input("\nReview the browser. Press Enter to close...")
        context.close()
        browser.close()
