
import os
import json
from playwright.sync_api import Playwright, sync_playwright
from config import BASE_URL

PORTAL_URL = BASE_URL + "/"
AUTH_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "auth.json")


def run(playwright: Playwright, auto_close=False) -> bool:
    browser = playwright.chromium.launch(headless=False, slow_mo=500, args=["--start-maximized"])
    context = browser.new_context(no_viewport=True)
    page = context.new_page()

    # Step 1: Open portal
    print("Opening Detego Health Portal...")
    page.goto(PORTAL_URL)
    page.wait_for_timeout(5000)

    # Step 2: Click Sign In
    print("Clicking Sign In button...")
    page.get_by_role("button", name="Sign In").click()
    page.wait_for_timeout(2000)

    # Step 3: Enter email
    email = input("Enter email address: ") or "bhanupratasingh.qa900@gmail.com"
    print(f"Entering email: {email}")
    page.get_by_role("textbox", name="Email address").click()
    page.get_by_role("textbox", name="Email address").fill(email)

    # Step 4: Click next/send OTP
    print("Clicking next button...")
    page.get_by_test_id("usernamePrimaryButton").click()
    page.wait_for_timeout(3000)

    # Step 5: Wait for OTP from user
    print("\n" + "=" * 50)
    print("Check your email - you should have received an OTP!")
    print("=" * 50)
    otp = input("Enter OTP here: ").strip()

    # Step 6: Fill OTP and submit
    print(f"Entering OTP: {otp}")
    page.get_by_role("textbox", name="Enter the code you received").fill(otp)
    print("Clicking Sign in...")
    page.get_by_role("button", name="Sign in").click()
    page.wait_for_timeout(5000)

    # Step 7: Wait for dashboard to fully load and stabilize
    # The SPA does an auto-refresh after login - wait for it to finish
    # so all cookies, localStorage, and session tokens are fully set
    print("Waiting for dashboard to fully load...")
    try:
        page.wait_for_url("**/dashboard**", timeout=30000)
        print(f"Dashboard URL detected: {page.url}")
    except Exception:
        print(f"Dashboard URL not detected. Current URL: {page.url}")

    # Wait for the SPA auto-refresh cycle to complete
    print("Waiting for SPA refresh to complete (10 seconds)...")
    page.wait_for_timeout(10000)

    # Navigate to dashboard explicitly to trigger any remaining auth redirects
    print("Navigating to dashboard again to confirm session is stable...")
    page.goto(BASE_URL + "/dashboard")
    page.wait_for_timeout(10000)

    # Check if we got redirected away from dashboard (session not valid)
    current_url = page.url
    print(f"\nURL after second navigation: {current_url}")

    if "dashboard" not in current_url.lower():
        print("WARNING: Not on dashboard - session may not be fully established.")
        print("Waiting additional 10 seconds for auth to settle...")
        page.wait_for_timeout(10000)
        current_url = page.url
        print(f"URL after extra wait: {current_url}")

    # Print storage state debug info before saving
    cookies = context.cookies()
    print(f"\nCookies captured: {len(cookies)}")
    for c in cookies:
        print(f"  {c['name']}: domain={c['domain']}, path={c['path']}")

    local_storage_size = page.evaluate("() => Object.keys(localStorage).length")
    session_storage_size = page.evaluate("() => Object.keys(sessionStorage).length")
    print(f"localStorage keys: {local_storage_size}")
    print(f"sessionStorage keys: {session_storage_size}")

    # Save session after page has fully stabilized
    print("\n" + "=" * 50)
    print(f"Current URL: {current_url}")
    context.storage_state(path=AUTH_FILE)
    print(f"Session saved to: {AUTH_FILE}")

    # Verify what was saved
    with open(AUTH_FILE, "r") as f:
        saved = json.load(f)
    print(f"Saved cookies: {len(saved.get('cookies', []))}")
    print(f"Saved origins (localStorage): {len(saved.get('origins', []))}")
    for origin in saved.get("origins", []):
        print(f"  Origin: {origin.get('origin', '?')} - {len(origin.get('localStorage', []))} keys")
    print("You can now run test scripts without logging in again.")
    print("=" * 50)

    if not auto_close:
        input("\nReview the browser. Press Enter to close...")
    context.close()
    browser.close()
    print("Done!")
    return os.path.exists(AUTH_FILE)


if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
