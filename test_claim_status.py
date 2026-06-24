
import os
import json
from playwright.sync_api import Playwright, sync_playwright
from config import BASE_URL
from utils import login_helper

DASHBOARD_URL = BASE_URL + "/dashboard"
TEST_DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "claim_test_data.json")


def navigate_to_claim_status(page):
    """Navigate to dashboard and click Claim Status button."""
    page.goto(DASHBOARD_URL)
    page.wait_for_timeout(5000)
    print("Clicking 'Claim Status' button...")
    page.get_by_role("button", name="Claim Status Look up the").click()
    page.wait_for_timeout(2000)


def fill_and_submit(page, member_id, member_dob, expected_type=""):
    """Fill claim status form fields and click Check Status."""
    if member_id:
        print(f"Filling Member ID: {member_id}")
        page.get_by_role("textbox", name="Member ID*").click()
        page.get_by_role("textbox", name="Member ID*").fill(member_id)

    if member_dob:
        print(f"Filling Member Date of Birth: {member_dob}")
        page.get_by_role("textbox", name="Member Date of Birth*").fill(member_dob)

    print("Clicking 'Check Status'...")
    page.get_by_role("button", name="Check Status").click()

    # Wait for response based on expected result type
    if expected_type == "validation":
        # Validation messages appear inline - wait for any error/required text
        print("Waiting for validation messages...")
        page.wait_for_timeout(2000)
    elif expected_type == "no_results":
        # App navigates to /claims page with "No claims were found" message
        print("Waiting for /claims page to load...")
        try:
            page.wait_for_url("**/claims**", timeout=15000)
            print("URL changed to /claims page.")
        except Exception:
            print("URL did not change to /claims, waiting for page content...")
        # Wait for the no-results message to be visible
        try:
            page.get_by_text("No claims were found").wait_for(state="visible", timeout=10000)
            print("'No claims were found' message is visible.")
        except Exception:
            print("'No claims were found' message did not appear, checking page content...")
    elif expected_type == "has_results":
        # App navigates to /claims page with actual claim results
        print("Waiting for /claims page to load...")
        try:
            page.wait_for_url("**/claims**", timeout=15000)
            print("URL changed to /claims page.")
        except Exception:
            print("URL did not change to /claims, waiting for page content...")
        # Wait for the success message to be visible
        try:
            page.get_by_text("Here are the claims we found").wait_for(state="visible", timeout=10000)
            print("'Here are the claims we found' message is visible.")
        except Exception:
            print("'Here are the claims we found' did not appear, checking page content...")
    else:
        # Default: wait for /claims page or network idle
        print("Waiting for results to load...")
        try:
            page.wait_for_url("**/claims**", timeout=15000)
        except Exception:
            pass
        try:
            page.wait_for_load_state("networkidle", timeout=10000)
        except Exception:
            pass
        page.wait_for_timeout(2000)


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

    # Navigate to claim status form
    navigate_to_claim_status(page)

    if action == "check_status":
        fill_and_submit(page, test_case["member_id"], test_case["member_dob"], test_case.get("expected_type", ""))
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
        # Click Go Back button from the claim status form page
        print("Clicking 'Go Back' button from claim status form...")
        try:
            page.get_by_role("button", name="Go Back").click()
            page.wait_for_timeout(3000)
        except Exception:
            try:
                page.get_by_text("Go Back").click()
                page.wait_for_timeout(3000)
            except Exception:
                print("  FAILED: 'Go Back' button not found on claim status form.")
                return False

        # Verify we returned to the dashboard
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
    """Run all claim status tests using an already logged-in page."""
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
    print("  CLAIM STATUS TEST REPORT")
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
