"""Create the three sample documents in docs/. Needs: pip install reportlab"""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

DOCS = Path(__file__).resolve().parent / "docs"

HANDBOOK = [
    ("Sunrise Tech Employee Handbook", [
        "Welcome to Sunrise Tech. This handbook explains how we work together. "
        "It applies to every full-time employee in our Pune and Kochi offices.",
        "Working hours. The normal working day is 9:30 am to 6:30 pm, Monday to Friday, "
        "with a one-hour lunch break. Core hours, when everyone must be available, are 11 am to 4 pm.",
        "Working from home. Employees may work from home on up to two days each week, "
        "after agreeing the days with their manager. New joiners work from the office "
        "for their first three months.",
    ]),
    ("Leave", [
        "Annual leave. Every employee receives 24 days of paid annual leave in each calendar year. "
        "Leave must be requested in the HR portal at least 7 days in advance. "
        "Up to 8 unused days may be carried forward to the next year; the rest lapse on 31 December.",
        "Sick leave. Employees receive 10 days of paid sick leave each year. "
        "A doctor's certificate is required for an absence of more than 2 consecutive days.",
        "Public holidays. The company observes 12 public holidays. The list for each office "
        "is published in the HR portal every December.",
    ]),
    ("Expenses", [
        "Claims. Business expenses are repaid when a claim is submitted with receipts "
        "within 30 days of the expense. Claims are paid with the next monthly salary.",
        "Meals. When working away from your home office, meals are repaid up to Rs. 800 per day. "
        "Alcohol is never repaid.",
        "Internet. Employees who work from home may claim up to Rs. 1000 per month "
        "towards their home internet bill.",
    ]),
]

TRAVEL = [
    ("Sunrise Tech Travel Policy", [
        "Approval. All business travel must be approved by your manager before any booking is made. "
        "Bookings are made through the travel desk, at least 14 days before a flight where possible.",
        "Flights. Domestic flights are booked in economy class. "
        "Business class is allowed only for international flights longer than 8 hours.",
        "Trains. For journeys shorter than 300 kilometres, travel by train is preferred. "
        "Train travel is booked in AC 2-tier or AC chair car.",
    ]),
    ("Hotels and local travel", [
        "Hotels. The hotel limit is Rs. 6000 per night in metro cities and Rs. 4000 per night elsewhere. "
        "Bookings above the limit need written approval from a director.",
        "Local travel. Taxis and auto-rickshaws are repaid in full when a receipt or app invoice is provided. "
        "Use of a personal car is repaid at Rs. 12 per kilometre.",
        "Company laptop. Carry your company laptop in your cabin bag, never in checked luggage. "
        "Report a lost or stolen laptop to the IT help desk within 2 hours.",
    ]),
]

IT_SECURITY = """Sunrise Tech IT Security Rules

Passwords. Your password must be at least 12 characters long. Never share it, not even with the IT help desk. Passwords are changed every 180 days.

Two-step login. Two-step login is compulsory for email, the HR portal and the code repository. Use the authenticator app, not SMS, where the service allows it.

Devices. Lock your screen whenever you leave your desk. Company laptops are encrypted and must not be lent to family members. Personal USB drives must not be connected to a company laptop.

Reporting. If you click a suspicious link or lose a device, tell the IT help desk at once on extension 4200. Reporting quickly is never punished.
"""


def write_pdf(path, pages):
    styles = getSampleStyleSheet()
    story = []
    for number, (heading, paragraphs) in enumerate(pages):
        if number:
            story.append(PageBreak())
        story.append(Paragraph(heading, styles["Heading1"]))
        for paragraph in paragraphs:
            story.append(Paragraph(paragraph, styles["BodyText"]))
            story.append(Spacer(1, 8))
    SimpleDocTemplate(str(path), pagesize=A4, invariant=1).build(story)


def main():
    DOCS.mkdir(exist_ok=True)
    write_pdf(DOCS / "employee_handbook.pdf", HANDBOOK)
    write_pdf(DOCS / "travel_policy.pdf", TRAVEL)
    (DOCS / "it_security.txt").write_text(IT_SECURITY, encoding="utf-8")
    print("Created 3 documents in", DOCS.name + "/")


if __name__ == "__main__":
    main()
