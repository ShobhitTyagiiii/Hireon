"""
PDF Report Generator for Hireon Interview Reports
Uses ReportLab to generate professional PDF reports
"""
import io
from django.utils import timezone


def generate_interview_pdf(interview):
    """Generate a PDF report for a completed interview"""
    buffer = io.BytesIO()
    
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.colors import HexColor, white, black
        from reportlab.lib.units import cm, mm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
        
        # Colors
        PRIMARY = HexColor('#0A0E27')
        ACCENT = HexColor('#6C63FF')
        SUCCESS = HexColor('#10B981')
        WARNING = HexColor('#F59E0B')
        DANGER = HexColor('#EF4444')
        LIGHT_BG = HexColor('#F8F9FF')
        GRAY = HexColor('#6B7280')
        
        doc = SimpleDocTemplate(
            buffer, pagesize=A4,
            rightMargin=2*cm, leftMargin=2*cm,
            topMargin=2*cm, bottomMargin=2*cm
        )
        
        styles = getSampleStyleSheet()
        story = []
        
        # Custom styles
        title_style = ParagraphStyle('Title', parent=styles['Heading1'],
            fontSize=24, textColor=PRIMARY, spaceAfter=6, alignment=TA_CENTER, fontName='Helvetica-Bold')
        subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'],
            fontSize=12, textColor=ACCENT, spaceAfter=20, alignment=TA_CENTER)
        heading_style = ParagraphStyle('Heading', parent=styles['Heading2'],
            fontSize=14, textColor=PRIMARY, spaceBefore=16, spaceAfter=8, fontName='Helvetica-Bold')
        body_style = ParagraphStyle('Body', parent=styles['Normal'],
            fontSize=10, textColor=black, spaceAfter=6, leading=16)
        
        report = interview.report_data or {}
        
        # Header
        story.append(Paragraph("HIREON", title_style))
        story.append(Paragraph("AI-Powered Interview Performance Report", subtitle_style))
        story.append(HRFlowable(width='100%', thickness=2, color=ACCENT))
        story.append(Spacer(1, 20))
        
        # Interview Details
        story.append(Paragraph("Interview Overview", heading_style))
        details_data = [
            ['Candidate', interview.user.get_full_name()],
            ['Company', interview.get_company_name()],
            ['Role', interview.job_role],
            ['Stage', interview.get_hiring_stage_display()],
            ['Difficulty', interview.get_difficulty_display()],
            ['Date', interview.completed_at.strftime('%B %d, %Y') if interview.completed_at else 'N/A'],
            ['Duration', interview.get_duration()],
        ]
        
        details_table = Table(details_data, colWidths=[5*cm, 11*cm])
        details_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), LIGHT_BG),
            ('TEXTCOLOR', (0, 0), (0, -1), PRIMARY),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#E5E7EB')),
        ]))
        story.append(details_table)
        story.append(Spacer(1, 20))
        
        # Scores Section
        story.append(Paragraph("Performance Scores", heading_style))
        
        def score_color(score):
            if score is None:
                return GRAY
            if score >= 80:
                return SUCCESS
            elif score >= 60:
                return WARNING
            return DANGER
        
        scores_data = [
            ['Metric', 'Score', 'Rating'],
            ['Overall Score', f"{interview.overall_score or 0:.0f}/100", get_rating(interview.overall_score)],
            ['Technical Skills', f"{interview.technical_score or 0:.0f}/100", get_rating(interview.technical_score)],
            ['Communication', f"{interview.communication_score or 0:.0f}/100", get_rating(interview.communication_score)],
            ['Problem Solving', f"{interview.problem_solving_score or 0:.0f}/100", get_rating(interview.problem_solving_score)],
            ['Confidence & Clarity', f"{interview.confidence_score or 0:.0f}/100", get_rating(interview.confidence_score)],
        ]
        
        scores_table = Table(scores_data, colWidths=[8*cm, 4*cm, 4*cm])
        scores_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, LIGHT_BG]),
            ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#E5E7EB')),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ]))
        story.append(scores_table)
        story.append(Spacer(1, 16))
        
        # Role Readiness
        readiness_map = {
            'not_ready': ('Not Ready', DANGER),
            'partially_ready': ('Partially Ready', WARNING),
            'interview_ready': ('Interview Ready', SUCCESS),
            'highly_recommended': ('Highly Recommended', ACCENT),
        }
        readiness_text, readiness_color = readiness_map.get(interview.role_readiness, ('N/A', GRAY))
        
        readiness_style = ParagraphStyle('Readiness', parent=styles['Normal'],
            fontSize=14, textColor=readiness_color, alignment=TA_CENTER,
            fontName='Helvetica-Bold', spaceBefore=8, spaceAfter=8)
        story.append(Paragraph(f"Role Readiness: {readiness_text}", readiness_style))
        story.append(Spacer(1, 8))
        
        # Executive Summary
        if report.get('executive_summary'):
            story.append(Paragraph("Executive Summary", heading_style))
            story.append(Paragraph(report['executive_summary'], body_style))
            story.append(Spacer(1, 12))
        
        # Strengths & Weaknesses
        if report.get('strengths') or report.get('weaknesses'):
            story.append(Paragraph("Strengths & Areas for Improvement", heading_style))
            
            sw_data = [['✓ Strengths', '✗ Areas for Improvement']]
            strengths = report.get('strengths', [])
            weaknesses = report.get('weaknesses', [])
            max_len = max(len(strengths), len(weaknesses), 1)
            
            for i in range(max_len):
                s = f"• {strengths[i]}" if i < len(strengths) else ''
                w = f"• {weaknesses[i]}" if i < len(weaknesses) else ''
                sw_data.append([Paragraph(s, body_style), Paragraph(w, body_style)])
            
            sw_table = Table(sw_data, colWidths=[8*cm, 8*cm])
            sw_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, 0), SUCCESS),
                ('BACKGROUND', (1, 0), (1, 0), DANGER),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('PADDING', (0, 0), (-1, -1), 8),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#E5E7EB')),
            ]))
            story.append(sw_table)
            story.append(Spacer(1, 16))
        
        # Company Feedback
        if report.get('company_specific_feedback'):
            story.append(Paragraph(f"Feedback for {interview.get_company_name()}", heading_style))
            story.append(Paragraph(report['company_specific_feedback'], body_style))
            story.append(Spacer(1, 12))
        
        # Hiring Likelihood
        if report.get('hiring_likelihood'):
            story.append(Paragraph("Hiring Likelihood Simulation", heading_style))
            likelihood_para = Paragraph(
                f"<b>{report['hiring_likelihood']}</b> — {report.get('hiring_likelihood_reason', '')}",
                body_style
            )
            story.append(likelihood_para)
            story.append(Spacer(1, 12))
        
        # Recommended Skills
        if report.get('recommended_skills'):
            story.append(Paragraph("Recommended Skills to Develop", heading_style))
            for skill in report['recommended_skills']:
                story.append(Paragraph(f"→ {skill}", body_style))
            story.append(Spacer(1, 12))
        
        # Footer
        story.append(HRFlowable(width='100%', thickness=1, color=ACCENT))
        footer_style = ParagraphStyle('Footer', parent=styles['Normal'],
            fontSize=8, textColor=GRAY, alignment=TA_CENTER, spaceBefore=8)
        story.append(Paragraph(
            f"Generated by Hireon AI Interview Platform • {timezone.now().strftime('%B %d, %Y')} • Confidential",
            footer_style
        ))
        
        doc.build(story)
        
    except ImportError:
        # Fallback: generate simple text-based PDF
        buffer.write(b"PDF generation requires ReportLab. Please install it with: pip install reportlab")
    
    buffer.seek(0)
    return buffer


def get_rating(score):
    if score is None:
        return 'N/A'
    if score >= 85:
        return 'Excellent'
    elif score >= 70:
        return 'Good'
    elif score >= 55:
        return 'Average'
    elif score >= 40:
        return 'Below Average'
    return 'Poor'
