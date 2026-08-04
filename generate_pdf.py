import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.pdfgen import canvas

class PageTrackerCanvas(canvas.Canvas):
    """Canvas that computes total page count dynamically and records section page locations."""
    section_pages = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#475569"))
        
        # Running Top Header
        self.drawString(43, 810, "ACADEMIC PROJECT REPORT  |  DATA MODIFICATION & REPLAY ATTACK SIMULATION")
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(43, 802, 552, 802)
        
        # Running Bottom Footer
        self.line(43, 45, 552, 45)
        self.setFont("Helvetica", 9)
        self.drawString(43, 32, "Confidential Student Academic Documentation")
        self.drawRightString(552, 32, f"Page {self._pageNumber} of {page_count}")
        self.restoreState()


class SectionMark(Paragraph):
    """Flowable marker to record exact page number of a section during PDF compilation."""
    def __init__(self, section_id, text, style):
        super().__init__(text, style)
        self.section_id = section_id

    def draw(self):
        PageTrackerCanvas.section_pages[self.section_id] = self.canv._pageNumber
        super().draw()


def create_story(page_map=None, styles=None):
    if styles is None:
        styles = getSampleStyleSheet()
        
    NAVY = colors.HexColor("#0f172a")
    PRIMARY_BLUE = colors.HexColor("#1e3a8a")
    TEXT_DARK = colors.HexColor("#1e293b")
    BORDER_COLOR = colors.HexColor("#cbd5e1")
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=21,
        alignment=TA_CENTER,
        textColor=NAVY,
        spaceAfter=8
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        alignment=TA_CENTER,
        textColor=PRIMARY_BLUE,
        spaceAfter=14
    )
    
    index_title_style = ParagraphStyle(
        'IndexTitle',
        parent=styles['Normal'],
        fontName='Helvetica-BoldOblique',
        fontSize=18,
        leading=22,
        alignment=TA_CENTER,
        textColor=NAVY,
        spaceBefore=6,
        spaceAfter=14
    )
    
    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=PRIMARY_BLUE,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        alignment=TA_JUSTIFY,
        textColor=TEXT_DARK,
        spaceAfter=8
    )
    
    bullet_style = ParagraphStyle(
        'BulletText',
        parent=body_style,
        leftIndent=15,
        spaceAfter=4,
        alignment=TA_LEFT
    )
    
    code_style = ParagraphStyle(
        'CodeBlock',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8.5,
        leading=11.5,
        textColor=NAVY,
        backColor=colors.HexColor("#f8fafc"),
        borderColor=BORDER_COLOR,
        borderWidth=0.5,
        borderPadding=8,
        spaceBefore=6,
        spaceAfter=10
    )
    
    index_cell_style = ParagraphStyle('IdxCell', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, textColor=TEXT_DARK)
    index_cell_center = ParagraphStyle('IdxCellC', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, alignment=TA_CENTER, textColor=TEXT_DARK)
    index_head_style = ParagraphStyle('IdxHead', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=14, textColor=NAVY)
    index_head_center = ParagraphStyle('IdxHeadC', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=14, alignment=TA_CENTER, textColor=NAVY)
    
    story = []
    
    # Header Banner Info
    story.append(Paragraph("<b>STUDENT PROJECT REPORT</b>", ParagraphStyle('TopTag', fontName='Helvetica-Bold', fontSize=10, textColor=PRIMARY_BLUE, alignment=TA_CENTER, spaceAfter=4)))
    story.append(Paragraph("Simulation of Data Modification & Replay Attack with HMAC-SHA256 Integrity Verification", title_style))
    story.append(Paragraph("Domain: University Grade Submission System  |  Platform: Python 3.10+ (Tkinter GUI)", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=NAVY, spaceAfter=10))
    
    # EXACT INDEX TABLE (Matching reference screenshot)
    story.append(Paragraph("INDEX", index_title_style))
    
    topics = [
        ("1", "Abstract"),
        ("2", "Introduction"),
        ("3", "Problem Statement"),
        ("4", "Objectives"),
        ("5", "Technologies Used"),
        ("6", "Software Requirements"),
        ("7", "System Architecture"),
        ("8", "Project Modules"),
        ("9", "Working"),
        ("10", "Data Modification Attack Explanation"),
        ("11", "Prevention Of Data Modification Attack"),
        ("12", "Outputs (Screenshots of Application Pages)"),
        ("13", "Outcome")
    ]
    
    idx_table_data = [
        [Paragraph("SR NO", index_head_center), Paragraph("Topic", index_head_style), Paragraph("PAGE NO", index_head_center)]
    ]
    
    for sr, top in topics:
        sec_num = int(sr)
        p_val = str(page_map.get(sec_num, sr)) if page_map else str(sr)
        idx_table_data.append([
            Paragraph(sr, index_cell_center),
            Paragraph(top, index_cell_style),
            Paragraph(p_val, index_cell_center)
        ])
        
    idx_table = Table(idx_table_data, colWidths=[45, 380, 80])
    idx_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.75, colors.HexColor("#000000")),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(idx_table)
    story.append(PageBreak())
    
    # 1. ABSTRACT
    story.append(SectionMark(1, "1. ABSTRACT", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    story.append(Paragraph(
        "Information security has become a critical pillar of modern academic and institutional communication systems, as sensitive administrative and student record data are transmitted across computer networks every day. During data transmission, malicious attackers or unauthorized users may attempt to intercept and modify the original information—such as altering academic marks or grades—which leads to unauthorized privileges, compromised record integrity, and loss of institutional trust. Such an attack is classified as a <b>Data Modification Attack</b>, an <b>Active Attack</b> in Information and Network Security. Additionally, an attacker may re-submit a previously valid packet, known as a <b>Replay Attack</b>.",
        body_style
    ))
    story.append(Paragraph(
        "This project presents a <b>Simulation of a Data Modification Attack and Replay Protection with HMAC-SHA256 Integrity Verification</b> developed using Python and the Tkinter graphical user interface library. The application models a three-tier architecture comprising: (1) <b>Professor (Sender)</b>, who formulates and signs student grade records; (2) <b>Untrusted Campus Network</b>, where an attacker intercepts, alters payloads, or replays packets; and (3) <b>University Registrar (Receiver)</b>, who verifies the integrity and freshness of received grade packets.",
        body_style
    ))
    story.append(Paragraph(
        "The <b>HMAC-SHA256 (Hash-based Message Authentication Code)</b> algorithm generates a unique, key-dependent cryptographic signature for every message. Upon receiving a packet, the Registrar independently re-computes the HMAC signature using a 256-bit secret key and checks sequence monotonicity. If signatures match and the sequence is fresh, the grade record is accepted. If modified or replayed, the system alerts the user and rejects the payload. The project includes interactive one-click attack triggers, live verification stats, session key rotation, and CSV audit logging.",
        body_style
    ))
    
    # 2. INTRODUCTION
    story.append(SectionMark(2, "2. INTRODUCTION", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    story.append(Paragraph(
        "In today's digital era, large amounts of sensitive information are transmitted over local campus networks and the Internet continuously. Ensuring the security, authenticity, and integrity of data during transmission is one of the primary challenges in Information and Network Security.",
        body_style
    ))
    story.append(Paragraph("Cybersecurity threats and attacks are broadly categorized into two main classes:", body_style))
    story.append(Paragraph("• <b>Passive Attacks</b>: The attacker monitors or eavesdrops on communication to read data without altering its contents (e.g., packet sniffing).", bullet_style))
    story.append(Paragraph("• <b>Active Attacks</b>: The attacker actively interferes with the communication stream by modifying, injecting, deleting, or replaying data packets.", bullet_style))
    story.append(Paragraph(
        "A <b>Data Modification Attack</b> is an active attack where an adversary alters a transmitted message before it reaches the intended recipient. If proper cryptographic integrity mechanisms are absent, the receiver accepts the tampered information as authentic. In a <b>Replay Attack</b>, an attacker re-transmits an old valid packet to duplicate an action unauthorizedly. This project demonstrates how HMAC-SHA256 signatures and monotonic sequence numbers detect and prevent both attacks effectively.",
        body_style
    ))
    
    # 3. PROBLEM STATEMENT
    story.append(SectionMark(3, "3. PROBLEM STATEMENT", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    story.append(Paragraph(
        "In digital university networks, when a professor submits student grades to the central registrar, an attacker intercepting unencrypted network traffic could alter a failing grade (<code>Final Grade: F</code>) to a passing grade (<code>Final Grade: A+</code>) or change scores (<code>Score: 42/100</code> to <code>95/100</code>).",
        body_style
    ))
    story.append(Paragraph(
        "<b>Core Problem Statement:</b> <i>\"How can unauthorized modification and replay of transmitted digital records be detected and prevented using cryptographic integrity and authentication techniques?\"</i>",
        body_style
    ))
    
    # 4. OBJECTIVES
    story.append(SectionMark(4, "4. OBJECTIVES", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    objectives = [
        "1. To understand Active vs. Passive Attacks in Network Security.",
        "2. To study the working mechanism of Data Modification Attacks and Replay Attacks.",
        "3. To simulate an untrusted network environment where data payloads are intercepted.",
        "4. To implement HMAC-SHA256 signature generation and verification using Python.",
        "5. To implement Sequence Number tracking to prevent stale packet replay attacks.",
        "6. To design a professional, high-contrast 3-panel Tkinter GUI dashboard.",
        "7. To provide One-Click Attack Presets (Grade Tamper F->A+, Score Tamper 42->95, Replay Packet).",
        "8. To maintain an automated Security Activity Log exportable to CSV format.",
        "9. To demonstrate secret session key rotation for resetting security contexts."
    ]
    for obj in objectives:
        story.append(Paragraph(f"• {obj}", bullet_style))
        
    # 5. TECHNOLOGIES USED
    story.append(SectionMark(5, "5. TECHNOLOGIES USED", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    techs = [
        ("Python 3.10+", "Primary programming language for cryptographic verification & app logic."),
        ("Tkinter GUI Library", "Standard toolkit for constructing the interactive 3-panel security dashboard."),
        ("HMAC-SHA256", "Combines SHA-256 hash algorithm with a 256-bit secret key for message authentication."),
        ("Python standard modules", "<code>hmac</code>, <code>hashlib</code>, <code>json</code>, <code>secrets</code>, <code>csv</code>, <code>dataclasses</code>.")
    ]
    for title, desc in techs:
        story.append(Paragraph(f"• <b>{title}</b>: {desc}", bullet_style))
        
    # 6. SOFTWARE REQUIREMENTS
    story.append(SectionMark(6, "6. SOFTWARE REQUIREMENTS", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    
    table_data = [
        [Paragraph("<b>SOFTWARE / COMPONENT</b>", ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=9, textColor=colors.white)),
         Paragraph("<b>PURPOSE IN PROJECT</b>", ParagraphStyle('TH2', fontName='Helvetica-Bold', fontSize=9, textColor=colors.white))],
        [Paragraph("Python 3.10+", body_style), Paragraph("Core application runtime and standard library execution", body_style)],
        [Paragraph("Tkinter Library", body_style), Paragraph("GUI dashboard creation and event management", body_style)],
        [Paragraph("hashlib & hmac", body_style), Paragraph("Cryptographic SHA-256 hashing and HMAC signing", body_style)],
        [Paragraph("Visual Studio Code / AGY", body_style), Paragraph("IDE for writing, debugging, and compiling Python code", body_style)],
        [Paragraph("Windows / macOS / Linux", body_style), Paragraph("Cross-platform host operating system", body_style)]
    ]
    
    t = Table(table_data, colWidths=[160, 345])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))

    # 7. SYSTEM ARCHITECTURE
    story.append(SectionMark(7, "7. SYSTEM ARCHITECTURE", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    
    arch_diagram = """+-------------------------------------------------------------------------+
|                         PROFESSOR (SENDER)                              |
|  - Prepares Grade Message: "Student STU-8841 | CS301 | Grade: F"          |
|  - Assigns Monotonic Sequence Number (#1, #2, #3...)                    |
|  - Signs packet with Shared Secret Key using HMAC-SHA256                |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                     UNTRUSTED CAMPUS NETWORK                            |
|  - Transmits JSON Packet: {"sequence": 1, "message": "...", "hmac": ".."} |
|  - ATTACKER INTERCEPTION & MANIPULATION:                                |
|    * Tamper Grade: Alters "Grade: F" -> "Grade: A+"                     |
|    * Tamper Score: Alters "Score: 42" -> "Score: 95"                    |
|    * Replay Attack: Re-transmits an old accepted packet                 |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                     REGISTRAR (RECEIVER)                                |
|  1. Parse JSON Packet & Extract Sequence, Message, HMAC Signature       |
|  2. Check Sequence Freshness: Is Sequence > Last Recorded Sequence?     |
|  3. Compute Expected HMAC = HMAC_SHA256(SecretKey, Canonical(Packet))   |
|  4. Constant-Time Signature Comparison (hmac.compare_digest)            |
+-------------------------------------------------------------------------+
                                    |
                 +------------------+------------------+
                 |                                     |
                 v                                     v
   [ Signatures Match & Fresh ]          [ Mismatch OR Stale Sequence ]
                 |                                     |
                 v                                     v
    ✅ ACCEPTED & RECORDED                 ❌ REJECTED & LOGGED
 (Grade saved into student file)        (Data Modification / Replay Alert)"""

    story.append(Paragraph(arch_diagram.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))

    # 8. PROJECT MODULES
    story.append(SectionMark(8, "8. PROJECT MODULES", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    
    modules = [
        ("Module 1: Sender Module (Professor)", "Allows entering student grade information, assigns a sequence number, and signs the record using HMAC-SHA256 with a 256-bit secret key."),
        ("Module 2: Untrusted Network & Attack Simulation Module", "Represents the insecure transit channel. Provides instant one-click attack triggers to simulate grade tampering (F -> A+), score tampering (42 -> 95), or replaying stale packets."),
        ("Module 3: HMAC Cryptographic Engine", "Uses Python's <code>hmac.new()</code> and <code>hashlib.sha256</code> to calculate fixed-length 64-character hexadecimal digests. Uses <code>hmac.compare_digest</code> to prevent timing attacks."),
        ("Module 4: Registrar Verification Module", "Checks sequence monotonicity and compares incoming vs expected signatures to decide packet acceptance."),
        ("Module 5: Security Activity Audit Log Module", "Logs all security events with timestamps and status tags, maintains live verification statistics, and exports activity logs to CSV.")
    ]
    for name, desc in modules:
        story.append(Paragraph(f"• <b>{name}</b>: {desc}", bullet_style))

    # 9. WORKING
    story.append(SectionMark(9, "9. WORKING", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    steps = [
        ("Step 1: Compose & Sign Grade Record", "Professor enters student details and clicks <code>1. Sign & Submit Grade [F5]</code>. The app computes HMAC-SHA256 signature and sequence #1."),
        ("Step 2: Transmission over Network", "The signed JSON packet enters Panel 2 (Untrusted Campus Network)."),
        ("Step 3: Attack Simulation (Optional)", "User clicks an attack preset: <code>⚡ Tamper (F -> A+)</code> or <code>🔄 Replay Packet</code>."),
        ("Step 4: Registrar Verification", "Registrar clicks <code>2. Registrar Verify Grade [F6]</code>. System verifies sequence freshness and signature match."),
        ("Step 5: Output & Audit Log", "Registrar displays <code>✅ ACCEPTED</code> or <code>❌ REJECTED: TAMPERING DETECTED</code>, updates stats, and appends a logged event.")
    ]
    for s_title, s_desc in steps:
        story.append(Paragraph(f"• <b>{s_title}</b>: {s_desc}", bullet_style))

    # 10. DATA MODIFICATION ATTACK EXPLANATION
    story.append(SectionMark(10, "10. DATA MODIFICATION ATTACK EXPLANATION", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    story.append(Paragraph(
        "A <b>Data Modification Attack</b> occurs when an unauthorized entity alters transmitted data payloads in transit. In our university scenario, when a grade record (<code>Final Grade: F</code>) is sent across an untrusted campus network, an attacker intercepting the unencrypted packet modifies the payload to <code>Final Grade: A+</code> or changes <code>Score: 42/100</code> to <code>Score: 95/100</code>.",
        body_style
    ))
    story.append(Paragraph(
        "Because HMAC-SHA256 generates a signature based on both the secret key and the exact byte contents of the message, modifying even a single character in the message string alters the expected cryptographic digest completely. When the Registrar re-computes HMAC-SHA256 over the altered message, the newly calculated digest does not match the received signature. The Registrar flags <code>HMAC Mismatch</code> and rejects the grade payload.",
        body_style
    ))

    # 11. PREVENTION OF DATA MODIFICATION ATTACK
    story.append(SectionMark(11, "11. PREVENTION OF DATA MODIFICATION ATTACK", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    story.append(Paragraph(
        "To prevent Data Modification and Replay attacks, the system employs five core security countermeasures:",
        body_style
    ))
    story.append(Paragraph("1. <b>HMAC-SHA256 Message Authentication</b>: Verifies message integrity and origin authenticity.", bullet_style))
    story.append(Paragraph("2. <b>Monotonic Sequence Counter</b>: Replay prevention by ensuring sequence numbers strictly increase.", bullet_style))
    story.append(Paragraph("3. <b>Secret Session Key Rotation</b>: Re-keys session dynamically to prevent long-term key exposure.", bullet_style))
    story.append(Paragraph("4. <b>Constant-Time Comparison</b>: Uses <code>hmac.compare_digest</code> to defeat side-channel timing attacks.", bullet_style))
    story.append(Paragraph("5. <b>Automated Audit Logging</b>: Exports verified and blocked events for forensic accountability.", bullet_style))

    # 12. OUTPUTS (SCREENSHOTS OF APPLICATION PAGES)
    story.append(PageBreak())
    story.append(SectionMark(12, "12. OUTPUTS (SCREENSHOTS OF APPLICATION PAGES)", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=8))
    
    outputs = [
        ("Output Scenario 1: Initial System State (Idle / Ready)",
         "Application launches in a clean idle state. Panel 01 displays default grade record ('Final Grade: F | Score: 42/100'). Panel 02 has no packet in transit. Panel 03 displays '● WAITING FOR GRADE RECORD'.",
         "screenshots/output_scenario_1.png"),
         
        ("Output Scenario 2: Grade Record Signing & Transmission (Sequence #1)",
         "Professor clicks <code>1. Sign & Submit Grade [F5]</code>. App computes HMAC-SHA256 signature for Sequence #1 using 256-bit secret key. Audit log appends: <code>[SIGNED] Sequence #1 signed with HMAC-SHA256 key</code>.",
         "screenshots/output_scenario_2.png"),
         
        ("Output Scenario 3: Transmitting Packet in Insecure Medium (Sequence #2)",
         "Professor signs Sequence #2. Panel 02 displays structured JSON packet with <code>sequence: 2</code>, payload message, and signature <code>ce5e151a...</code>. Registrar Status: <code>● SIGNED: Grade record signed & sent.</code>",
         "screenshots/output_scenario_3.png"),
         
        ("Output Scenario 4: Attack Simulation (Data Modification F -> A+)",
         "Attacker clicks <code>⚡ Tamper (F -> A+)</code>. Payload string is altered from 'Grade: F' to 'Grade: A+' in transit. The signature remains unchanged (<code>ce5e151a...</code>). System displays: <code>⚠️ ATTACK EXECUTED: Grade altered to A+! HMAC was NOT updated.</code>",
         "screenshots/output_scenario_4.png"),
         
        ("Output Scenario 5: Registrar Verification & Attack Rejection",
         "Registrar clicks <code>2. Registrar Verify Grade [F6]</code>. System re-computes expected HMAC over modified payload ('Grade: A+'), detects HMAC mismatch, rejects packet with <code>❌ TAMPERING DETECTED</code>, updates blocked stats, and appends a red audit log entry.",
         "screenshots/output_scenario_5.png")
    ]
    
    for out_title, out_desc, img_path in outputs:
        scenario_elements = []
        scenario_elements.append(Paragraph(f"<b>{out_title}</b>", ParagraphStyle('ScenTitle', parent=body_style, fontName='Helvetica-Bold', fontSize=10, textColor=PRIMARY_BLUE)))
        scenario_elements.append(Paragraph(out_desc, body_style))
        if os.path.exists(img_path):
            scenario_elements.append(Spacer(1, 4))
            scenario_elements.append(Image(img_path, width=470, height=215))
            scenario_elements.append(Spacer(1, 10))
        story.append(KeepTogether(scenario_elements))

    # 13. OUTCOME
    story.append(SectionMark(13, "13. OUTCOME", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=PRIMARY_BLUE, spaceAfter=6))
    story.append(Paragraph(
        "The project successfully demonstrates the concept of a <b>Data Modification Attack</b> and <b>Replay Attack</b> within an active Information and Network Security context. The developed Python/Tkinter application provides a hands-on, practical simulation of how cryptographic techniques protect sensitive university grade records from unauthorized tampering and replay attempts.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Key Achievements:</b><br/>"
        "• Successfully implemented HMAC-SHA256 message integrity verification.<br/>"
        "• Implemented sequence number tracking for replay attack prevention.<br/>"
        "• Designed an interactive, color-coded, professional 3-panel GUI with live stats (VERIFIED vs BLOCKED).<br/>"
        "• Provided one-click attack triggers and automated CSV audit log export.<br/>"
        "• Demonstrated practical cybersecurity concepts clearly for academic evaluation.",
        body_style
    ))
    
    return story


def build_pdf(filename="PROJECT_DOCUMENTATION.pdf"):
    # Pass 1: Build story to capture exact section page numbers
    doc_temp = SimpleDocTemplate(
        "temp_pass.pdf",
        pagesize=A4,
        leftMargin=43,
        rightMargin=43,
        topMargin=54,
        bottomMargin=54
    )
    story1 = create_story(page_map=None)
    doc_temp.build(story1, canvasmaker=PageTrackerCanvas)
    
    # Captured Page Mapping
    page_map = PageTrackerCanvas.section_pages
    print("Pass 1 Captured Section Page Mapping:", page_map)
    
    # Pass 2: Build final PDF with accurate INDEX page numbers
    doc_final = SimpleDocTemplate(
        filename,
        pagesize=A4,
        leftMargin=43,
        rightMargin=43,
        topMargin=54,
        bottomMargin=54
    )
    story2 = create_story(page_map=page_map)
    doc_final.build(story2, canvasmaker=PageTrackerCanvas)
    
    # Clean up temp file
    if os.path.exists("temp_pass.pdf"):
        try:
            os.remove("temp_pass.pdf")
        except Exception:
            pass
            
    print(f"Final PDF successfully generated with INDEX table: {filename}")

if __name__ == "__main__":
    output_path = "PROJECT_DOCUMENTATION.pdf"
    if len(sys.argv) > 1:
        output_path = sys.argv[1]
    build_pdf(output_path)
