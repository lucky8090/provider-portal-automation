
from playwright.sync_api import sync_playwright
from config import BASE_URL
from utils import login_helper

DASHBOARD_URL = BASE_URL + "/dashboard"

TEST_DATA = [
    {
        "test_id": "TC01",
        "description": "Click Sign Out - verify redirected to Entra logout page",
    },
    {
        "test_id": "TC02",
        "description": "Click user account on Pick an account page - complete sign out",
    },
    {
        "test_id": "TC03",
        "description": "After sign out, navigate to dashboard URL - verify session is dead",
    },
]


def run(page) -> dict:
    """Run sign out tests using an already logged-in page.

    NOTE: After these tests the session is dead. This should be the
    last test that uses the shared browser session.
    """
    results = {}

    print(f"Loaded {len(TEST_DATA)} test case(s) for Sign Out")

    # ------------------------------------------------------------------
    # TC01: Click Sign Out and verify redirect to Entra logout page
    # ------------------------------------------------------------------
    tc = TEST_DATA[0]
    test_id = tc["test_id"]
    print(f"\n  [{test_id}] {tc['description']}")
    print("-" * 60)

    try:
        # Make sure we are on the dashboard before signing out
        page.goto(DASHBOARD_URL)
        page.wait_for_timeout(5000)

        print("  Clicking 'Sign Out' button...")
        page.get_by_role("button", name="Sign Out").click()
        page.wait_for_timeout(5000)

        current_url = page.url.lower()
        page_text = (page.text_content("body") or "").lower()
        print(f"  Current URL after sign out: {page.url}")

        has_logout_url = "logout" in current_url
        has_pick_account = "pick an account" in page_text
        has_sign_out_of = "sign out of" in page_text

        if has_logout_url or has_pick_account or has_sign_out_of:
            matched = []
            if has_logout_url:
                matched.append("URL contains 'logout'")
            if has_pick_account:
                matched.append("page has 'Pick an account'")
            if has_sign_out_of:
                matched.append("page has 'sign out of'")
            print(f"  PASSED: Redirected to Entra logout page ({', '.join(matched)})")
            results[test_id] = True
        else:
            print(f"  FAILED: Not on Entra logout page")
            results[test_id] = False
    except Exception as e:
        print(f"  FAILED: {e}")
        results[test_id] = False

    # ------------------------------------------------------------------
    # TC02: Click user account on Pick an account page to complete sign out
    # ------------------------------------------------------------------
    tc = TEST_DATA[1]
    test_id = tc["test_id"]
    print(f"\n  [{test_id}] {tc['description']}")
    print("-" * 60)

    try:
        # Click on the user's account tile to complete sign out
        print("  Clicking user account to complete sign out...")
        page.locator("[role='listitem']").first.click()
        page.wait_for_timeout(5000)

        current_url = page.url.lower()
        print(f"  Current URL after account click: {page.url}")

        # After completing sign out, should redirect back to portal login page
        if "/dashboard" not in current_url:
            print(f"  PASSED: Sign out completed, no longer on dashboard")
            results[test_id] = True
        else:
            print(f"  FAILED: Still on dashboard after sign out")
            results[test_id] = False
    except Exception as e:
        print(f"  FAILED: {e}")
        results[test_id] = False

    # ------------------------------------------------------------------
    # TC03: Navigate to dashboard URL - should redirect (session dead)
    # ------------------------------------------------------------------
    tc = TEST_DATA[2]
    test_id = tc["test_id"]
    print(f"\n  [{test_id}] {tc['description']}")
    print("-" * 60)

    try:
        print(f"  Navigating directly to {DASHBOARD_URL}...")
        page.goto(DASHBOARD_URL)
        page.wait_for_timeout(5000)

        current_url = page.url.lower()
        print(f"  Current URL: {page.url}")

        if "/dashboard" not in current_url:
            print(f"  PASSED: Redirected away from dashboard (session is dead)")
            results[test_id] = True
        else:
            print(f"  FAILED: Still on dashboard URL - session may still be active")
            results[test_id] = False
    except Exception as e:
        print(f"  FAILED: {e}")
        results[test_id] = False

    # Print summary
    passed = sum(1 for v in results.values() if v)
    failed = sum(1 for v in results.values() if not v)
    total = len(results)

    print("\n" + "=" * 60)
    print("  SIGN OUT TEST REPORT")
    print("=" * 60)
    for tc in TEST_DATA:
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
