
import os
import json
from playwright.sync_api import Playwright, sync_playwright
from config import BASE_URL
from utils import login_helper

DASHBOARD_URL = BASE_URL + "/dashboard"
TEST_DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eligibility_test_data.json")


def navigate_to_eligibility(page):
    """Navigate to dashboard and click Member Eligibility button."""
    page.goto(DASHBOARD_URL)
    page.wait_for_timeout(5000)
    print("Clicking 'Member Eligibility' button...")
    page.get_by_role("button", name="Member Eligibility Verify a").click()
    page.wait_for_timeout(2000)


def fill_and_submit(page, member_id, member_dob, expected_type=""):
    """Fill eligibility form fields and click Check Eligibility."""
    if member_id:
        print(f"Filling Member ID: {member_id}")
        page.get_by_role("textbox", name="Member ID*").click()
        page.get_by_role("textbox", name="Member ID*").fill(member_id)

    if member_dob:
        print(f"Filling Member Date of Birth: {member_dob}")
        page.get_by_role("textbox", name="Member Date of Birth*").fill(member_dob)

    # Wait for form to be fully ready before clicking submit
    page.wait_for_timeout(3000)

    print("Clicking 'Check Eligibility'...")
    page.get_by_role("button", name="Check Eligibility").click()

    # Wait for response based on expected result type
    if expected_type == "validation":
        print("Waiting for validation messages...")
        page.wait_for_timeout(2000)
    else:
        print("Waiting for results page to load...")
        page.wait_for_timeout(8000)


def log_page_state(page):
    """Log current URL and visible page content for debugging."""
    current_url = page.url
    page_text = (page.text_content("body") or "").strip()
    # Show first 500 chars of page content for visibility
    preview = page_text[:500]
    if len(page_text) > 500:
        preview += "..."
    print(f"\n  --- Page State ---")
    print(f"  URL: {current_url}")
    print(f"  Page Content:")
    for line in preview.splitlines():
        stripped = line.strip()
        if stripped:
            print(f"    {stripped}")
    print(f"  --- End Page State ---\n")


def check_expected_texts(page, expected_texts):
    """Check if any of the expected texts appear on the page."""
    page_text = (page.text_content("body") or "").lower()
    found = [t for t in expected_texts if t.lower() in page_text]
    return found


def run_single_test(page, test_case):
    """Run a single test case and return True if passed."""
    test_id = test_case["test_id"]
    description = test_case["description"]
    action = test_case["action"]
    expected_texts = test_case["expected_texts"]

    print(f"\n  [{test_id}] {description}")
    print("-" * 60)

    # Navigate to eligibility form
    navigate_to_eligibility(page)

    if action == "check_eligibility":
        fill_and_submit(page, test_case["member_id"], test_case["member_dob"], test_case.get("expected_type", ""))
        log_page_state(page)

        # For validation, ALL expected messages must appear
        if test_case.get("expected_type") == "validation":
            found = check_expected_texts(page, expected_texts)
            missing = [t for t in expected_texts if t.lower() not in (page.text_content("body") or "").lower()]
            if missing:
                print(f"  FAILED: Missing validation message(s): {', '.join(missing)}")
                return False
            print(f"  PASSED: All validation messages found: {', '.join(found)}")
            return True

        # For other types, at least one expected text must appear
        found = check_expected_texts(page, expected_texts)
        if not found:
            print(f"  FAILED: None of the expected texts found: {', '.join(expected_texts)}")
            return False

        # Check that unwanted texts are NOT on the page
        not_expected = test_case.get("not_expected_texts", [])
        if not_expected:
            bad_found = check_expected_texts(page, not_expected)
            if bad_found:
                print(f"  FAILED: Found unwanted text(s): {', '.join(bad_found)}")
                return False

        print(f"  PASSED: Found expected text(s): {', '.join(found)}")
        return True

    elif action == "go_back_to_dashboard":
        # Click Go Back button from the eligibility form page
        print("Clicking 'Go Back' button from eligibility form...")
        try:
            page.get_by_role("button", name="Go Back").click()
        except Exception:
            try:
                page.get_by_text("Go Back").click()
            except Exception:
                print("  FAILED: 'Go Back' button not found on eligibility form.")
                return False
        page.wait_for_timeout(3000)
        log_page_state(page)

        # Verify we returned to the dashboard
        found = check_expected_texts(page, expected_texts)
        if found:
            print(f"  PASSED: Returned to dashboard. Found: {', '.join(found)}")
            return True
        else:
            print(f"  FAILED: Did not return to dashboard. Expected: {', '.join(expected_texts)}")
            return False

    elif action == "submit_then_new_search":
        # Submit valid data first
        fill_and_submit(page, test_case["member_id"], test_case["member_dob"], test_case.get("expected_type", ""))

        # Click New Search button on results page
        print("Clicking 'New Search' button...")
        try:
            page.get_by_role("button", name="New Search").click()
        except Exception:
            try:
                page.get_by_text("New Search").click()
            except Exception:
                print("  FAILED: 'New Search' button not found on results page.")
                return False
        page.wait_for_timeout(3000)
        log_page_state(page)

        # Verify we are back on the eligibility form
        found = check_expected_texts(page, expected_texts)
        if found:
            print(f"  PASSED: Returned to eligibility form. Found: {', '.join(found)}")
            return True
        else:
            print(f"  FAILED: Did not return to eligibility form. Expected: {', '.join(expected_texts)}")
            return False

    elif action == "submit_then_back_to_dashboard":
        # Submit valid data first
        fill_and_submit(page, test_case["member_id"], test_case["member_dob"], test_case.get("expected_type", ""))

        # Click Back to Dashboard button on results page
        print("Clicking 'Back to Dashboard' button...")
        try:
            page.get_by_role("button", name="Back to Dashboard").click()
        except Exception:
            try:
                page.get_by_text("Back to Dashboard").click()
            except Exception:
                print("  FAILED: 'Back to Dashboard' button not found on results page.")
                return False

        # Wait for dashboard to load
        try:
            page.wait_for_url("**/dashboard**", timeout=10000)
            print("URL changed to dashboard.")
        except Exception:
            pass
        page.wait_for_timeout(3000)
        log_page_state(page)

        # Verify we are back on the dashboard
        found = check_expected_texts(page, expected_texts)
        if found:
            print(f"  PASSED: Returned to dashboard. Found: {', '.join(found)}")
            return True
        else:
            print(f"  FAILED: Did not return to dashboard. Expected: {', '.join(expected_texts)}")
            return False

    else:
        print(f"  SKIPPED: Unknown action '{action}'")
        return False


def run(page) -> dict:
    """Run all member eligibility tests using an already logged-in page."""
    if not os.path.exists(TEST_DATA_FILE):
        print(f"Test data file not found: {TEST_DATA_FILE}")
        return {}

    with open(TEST_DATA_FILE, "r") as f:
        test_cases = json.load(f)

    print(f"Loaded {len(test_cases)} test case(s) from {TEST_DATA_FILE}")

    results = {}
    for tc in test_cases:
        test_id = tc["test_id"]
        try:
            results[test_id] = run_single_test(page, tc)
        except Exception as e:
            print(f"  FAILED: {test_id} crashed - {e}")
            results[test_id] = False

    # Print summary
    passed = sum(1 for v in results.values() if v)
    failed = sum(1 for v in results.values() if not v)
    total = len(results)

    print("\n" + "=" * 60)
    print("  MEMBER ELIGIBILITY TEST REPORT")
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
        login_helper(page)
        run(page)
        input("\nReview the browser. Press Enter to close...")
        context.close()
        browser.close()
