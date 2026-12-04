#!/usr/bin/env python3
"""Makes the printable PDFs in src/downloads/ (copied to docs/downloads/ by build.py).

Run after build.py, because it reads the built guide pages:
    python3 build.py && python3 tools/make_pdfs.py && python3 build.py
- One PDF per free guide, laid out from the guide's own page text (nothing is rewritten).
- The one-page 7-Day Signal Tracker, from TRACKER below.
Fonts: EB Garamond and Jost (SIL Open Font License), in tools/fonts/.
"""
import html, json, os, re
from html.parser import HTMLParser
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Flowable, KeepTogether, CondPageBreak)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, 'tools', 'fonts')
OUT = os.path.join(ROOT, 'src', 'downloads')
for name, f in [('Garamond', 'EBGaramond-Regular'), ('Garamond-Medium', 'EBGaramond-Medium'),
                ('Garamond-Italic', 'EBGaramond-Italic'), ('Jost', 'Jost-Regular'),
                ('Jost-Medium', 'Jost-Medium'), ('Jost-SemiBold', 'Jost-SemiBold')]:
    pdfmetrics.registerFont(TTFont(name, os.path.join(FONTS, f + '.ttf')))
pdfmetrics.registerFontFamily('Jost', normal='Jost', bold='Jost-SemiBold', italic='Jost', boldItalic='Jost-SemiBold')
pdfmetrics.registerFontFamily('Garamond', normal='Garamond', bold='Garamond-Medium', italic='Garamond-Italic',
                              boldItalic='Garamond-Italic')

NAVY, INK, BODY, MUTED = HexColor('#14304F'), HexColor('#1B2F47'), HexColor('#33445A'), HexColor('#4E5D6E')
GOLD, GOLD_TEXT, LINEN, IVORY, RULE = HexColor('#B8924A'), HexColor('#7C5E26'), HexColor('#EFEAE0'), HexColor('#F7F4EE'), HexColor('#D9D2C3')
W, H = letter
M = 0.75 * inch
CW = W - 2 * M

S = {
    'body': ParagraphStyle('body', fontName='Jost', fontSize=10.5, leading=15.5, textColor=BODY, spaceAfter=8),
    'strong': ParagraphStyle('strong', fontName='Jost-Medium', fontSize=10.5, leading=15.5, textColor=INK, spaceAfter=8),
    'h2': ParagraphStyle('h2', fontName='Garamond', fontSize=21, leading=24, textColor=INK, spaceBefore=14, spaceAfter=8),
    'h3': ParagraphStyle('h3', fontName='Garamond-Medium', fontSize=15, leading=18, textColor=INK, spaceBefore=10, spaceAfter=6),
    'eyebrow': ParagraphStyle('eyebrow', fontName='Jost-Medium', fontSize=7.5, leading=10, textColor=GOLD_TEXT, spaceBefore=16, spaceAfter=2),
    'label': ParagraphStyle('label', fontName='Jost-SemiBold', fontSize=7.5, leading=10, textColor=GOLD_TEXT, spaceAfter=3),
    'italic': ParagraphStyle('italic', fontName='Garamond-Italic', fontSize=14, leading=17, textColor=GOLD_TEXT, spaceAfter=8),
    'boxtitle': ParagraphStyle('boxtitle', fontName='Garamond', fontSize=14.5, leading=17, textColor=INK, spaceAfter=5),
    'cardtitle': ParagraphStyle('cardtitle', fontName='Garamond', fontSize=13.5, leading=16, textColor=INK, spaceAfter=3),
    'num': ParagraphStyle('num', fontName='Garamond', fontSize=12.5, leading=15, textColor=GOLD_TEXT, spaceAfter=2),
    'small': ParagraphStyle('small', fontName='Jost', fontSize=9.5, leading=13.5, textColor=BODY, spaceAfter=4),
    'prompt': ParagraphStyle('prompt', fontName='Jost', fontSize=9.5, leading=13, textColor=MUTED, spaceAfter=0),
    'note': ParagraphStyle('note', fontName='Jost', fontSize=8.5, leading=12, textColor=MUTED, spaceBefore=12),
    'day': ParagraphStyle('day', fontName='Jost-SemiBold', fontSize=8.5, leading=11, textColor=INK, spaceBefore=4, spaceAfter=3),
    'action': ParagraphStyle('action', fontName='Jost', fontSize=11, leading=15, textColor=INK),
    'pill': ParagraphStyle('pill', fontName='Jost-Medium', fontSize=9.5, leading=13, textColor=INK, spaceAfter=8),
    'th': ParagraphStyle('th', fontName='Jost-SemiBold', fontSize=7, leading=9, textColor=GOLD_TEXT),
    'rowh': ParagraphStyle('rowh', fontName='Garamond-Medium', fontSize=12, leading=14, textColor=INK),
    'td': ParagraphStyle('td', fontName='Jost', fontSize=9, leading=12.5, textColor=BODY),
}

for _k in ('eyebrow', 'h2', 'h3', 'label', 'prompt', 'day', 'num', 'boxtitle', 'italic'):
    S[_k].keepWithNext = 1


class Lines(Flowable):
    """Ruled writing lines in gold."""
    def __init__(self, n=1, gap=0.34 * inch, width=None):
        super().__init__(); self.n, self.gap, self.w = n, gap, width
    def wrap(self, aw, ah):
        self.width = self.w or aw
        return self.width, self.n * self.gap + 4
    def draw(self):
        c = self.canv; c.setStrokeColor(GOLD); c.setLineWidth(0.6)
        for i in range(self.n):
            y = (self.n - 1 - i) * self.gap + 2
            c.line(0, y, self.width, y)


class Box(Flowable):
    """A small empty checkbox."""
    def __init__(self, size=8):
        super().__init__(); self.s = size
    def wrap(self, aw, ah):
        return self.s, self.s
    def draw(self):
        c = self.canv; c.setStrokeColor(GOLD); c.setLineWidth(0.7)
        c.roundRect(0, -1, self.s, self.s, 1.5, stroke=1, fill=0)


# ---- a small DOM ----------------------------------------------------------
class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []
    @property
    def style(self):
        return self.attrs.get('style', '')
    def els(self):
        return [c for c in self.children if isinstance(c, Node)]


VOID = {'br', 'img', 'hr', 'meta', 'link', 'input'}


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('root', {}); self.cur = self.root
    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur); self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n
    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent
    def handle_data(self, d):
        self.cur.children.append(d)


def parse(s):
    t = Tree(); t.feed(s); return t.root


def inline(n):
    """Text of a node as Paragraph markup."""
    out = []
    for c in n.children:
        if isinstance(c, str):
            out.append(html.escape(re.sub(r'\s+', ' ', c), quote=False).replace('→', '<font name="Garamond">→</font>'))
        elif c.tag == 'br':
            out.append('<br/>')
        elif c.tag in ('b', 'strong'):
            out.append('<b>' + inline(c) + '</b>')
        elif c.tag in ('i', 'em'):
            out.append('<i>' + inline(c) + '</i>')
        elif c.tag == 'svg':
            continue
        else:
            out.append(inline(c))
    return ''.join(out).strip()


def para(n, style, dark=False):
    txt = inline(n)
    if not txt:
        return []
    st = S[style]
    return [Paragraph(txt, st)]


def boxed(flows, bg, bar, pad=10):
    t = Table([[flows]], colWidths=[CW])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), bg), ('LINEBEFORE', (0, 0), (0, -1), 2.2, bar),
                           ('LEFTPADDING', (0, 0), (-1, -1), pad + 4), ('RIGHTPADDING', (0, 0), (-1, -1), pad + 2),
                           ('TOPPADDING', (0, 0), (-1, -1), pad), ('BOTTOMPADDING', (0, 0), (-1, -1), pad - 2)]))
    return [Spacer(1, 4), t, Spacer(1, 10)]


def p_style(st):
    if 'text-transform: uppercase' in st:
        if 'margin: 56px' in st:
            return 'eyebrow'
        if 'font-size: 13px' in st:
            return 'day'
        return 'label'
    if 'font-style: italic' in st:
        return 'italic'
    if 'display: inline-block' in st:
        return 'pill'
    if 'font-size: 24px' in st:
        return 'boxtitle'
    if 'font-size: 21px' in st or 'font-size: 22px' in st:
        return 'cardtitle'
    if 'margin: 48px' in st:
        return 'note'
    if 'font-size: 15px' in st and '#4E5D6E' in st:
        return 'prompt'
    if 'font-size: 15px' in st or 'font-size: 17px' in st:
        return 'small'
    if 'font-weight: 500' in st:
        return 'strong'
    if 'margin: 6px 0 0' in st:
        return 'action'
    return 'body'


def block(n):
    """Flowables for one element."""
    st, tag = n.style, n.tag
    if tag == 'p':
        s = p_style(st)
        fl = para(n, s)
        if s == 'strong' and 'border-top' in st and fl:
            return [Spacer(1, 2), Table([[fl]], colWidths=[CW], style=[('LINEABOVE', (0, 0), (-1, 0), 0.6, RULE),
                    ('LEFTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)])]
        if s == 'pill' and fl:
            from reportlab.pdfbase.pdfmetrics import stringWidth
            pw = min(stringWidth(fl[0].getPlainText(), 'Jost-Medium', 9.5) + 24, CW)
            t = Table([[fl[0]]], colWidths=[pw], hAlign='LEFT')
            t.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.7, GOLD), ('ROUNDEDCORNERS', [9, 9, 9, 9]),
                                   ('LEFTPADDING', (0, 0), (-1, -1), 10), ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                                   ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]))
            return [t, Spacer(1, 8)]
        return fl
    if tag == 'h2':
        return [CondPageBreak(1.4 * inch)] + para(n, 'h2')
    if tag == 'h3':
        return [CondPageBreak(1.0 * inch)] + para(n, 'h3')
    if tag in ('ul', 'ol'):
        return listing(n)
    if tag == 'table':
        return table(n)
    if tag == 'span':
        if 'uppercase' in st:
            return para(n, 'label')
        return para(n, 'body')
    if tag == 'div':
        if 'height: 34px' in st:
            return [Lines(2)]
        if 'background: #14304F' in st or 'background: #EFEAE0' in st:
            inner = children(n)
            if 'border-left' in st:
                return boxed(inner, IVORY if '#14304F' in st else LINEN, NAVY if '#14304F' in st else GOLD)
            if 'margin: 0 0 22px' in st:  # day "Action" box
                return boxed(inner, LINEN, GOLD, 9)
            return boxed(inner, LINEN if '#EFEAE0' in st else IVORY, GOLD)
        if 'display: grid' in st:
            return grid(n)
        if "font-family: 'EB Garamond'" in st and 'font-size: 20px' in st:
            return para(n, 'num')
        if n.els() and all(c.tag in ('p', 'div') for c in n.els()) and any('height: 34px' in c.style for c in n.els()):
            return [KeepTogether(children(n))] + [Spacer(1, 6)]
        return children(n)
    return children(n)


def children(n):
    out = []
    for c in n.children:
        if isinstance(c, Node):
            out += block(c)
        elif c.strip():
            out.append(Paragraph(html.escape(c.strip()), S['body']))
    return out


def listing(n):
    out = []
    ordered = n.tag == 'ol'
    for i, li in enumerate([c for c in n.els() if c.tag == 'li']):
        st = li.style
        spans = li.els()
        if 'align-items: flex-end' in st:  # "Mine: ______"
            label = ''.join(inline(s) for s in spans if 'flex: 1' not in s.style) or inline(li)
            t = Table([[Paragraph(label, S['body']), Lines(1, gap=0.22 * inch)]], colWidths=[0.6 * inch, None])
            t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'BOTTOM'), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                                   ('BOTTOMPADDING', (0, 0), (-1, -1), 1), ('TOPPADDING', (0, 0), (-1, -1), 3)]))
            out.append(t)
        elif 'align-items: center' in st:  # checkbox
            text = ' '.join(inline(s) for s in spans if 'border: 1px' not in s.style)
            t = Table([[Box(), Paragraph(text, S['small'])]], colWidths=[16, None])
            t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                                   ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
            out.append(t)
        else:
            text = ' '.join(inline(s) for s in spans if 'border-radius: 50%' not in s.style) if spans else inline(li)
            if not text:
                text = inline(li)
            bullet = f'{i + 1}.' if ordered else '•'
            out.append(Paragraph(text, ParagraphStyle('li', parent=S['small' if ordered else 'body'], leftIndent=14,
                                 bulletIndent=2, bulletFontName='Jost', bulletColor=GOLD, spaceAfter=4), bulletText=bullet))
    return out + [Spacer(1, 6)]


def grid(n):
    cards = n.els()
    cols = 2 if len(cards) != 3 else 3
    cw = (CW - (cols - 1) * 12) / cols
    cells = []
    for c in cards:
        inner = children(c)
        cells.append(inner)
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    for r in rows:
        while len(r) < cols:
            r.append('')
    widths = []
    for i in range(cols):
        widths += [cw] + ([12] if i < cols - 1 else [])
    data = [[x for j, c in enumerate(r) for x in ([c] + ([''] if j < cols - 1 else []))] for r in rows]
    t = Table(data, colWidths=widths)
    style = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
             ('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 8)]
    boxedcards = all('background' in c.style for c in cards)
    for ri, r in enumerate(rows):
        for j in range(cols):
            if r[j] == '':
                continue
            col = j * 2
            if boxedcards:
                dark = '#14304F' in cards[ri * cols + j].style
                style += [('BACKGROUND', (col, ri), (col, ri), IVORY if dark else LINEN),
                          ('LEFTPADDING', (col, ri), (col, ri), 10), ('RIGHTPADDING', (col, ri), (col, ri), 10)]
                if dark:
                    style += [('BOX', (col, ri), (col, ri), 0.7, NAVY)]
            else:
                style += [('LINEABOVE', (col, ri), (col, ri), 0.8, GOLD)]
    t.setStyle(TableStyle(style))
    return [Spacer(1, 2), t, Spacer(1, 10)]


def table(n):
    rows = []
    blank_rows = []
    head = []
    for tr in [x for x in walk(n) if x.tag == 'tr']:
        cells = [c for c in tr.els() if c.tag in ('th', 'td')]
        in_head = tr.parent.tag == 'thead'
        row = []
        empty = True
        for c in cells:
            txt = inline(c)
            if txt:
                empty = False
            if in_head:
                row.append(Paragraph(txt.upper(), S['th']))
            elif c.tag == 'th':
                row.append(Paragraph(txt, S['rowh']))
            else:
                row.append(Paragraph(txt, S['td']))
        if in_head:
            head.append(len(rows))
        elif empty:
            blank_rows.append(len(rows))
        rows.append(row)
    ncol = max(len(r) for r in rows)
    # column widths: weight by text length, with a floor
    lens = [0] * ncol
    for r in rows:
        for i, c in enumerate(r):
            lens[i] = max(lens[i], len(c.getPlainText()) if hasattr(c, 'getPlainText') else 0)
    lens = [max(l, 14) for l in lens]
    if blank_rows:
        hl = [len(rows[head[0]][i].getPlainText()) if head else 10 for i in range(ncol)]
        lens = [max(h, 8) for h in hl]
    from reportlab.pdfbase.pdfmetrics import stringWidth
    rowheads = [r[0] for i, r in enumerate(rows) if i not in head and isinstance(r[0], Paragraph) and r[0].style.name == 'rowh']
    if rowheads and not blank_rows:
        longest_word = max(stringWidth(w, 'Garamond-Medium', 12) for p in rowheads for w in p.getPlainText().split())
        natural = max(stringWidth(p.getPlainText(), 'Garamond-Medium', 12) for p in rowheads)
        c0 = min(max(longest_word + 12, min(natural + 10, 1.45 * inch), 0.95 * inch), 1.6 * inch)
        rest = lens[1:]
        tot = sum(min(l, 160) for l in rest)
        widths = [c0] + [(CW - c0) * min(l, 160) / tot for l in rest]
    else:
        tot = sum(min(l, 160) for l in lens)
        widths = [CW * min(l, 160) / tot for l in lens]
    t = Table(rows, colWidths=widths, repeatRows=len(head),
              rowHeights=[0.42 * inch if i in blank_rows else None for i in range(len(rows))])
    style = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
             ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
             ('LINEBELOW', (0, 0), (-1, -1), 0.5, RULE)]
    if head:
        style += [('VALIGN', (0, 0), (-1, head[-1]), 'BOTTOM'), ('LINEBELOW', (0, head[-1]), (-1, head[-1]), 0.8, GOLD)]
    if blank_rows:
        style += [('LINEBEFORE', (1, 0), (-1, -1), 0.4, RULE), ('LEFTPADDING', (1, 0), (-1, -1), 5)]
    t.setStyle(TableStyle(style))
    return [Spacer(1, 4), t, Spacer(1, 12)]


def walk(n):
    for c in n.els():
        yield c
        yield from walk(c)


# ---- pages -----------------------------------------------------------------
def doc(path, title, header_title, top=0.85 * inch, bottom=0.8 * inch):
    d = BaseDocTemplate(path, pagesize=letter, leftMargin=M, rightMargin=M, topMargin=top, bottomMargin=bottom,
                        title=title, author='Maria Providencia Castro', subject='Get Real Integrative Health',
                        creator='Get Real Integrative Health')
    frame = Frame(M, bottom, CW, H - top - bottom, id='f', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    def deco(c, d_):
        c.saveState()
        c.setFont('Jost-Medium', 7); c.setFillColor(GOLD_TEXT)
        if d_.page > 1:
            c.drawString(M, H - 0.55 * inch, 'GET REAL INTEGRATIVE HEALTH')
            c.setFillColor(MUTED); c.setFont('Garamond-Italic', 9.5)
            c.drawRightString(W - M, H - 0.55 * inch, header_title)
            c.setStrokeColor(GOLD); c.setLineWidth(0.5); c.line(M, H - 0.62 * inch, W - M, H - 0.62 * inch)
        c.setFont('Jost', 7); c.setFillColor(MUTED)
        c.drawString(M, 0.5 * inch, '© 2026 Get Real Integrative Health  ·  For education, not medical advice')
        c.drawRightString(W - M, 0.5 * inch, str(d_.page))
        c.restoreState()
    d.addPageTemplates([PageTemplate(id='p', frames=[frame], onPage=deco)])
    return d


def title_block(eyebrow, title, subtitle, byline):
    return [
        Paragraph(eyebrow.upper(), ParagraphStyle('e', parent=S['label'], fontSize=8, leading=11, spaceAfter=10)),
        Paragraph(html.escape(title) + '<font color="#B8924A">.</font>',
                  ParagraphStyle('t', fontName='Garamond', fontSize=32, leading=35, textColor=INK, spaceAfter=8)),
        Paragraph(html.escape(subtitle), ParagraphStyle('st', fontName='Garamond-Italic', fontSize=16, leading=20, textColor=GOLD_TEXT, spaceAfter=10)),
        Paragraph(html.escape(byline), ParagraphStyle('by', fontName='Jost', fontSize=9, leading=12, textColor=MUTED, spaceAfter=10)),
        Lines(1, gap=0.1 * inch, width=0.8 * inch), Spacer(1, 10),
    ]


def closing(lines, booking_url):
    a, b, c = lines
    flows = [Paragraph(html.escape(a).upper(), S['label']),
             Paragraph(html.escape(b), ParagraphStyle('cb', parent=S['boxtitle'], fontSize=17, leading=20)),
             Paragraph(html.escape(c), S['body']),
             Paragraph(f'<a href="{html.escape(booking_url)}" color="#1B2F47"><u>Book your consultation</u></a>'
                       f'  <font color="#4E5D6E" size="8.5">{html.escape(booking_url)}</font>', S['strong'])]
    return [CondPageBreak(1.8 * inch), Spacer(1, 10)] + boxed(flows, LINEN, GOLD, 12)


def guide_pdf(i, g, total, site):
    src = open(os.path.join(ROOT, 'docs', 'guides', g['slug'] + '.html'), encoding='utf-8').read()
    art = src[src.find('<article'):src.find('</article>') + 10]
    # On paper there is no print button above, so this one line is worded for the PDF.
    art = art.replace('use the print button above, and write directly on the pages that matter today.',
                      'write directly on the pages that matter today.')
    tail = src[src.find('</article>'):]
    tree = parse(art)
    article = [x for x in walk(tree) if x.tag == 'article'][0]
    container = article.els()[0]
    body = children(container)

    # closing card: the three lines under "Want a second set of eyes?" on the page
    m = re.search(r'<span[^>]*>(Want a second set of eyes\?)</span>\s*<span[^>]*>(.*?)</span>\s*<span[^>]*>(.*?)</span>', tail, re.S)
    end = closing([html.unescape(x) for x in m.groups()], site['booking_url']) if m else []
    path = os.path.join(OUT, g['slug'] + '.pdf')
    d = doc(path, g['title'], g['title'])
    story = title_block(f'Free guide · Step {i + 1} of {total}', g['title'], g['subtitle'],
                        f"By Maria Providencia Castro  ·  {g['time']}") + body + end
    d.build(story)
    return path


TRACKER = 'see tracker.py'


def main():
    os.makedirs(OUT, exist_ok=True)
    site = json.load(open(os.path.join(ROOT, 'src', 'data', 'site.json')))
    guides = json.load(open(os.path.join(ROOT, 'src', 'data', 'guides.json')))
    from pypdf import PdfReader
    listed = []
    for i, g in enumerate(guides):
        p = guide_pdf(i, g, len(guides), site)
        listed.append({'title': g['title'], 'label': f'Guide · Step {i + 1}', 'file': os.path.basename(p)})
        print('wrote', os.path.relpath(p, ROOT))
    import tracker
    p = tracker.make(OUT, site)
    listed.append({'title': tracker.TEXT['title'], 'label': 'Printable · New', 'file': os.path.basename(p)})
    print('wrote', os.path.relpath(p, ROOT))
    for r in listed:
        n = len(PdfReader(os.path.join(OUT, r['file'])).pages)
        r['pages'] = f"{n} page{'s' if n != 1 else ''}"
    with open(os.path.join(OUT, 'downloads.json'), 'w', encoding='utf-8') as f:
        json.dump(listed, f, indent=2, ensure_ascii=False)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
