
import os
from playwright.sync_api import Playwright, sync_playwright
from config import BASE_URL

PORTAL_URL = BASE_URL + "/"
SESSION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "session.json")


def run(playwright: Playwright) -> None:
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

    # Step 7: Verify login
    current_url = page.url
    page_text = page.text_content("body") or ""

    error_keywords = ["invalid", "incorrect", "failed", "error", "denied", "expired"]
    success_keywords = ["dashboard", "welcome", "home", "portal", "logout", "sign out", "profile"]

    has_error = any(kw in page_text.lower() for kw in error_keywords)
    has_success = any(kw in page_text.lower() for kw in success_keywords)

    print("\n" + "=" * 50)
    if has_error and not has_success:
        print("LOGIN FAILED!")
        context.close()
        browser.close()
        return
    elif has_success or "dto-ai-portal" in current_url:
        print("LOGIN SUCCESSFUL!")
    else:
        print("STATUS UNCLEAR - check the browser")
    print(f"Current URL: {current_url}")
    print("=" * 50)

    # Step 8: Save session/cookies to file
    context.storage_state(path=SESSION_FILE)
    print(f"\nSession saved to: {SESSION_FILE}")
    print("You can now run test scripts without logging in again.")

    # Keep browser open so you can see
    input("\nReview the browser. Press Enter to close...")
    context.close()
    browser.close()
    print("Done!")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
