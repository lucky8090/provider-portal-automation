
# pip install reportlab

import os
import json
from datetime import datetime
from playwright.sync_api import sync_playwright
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from utils import login_helper
from test_registration_with_contact import run as run_registration
from test_claim_status import run as run_claim_status
from test_member_eligibility import run as run_member_eligibility
from test_navigation import run as run_navigation
from test_dashboard_contact_us import run as run_dashboard_contact_us
from test_dashboard_ui import run as run_dashboard_ui
from test_sign_out import run as run_sign_out

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "test_report.pdf")


def load_descriptions():
    """Load test descriptions from JSON files and map to result keys."""
    descriptions = {}

    # Registration with Contact Us - keys come directly from the test results dict
    # so they are self-describing (e.g. "Registration - CU-Step1 - Empty Submit Validation")

    # Claim Status
    path = os.path.join(BASE_DIR, "claim_test_data.json")
    if os.path.exists(path):
        with open(path, "r") as f:
            for tc in json.load(f):
                descriptions[f"Claim Status - {tc['test_id']}"] = tc["description"]

    # Member Eligibility
    path = os.path.join(BASE_DIR, "eligibility_test_data.json")
    if os.path.exists(path):
        with open(path, "r") as f:
            for tc in json.load(f):
                descriptions[f"Eligibility - {tc['test_id']}"] = tc["description"]

    # Navigation
    path = os.path.join(BASE_DIR, "navigation_test_data.json")
    if os.path.exists(path):
        with open(path, "r") as f:
            for tc in json.load(f):
                descriptions[f"Navigation - {tc['test_id']}"] = tc["description"]

    return descriptions


def get_module(key):
    """Get module name from result key."""
    if key.startswith("Claim Status"):
        return "Claim Status"
    elif key.startswith("Eligibility"):
        return "Member Eligibility"
    elif key.startswith("Navigation"):
        return "Navigation"
    elif key.startswith("Dashboard UI"):
        return "Dashboard UI"
    elif key.startswith("Dashboard Contact"):
        return "Contact Us (Dashboard)"
    elif key.startswith("Sign Out"):
        return "Sign Out"
    elif "Incomplete Reg" in key and "CU-" in key:
        return "Contact Us (Incomplete Reg)"
    elif "Incomplete Reg" in key:
        return "Incomplete Registration"
    elif "Registration" in key and "CU-" in key:
        return "Contact Us (Registration)"
    elif "Registration" in key:
        return "Registration"
    elif "Login" in key:
        return "Login"
    else:
        return "Other"


def generate_pdf(results, descriptions, execution_time):
    """Generate PDF test report."""
    doc = SimpleDocTemplate(
        REPORT_FILE,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=18,
        spaceAfter=6,
    )
    elements.append(Paragraph("Detego Health Provider Portal", title_style))
    elements.append(Paragraph("Test Automation Report", title_style))
    elements.append(Spacer(1, 12))

    # Date and time
    info_style = ParagraphStyle(
        "Info",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.grey,
    )
    elements.append(Paragraph(f"Execution Date: {execution_time}", info_style))
    elements.append(Spacer(1, 20))

    # Summary
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed

    summary_heading = ParagraphStyle(
        "SummaryHeading",
        parent=styles["Heading2"],
        fontSize=14,
        spaceAfter=10,
    )
    elements.append(Paragraph("Summary", summary_heading))

    summary_data = [
        ["Total Tests", "Passed", "Failed"],
        [str(total), str(passed), str(failed)],
    ]
    summary_table = Table(summary_data, colWidths=[2 * inch, 2 * inch, 2 * inch])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 10),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 8),
        ("TOPPADDING", (0, 1), (-1, -1), 8),
        ("BACKGROUND", (1, 1), (1, 1), colors.HexColor("#27ae60")),
        ("TEXTCOLOR", (1, 1), (1, 1), colors.white),
        ("BACKGROUND", (2, 1), (2, 1), colors.HexColor("#e74c3c") if failed > 0 else colors.HexColor("#27ae60")),
        ("TEXTCOLOR", (2, 1), (2, 1), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#bdc3c7")),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 25))

    # Detailed results grouped by module
    elements.append(Paragraph("Detailed Results", summary_heading))

    # Group results by module, preserving insertion order
    modules = {}
    for key in results:
        module = get_module(key)
        if module not in modules:
            modules[module] = []
        modules[module].append(key)

    module_heading = ParagraphStyle(
        "ModuleHeading",
        parent=styles["Heading3"],
        fontSize=12,
        spaceBefore=15,
        spaceAfter=8,
        textColor=colors.HexColor("#2c3e50"),
    )

    id_cell_style = ParagraphStyle(
        "IdCell",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        fontName="Helvetica-Bold",
    )

    desc_cell_style = ParagraphStyle(
        "DescCell",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        wordWrap="CJK",
    )

    # Column widths: Test ID 1.6in, Description 3.7in, Status 0.7in = 6.0in total
    col_widths = [1.6 * inch, 3.7 * inch, 0.7 * inch]

    for module_name, keys in modules.items():
        elements.append(Paragraph(module_name, module_heading))

        table_data = [["Test ID", "Description", "Status"]]
        for key in keys:
            # Extract test ID
            if " - " in key:
                test_id = key.split(" - ", 1)[1]
            else:
                test_id = key

            description = descriptions.get(key, key)
            status = "PASS" if results[key] else "FAIL"
            table_data.append([
                Paragraph(test_id, id_cell_style),
                Paragraph(description, desc_cell_style),
                status,
            ])

        table = Table(table_data, colWidths=col_widths)

        # Build row-level styles
        table_styles = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#34495e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("ALIGN", (2, 0), (2, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
            ("TOPPADDING", (0, 0), (-1, 0), 10),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 8),
            ("TOPPADDING", (0, 1), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#bdc3c7")),
        ]

        # Color each status cell green/red
        for i in range(1, len(table_data)):
            status_val = results[keys[i - 1]]
            bg = colors.HexColor("#27ae60") if status_val else colors.HexColor("#e74c3c")
            table_styles.append(("BACKGROUND", (2, i), (2, i), bg))
            table_styles.append(("TEXTCOLOR", (2, i), (2, i), colors.white))
            table_styles.append(("FONTNAME", (2, i), (2, i), "Helvetica-Bold"))
            # Alternate row background
            if i % 2 == 0:
                table_styles.append(("BACKGROUND", (0, i), (1, i), colors.HexColor("#f5f6fa")))

        table.setStyle(TableStyle(table_styles))
        elements.append(table)

    # Footer
    elements.append(Spacer(1, 30))
    footer_style = ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.grey,
        alignment=1,
    )
    elements.append(Paragraph("Generated by Detego Health Test Automation Framework", footer_style))

    doc.build(elements)


def main():
    results = {}
    execution_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sync_playwright() as playwright:

        # ==============================================================
        # PHASE 1: Registration (own browser - starts from scratch)
        # ==============================================================
        print("\n" + "#" * 60)
        print("  TEST 1: REGISTRATION WITH CONTACT US")
        print("#" * 60 + "\n")
        try:
            reg_results = run_registration(playwright, auto_close=True)
            for test_id, passed in reg_results.items():
                results[f"Registration - {test_id}"] = passed
        except Exception as e:
            print(f"Registration crashed: {e}")
            results["Registration"] = False

        # ==============================================================
        # PHASE 2: Login once, then run ALL remaining tests on same page
        # ==============================================================

        # Load captured email from registration
        captured_email = None
        captured_path = os.path.join(BASE_DIR, "captured_user_data.json")
        if os.path.exists(captured_path):
            try:
                with open(captured_path, "r") as f:
                    captured_data = json.load(f)
                    captured_email = captured_data.get("email")
                print(f"\nLoaded registered email: {captured_email}")
            except Exception:
                pass

        # Open ONE browser for all remaining tests
        browser = playwright.chromium.launch(headless=False, slow_mo=500, args=["--start-maximized"])
        context = browser.new_context(no_viewport=True)
        page = context.new_page()

        # Login once using captured email (auto-fills email, only asks OTP)
        print("\n" + "#" * 60)
        print("  LOGIN (shared session for all remaining tests)")
        print("#" * 60 + "\n")
        login_email = login_helper(page, email=captured_email)

        # Test 2: Claim Status Check (data-driven)
        print("\n" + "#" * 60)
        print("  TEST 2: CLAIM STATUS CHECK (DATA-DRIVEN)")
        print("#" * 60 + "\n")
        try:
            claim_results = run_claim_status(page)
            for test_id, passed in claim_results.items():
                results[f"Claim Status - {test_id}"] = passed
        except Exception as e:
            print(f"Claim Status crashed: {e}")
            results["Claim Status"] = False

        # Test 3: Member Eligibility Check (data-driven)
        print("\n" + "#" * 60)
        print("  TEST 3: MEMBER ELIGIBILITY CHECK (DATA-DRIVEN)")
        print("#" * 60 + "\n")
        try:
            eligibility_results = run_member_eligibility(page)
            for test_id, passed in eligibility_results.items():
                results[f"Eligibility - {test_id}"] = passed
        except Exception as e:
            print(f"Member Eligibility crashed: {e}")
            results["Member Eligibility"] = False

        # Test 4: Navigation Check (data-driven)
        print("\n" + "#" * 60)
        print("  TEST 4: NAVIGATION CHECK (DATA-DRIVEN)")
        print("#" * 60 + "\n")
        try:
            nav_results = run_navigation(page)
            for test_id, passed in nav_results.items():
                results[f"Navigation - {test_id}"] = passed
        except Exception as e:
            print(f"Navigation crashed: {e}")
            results["Navigation"] = False

        # Test 5: Dashboard UI Verification (data-driven)
        print("\n" + "#" * 60)
        print("  TEST 5: DASHBOARD UI VERIFICATION (DATA-DRIVEN)")
        print("#" * 60 + "\n")
        try:
            ui_results = run_dashboard_ui(page, login_email=login_email)
            for test_id, passed in ui_results.items():
                results[f"Dashboard UI - {test_id}"] = passed
        except Exception as e:
            print(f"Dashboard UI crashed: {e}")
            results["Dashboard UI"] = False

        # Test 6: Dashboard Contact Us (data-driven)
        print("\n" + "#" * 60)
        print("  TEST 6: DASHBOARD CONTACT US (DATA-DRIVEN)")
        print("#" * 60 + "\n")
        try:
            dcu_results = run_dashboard_contact_us(page)
            for test_id, passed in dcu_results.items():
                results[f"Dashboard Contact Us - {test_id}"] = passed
        except Exception as e:
            print(f"Dashboard Contact Us crashed: {e}")
            results["Dashboard Contact Us"] = False

        # Test 8: Sign Out (ends the shared session)
        print("\n" + "#" * 60)
        print("  TEST 8: SIGN OUT")
        print("#" * 60 + "\n")
        try:
            so_results = run_sign_out(page)
            for test_id, passed in so_results.items():
                results[f"Sign Out - {test_id}"] = passed
        except Exception as e:
            print(f"Sign Out crashed: {e}")
            results["Sign Out"] = False

        # Close shared browser session
        print("\nShared session tests complete. Closing browser...")
        context.close()
        browser.close()

    # Terminal Report
    passed = sum(1 for v in results.values() if v)
    failed = sum(1 for v in results.values() if not v)
    total = len(results)

    print("\n" + "=" * 60)
    print("  FINAL TEST REPORT")
    print("=" * 60)
    for name, result in results.items():
        status = "PASSED" if result else "FAILED"
        print(f"  {name:.<40} {status}")
    print("-" * 60)
    print(f"  Total: {total}  |  Passed: {passed}  |  Failed: {failed}")
    print("=" * 60)

    if failed == 0:
        print("\n  ALL TESTS PASSED!\n")
    else:
        print(f"\n  {failed} TEST(S) FAILED!\n")

    # PDF Report
    descriptions = load_descriptions()
    generate_pdf(results, descriptions, execution_time)
    print(f"PDF report saved to {REPORT_FILE}")


if __name__ == "__main__":
    main()
