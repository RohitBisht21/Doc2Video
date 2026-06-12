"""Creates a sample product feature document for testing the pipeline."""
import os

from docx import Document
from docx.shared import Inches
from PIL import Image, ImageDraw


def mock_screenshot(path, title, rows, accent=(79, 70, 229)):
    """Draw a fake app screenshot so the doc has embedded images."""
    W, H = 1200, 760
    img = Image.new("RGB", (W, H), (244, 246, 252))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, W, 56], 12, fill=(28, 32, 58))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([18 + i * 28, 20, 34 + i * 28, 36], fill=c)
    d.text((100, 18), title, fill=(220, 225, 245))
    d.rectangle([0, 56, 230, H], fill=(243, 240, 255))
    for i in range(6):
        y = 100 + i * 64
        d.rounded_rectangle([20, y, 210, y + 40], 10,
                            fill=accent if i == 0 else (224, 222, 245))
    for i, (label, w) in enumerate(rows):
        y = 110 + i * 100
        d.rounded_rectangle([260, y, W - 40, y + 78], 14, fill=(255, 255, 255),
                            outline=(225, 228, 240))
        d.ellipse([280, y + 20, 318, y + 58], fill=accent)
        d.rounded_rectangle([340, y + 18, 340 + w, y + 36], 6,
                            fill=(60, 65, 95))
        d.rounded_rectangle([340, y + 46, 340 + int(w * 0.6), y + 60], 6,
                            fill=(190, 195, 215))
        d.text((282, y + 28), label, fill=(255, 255, 255))
    return img.save(path) or path


os.makedirs("samples", exist_ok=True)
mock_screenshot("samples/shot_inbox.png", "FlowDesk - Inbox",
                [("T", 420), ("A", 360), ("B", 480), ("C", 300)])
mock_screenshot("samples/shot_dash.png", "FlowDesk - Analytics",
                [("9", 300), ("4", 520), ("7", 380), ("2", 450)],
                accent=(34, 211, 238))

doc = Document()
doc.add_heading("FlowDesk - Smart Helpdesk for Growing Teams", 0)
doc.add_paragraph(
    "FlowDesk is an all-in-one helpdesk platform that helps support teams "
    "resolve customer issues faster. It brings tickets, knowledge and "
    "automation together in one clean workspace, so your team spends less "
    "time juggling tools and more time helping customers."
)

doc.add_heading("Unified Ticket Inbox", level=1)
doc.add_paragraph(
    "All customer conversations from email, chat and web forms land in a "
    "single prioritized inbox. Smart filters and SLA timers make sure "
    "nothing slips through the cracks. Agents can assign, merge and tag "
    "tickets in one click."
)
doc.add_picture("samples/shot_inbox.png", width=Inches(5.5))

doc.add_heading("AI-Powered Auto Replies", level=1)
doc.add_paragraph(
    "FlowDesk drafts reply suggestions using your past resolved tickets and "
    "knowledge base articles. Agents review, edit and send in seconds. "
    "Routine questions can be resolved automatically, cutting first "
    "response time by up to 60 percent."
)

doc.add_heading("Visual Workflow Automation", level=1)
doc.add_paragraph(
    "Build automation rules with a drag-and-drop builder. Route billing "
    "questions to the finance queue, escalate angry customers to a senior "
    "agent, or trigger follow-up emails after resolution. No code required."
)

doc.add_heading("Real-Time Analytics Dashboard", level=1)
doc.add_paragraph(
    "Track response times, customer satisfaction and agent workload on a "
    "live dashboard. Spot trends early with weekly digest reports delivered "
    "straight to your inbox."
)
doc.add_picture("samples/shot_dash.png", width=Inches(5.5))

doc.save("samples/FlowDesk.docx")
print("samples/FlowDesk.docx created")
