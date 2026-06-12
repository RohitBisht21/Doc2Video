"""Parse a .docx or .pdf product document into structured JSON.

Output: {title, intro, sections: [{heading, text}], images: [paths]}
"""
import json
import os
import sys


NS_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def parse_docx(path: str, img_dir: str):
    from docx import Document
    doc = Document(path)
    title, intro = None, []
    sections = []
    current = None
    images = []
    os.makedirs(img_dir, exist_ok=True)
    for p in doc.paragraphs:
        # embedded images in this paragraph -> attach to current section
        for blip in p._p.iter():
            if blip.tag.endswith("}blip"):
                rid = blip.get(f"{NS_R}embed")
                if not rid or rid not in doc.part.rels:
                    continue
                part = doc.part.rels[rid].target_part
                ext = str(part.partname).rsplit(".", 1)[-1]
                out = os.path.join(img_dir, f"doc_img_{len(images)}.{ext}")
                with open(out, "wb") as f:
                    f.write(part.blob)
                images.append(out)
                if current is not None and "image" not in current:
                    current["image"] = out
        text = p.text.strip()
        if not text:
            continue
        style = (p.style.name or "").lower()
        if style.startswith("title") or (style == "heading 0"):
            title = text
        elif style.startswith("heading"):
            current = {"heading": text, "text": ""}
            sections.append(current)
        else:
            if current is None:
                intro.append(text)
            else:
                current["text"] = (current["text"] + " " + text).strip()
    if title is None and sections:
        title = sections.pop(0)["heading"]
    return {"title": title or "Product Walkthrough",
            "intro": " ".join(intro), "sections": sections, "images": images}


def parse_pdf(path: str, img_dir: str):
    import pdfplumber
    title, intro, sections, current = None, [], [], None
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            words = page.extract_words(extra_attrs=["size"]) or []
            if not words:
                continue
            sizes = sorted({round(w["size"], 1) for w in words}, reverse=True)
            body_size = sizes[-1] if sizes else 10
            # group words into lines
            lines, line, last_top = [], [], None
            for w in words:
                if last_top is not None and abs(w["top"] - last_top) > 3:
                    lines.append(line)
                    line = []
                line.append(w)
                last_top = w["top"]
            if line:
                lines.append(line)
            for ln in lines:
                text = " ".join(w["text"] for w in ln).strip()
                if not text:
                    continue
                size = max(w["size"] for w in ln)
                if size >= body_size * 1.6 and title is None:
                    title = text
                elif size >= body_size * 1.2 and len(text) < 80:
                    current = {"heading": text, "text": ""}
                    sections.append(current)
                else:
                    if current is None:
                        intro.append(text)
                    else:
                        current["text"] = (current["text"] + " " + text).strip()
    return {"title": title or "Product Walkthrough",
            "intro": " ".join(intro), "sections": sections, "images": []}


def parse(path: str, img_dir: str = "work/images"):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return parse_docx(path, img_dir)
    if ext == ".pdf":
        return parse_