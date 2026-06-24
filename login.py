
from playwright.sync_api import Playwright, sync_playwright
from config import BASE_URL


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False, slow_mo=500, args=["--start-maximized"])
    context = browser.new_context(no_viewport=True)
    page = context.new_page()

    # Step 1: Open portal
    print("🌐 Opening Detego Health Portal...")
    page.goto(BASE_URL + "/")
    page.wait_for_timeout(5000)

    # Step 2: Click Sign In
    print("🖱️  Clicking Sign In button...")
    page.get_by_role("button", name="Sign In").click()
    page.wait_for_timeout(2000)

    # Step 3: Enter email
    email = input("📧 Enter email address: ") or "bhanupratasingh.qa900@gmail.com"
    print(f"✍️  Entering email: {email}")
    page.get_by_role("textbox", name="Email address").click()
    page.get_by_role("textbox", name="Email address").fill(email)

    # Step 4: Click next/send OTP
    print("🖱️  Clicking next button...")
    page.get_by_test_id("usernamePrimaryButton").click()
    page.wait_for_timeout(3000)

    # Step 5: Wait for OTP from user
    print("\n" + "=" * 50)
    print("⏳ Check your email - you should have received an OTP!")
    print("=" * 50)
    otp = input("🔑 Enter OTP here: ").strip()

    # Step 6: Fill OTP and submit
    print(f"✍️  Entering OTP: {otp}")
    page.get_by_role("textbox", name="Enter the code you received").fill(otp)

    print("🖱️  Clicking Sign in...")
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
        print("❌ LOGIN FAILED!")
        print("   Login failed!")
    elif has_success or "dto-ai-portal" in current_url:
        print("✅ LOGIN SUCCESSFUL!")
    else:
        print("⚠️  STATUS UNCLEAR")
    print(f"   Current URL: {current_url}")
    print("=" * 50)

    # Step 8: Check "Welcome" text on dashboard
    print("\n🔍 Checking for 'Welcome' text on dashboard...")
    try:
        welcome_locator = page.get_by_text("Welcome")
        welcome_locator.wait_for(timeout=10000)
        print("✅ TEST PASSED: 'Welcome' text is visible on dashboard!")
    except Exception:
        print("❌ TEST FAILED: 'Welcome' text not found on dashboard!")

    # Keep browser open so you can see
    input("\n👀 Review the browser. Press Enter to close...")
    context.close()
    browser.close()
    print("🏁 Done!")


with sync_playwright() as playwright:
    run(playwright)