from config import BASE_URL

PORTAL_URL = BASE_URL + "/"
DASHBOARD_URL = BASE_URL + "/dashboard"


def login_helper(page, email=None):
    """Perform a fresh login via Microsoft Entra External ID.

    Goes to the portal, clicks Sign In, asks for email and OTP in terminal,
    and waits for the dashboard to load.

    If email is provided, it will be used directly (no prompt).
    Otherwise, the user is prompted to enter an email.

    Returns the email address used for login.
    """
    # Step 1: Open portal
    print("Opening Detego Health Portal...")
    page.goto(PORTAL_URL)
    page.wait_for_timeout(5000)

    # Step 2: Click Sign In
    print("Clicking Sign In button...")
    page.get_by_role("button", name="Sign In").click()
    page.wait_for_timeout(5000)

    # Step 3: Enter email
    if email:
        print(f"Using registered email: {email}")
    else:
        email = ""
        while not email:
            email = input("Enter email address: ").strip()
            if not email:
                print("Email is required. Please try again.")
    print(f"Entering email: {email}")
    page.get_by_role("textbox", name="Email address").click()
    page.get_by_role("textbox", name="Email address").fill(email)

    # Step 4: Click next/send OTP
    print("Clicking next button...")
    page.get_by_test_id("usernamePrimaryButton").click()
    page.wait_for_timeout(5000)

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

    # Step 7: Wait for dashboard to load
    print("Waiting for dashboard to load...")
    try:
        page.wait_for_url("**/dashboard**", timeout=30000)
        print(f"Dashboard loaded: {page.url}")
    except Exception:
        print(f"Dashboard URL not detected. Current URL: {page.url}")

    # Wait for SPA refresh to complete
    page.wait_for_timeout(8000)
    print(f"Login complete. Current URL: {page.url}")

    return email
