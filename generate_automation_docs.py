"""
Generate Automation_Documentation.pdf — a comprehensive guide for the
Detego Health Provider Portal test automation project.
"""

import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, ListFlowable, ListItem,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PDF = os.path.join(BASE_DIR, "Automation_Documentation.pdf")

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
_styles = getSampleStyleSheet()

TITLE_STYLE = ParagraphStyle(
    "DocTitle", parent=_styles["Title"], fontSize=24, leading=30,
    textColor=colors.HexColor("#1a237e"), spaceAfter=4, alignment=TA_CENTER,
)
SUBTITLE_STYLE = ParagraphStyle(
    "DocSubtitle", parent=_styles["Normal"], fontSize=12, leading=16,
    textColor=colors.HexColor("#455a64"), alignment=TA_CENTER, spaceAfter=20,
)
SECTION_STYLE = ParagraphStyle(
    "SectionHeading", parent=_styles["Heading1"], fontSize=16, leading=20,
    textColor=colors.white, spaceBefore=20, spaceAfter=10,
)
SUBSECTION_STYLE = ParagraphStyle(
    "SubSection", parent=_styles["Heading2"], fontSize=13, leading=17,
    textColor=colors.HexColor("#1565c0"), spaceBefore=14, spaceAfter=6,
)
BODY_STYLE = ParagraphStyle(
    "Body", parent=_styles["Normal"], fontSize=10, leading=14,
    spaceAfter=6, wordWrap="CJK",
)
BODY_BOLD = ParagraphStyle(
    "BodyBold", parent=BODY_STYLE, fontName="Helvetica-Bold",
)
CODE_STYLE = ParagraphStyle(
    "Code", parent=_styles["Normal"], fontName="Courier", fontSize=9,
    leading=13, backColor=colors.HexColor("#f5f5f5"), borderWidth=0.5,
    borderColor=colors.HexColor("#ccc"), borderPadding=6,
    spaceBefore=4, spaceAfter=8, leftIndent=12,
)
BULLET_STYLE = ParagraphStyle(
    "Bullet", parent=BODY_STYLE, leftIndent=20, bulletIndent=8,
    spaceBefore=2, spaceAfter=2,
)
FOOTER_STYLE = ParagraphStyle(
    "Footer", parent=_styles["Normal"], fontSize=8, leading=10,
    textColor=colors.HexColor("#78909c"), alignment=TA_CENTER,
)
TABLE_HEADER_STYLE = ParagraphStyle(
    "TH", parent=_styles["Normal"], fontSize=9, leading=12,
    fontName="Helvetica-Bold", textColor=colors.white, wordWrap="CJK",
)
TABLE_CELL_STYLE = ParagraphStyle(
    "TD", parent=_styles["Normal"], fontSize=9, leading=12, wordWrap="CJK",
)

DARK_BLUE = colors.HexColor("#1a237e")
MID_BLUE = colors.HexColor("#1565c0")
LIGHT_BG = colors.HexColor("#f5f7fa")
GRID_COLOR = colors.HexColor("#b0bec5")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _esc(text):
    return (str(text)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br/>"))


def section_banner(title):
    """Return a coloured table that acts as a section heading banner."""
    t = Table(
        [[Paragraph(title, SECTION_STYLE)]],
        colWidths=[6.7 * inch],
        rowHeights=[36],
    )
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), MID_BLUE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def body(text):
    return Paragraph(_esc(text), BODY_STYLE)


def bold(text):
    return Paragraph(f"<b>{_esc(text)}</b>", BODY_STYLE)


def code(text):
    return Paragraph(_esc(text), CODE_STYLE)


def bullets(items):
    return ListFlowable(
        [ListItem(Paragraph(_esc(i), BULLET_STYLE), bulletColor=MID_BLUE)
         for i in items],
        bulletType="bullet", start="",
        bulletFontSize=8, leftIndent=20, bulletOffsetY=-1,
    )


def two_col_table(rows, col1_width=2.2 * inch, col2_width=4.5 * inch):
    data = []
    for label, value in rows:
        data.append([
            Paragraph(f"<b>{_esc(label)}</b>", TABLE_CELL_STYLE),
            Paragraph(_esc(value), TABLE_CELL_STYLE),
        ])
    t = Table(data, colWidths=[col1_width, col2_width])
    style_cmds = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID_COLOR),
    ]
    for i in range(len(data)):
        if i % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT_BG))
    t.setStyle(TableStyle(style_cmds))
    return t


def file_table(rows):
    header = [
        Paragraph("File", TABLE_HEADER_STYLE),
        Paragraph("Description", TABLE_HEADER_STYLE),
    ]
    data = [header]
    for fname, desc in rows:
        data.append([
            Paragraph(f"<b>{_esc(fname)}</b>", TABLE_CELL_STYLE),
            Paragraph(_esc(desc), TABLE_CELL_STYLE),
        ])
    t = Table(data, colWidths=[2.6 * inch, 4.1 * inch])
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), MID_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID_COLOR),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT_BG))
    t.setStyle(TableStyle(style_cmds))
    return t


def numbered_steps(items):
    return ListFlowable(
        [ListItem(Paragraph(_esc(i), BULLET_STYLE), bulletColor=MID_BLUE)
         for i in items],
        bulletType="1", bulletFontSize=9,
        leftIndent=24, bulletOffsetY=-1,
    )


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------
def sec_project_overview():
    els = [section_banner("1. Project Overview")]
    els.append(two_col_table([
        ("Portal", "Detego Health Provider Portal"),
        ("Purpose",
         "Automated testing of registration, login, dashboard, claim status, "
         "member eligibility, navigation, contact us, and sign out flows"),
        ("Built With", "Python + Playwright + Claude Code"),
    ]))
    return els


def sec_tech_stack():
    els = [section_banner("2. Tech Stack")]
    els.append(file_table([
        ("Python 3.x", "Programming language"),
        ("Playwright", "Browser automation framework"),
        ("Claude Code", "AI coding assistant used to write/edit test files from terminal"),
        ("reportlab", "PDF report generation"),
        ("Node.js + npm", "Required for Claude Code installation"),
    ]))
    return els


def sec_installation():
    els = [section_banner("3. Complete Installation Guide")]

    # Step 1
    els.append(Paragraph("<b>Step 1 — Install Python</b>", SUBSECTION_STYLE))
    els.append(bullets([
        "Download from https://www.python.org/downloads/",
        'During install: CHECK "Add Python to PATH" checkbox',
        "Verify: open PowerShell and run:",
    ]))
    els.append(code("python --version"))

    # Step 2
    els.append(Paragraph("<b>Step 2 — Install Playwright</b>", SUBSECTION_STYLE))
    els.append(body("Open PowerShell and run:"))
    els.append(code("pip install playwright\nplaywright install chromium"))
    els.append(body("Verify:"))
    els.append(code("playwright --version"))

    # Step 3
    els.append(Paragraph("<b>Step 3 — Install reportlab</b>", SUBSECTION_STYLE))
    els.append(code("pip install reportlab"))

    # Step 4
    els.append(Paragraph("<b>Step 4 — Install Node.js</b>", SUBSECTION_STYLE))
    els.append(bullets([
        "Download LTS from https://nodejs.org/en/download",
        'Install with default settings, CHECK "Add to PATH"',
        "Close and reopen PowerShell",
        "Verify:",
    ]))
    els.append(code("node --version\nnpm --version"))
    els.append(body("If npm is not found, run:"))
    els.append(code("Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned"))

    # Step 5
    els.append(Paragraph("<b>Step 5 — Install Claude Code</b>", SUBSECTION_STYLE))
    els.append(code("npm install -g @anthropic-ai/claude-code"))
    els.append(body("Verify:"))
    els.append(code("claude --version"))
    els.append(bullets([
        'First time: run "claude" in PowerShell — it opens a browser for login with your Claude Pro account.',
    ]))
    return els


def sec_folder_structure():
    els = [section_banner("4. Folder Structure")]
    els.append(body("C:\\Playwright"))
    els.append(Spacer(1, 4))

    els.append(Paragraph("<b>Python Scripts</b>", SUBSECTION_STYLE))
    els.append(file_table([
        ("config.py", "BASE_URL and project settings"),
        ("run_all_tests.py", "Master test runner — executes all modules, generates PDF report"),
        ("utils.py", "Shared login helper used by run_all_tests.py"),
        ("login.py", "Basic standalone login script"),
        ("save_session.py", "Login and save session to auth.json"),
        ("test_registration_with_contact.py", "Full registration + contact us form on each step"),
        ("test_incomplete_registration.py", "Incomplete registration resume flow"),
        ("test_claim_status.py", "Claim status data-driven tests"),
        ("test_member_eligibility.py", "Member eligibility data-driven tests"),
        ("test_navigation.py", "Logo click, privacy policy, terms of use navigation tests"),
        ("test_dashboard_contact_us.py", "Dashboard contact us form tests"),
        ("test_dashboard_ui.py", "Dashboard element verification (welcome name, email, provider)"),
        ("test_sign_out.py", "Sign out and session verification"),
        ("generate_test_cases_report.py", "Generates test cases PDF (test_cases_document.pdf)"),
        ("generate_automation_docs.py", "Generates this documentation (Automation_Documentation.pdf)"),
    ]))

    els.append(Spacer(1, 8))
    els.append(Paragraph("<b>JSON Test Data Files</b>", SUBSECTION_STYLE))
    els.append(file_table([
        ("claim_test_data.json", "Test cases for claim status checks"),
        ("eligibility_test_data.json", "Test cases for member eligibility checks"),
        ("navigation_test_data.json", "Test cases for logo, privacy policy, terms of use links"),
        ("dashboard_contact_us_test_data.json", "Test cases for dashboard contact us form"),
        ("dashboard_ui_test_data.json", "Test cases for dashboard UI element verification"),
        ("incomplete_reg_test_data.json", "Test cases for incomplete registration flow"),
        ("reg_contact_us_test_data.json", "Test cases for contact us during registration"),
        ("captured_user_data.json", "Stores email, first_name, last_name from registration for dashboard verification"),
        ("auth.json", "Saved browser session (auth state)"),
    ]))
    return els


def sec_config_management():
    els = [section_banner("5. Config Management")]
    els.append(body(
        "config.py contains the single BASE_URL variable. All test files import "
        "BASE_URL from config.py — URLs are never hardcoded in test scripts."
    ))
    els.append(Spacer(1, 4))
    els.append(body("To switch environments, change one line in config.py:"))
    els.append(Spacer(1, 4))
    els.append(two_col_table([
        ("Non-Production (NP)",
         "https://dto-ai-portal-np-web-fnhzc8fvdxd3dad6.eastus-01.azurewebsites.net"),
        ("Production",
         "https://dto-ai-portal-pr-web-gagzafdrdhhqatas.eastus-01.azurewebsites.net"),
    ]))
    return els


def sec_test_data():
    els = [section_banner("6. Test Data Management")]
    els.append(bullets([
        "All test data is stored in JSON files — one per module.",
        "Each JSON entry contains: test_id, description, input data, and expected result.",
        "To add a new test case: add an entry in the JSON file. No code change needed.",
        "The test script reads the JSON at runtime and iterates over every entry.",
    ]))
    els.append(Spacer(1, 4))
    els.append(Paragraph("<b>JSON Files</b>", SUBSECTION_STYLE))
    els.append(bullets([
        "claim_test_data.json",
        "eligibility_test_data.json",
        "navigation_test_data.json",
        "dashboard_contact_us_test_data.json",
        "dashboard_ui_test_data.json",
        "incomplete_reg_test_data.json",
        "reg_contact_us_test_data.json",
    ]))
    return els


def sec_test_execution():
    els = [section_banner("7. Test Execution")]
    els.append(bold("Run all tests:"))
    els.append(code("cd C:\\Playwright\npython run_all_tests.py"))
    els.append(bold("Run an individual test:"))
    els.append(code("python test_claim_status.py"))
    els.append(body(
        "A PDF report (test_report.pdf) is generated automatically at the end of "
        "run_all_tests.py with a summary and per-module results."
    ))
    return els


def sec_execution_order():
    els = [section_banner("8. Test Execution Order")]
    els.append(numbered_steps([
        "Registration with Contact Us (own browser, new email)",
        "Login with registered email (new shared browser, email auto-filled, only OTP needed)",
        "Dashboard UI verification (shared session)",
        "Claim Status tests (shared session)",
        "Member Eligibility tests (shared session)",
        "Navigation tests (shared session)",
        "Dashboard Contact Us (shared session)",
        "Sign Out (shared session ends)",
        "Incomplete Registration flow (own browser, new email)",
    ]))
    return els


def sec_browser_session():
    els = [section_banner("9. Browser Session Management")]
    els.append(two_col_table([
        ("Registration", "Own browser — starts from scratch, closes after completion"),
        ("Login", "New browser opens, stays open for tests 3-8"),
        ("Tests 3-8", "Same browser, same page, no re-login needed"),
        ("Sign Out", "Ends the shared session, browser closes"),
        ("Incomplete Registration", "Own browser — separate flow, independent email"),
    ], col1_width=1.8 * inch, col2_width=4.9 * inch))
    els.append(Spacer(1, 6))
    els.append(body(
        "Browser is always maximized using --start-maximized flag and no_viewport=True."
    ))
    return els


def sec_otp_handling():
    els = [section_banner("10. OTP / MFA Handling")]
    els.append(bullets([
        "Portal uses Microsoft Entra External ID for authentication.",
        "An OTP is sent to the user's email on every login — it changes each time.",
        'The script pauses at the OTP step and shows "Enter OTP here:" in the terminal.',
        "User checks their email, enters the OTP, and the script continues.",
        "Everything else is fully automated.",
        "After registration, the login test auto-fills the registered email — only the OTP is prompted.",
        "auth.json session approach was tried but doesn't work reliably with Entra — a fresh login is used instead.",
    ]))
    return els


def sec_user_data_capture():
    els = [section_banner("11. User Data Capture & Verification")]
    els.append(bullets([
        "During registration: email, first_name, and last_name are saved to captured_user_data.json.",
        "test_dashboard_ui.py reads this file after login.",
        "Compares: welcome name on dashboard = first_name from file.",
        "Compares: header email = email from file.",
        "Provider name: just checks it is not empty (value comes from backend, cannot be predicted).",
        "If the file doesn't exist (running dashboard test standalone): values are verified as not empty/null.",
    ]))
    return els


def sec_contact_us_data():
    els = [section_banner("12. Contact Us Dummy Data")]
    els.append(two_col_table([
        ("Name", "QA Automation Bot"),
        ("Email", "bhanu@pisteyo.com"),
        ("Subject (dashboard)", "[AUTO-TEST] Ignore - Contact Query"),
        ("Description format",
         "This is test message from pisteyo team. Please ignore this message. Ref: [UNIQUE-REF]"),
        ("Ref codes", "REG-STEP2, REG-STEP3, REG-STEP4, DASH-CONTACT"),
        ("Claim Number", "AUTO-TEST-000 (when Claims topic is selected)"),
    ], col1_width=2.0 * inch, col2_width=4.7 * inch))
    els.append(Spacer(1, 6))
    els.append(body(
        "Purpose: care guides see [AUTO-TEST] and know the message is from "
        "the testing team, not a real user."
    ))
    return els


def sec_codegen():
    els = [section_banner("13. How to Record New Flows (Codegen)")]
    els.append(bold("Basic recording:"))
    els.append(code("playwright codegen https://portal-url.com"))
    els.append(bold("With saved login session:"))
    els.append(code("playwright codegen --load-storage=auth.json https://portal-url.com/dashboard"))
    els.append(bullets([
        "Perform the flow manually — codegen records every action as Python code.",
        "Copy the recorded code, paste it in Claude Code, and ask it to create a data-driven test.",
    ]))
    return els


def sec_add_test_cases():
    els = [section_banner("14. How to Add New Test Cases")]
    els.append(numbered_steps([
        "Open the relevant JSON test data file.",
        "Add a new entry with test_id, description, input data, and expected result.",
        "Run the test — the new case is automatically picked up.",
        "No code change is needed.",
    ]))
    return els


def sec_add_test_module():
    els = [section_banner("15. How to Add a New Test Module")]
    els.append(numbered_steps([
        "Record the flow with playwright codegen.",
        "Paste the recorded code in Claude Code.",
        "Ask Claude Code to create a data-driven test with a JSON file.",
        "Ask Claude Code to add the new module to run_all_tests.py.",
        "Run and verify.",
    ]))
    return els


def sec_pdf_report():
    els = [section_banner("16. PDF Report")]
    els.append(bullets([
        "Generated by run_all_tests.py at the end of execution.",
        "Saved as: C:\\Playwright\\test_report.pdf",
        "Contains: title, execution date/time, summary (total / passed / failed), "
        "and a detailed table per module with test ID, description, and status.",
    ]))
    return els


def sec_common_issues():
    els = [section_banner("17. Common Issues & Fixes")]
    els.append(file_table([
        ("Session expired",
         "Run save_session.py, or let run_all_tests.py handle login automatically."),
        ("Timeout exceeded",
         "SPA takes time to load. Increase wait_for_timeout value."),
        ("networkidle timeout",
         "Never use networkidle with SPA apps. Use wait_for_timeout instead."),
        ("npm not found",
         "Run: Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned, then reopen PowerShell."),
        ("Module not found playwright",
         "Run: pip install playwright"),
        ("Module not found reportlab",
         "Run: pip install reportlab"),
        ("claude not found",
         "Run: npm install -g @anthropic-ai/claude-code"),
        ("Browser opens login instead of dashboard",
         "auth.json expired. Script handles this with a fresh login."),
    ]))
    return els


def sec_important_rules():
    els = [section_banner("18. Important Rules")]
    els.append(bullets([
        "Always use BASE_URL from config.py — never hardcode URLs.",
        "Browser maximized: --start-maximized + no_viewport=True.",
        "Use page.wait_for_timeout(5000) after navigations.",
        "Never use page.wait_for_load_state('networkidle') — SPA apps never reach idle.",
        "Page objects: selectors + methods only, NO assertions.",
        "Assertions only in test files.",
        "All messages in English.",
        "Contact us forms: always use approved dummy data with [AUTO-TEST] prefix.",
    ]))
    return els


# ---------------------------------------------------------------------------
# Build PDF
# ---------------------------------------------------------------------------
def generate_pdf():
    doc = SimpleDocTemplate(
        OUTPUT_PDF,
        pagesize=A4,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )

    elements = []

    # --- Cover / Title ---
    elements.append(Spacer(1, 1.2 * inch))
    elements.append(Paragraph("Detego Health Provider Portal", TITLE_STYLE))
    elements.append(Paragraph("Automation Documentation", TITLE_STYLE))
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph(
        f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
        SUBTITLE_STYLE,
    ))
    elements.append(Spacer(1, 0.15 * inch))

    divider = Table([[""]], colWidths=[5.0 * inch], rowHeights=[2])
    divider.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), MID_BLUE),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))
    divider.hAlign = "CENTER"
    elements.append(divider)

    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph(
        "A complete guide covering project setup, architecture, test execution, "
        "session management, OTP handling, and how to extend the test suite.",
        ParagraphStyle("Intro", parent=BODY_STYLE, alignment=TA_CENTER, fontSize=11),
    ))

    elements.append(PageBreak())

    # --- Table of Contents ---
    elements.append(section_banner("Table of Contents"))
    elements.append(Spacer(1, 8))
    toc_items = [
        "1. Project Overview",
        "2. Tech Stack",
        "3. Complete Installation Guide",
        "4. Folder Structure",
        "5. Config Management",
        "6. Test Data Management",
        "7. Test Execution",
        "8. Test Execution Order",
        "9. Browser Session Management",
        "10. OTP / MFA Handling",
        "11. User Data Capture & Verification",
        "12. Contact Us Dummy Data",
        "13. How to Record New Flows (Codegen)",
        "14. How to Add New Test Cases",
        "15. How to Add a New Test Module",
        "16. PDF Report",
        "17. Common Issues & Fixes",
        "18. Important Rules",
    ]
    for item in toc_items:
        elements.append(Paragraph(item, ParagraphStyle(
            "TOC", parent=BODY_STYLE, fontSize=11, leading=18,
            leftIndent=20, spaceBefore=0, spaceAfter=0,
        )))
    elements.append(PageBreak())

    # --- Sections ---
    section_builders = [
        sec_project_overview,
        sec_tech_stack,
        sec_installation,
        sec_folder_structure,
        sec_config_management,
        sec_test_data,
        sec_test_execution,
        sec_execution_order,
        sec_browser_session,
        sec_otp_handling,
        sec_user_data_capture,
        sec_contact_us_data,
        sec_codegen,
        sec_add_test_cases,
        sec_add_test_module,
        sec_pdf_report,
        sec_common_issues,
        sec_important_rules,
    ]

    for builder in section_builders:
        elements.extend(builder())
        elements.append(Spacer(1, 16))

    # --- Footer ---
    elements.append(Spacer(1, 0.3 * inch))
    foot_line = Table([[""]], colWidths=[6.7 * inch], rowHeights=[1])
    foot_line.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), GRID_COLOR),
    ]))
    elements.append(foot_line)
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "Generated by Detego Health Test Automation Framework",
        FOOTER_STYLE,
    ))

    doc.build(elements)
    print(f"PDF generated: {OUTPUT_PDF}")


if __name__ == "__main__":
    generate_pdf()
