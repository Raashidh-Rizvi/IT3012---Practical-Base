# generate_pdf.py
"""
Script to generate a publication-quality PDF report from Week_05_Report.md
using ReportLab.
"""

import os
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))

        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 750, "IT3012: Intelligent Agents — Practical 05 Technical Report")
            self.drawRightString(612 - 54, 750, "Knowledge Base & Forward Chaining")
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.5)
            self.line(54, 744, 612 - 54, 744)

        # Footer (all pages)
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(54, 45, 612 - 54, 45)
        self.drawString(54, 32, "Faculty of Computing — Intelligent Agents (Year 3 Semester 1)")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(612 - 54, 32, page_str)
        self.restoreState()


def build_pdf(filename="Week_05_Report.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    primary_color = colors.HexColor("#1e293b")
    accent_color = colors.HexColor("#2563eb")
    dark_slate = colors.HexColor("#0f172a")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=dark_slate,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=accent_color,
        spaceAfter=12
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=primary_color,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#334155"),
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'Bullet',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )

    code_style = ParagraphStyle(
        'Code',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#0f172a")
    )

    callout_style = ParagraphStyle(
        'Callout',
        parent=body_style,
        fontName='Helvetica-Oblique',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#1e3a8a")
    )

    story = []

    # Title & Subtitle
    story.append(Paragraph("IT3012: Intelligent Agents — Practical 05 Report", title_style))
    story.append(Paragraph("Knowledge Base (KB) & Forward Chaining Inference Engine Architecture", subtitle_style))

    # Meta banner table
    meta_data = [
        [Paragraph("<b>Module:</b> IT3012 Intelligent Agents", body_style),
         Paragraph("<b>Period:</b> Year 3 · Sem 1 · 2026", body_style)],
        [Paragraph("<b>Student:</b> Raashidh Rizvi", body_style),
         Paragraph("<b>Date:</b> September 2026", body_style)],
        [Paragraph("<b>Engine:</b> Logic Engine & A* Feasibility", body_style),
         Paragraph("<b>Status:</b> Completed & Fully Verified ✅", body_style)]
    ]
    t_meta = Table(meta_data, colWidths=[250, 254])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#e2e8f0")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 10))

    # Executive Summary
    story.append(Paragraph("Executive Summary", h1_style))
    story.append(Paragraph(
        "In previous practicals, the Drow Ranger agent utilized Breadth-First Search (BFS), Uniform-Cost Search (UCS), "
        "and heuristic A* Search to discover shortest physical paths in a grid world. However, those pathfinding algorithms "
        "operated under a naive, purely geometric assumption: every non-wall tile was deemed unconditionally safe. "
        "In <b>Practical 05</b>, we bridge the gap between classical heuristic pathfinding and formal epistemic reasoning by designing "
        "a declarative <b>Knowledge Base (KB)</b>, a data-driven <b>Forward Chaining Inference Engine</b> using Generalized Modus Ponens, "
        "and an integrated <b>A* Search</b> algorithm that validates both <i>Reachability</i> (physical obstacles) and "
        "<i>Logical Feasibility</i> (epistemic threat proofs) before expanding candidate nodes.",
        body_style
    ))

    # Section 1: System Architecture
    story.append(Paragraph("1. System Architecture and Implementation", h1_style))
    story.append(Paragraph("1.1 Knowledge Base (logic_engine.py)", h2_style))
    story.append(Paragraph(
        "The KnowledgeBase class provides a declarative storage architecture that completely separates domain facts and rules "
        "from operational algorithms:",
        body_style
    ))
    
    code_kb = (
        "class KnowledgeBase:\n"
        "    def __init__(self):\n"
        "        self.facts = set()   # Unique atomic propositions (e.g. 'TargetVisible')\n"
        "        self.rules = []      # Horn clauses: ([premises], 'conclusion')\n\n"
        "    def tell_fact(self, fact_string: str) -> None:\n"
        "        self.facts.add(fact_string)\n\n"
        "    def tell_rule(self, premise_list: list, conclusion_string: str) -> None:\n"
        "        self.rules.append((list(premise_list), conclusion_string))\n\n"
        "    def clear_facts(self) -> None:\n"
        "        self.facts.clear()\n"
    )
    t_code1 = Table([[Preformatted(code_kb, code_style)]], colWidths=[504])
    t_code1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f1f5f9")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_code1)
    story.append(Spacer(1, 6))

    story.append(Paragraph("1.2 Forward Chaining Engine (forward_chain)", h2_style))
    story.append(Paragraph(
        "The inference engine executes data-driven forward chaining by evaluating Horn clauses in a fixed-point while loop:",
        body_style
    ))

    code_fc = (
        "def forward_chain(self) -> None:\n"
        "    new_facts_added = True\n"
        "    while new_facts_added:\n"
        "        new_facts_added = False\n"
        "        for premises, conclusion in self.rules:\n"
        "            if conclusion not in self.facts:\n"
        "                # Generalized Modus Ponens check\n"
        "                if all(premise in self.facts for premise in premises):\n"
        "                    self.facts.add(conclusion)\n"
        "                    new_facts_added = True\n"
    )
    t_code2 = Table([[Preformatted(code_fc, code_style)]], colWidths=[504])
    t_code2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f1f5f9")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_code2)
    story.append(Spacer(1, 8))

    # Section 2: Integration into Grid Game
    story.append(Paragraph("2. Integration into the Grid Game and A* Search (agent.py)", h1_style))
    story.append(Paragraph(
        "Domain safety rules are registered inside SearchAgent.__init__ using propositional Horn clauses:<br/>"
        "• <b>Rule 1:</b> TargetVisible ∧ HasDust ⇒ SafeToEngage<br/>"
        "• <b>Rule 2:</b> SafeToEngage ∧ BloodseekerMissing ⇒ Retreat",
        body_style
    ))
    story.append(Paragraph(
        "During A* neighbor generation, candidate tiles undergo dual validation: physical bounds/walls, followed by "
        "logical feasibility via self.kb.forward_chain(). If <b>'Retreat'</b> is derived, the node is pruned as Infeasible.",
        body_style
    ))

    # Section 3: Verification Results
    story.append(Paragraph("3. Automated Verification and Test Suite", h1_style))
    
    test_table_data = [
        [Paragraph("<b>Test Case</b>", body_style),
         Paragraph("<b>Description</b>", body_style),
         Paragraph("<b>Status</b>", body_style)],
        [Paragraph("Test Case 1 (Part 4.1)", body_style),
         Paragraph("Safe Engagement: Deduces SafeToEngage; Retreat absent", body_style),
         Paragraph("<b>PASS ✅</b>", body_style)],
        [Paragraph("Test Case 2 (Part 4.1)", body_style),
         Paragraph("Unsafe Engagement: Deduces Retreat (Bloodseeker Missing)", body_style),
         Paragraph("<b>PASS ✅</b>", body_style)],
        [Paragraph("KB API Integrity", body_style),
         Paragraph("Set uniqueness and fact clearing without rule corruption", body_style),
         Paragraph("<b>PASS ✅</b>", body_style)],
        [Paragraph("Multi-Hop Inference", body_style),
         Paragraph("4-hop Horn clause chain (A ⇒ B ⇒ C ⇒ D ⇒ E)", body_style),
         Paragraph("<b>PASS ✅</b>", body_style)],
        [Paragraph("A* Feasibility Pruning", body_style),
         Paragraph("A* detours around physically open tile when Retreat is inferred", body_style),
         Paragraph("<b>PASS ✅</b>", body_style)],
        [Paragraph("A* Path Infeasibility", body_style),
         Paragraph("Returns [] when all candidate paths are logically infeasible", body_style),
         Paragraph("<b>PASS ✅</b>", body_style)],
        [Paragraph("Baseline A* Unit Tests", body_style),
         Paragraph("All 6 test cases in test_astar.py pass with 0 regressions", body_style),
         Paragraph("<b>PASS ✅</b>", body_style)]
    ]
    t_test = Table(test_table_data, colWidths=[130, 290, 84])
    t_test.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#e2e8f0")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_test)
    story.append(Spacer(1, 10))

    # Section 4: Theory-to-Implementation Mapping
    story.append(Paragraph("4. Theory-to-Implementation Mapping (Analytical Questions)", h1_style))

    # Question 1
    story.append(Paragraph("Question 1: Reachability vs. Feasibility (Apply)", h2_style))
    story.append(Paragraph(
        "<b>Reachability (Physical Space):</b> A node n' is reachable if the agent can physically move into it without "
        "colliding with physical obstacles or exceeding the boundaries of the grid world (0 ≤ x' < W, 0 ≤ y' < H, n' ∉ Walls). "
        "This is an ontological question governed strictly by the transition model.<br/>"
        "<b>Feasibility (Epistemic / Logical Space):</b> A node is feasible if entering it complies with the agent's safety rules "
        "and threat policies. A cell may be completely clear of physical walls yet logically hazardous (e.g. enemy ambush territory).<br/>"
        "<b>How the KB Enforces Feasibility:</b> In our updated A* neighbor loop, physical reachability is checked first. "
        "Before adding an open neighbor to the priority queue, the agent clears facts, injects the tile's percepts, and triggers "
        "forward_chain(). If 'Retreat' is entailed, the node is pruned via continue. Thus, reachability is a necessary but "
        "insufficient condition for expansion; the node must also be mathematically proven feasible.",
        body_style
    ))
    story.append(Spacer(1, 6))

    # Question 2
    story.append(Paragraph("Question 2: Declarative vs. Procedural Paradigms (Analyze)", h2_style))
    story.append(Paragraph(
        "<b>Why Declarative KB:</b> Hardcoding procedural if-else statements (e.g., if 'TargetVisible' in percepts and 'HasDust' in percepts:) "
        "tightly couples domain rules directly to control code. By contrast, a declarative KnowledgeBase decouples <i>knowledge representation</i> "
        "from the <i>inference algorithm</i> (Kowalski's Principle: Algorithm = Logic + Control).<br/>"
        "<b>Impact of 50 New Rules:</b><br/>"
        "• <i>Procedural Paradigm:</i> Adding 50 rules with interdependencies creates exponential branching and high Cyclomatic Complexity. "
        "Developers must manually order conditions, track multi-level dependencies, and risk catastrophic bugs.<br/>"
        "• <i>Declarative Paradigm:</i> Adding 50 rules simply requires 50 calls to tell_rule(). The forward_chain() inference engine "
        "and A* search code remain completely untouched. The engine automatically handles multi-hop derivations regardless of the "
        "declaration order, scaling at O(1) maintenance complexity per rule.",
        body_style
    ))
    story.append(Spacer(1, 6))

    # Question 3
    story.append(Paragraph("Question 3: Modus Ponens & Horn Clauses (Understand)", h2_style))
    story.append(Paragraph(
        "<b>Horn Clause Formulation:</b> A definite Horn clause is a disjunction of literals with exactly one positive literal, "
        "equivalent to an implication with a conjunction of premises: (p₁ ∧ p₂ ∧ ... ∧ pₖ) ⇒ q. "
        "The rule ['TargetVisible', 'HasDust'] ⇒ 'SafeToEngage' is a Horn clause where premises are TargetVisible and HasDust, "
        "and conclusion is SafeToEngage.<br/>"
        "<b>Mathematical Execution via Modus Ponens:</b> Modus Ponens states that given α ⇒ β and α, we infer β. "
        "In our forward_chain() implementation, the statement:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<code>if all(premise in self.facts for premise in premises): self.facts.add(conclusion)</code><br/>"
        "directly verifies whether the antecedent conjunction evaluates to True in the known model. When satisfied, the conclusion "
        "is deduced and asserted into facts. The outer while loop computes the fixed point (transitive closure / least Herbrand model), "
        "allowing intermediate conclusions (e.g., SafeToEngage) to immediately serve as premises for subsequent inferences (e.g., Retreat).",
        body_style
    ))
    story.append(Spacer(1, 10))

    # Conclusion
    story.append(Paragraph("5. Conclusion & Verification Sign-Off", h1_style))
    story.append(Paragraph(
        "All objectives of Practical 05 have been fully achieved. The KnowledgeBase class, Forward Chaining algorithm, and "
        "A* feasibility pruning have been validated across automated test suites with 100% pass rates. The lab is locked and finalized.",
        body_style
    ))

    # Build PDF
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF generated successfully: {filename}")


if __name__ == "__main__":
    build_pdf()
