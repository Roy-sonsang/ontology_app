from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import os

def create_sample_pdf():
    filename = "sample_report.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter

    # 제목
    c.setFont("Helvetica-Bold", 20)
    c.drawString(100, height - 100, "Project Phoenix: AI-based Logistics Automation")

    # 배경
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, height - 150, "1. Background")
    c.setFont("Helvetica", 12)
    text = [
        "The goal of Project Phoenix is to revolutionize the logistics industry using AI.",
        "We focus on reducing delivery times and optimizing warehouse storage.",
        "This project utilizes cutting-edge technologies like Gemini 3.1 Flash-Lite and Neo4j."
    ]
    y = height - 170
    for line in text:
        c.drawString(100, y, line)
        y -= 20

    # 팀 구성
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, y - 20, "2. Team Structure")
    y -= 40
    team = [
        "- Kim Cheol-su: Team Lead (Strategic Planning)",
        "- Lee Young-hee: ML Engineer (Model Optimization)",
        "- Park Ji-min: Backend Engineer (System Architecture)"
    ]
    for member in team:
        c.drawString(100, y, member)
        y -= 20

    # 기술 스택
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, y - 20, "3. Tech Stack")
    y -= 40
    tech = [
        "- Language: Python",
        "- AI Model: Gemini 3.1 Flash-Lite",
        "- Database: Neo4j (Graph Database)",
        "- Infrastructure: Docker & Kubernetes"
    ]
    for item in tech:
        c.drawString(100, y, item)
        y -= 20

    # 관계
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, y - 20, "4. Key Relationships")
    y -= 40
    rels = [
        "Kim Cheol-su manages the entire project and directs the team.",
        "Lee Young-hee uses Gemini 3.1 Flash-Lite for processing large contexts.",
        "Park Ji-min integrates Neo4j with the backend system.",
        "Project Phoenix is supported by the Innovation Department."
    ]
    for rel in rels:
        c.drawString(100, y, rel)
        y -= 20

    c.save()
    print(f"Successfully created {filename} (Updated for Gemini 3.1 Flash-Lite)")

if __name__ == "__main__":
    create_sample_pdf()
