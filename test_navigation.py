
import os
import json
from playwright.sync_api import Playwright, sync_playwright
from config import BASE_URL
from utils import login_helper

DASHBOARD_URL = BASE_URL + "/dashboard"
TEST_DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "navigation_test_data.json")


def go_to_dashboard(page):
    """Navigate to dashboard."""
    page.goto(DASHBOARD_URL)
    page.wait_for_timeout(5000)


def log_page_state(page):
    """Log current URL and visible page content for debugging."""
    current_url = page.url
    page_text = (page.text_content("body") or "").strip()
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
    expected_url = test_case.get("expected_url_contains", "")

    print(f"\n  [{test_id}] {description}")
    print("-" * 60)

    # Start fresh from dashboard
    go_to_dashboard(page)

    if action == "click_logo":
        # Click Detego Health logo from dashboard
        print("Clicking Detego Health logo...")
        page.get_by_role("button", name="Go to dashboard").click()
        page.wait_for_timeout(5000)
        log_page_state(page)

    elif action == "navigate_then_click_logo":
        # Navigate to a sub-page first, then click logo
        navigate_to = test_case["navigate_to"]
        print(f"Navigating to '{navigate_to}'...")
        page.get_by_role("button", name=navigate_to).click()
        page.wait_for_timeout(5000)
        print("Clicking Detego Health logo...")
        page.get_by_role("button", name="Go to dashboard").click()
        page.wait_for_timeout(5000)
        log_page_state(page)

    elif action == "click_link_then_back":
        # Click a footer link, verify heading, then click Back to Dashboard
        link_name = test_case["link_name"]
        expected_heading = test_case.get("expected_heading", "")

        print(f"Clicking '{link_name}' link...")
        page.get_by_role("link", name=link_name).click()
        page.wait_for_timeout(5000)

        # Verify the page heading
        if expected_heading:
            try:
                page.get_by_role("heading", name=expected_heading).wait_for(state="visible", timeout=5000)
                print(f"'{expected_heading}' heading is visible.")
            except Exception:
                print(f"'{expected_heading}' heading not found.")

        log_page_state(page)

        # Click Back to Dashboard
        print("Clicking 'Back to Dashboard' link...")
        page.get_by_role("link", name="Back to Dashboard").first.click()
        page.wait_for_timeout(5000)
        log_page_state(page)

    else:
        print(f"  SKIPPED: Unknown action '{action}'")
        return False

    # Verify: check URL contains expected string
    current_url = page.url
    if expected_url and expected_url.lower() not in current_url.lower():
        print(f"  FAILED: URL does not contain '{expected_url}'. Current URL: {current_url}")
        return False

    # Verify: check expected texts on page
    found = check_expected_texts(page, expected_texts)
    if not found:
        print(f"  FAILED: None of the expected texts found: {', '.join(expected_texts)}")
        return False

    print(f"  PASSED: URL contains '{expected_url}', found text(s): {', '.join(found)}")
    return True


def run(page) -> dict:
    """Run all navigation tests using an already logged-in page."""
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
    print("  NAVIGATION TEST REPORT")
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
