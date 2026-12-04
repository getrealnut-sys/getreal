"""The one-page 7-Day Signal Tracker, drawn from the Read the Signals workbook."""
import html, os
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
import make_pdfs as mp

TEXT = {
    'eyebrow': 'Printable · from the Read the Signals workbook',
    'title': '7-Day Signal Tracker',
    'subtitle': 'One clue. One change. Seven days.',
    'intro': 'Choose one clue. Try one change. Keep the rest steady. Changing one thing at a time makes it '
             'easier to tell whether it truly helped. Look for what repeats, not a perfect score.',
    'setup': ['The one clue I will watch:', 'The one thing I will try, and when:', 'What I will keep about the same:'],
    'key': 'Feeling key:  R revved up  ·  D drained  ·  M mixed  ·  S steady  ·  ? not sure',
    'cols': ['Day + date', 'Feeling', 'What was happening + first clue', 'What I tried', 'Strength before / after (0–10)', 'How long it lasted'],
    'end_label': 'At the end of seven days',
    'end_choices': ['Keep', 'Change', 'Stop', 'Ask my provider'],
    'end_lines': ['What helped most:', 'One question for my provider:'],
    'safety': 'Stop rule: stop any practice if you feel worse, lightheaded, short of breath, numb, confused, or more upset. '
              'New, severe, or quickly worsening symptoms need medical care. In the U.S., call 911 for immediate danger. '
              'Call or text 988 for suicidal or emotional crisis support.',
    'scope': 'This tracker is for education and tracking. It does not diagnose, treat, or replace individualized medical or mental health care.',
}


def fill_line(label, width):
    t = Table([[Paragraph(html.escape(label), mp.S['prompt']), mp.Lines(1, gap=0.2 * inch)]],
              colWidths=[None, width])
    return t


def make(out_dir, site):
    S = mp.S
    path = os.path.join(out_dir, 'signal-tracker.pdf')
    d = mp.doc(path, TEXT['title'], TEXT['title'], top=0.6 * inch, bottom=0.75 * inch)
    story = mp.title_block(TEXT['eyebrow'], TEXT['title'], TEXT['subtitle'], 'By Maria Providencia Castro')
    story[1].style = ParagraphStyle('t2', parent=story[1].style, fontSize=26, leading=28)
    story += [Paragraph(html.escape(TEXT['intro']), S['body']), Spacer(1, 2)]
    for lab in TEXT['setup']:
        t = Table([[Paragraph(html.escape(lab), S['prompt']), mp.Lines(1, gap=0.2 * inch)]], colWidths=[2.3 * inch, None])
        t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'BOTTOM'), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                               ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 1)]))
        story.append(t)
    story += [Spacer(1, 6), Paragraph(html.escape(TEXT['key']), ParagraphStyle('k', parent=S['small'], textColor=mp.INK)), Spacer(1, 2)]
    head = [Paragraph(html.escape(c).upper(), S['th']) for c in TEXT['cols']]
    rows = [head] + [[Paragraph(f'Day {i}', S['rowh']), '', '', '', '', ''] for i in range(1, 8)]
    w = mp.CW
    widths = [0.85 * inch, 0.6 * inch, 2.05 * inch, 1.6 * inch, 1.0 * inch]
    widths.append(w - sum(widths))
    t = Table(rows, colWidths=widths, rowHeights=[None] + [0.42 * inch] * 7)
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, 0), 'BOTTOM'), ('VALIGN', (0, 1), (-1, -1), 'TOP'),
                           ('LEFTPADDING', (0, 0), (-1, -1), 5), ('RIGHTPADDING', (0, 0), (-1, -1), 5),
                           ('LEFTPADDING', (0, 0), (0, -1), 0),
                           ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                           ('LINEBELOW', (0, 0), (-1, 0), 0.8, mp.GOLD), ('LINEBELOW', (0, 1), (-1, -1), 0.5, mp.RULE),
                           ('LINEBEFORE', (1, 0), (-1, -1), 0.4, mp.RULE)]))
    story += [t, Spacer(1, 6)]
    boxes = Table([[mp.Box(9), Paragraph(c, S['small'])] for c in TEXT['end_choices']], colWidths=[16, None])
    choice_cells = [[mp.Box(9), Paragraph(html.escape(c), ParagraphStyle('c', parent=S['small'], textColor=mp.INK))] for c in TEXT['end_choices']]
    flat = [x for pair in choice_cells for x in pair]
    ct = Table([flat], colWidths=[14, 0.55 * inch, 14, 0.75 * inch, 14, 0.5 * inch, 14, None], hAlign='LEFT')
    ct.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 0)]))
    end = [Paragraph(TEXT['end_label'].upper(), S['label']), ct, Spacer(1, 4)]
    for lab in TEXT['end_lines']:
        lt = Table([[Paragraph(html.escape(lab), S['prompt']), mp.Lines(1, gap=0.2 * inch)]], colWidths=[2.0 * inch, None])
        lt.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'BOTTOM'), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                                ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 1)]))
        end.append(lt)
    story += mp.boxed(end, mp.LINEN, mp.GOLD, 10)
    story += [Paragraph(html.escape(TEXT['safety']), ParagraphStyle('sf', parent=S['note'], spaceBefore=0, textColor=mp.BODY)),
              Paragraph(html.escape(TEXT['scope']), ParagraphStyle('sc', parent=S['note'], spaceBefore=3))]
    d.build(story)
    return path
