"""
Generate a PDF report of all 18 test cases for the Detego Health Provider Portal.
Reads test data JSON files and test scripts to extract test case information.
"""

import json
import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PDF = os.path.join(BASE_DIR, "test_cases_document.pdf")

# Styles
styles = getSampleStyleSheet()
title_style = ParagraphStyle(
    "CustomTitle", parent=styles["Title"], fontSize=22, spaceAfter=6,
    textColor=colors.HexColor("#1a237e")
)
subtitle_style = ParagraphStyle(
    "Subtitle", parent=styles["Normal"], fontSize=12, spaceAfter=20,
    textColor=colors.HexColor("#455a64"), alignment=1
)
module_heading_style = ParagraphStyle(
    "ModuleHeading", parent=styles["Heading1"], fontSize=15, spaceBefore=18,
    spaceAfter=10, textColor=colors.HexColor("#1565c0"),
    borderWidth=1, borderColor=colors.HexColor("#1565c0"), borderPadding=4
)
cell_style = ParagraphStyle(
    "CellStyle", parent=styles["Normal"], fontSize=7.5, leading=10,
    wordWrap="CJK"
)
cell_bold = ParagraphStyle(
    "CellBold", parent=cell_style, fontName="Helvetica-Bold"
)
header_style = ParagraphStyle(
    "HeaderStyle", parent=styles["Normal"], fontSize=8, leading=10,
    fontName="Helvetica-Bold", textColor=colors.white, wordWrap="CJK"
)


def P(text, style=cell_style):
    """Create a Paragraph with the given text, escaping HTML entities."""
    safe = str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    safe = safe.replace("\n", "<br/>")
    return Paragraph(safe, style)


def build_registration_test_cases():
    """Extract registration test cases from test_registration.py."""
    return [
        {
            "tc_id": "REG-TC01",
            "description": "New user registration - Happy path with valid data",
            "steps": (
                "1. Open Detego Health Portal\n"
                "2. Click 'Create an account'\n"
                "3. Click 'Begin Registration'\n"
                "4. Enter email address\n"
                "5. Click Continue, receive verification code\n"
                "6. Enter 8-digit verification code\n"
                "7. Accept Terms & Conditions\n"
                "8. Fill personal details (First Name, Last Name, TIN, Phone)\n"
                "9. Fill claim verification (Member ID, DOB, Date of Service, Payments)\n"
                "10. Click Submit"
            ),
            "test_data": (
                "Email: bhanupratasingh.qa900@gmail.com\n"
                "First Name: Bhanu\n"
                "Last Name: Singh\n"
                "TIN: 363261413\n"
                "Phone: (789) 456-1234\n"
                "Member ID: 684434742\n"
                "Member DOB: 1976-06-08\n"
                "Date of Service: 2026-03-06\n"
                "Date of Service: 2026-03-06"
            ),
            "expected": "'Registration Complete!' heading is displayed"
        }
    ]


def build_login_test_cases():
    """Extract login test cases from login.py."""
    return [
        {
            "tc_id": "LOGIN-TC01",
            "description": "Valid login with registered email and correct OTP",
            "steps": (
                "1. Open Detego Health Portal\n"
                "2. Click 'Sign In' button\n"
                "3. Enter registered email address\n"
                "4. Click Next to receive OTP\n"
                "5. Enter OTP received via email\n"
                "6. Click 'Sign in'\n"
                "7. Verify dashboard loads with 'Welcome' text"
            ),
            "test_data": "Email: bhanupratasingh.qa900@gmail.com\nOTP: (received via email)",
            "expected": (
                "Login successful - dashboard page loads.\n"
                "URL contains portal domain.\n"
                "'Welcome' text visible on dashboard."
            )
        }
    ]


def build_claim_status_test_cases():
    """Load claim status test cases from JSON."""
    path = os.path.join(BASE_DIR, "claim_test_data.json")
    with open(path, "r") as f:
        data = json.load(f)

    action_steps = {
        "check_status": (
            "1. Navigate to Dashboard\n"
            "2. Click 'Claim Status' button\n"
            "3. Fill Member ID and Member DOB\n"
            "4. Click 'Check Status'\n"
            "5. Verify result page content"
        ),
        "go_back_to_dashboard": (
            "1. Navigate to Dashboard\n"
            "2. Click 'Claim Status' button\n"
            "3. Click 'Go Back' button\n"
            "4. Verify return to dashboard"
        ),
    }

    results = []
    for tc in data:
        tid = f"CS-{tc['test_id']}"
        action = tc["action"]
        steps = action_steps.get(action, "See test script")

        test_data_parts = []
        if tc.get("member_id"):
            test_data_parts.append(f"Member ID: {tc['member_id']}")
        elif action == "check_status":
            test_data_parts.append("Member ID: (empty)")
        if tc.get("member_dob"):
            test_data_parts.append(f"Member DOB: {tc['member_dob']}")
        elif action == "check_status":
            test_data_parts.append("Member DOB: (empty)")
        if not test_data_parts:
            test_data_parts.append("N/A - no form input")

        expected_parts = [f"Expected: {', '.join(tc['expected_texts'])}"]
        if tc.get("not_expected_texts"):
            expected_parts.append(f"Not expected: {', '.join(tc['not_expected_texts'])}")

        results.append({
            "tc_id": tid,
            "description": tc["description"],
            "steps": steps,
            "test_data": "\n".join(test_data_parts),
            "expected": "\n".join(expected_parts),
        })
    return results


def build_eligibility_test_cases():
    """Load eligibility test cases from JSON."""
    path = os.path.join(BASE_DIR, "eligibility_test_data.json")
    with open(path, "r") as f:
        data = json.load(f)

    action_steps = {
        "check_eligibility": (
            "1. Navigate to Dashboard\n"
            "2. Click 'Member Eligibility' button\n"
            "3. Fill Member ID and Member DOB\n"
            "4. Click 'Check Eligibility'\n"
            "5. Verify result page content"
        ),
        "go_back_to_dashboard": (
            "1. Navigate to Dashboard\n"
            "2. Click 'Member Eligibility' button\n"
            "3. Click 'Go Back' button\n"
            "4. Verify return to dashboard"
        ),
        "submit_then_new_search": (
            "1. Navigate to Dashboard\n"
            "2. Click 'Member Eligibility' button\n"
            "3. Fill valid Member ID and DOB\n"
            "4. Click 'Check Eligibility'\n"
            "5. On results page, click 'New Search'\n"
            "6. Verify return to eligibility form"
        ),
        "submit_then_back_to_dashboard": (
            "1. Navigate to Dashboard\n"
            "2. Click 'Member Eligibility' button\n"
            "3. Fill valid Member ID and DOB\n"
            "4. Click 'Check Eligibility'\n"
            "5. On results page, click 'Back to Dashboard'\n"
            "6. Verify return to dashboard"
        ),
    }

    results = []
    for tc in data:
        tid = f"ME-{tc['test_id']}"
        action = tc["action"]
        steps = action_steps.get(action, "See test script")

        test_data_parts = []
        if tc.get("member_id"):
            test_data_parts.append(f"Member ID: {tc['member_id']}")
        elif action == "check_eligibility":
            test_data_parts.append("Member ID: (empty)")
        if tc.get("member_dob"):
            test_data_parts.append(f"Member DOB: {tc['member_dob']}")
        elif action == "check_eligibility":
            test_data_parts.append("Member DOB: (empty)")
        if not test_data_parts:
            test_data_parts.append("N/A - no form input")

        expected_parts = [f"Expected: {', '.join(tc['expected_texts'])}"]
        if tc.get("not_expected_texts"):
            expected_parts.append(f"Not expected: {', '.join(tc['not_expected_texts'])}")

        results.append({
            "tc_id": tid,
            "description": tc["description"],
            "steps": steps,
            "test_data": "\n".join(test_data_parts),
            "expected": "\n".join(expected_parts),
        })
    return results


def build_navigation_test_cases():
    """Load navigation test cases from JSON."""
    path = os.path.join(BASE_DIR, "navigation_test_data.json")
    with open(path, "r") as f:
        data = json.load(f)

    results = []
    for tc in data:
        tid = f"NAV-{tc['test_id']}"
        action = tc["action"]

        if action == "click_logo":
            steps = (
                "1. Navigate to Dashboard\n"
                "2. Click Detego Health logo\n"
                "3. Verify stays on dashboard"
            )
            test_data = "N/A - logo click only"
        elif action == "navigate_then_click_logo":
            target = tc.get("navigate_to", "sub-page")
            steps = (
                f"1. Navigate to Dashboard\n"
                f"2. Click '{target}' button\n"
                "3. Click Detego Health logo\n"
                "4. Verify return to dashboard"
            )
            test_data = f"Navigate to: {target}"
        elif action == "click_link_then_back":
            link = tc.get("link_name", "link")
            steps = (
                f"1. Navigate to Dashboard\n"
                f"2. Click '{link}' link in footer\n"
                f"3. Verify '{tc.get('expected_heading', link)}' heading visible\n"
                "4. Click 'Back to Dashboard'\n"
                "5. Verify return to dashboard"
            )
            test_data = f"Link: {link}"
        else:
            steps = "See test script"
            test_data = "N/A"

        expected = (
            f"URL contains: {tc.get('expected_url_contains', 'dashboard')}\n"
            f"Expected text: {', '.join(tc['expected_texts'])}"
        )

        results.append({
            "tc_id": tid,
            "description": tc["description"],
            "steps": steps,
            "test_data": test_data,
            "expected": expected,
        })
    return results


def build_contact_us_test_cases():
    """Contact Us test cases - placeholder for future contact_us_test_data.json."""
    return []


def create_module_table(test_cases):
    """Create a table for a module's test cases with proper wrapping."""
    col_widths = [0.7 * inch, 1.6 * inch, 2.4 * inch, 1.8 * inch, 2.0 * inch]

    header = [
        P("TC ID", header_style),
        P("Test Scenario / Description", header_style),
        P("Steps", header_style),
        P("Test Data", header_style),
        P("Expected Result", header_style),
    ]

    table_data = [header]
    for tc in test_cases:
        row = [
            P(tc["tc_id"], cell_bold),
            P(tc["description"], cell_style),
            P(tc["steps"], cell_style),
            P(tc["test_data"], cell_style),
            P(tc["expected"], cell_style),
        ]
        table_data.append(row)

    table = Table(table_data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        # Header
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1565c0")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        # Body
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 7.5),
        ("TOPPADDING", (0, 1), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        # Grid
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#b0bec5")),
        # Alternating row colors
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))

    # Alternating row colors
    for i in range(1, len(table_data)):
        bg = colors.HexColor("#f5f7fa") if i % 2 == 0 else colors.white
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, i), (-1, i), bg),
        ]))

    return table


def generate_pdf():
    """Generate the full test cases PDF document."""
    doc = SimpleDocTemplate(
        OUTPUT_PDF,
        pagesize=landscape(letter),
        leftMargin=0.5 * inch,
        rightMargin=0.5 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.5 * inch,
    )

    elements = []

    # Title
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph(
        "Detego Health Provider Portal - Test Cases Document", title_style
    ))
    elements.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", subtitle_style
    ))
    elements.append(Paragraph(
        "Total Test Cases: 18 | Modules: 6", subtitle_style
    ))
    elements.append(Spacer(1, 0.2 * inch))

    # Horizontal rule
    line_table = Table([[""]],
                       colWidths=[9.5 * inch], rowHeights=[2])
    line_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#1565c0")),
    ]))
    elements.append(line_table)
    elements.append(Spacer(1, 0.3 * inch))

    # Define modules
    modules = [
        ("1. Registration Module", build_registration_test_cases(), "1 Test Case"),
        ("2. Login Module", build_login_test_cases(), "1 Test Case"),
        ("3. Claim Status Module", build_claim_status_test_cases(), "5 Test Cases"),
        ("4. Member Eligibility Module", build_eligibility_test_cases(), "6 Test Cases"),
        ("5. Navigation Module", build_navigation_test_cases(), "5 Test Cases"),
    ]

    # Count check
    total = sum(len(m[1]) for m in modules)
    print(f"Total test cases collected: {total}")

    for i, (module_name, test_cases, count_label) in enumerate(modules):
        if i > 0:
            elements.append(Spacer(1, 0.15 * inch))

        # Module heading with count
        elements.append(Paragraph(
            f"{module_name} &nbsp;&nbsp;<font size=10 color='#455a64'>({count_label})</font>",
            module_heading_style
        ))
        elements.append(Spacer(1, 0.1 * inch))

        # Table
        table = create_module_table(test_cases)
        elements.append(table)
        elements.append(Spacer(1, 0.2 * inch))

    # Footer note
    elements.append(Spacer(1, 0.3 * inch))
    footer_line = Table([[""]],
                        colWidths=[9.5 * inch], rowHeights=[1])
    footer_line.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#b0bec5")),
    ]))
    elements.append(footer_line)
    elements.append(Spacer(1, 0.1 * inch))
    elements.append(Paragraph(
        "This document is auto-generated from test data files and test scripts. "
        "All test cases are executed using Playwright automation framework with Python.",
        ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8,
                       textColor=colors.HexColor("#78909c"), alignment=1)
    ))

    doc.build(elements)
    print(f"\nPDF generated successfully: {OUTPUT_PDF}")


if __name__ == "__main__":
    generate_pdf()
