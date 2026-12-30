from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

def split_url(word: str):
    """Split a word into (text before, URL, text after). URL is "" if there is none."""
    start = word.find("http")
    if start == -1 or "://" not in word[start:]:
        return word, "", ""
    url = word[start:].rstrip(".,;:)]>")
    before, after = word[:start], word[start + len(url):]
    # already written as [text](url): remove the brackets
    if before.startswith("[") and before.endswith("](") and after.startswith(")"):
        before, after = "", after[1:]
    return before, url, after


def short_links(text: str):
    """Hide long URLs behind the word 'link' (for the chat screen)."""
    lines = []
    for line in text.split("\n"):
        words = []
        for word in line.split(" "):
            before, url, after = split_url(word)
            words.append(f"{before}[link]({url}){after}" if url else word)
        lines.append(" ".join(words))
    return "\n".join(lines)


def pdf_line(line: str):
    """One line as PDF markup, with each URL shown as a clickable 'link'."""
    words = []
    for word in line.split(" "):
        before, url, after = split_url(word)
        if url:
            href = escape(url, {'"': "&quot;"})
            link = f'<a href="{href}" color="blue"><u>link</u></a>'
            words.append(escape(before) + link + escape(after))
        else:
            words.append(escape(word))
    return " ".join(words)


def make_pdf(city: str, plan: str):
    """Make the travel plan PDF and return it (nothing is saved on the disk)."""
    plan = plan.replace("₹", "Rs ").replace("→", "->").replace("**", "")   # the PDF font lacks these
    style = getSampleStyleSheet()["Normal"]

    story = [Paragraph(pdf_line(line.strip()), style) if line.strip()
             else Spacer(1, style.leading)
             for line in plan.split("\n")]

    buffer = BytesIO()
    SimpleDocTemplate(buffer, title=f"Travel Plan: {escape(city)}").build(story)
    return buffer.getvalue()