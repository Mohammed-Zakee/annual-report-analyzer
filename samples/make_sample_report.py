"""Generate samples/lanka_finserve_2026.pdf, a FICTIONAL annual report used for demos and tests."""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

PAGES = [
    ("Lanka FinServe PLC: Annual Report 2026", [
        "This is a fictional company and report, created only to demonstrate the Annual Report Analyzer.",
        "Lanka FinServe PLC provides digital payments, microloans and savings products to small businesses and households in Sri Lanka.",
    ]),
    ("Chairman's Message", [
        "2026 was a year of recovery for the Sri Lankan economy and a year of strong growth for Lanka FinServe.",
        "The Board has recommended a final dividend of LKR 4.50 per share, up from LKR 3.00 per share last year.",
        "Our customer base grew to 1.2 million active users, of which 38% now use the mobile app every month.",
    ]),
    ("Financial Highlights", [
        "Total revenue was LKR 18.4 billion in 2026, an increase of 21% compared with LKR 15.2 billion in 2025.",
        "Net interest income rose to LKR 11.1 billion from LKR 9.3 billion.",
        "Fee and commission income from digital payments grew 34% to LKR 5.6 billion.",
        "Net profit after tax was LKR 3.2 billion, compared with LKR 2.4 billion in 2025, an increase of 33%.",
        "Earnings per share were LKR 12.80. Return on equity improved to 16.5% from 13.9%.",
        "The cost-to-income ratio improved to 48% from 53% as more transactions moved to digital channels.",
    ]),
    ("Risk Management", [
        "The principal risks facing the Group are credit risk, liquidity risk, cyber security risk and regulatory change.",
        "The non-performing loan ratio rose to 5.8% from 4.9%, mainly in the microloan portfolio affected by high living costs.",
        "Impairment charges increased to LKR 2.1 billion. The Group has tightened lending criteria for first-time borrowers.",
        "Cyber security risk is rising as digital transactions grow; the Group invested LKR 600 million in fraud detection and security.",
        "Changes to Central Bank of Sri Lanka regulations on digital lending may increase compliance costs.",
    ]),
    ("Capital and Liquidity", [
        "The Tier 1 capital ratio was 14.2%, comfortably above the regulatory minimum of 8.5%.",
        "The liquidity coverage ratio stood at 182%. Customer deposits grew 17% to LKR 96 billion.",
    ]),
    ("Outlook", [
        "Management expects revenue growth of 15% to 18% in 2027, supported by expansion of digital payments to merchants outside Colombo.",
        "The Group plans to launch an AI-based credit scoring model for thin-file customers in the first half of 2027.",
        "Management expects the non-performing loan ratio to stabilise as interest rates ease.",
    ]),
]

def build(out=Path(__file__).with_name("lanka_finserve_2026.pdf")):
    ss = getSampleStyleSheet()
    story = []
    for i, (title, paras) in enumerate(PAGES):
        story.append(Paragraph(title, ss["Title"] if i == 0 else ss["Heading1"]))
        story += [Paragraph(p, ss["BodyText"]) for p in paras]
        if i < len(PAGES) - 1:
            story.append(PageBreak())
    SimpleDocTemplate(str(out), pagesize=A4).build(story)
    return out

if __name__ == "__main__":
    print(build())
