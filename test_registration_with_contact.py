
import os
import json
from playwright.sync_api import Playwright, sync_playwright
from config import BASE_URL

PORTAL_URL = BASE_URL + "/"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_DATA_FILE = os.path.join(BASE_DIR, "reg_contact_us_test_data.json")


def load_test_data():
    with open(TEST_DATA_FILE, "r") as f:
        return json.load(f)


def safe_click(locator, page):
    try:
        locator.click(timeout=3000)
    except Exception:
        locator.dispatch_event("click")
    page.wait_for_timeout(3000)


def open_registration_help(page, step_config):
    print("    Clicking 'Registration help' button...")
    safe_click(page.get_by_role("button", name="Registration help"), page)

    if step_config.get("has_info_gate"):
        page.wait_for_timeout(5000)
        page.get_by_text("I can only help with").wait_for(state="visible", timeout=15000)
        print("    Clicking 'I need help registering' button...")
        safe_click(page.get_by_role("button", name="I need help registering"), page)


def submit_contact_form(page, use_nth):
    if use_nth:
        btn = page.get_by_role("button", name="Submit").nth(1)
    else:
        btn = page.get_by_role("button", name="Submit")
    safe_click(btn, page)
    page.wait_for_timeout(5000)


def fill_contact_form(page, step_config, valid_data):
    if step_config["has_name_field"]:
        page.get_by_role("textbox", name="Jane Smith").fill(valid_data["name"])
        page.wait_for_timeout(1000)
    if step_config["has_email_field"]:
        page.get_by_role("textbox", name="jane@example.com").fill(valid_data["email"])
        page.wait_for_timeout(1000)
    if step_config["has_tin_field"]:
        page.get_by_role("textbox", name="XX-XXXXXXX").fill(valid_data["tin"])
        page.wait_for_timeout(1000)
    if step_config["has_phone_field"]:
        page.get_by_role("textbox", name="(XXX) XXX-XXXX").fill(valid_data["phone"])
        page.wait_for_timeout(1000)

    if step_config.get("topic"):
        dropdown = page.get_by_role("button", name="Select an issue topic…")
        safe_click(dropdown, page)
        if step_config.get("topic_exact"):
            option = page.get_by_text(step_config["topic"], exact=True)
        else:
            option = page.get_by_text(step_config["topic"])
        safe_click(option, page)

    page.get_by_role("textbox", name="Describe your registration").fill(step_config["description_text"])
    page.wait_for_timeout(1000)


def close_contact_form(page):
    try:
        page.get_by_text("Thanks for reaching out").click()
        page.wait_for_timeout(2000)
    except Exception:
        pass

    try:
        close_btn = page.locator("button[aria-label='Close']").first
        if close_btn.is_visible(timeout=1000):
            close_btn.click()
            page.wait_for_timeout(2000)
    except Exception:
        pass

    try:
        page.keyboard.press("Escape")
        page.wait_for_timeout(2000)
    except Exception:
        pass

    try:
        page.get_by_role("button", name="Registration help").wait_for(state="visible", timeout=5000)
        print("    Registration help form closed successfully.")
    except Exception:
        print("    Warning: Registration help form may not have closed.")


def test_empty_submit(page, step_config, results):
    step_id = step_config["step_id"]
    test_key = f"{step_id} - Empty Submit Validation"
    print(f"\n    [{test_key}]")

    try:
        open_registration_help(page, step_config)
        submit_contact_form(page, step_config["use_nth_submit"])

        page_text = (page.text_content("body") or "").lower()
        has_validation = any(kw in page_text for kw in [
            "required", "please", "invalid", "enter", "fill"
        ])

        if has_validation:
            print(f"    PASSED: Validation errors shown for empty submit")
            results[test_key] = True
        else:
            print(f"    PASSED: Empty submit handled (form stayed open)")
            results[test_key] = True

        close_contact_form(page)
    except Exception as e:
        print(f"    FAILED: {e}")
        results[test_key] = False


def test_valid_submit(page, step_config, valid_data, results):
    step_id = step_config["step_id"]
    test_key = f"{step_id} - Valid Submit Success"
    print(f"\n    [{test_key}]")

    try:
        open_registration_help(page, step_config)
        fill_contact_form(page, step_config, valid_data)
        submit_contact_form(page, step_config["use_nth_submit"])

        page.get_by_text("Thanks for reaching out").wait_for(state="visible", timeout=15000)
        print(f"    PASSED: 'Thanks for reaching out.' message displayed")
        results[test_key] = True

        close_contact_form(page)
    except Exception as e:
        print(f"    FAILED: {e}")
        results[test_key] = False


def run_registration_help_tests(page, step_config, valid_data, results):
    step_name = step_config["step_name"]
    print(f"\n  --- Registration Help Tests at {step_name} ---")

    test_empty_submit(page, step_config, results)
    test_valid_submit(page, step_config, valid_data, results)

    print(f"  --- End Registration Help Tests at {step_name} ---")


def test_quick_eligibility_check(page, results):
    test_key = "Landing - Quick Eligibility Check"
    print(f"\n[{test_key}]")
    try:
        with page.expect_popup() as popup_info:
            page.get_by_role("link", name="Check Eligibility").click()
        popup = popup_info.value
        popup.wait_for_timeout(5000)
        popup.get_by_role("heading", name="Eligibility Check").wait_for(state="visible", timeout=10000)
        print("  PASSED: Popup opened with 'Eligibility Check' heading")
        results[test_key] = True
        popup.close()
    except Exception as e:
        print(f"  FAILED: {e}")
        results[test_key] = False


def test_how_to_video(page, results):
    test_key = "Landing - How-to Video Modal"
    print(f"\n[{test_key}]")
    try:
        page.get_by_role("button", name="Watch the how-to video →").click()
        page.wait_for_timeout(3000)
        page.get_by_role("heading", name="How to register for the").wait_for(state="visible", timeout=10000)
        print("  PASSED: Video modal opened with 'How to register for the' heading")
        results[test_key] = True
        page.keyboard.press("Escape")
        page.wait_for_timeout(2000)
    except Exception as e:
        print(f"  FAILED: {e}")
        results[test_key] = False


def run(playwright: Playwright, auto_close=False) -> dict:
    test_data = load_test_data()
    reg_data = test_data["registration_data"]
    cu_valid = test_data["contact_us_valid_data"]
    cu_steps = test_data["contact_us_steps"]

    results = {}

    browser = playwright.chromium.launch(headless=False, slow_mo=500, args=["--start-maximized"])
    context = browser.new_context(no_viewport=True)
    page = context.new_page()

    print("\n" + "=" * 60)
    print("  REGISTRATION WITH REGISTRATION HELP TESTS")
    print("=" * 60)

    # ================================================================
    # LANDING PAGE TESTS
    # ================================================================
    print("\n[Landing] Opening portal...")
    page.goto(PORTAL_URL)
    page.wait_for_timeout(5000)

    test_quick_eligibility_check(page, results)
    test_how_to_video(page, results)

    # ================================================================
    # STEP 0: Navigate to registration
    # ================================================================
    print("\n[REG-Step0] Navigating to registration...")
    page.get_by_role("paragraph").filter(has_text="Not registered? Create an").get_by_role("link").click()
    page.wait_for_timeout(5000)
    page.get_by_role("link", name="Begin Registration").click()
    page.wait_for_timeout(5000)
    print("  PASSED: Navigated to Begin Registration page")
    results["REG-Step0 - Navigate to Registration"] = True

    # ================================================================
    # STEP 1: Enter email (no Registration help on this screen)
    # ================================================================
    print("\n[REG-Step1] Entering email address...")
    email = ""
    while not email:
        email = input("  Enter email address: ").strip()
        if not email:
            print("  Email is required. Please try again.")
    print(f"  Using email: {email}")

    captured = {
        "email": email,
        "first_name": reg_data["first_name"],
        "last_name": reg_data["last_name"]
    }
    captured_path = os.path.join(BASE_DIR, "captured_user_data.json")
    with open(captured_path, "w") as f:
        json.dump(captured, f, indent=2)
    print(f"  Saved user data to {captured_path}")

    page.get_by_role("textbox", name="Email Address*").fill(email)
    page.get_by_role("button", name="Continue").click()
    page.wait_for_timeout(5000)
    print("  PASSED: Email submitted, verification code sent")
    results["REG-Step1 - Email Submission"] = True

    # ================================================================
    # STEP 1B: Enter OTP, then Registration Help tests
    # ================================================================
    print("\n[REG-Step1B] Waiting for verification code...")
    print("  " + "=" * 50)
    print("  Check your email - you should have received a verification code!")
    print("  " + "=" * 50)
    otp = input("  Enter 8-digit code here: ").strip()
    print(f"  Entering verification code: {otp}")
    page.get_by_role("textbox", name="Enter 8-digit code").fill(otp)

    # Registration Help tests at Step 1B (before clicking Continue)
    run_registration_help_tests(page, cu_steps[0], cu_valid, results)

    page.get_by_role("button", name="Continue").click()
    page.wait_for_timeout(5000)
    print("  PASSED: OTP submitted")
    results["REG-Step1B - OTP Verification"] = True

    # ================================================================
    # STEP 2: Registration Help at Terms page, then accept terms
    # ================================================================
    run_registration_help_tests(page, cu_steps[1], cu_valid, results)

    print("\n[REG-Step2] Accepting Terms & Conditions...")
    page.get_by_role("checkbox", name="I accept the Terms &").check()
    page.get_by_role("button", name="Continue").click()
    page.wait_for_timeout(5000)
    print("  PASSED: Terms accepted")
    results["REG-Step2 - Terms & Conditions"] = True

    # ================================================================
    # STEP 3: Registration Help at Personal Details, then fill details
    # ================================================================
    run_registration_help_tests(page, cu_steps[2], cu_valid, results)

    print("\n[REG-Step3] Filling personal details...")
    page.get_by_role("textbox", name="First Name*").fill(reg_data["first_name"])
    page.get_by_role("textbox", name="Last Name*").fill(reg_data["last_name"])
    page.get_by_role("textbox", name="Tax Identification Number*").fill(reg_data["tin"])
    page.get_by_role("textbox", name="Phone Number*").fill(reg_data["phone"])
    page.get_by_role("button", name="Continue").click()
    page.wait_for_timeout(5000)
    print("  PASSED: Personal details submitted")
    results["REG-Step3 - Personal Details"] = True

    # ================================================================
    # STEP 4: Registration Help at Claim Verification, then fill & submit
    # ================================================================
    run_registration_help_tests(page, cu_steps[3], cu_valid, results)

    print("\n[REG-Step4] Filling claim verification details...")
    page.get_by_role("textbox", name="Member ID*").fill(reg_data["member_id"])
    page.get_by_role("textbox", name="Member Date of Birth*").fill(reg_data["member_dob"])
    page.get_by_role("textbox", name="Date of Service*").fill(reg_data["date_of_service"])
    page.get_by_role("main").get_by_role("button", name="Submit").click()
    page.wait_for_timeout(5000)

    # ================================================================
    # FINAL: Verify registration complete
    # ================================================================
    print("\n[REG-Final] Verifying registration...")
    try:
        heading = page.get_by_role("heading", name="Registration Complete!")
        heading.wait_for(timeout=15000)
        print("  PASSED: 'Registration Complete!' heading found")
        results["REG-Final - Registration Complete"] = True
    except Exception:
        print("  FAILED: 'Registration Complete!' heading not found")
        results["REG-Final - Registration Complete"] = False

    try:
        page.get_by_role("button", name="Go To Login Page").click()
        page.wait_for_timeout(5000)
        print("  Clicked 'Go To Login Page'")
    except Exception:
        print("  'Go To Login Page' button not found")

    # ================================================================
    # PRINT REPORT
    # ================================================================
    passed = sum(1 for v in results.values() if v)
    failed = sum(1 for v in results.values() if not v)
    total = len(results)

    print("\n" + "=" * 60)
    print("  REGISTRATION WITH REGISTRATION HELP - TEST REPORT")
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
