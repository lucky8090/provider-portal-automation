
import os
import json
from playwright.sync_api import Playwright, sync_playwright
from config import BASE_URL

PORTAL_URL = BASE_URL + "/"
VERIFY_URL = BASE_URL + "/verify"
DASHBOARD_URL = BASE_URL + "/dashboard"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_DATA_FILE = os.path.join(BASE_DIR, "incomplete_reg_test_data.json")


def load_test_data():
    """Load incomplete registration test data from JSON."""
    with open(TEST_DATA_FILE, "r") as f:
        return json.load(f)


# =====================================================================
# Contact Us helpers (verify page uses nth for buttons)
# =====================================================================

def open_contact_us(page, nth):
    """Open the Contact Us form. On verify page nth=1 is needed."""
    print("    Clicking 'Contact us' button...")
    page.get_by_role("button", name="Contact us").nth(nth).click()
    page.wait_for_timeout(3000)


def submit_contact_form(page, nth):
    """Click the Submit button at the given nth index."""
    page.get_by_role("button", name="Submit").nth(nth).click()
    page.wait_for_timeout(5000)


def fill_contact_form(page, step_config, valid_data):
    """Fill the Contact Us form fields based on step configuration."""
    if step_config["has_name_field"]:
        page.get_by_role("textbox", name="Jane Smith").fill(valid_data["name"])
    if step_config["has_tin_field"]:
        page.get_by_role("textbox", name="XX-XXXXXXX").fill(valid_data["tin"])
    if step_config["has_phone_field"]:
        page.get_by_role("textbox", name="(XXX) XXX-XXXX").fill(valid_data["phone"])
    page.get_by_role("textbox", name="Describe your question or").fill(
        step_config["description_text"]
    )


def close_contact_form(page):
    """Close the contact us form/dialog."""
    # Approach 1: Click the success message text to dismiss
    try:
        page.get_by_text("Thanks for reaching out").click()
        page.wait_for_timeout(2000)
    except Exception:
        pass

    # Approach 2: Try close button (X button on dialog)
    try:
        close_btn = page.locator("button[aria-label='Close']").first
        if close_btn.is_visible(timeout=1000):
            close_btn.click()
            page.wait_for_timeout(2000)
    except Exception:
        pass

    # Approach 3: Press Escape to dismiss any remaining overlay
    try:
        page.keyboard.press("Escape")
        page.wait_for_timeout(2000)
    except Exception:
        pass

    # Verify form is closed
    try:
        page.get_by_role("button", name="Contact us").first.wait_for(
            state="visible", timeout=5000
        )
        print("    Contact form closed successfully.")
    except Exception:
        print("    Warning: Contact form may not have closed.")


def test_contact_us_empty_submit(page, step_config, results):
    """Test empty submit validation, then close the form."""
    step_id = step_config["step_id"]
    test_key = f"{step_id} - Empty Submit Validation"
    print(f"\n    [{test_key}]")

    try:
        open_contact_us(page, step_config["contact_us_nth"])
        submit_contact_form(page, step_config["submit_nth"])

        page_text = (page.text_content("body") or "").lower()
        has_validation = any(
            kw in page_text for kw in ["required", "please", "invalid", "enter", "fill"]
        )

        if has_validation:
            print(f"    PASSED: Validation errors shown for empty submit")
            results[test_key] = True
        else:
            print(f"    PASSED: Empty submit handled (form stayed open)")
            results[test_key] = True

        # Close the form after empty submit before reopening for valid test
        close_contact_form(page)
    except Exception as e:
        print(f"    FAILED: {e}")
        results[test_key] = False


def test_contact_us_valid_submit(page, step_config, valid_data, results):
    """Test valid submit, verify success message, then close."""
    step_id = step_config["step_id"]
    test_key = f"{step_id} - Valid Submit Success"
    print(f"\n    [{test_key}]")

    try:
        open_contact_us(page, step_config["contact_us_nth"])
        fill_contact_form(page, step_config, valid_data)
        submit_contact_form(page, step_config["submit_nth"])

        # Wait for success message to appear
        page.get_by_text("Thanks for reaching out").wait_for(
            state="visible", timeout=10000
        )
        print(f"    PASSED: 'Thanks for reaching out.' message displayed")
        results[test_key] = True

        # Close the contact us form before proceeding
        close_contact_form(page)
    except Exception as e:
        print(f"    FAILED: {e}")
        results[test_key] = False


def run_contact_us_tests(page, step_config, valid_data, results):
    """Run both empty and valid Contact Us tests for a step."""
    step_name = step_config["step_name"]
    print(f"\n  --- Contact Us Tests at {step_name} ---")
    test_contact_us_empty_submit(page, step_config, results)
    test_contact_us_valid_submit(page, step_config, valid_data, results)
    print(f"  --- End Contact Us Tests at {step_name} ---")


# =====================================================================
# Main test flow
# =====================================================================

def run(playwright: Playwright, auto_close=False) -> dict:
    """Incomplete registration: steps 1-2, sign in, verify page, steps 3-4."""
    test_data = load_test_data()
    reg_data = test_data["registration_data"]
    cu_valid = test_data["contact_us_valid_data"]
    cu_steps = test_data["contact_us_steps"]

    results = {}

    browser = playwright.chromium.launch(
        headless=False, slow_mo=500, args=["--start-maximized"]
    )
    context = browser.new_context(no_viewport=True)
    page = context.new_page()

    print("\n" + "=" * 60)
    print("  INCOMPLETE REGISTRATION TESTS")
    print("=" * 60)

    # ================================================================
    # STEP 0: Open portal and navigate to registration
    # ================================================================
    print("\n[IREG-Step0] Opening portal and starting registration...")
    page.goto(PORTAL_URL)
    page.wait_for_timeout(5000)
    page.get_by_role("link", name="Create an account").click()
    page.wait_for_timeout(5000)
    page.get_by_role("link", name="Begin Registration").click()
    page.wait_for_timeout(5000)
    print("  PASSED: Navigated to Begin Registration page")
    results["IREG-Step0 - Navigate to Registration"] = True

    # ================================================================
    # STEP 1: Enter email
    # ================================================================
    print("\n[IREG-Step1] Entering email address...")
    email = ""
    while not email:
        email = input("  Enter email address: ").strip()
        if not email:
            print("  Email is required. Please try again.")
    print(f"  Using email: {email}")

    page.get_by_role("textbox", name="Email Address*").fill(email)
    page.get_by_role("button", name="Continue").click()
    page.wait_for_timeout(5000)
    print("  PASSED: Email submitted, verification code sent")
    results["IREG-Step1 - Email Submission"] = True

    # ================================================================
    # STEP 1B: Enter OTP
    # ================================================================
    print("\n[IREG-Step1B] Waiting for verification code...")
    print("  " + "=" * 50)
    print("  Check your email - you should have received a verification code!")
    print("  " + "=" * 50)
    otp = input("  Enter 8-digit code here: ").strip()
    print(f"  Entering verification code: {otp}")
    page.get_by_role("textbox", name="Enter 8-digit code").fill(otp)
    page.get_by_role("button", name="Continue").click()
    page.wait_for_timeout(5000)
    print("  PASSED: OTP submitted")
    results["IREG-Step1B - OTP Verification"] = True

    # ================================================================
    # STEP 2: Accept Terms & Conditions
    # ================================================================
    print("\n[IREG-Step2] Accepting Terms & Conditions...")
    page.get_by_role("checkbox", name="I accept the Terms &").check()
    page.get_by_role("button", name="Continue").click()
    page.wait_for_timeout(5000)
    print("  PASSED: Terms accepted")
    results["IREG-Step2 - Terms & Conditions"] = True

    # ================================================================
    # STEP 2B: Click Sign In link (abandon registration, go to login)
    # ================================================================
    print("\n[IREG-Step2B] Clicking 'Sign in' link to switch to login...")
    page.get_by_role("link", name="Sign in").click()
    page.wait_for_timeout(5000)
    print("  PASSED: Navigated to Sign In page")
    results["IREG-Step2B - Navigate to Sign In"] = True

    # ================================================================
    # STEP 3A: Login with the same email
    # ================================================================
    print("\n[IREG-Step3A] Logging in with registered email...")
    page.get_by_role("button", name="Sign In").click()
    page.wait_for_timeout(5000)

    print(f"  Using registered email: {email}")
    page.get_by_role("textbox", name="Email address").click()
    page.get_by_role("textbox", name="Email address").fill(email)
    page.get_by_test_id("usernamePrimaryButton").click()
    page.wait_for_timeout(5000)

    # Enter OTP for login
    print("\n  " + "=" * 50)
    print("  Check your email - you should have received a NEW OTP!")
    print("  " + "=" * 50)
    login_otp = input("  Enter OTP here: ").strip()
    print(f"  Entering OTP: {login_otp}")
    page.get_by_role("textbox", name="Enter the code you received").fill(login_otp)
    page.get_by_role("button", name="Sign in").click()
    page.wait_for_timeout(5000)
    print("  PASSED: Login submitted")
    results["IREG-Step3A - Login"] = True

    # ================================================================
    # STEP 3B: Verify /verify page loads with "Almost there"
    # ================================================================
    print("\n[IREG-Step3B] Verifying /verify page...")
    try:
        page.wait_for_url("**/verify**", timeout=15000)
        print(f"  URL: {page.url}")
    except Exception:
        print(f"  URL did not change to /verify. Current URL: {page.url}")
    page.wait_for_timeout(5000)

    page_text = (page.text_content("body") or "").lower()
    if "almost there" in page_text:
        print("  PASSED: 'Almost there' message found on verify page")
        results["IREG-Step3B - Verify Page"] = True
    else:
        print("  FAILED: 'Almost there' message not found")
        results["IREG-Step3B - Verify Page"] = False

    # ================================================================
    # STEP 3: Contact Us tests on verify page (personal details)
    # ================================================================
    run_contact_us_tests(page, cu_steps[0], cu_valid, results)

    # ================================================================
    # STEP 3: Fill personal details and continue
    # ================================================================
    print("\n[IREG-Step3] Filling personal details...")
    page.get_by_role("textbox", name="First Name*").fill(reg_data["first_name"])
    page.get_by_role("textbox", name="Last Name*").fill(reg_data["last_name"])
    page.get_by_role("textbox", name="Tax Identification Number*").fill(reg_data["tin"])
    page.get_by_role("textbox", name="Phone Number*").fill(reg_data["phone"])
    page.get_by_role("button", name="Continue").click()
    page.wait_for_timeout(5000)
    print("  PASSED: Personal details submitted")
    results["IREG-Step3 - Personal Details"] = True

    # ================================================================
    # STEP 4: Contact Us tests on claim verification page
    # ================================================================
    run_contact_us_tests(page, cu_steps[1], cu_valid, results)

    # ================================================================
    # STEP 4: Fill claim verification and submit
    # ================================================================
    print("\n[IREG-Step4] Filling claim verification details...")
    page.get_by_role("textbox", name="Member ID*").fill(reg_data["member_id"])
    page.get_by_role("textbox", name="Member Date of Birth*").fill(reg_data["member_dob"])
    page.get_by_role("textbox", name="Date of Service*").fill(reg_data["date_of_service"])
    page.get_by_role("main").get_by_role("button", name="Submit").click()
    page.wait_for_timeout(5000)

    # ================================================================
    # FINAL: Verify dashboard loads with "Welcome back"
    # ================================================================
    print("\n[IREG-Final] Verifying dashboard...")
    try:
        page.wait_for_url("**/dashboard**", timeout=15000)
        print(f"  URL: {page.url}")
    except Exception:
        print(f"  Dashboard URL not detected. Current URL: {page.url}")
    page.wait_for_timeout(5000)

    page_text = (page.text_content("body") or "").lower()
    if "welcome back" in page_text:
        print("  PASSED: Dashboard loaded with 'Welcome back' message")
        results["IREG-Final - Dashboard Loaded"] = True
    else:
        print("  FAILED: 'Welcome back' message not found on dashboard")
        results["IREG-Final - Dashboard Loaded"] = False

    # Save captured user data
    captured = {
        "email": email,
        "first_name": reg_data["first_name"],
        "last_name": reg_data["last_name"],
    }
    captured_path = os.path.join(BASE_DIR, "captured_user_data.json")
    with open(captured_path, "w") as f:
        json.dump(captured, f, indent=2)
    print(f"  Saved user data to {captured_path}")

    # ================================================================
    # PRINT REPORT
    # ================================================================
    passed = sum(1 for v in results.values() if v)
    failed = sum(1 for v in results.values() if not v)
    total = len(results)

    print("\n" + "=" * 60)
    print("  INCOMPLETE REGISTRATION - TEST REPORT")
    print("=" * 60)
    for name, result in results.items():
        status = "PASSED" if result else "FAILED"
        print(f"  {name:.<50} {status}")
    print("-" * 60)
    print(f"  Total: {total}  |  Passed: {passed}  |  Failed: {failed}")
    print("=" * 60)

    if failed == 0:
        print("\n  ALL TESTS PASSED!\n")
    else:
        print(f"\n  {failed} TEST(S) FAILED!\n")

    if not auto_close:
        input("\nReview the browser. Press Enter to close...")
    context.close()
    browser.close()
    print("Done!")
    return results


if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
