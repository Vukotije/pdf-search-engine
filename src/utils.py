import pickle
import os
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import yellow, black
from src.config import (
    TRIE_FILE_PATH, PAGERANK_FILE_PATH, PAGES_FILE_PATH,
    SOURCE_PDF_PATH, RESULTS_PDF_PATH, SERIALIZED_DATA_DIR
)

# Ensure serialized data directory exists
os.makedirs(SERIALIZED_DATA_DIR, exist_ok=True)


def deserialize_hashmap():
    with open(PAGES_FILE_PATH, 'rb') as file:
        return pickle.load(file)


def deserialize_trie():
    with open(TRIE_FILE_PATH, 'rb') as file:
        return pickle.load(file)


def deserialize_pagerank():
    with open(PAGERANK_FILE_PATH, 'rb') as file:
        return pickle.load(file)


def serialize_hashmap(trie):
    with open(PAGES_FILE_PATH, 'wb') as file:
        pickle.dump(trie, file)


def serialize_trie(trie):
    with open(TRIE_FILE_PATH, 'wb') as file:
        pickle.dump(trie, file)


def serialize_pagerank(pagerank):
    with open(PAGERANK_FILE_PATH, 'wb') as file:
        pickle.dump(pagerank, file)


def parse_pdf():
    doc = fitz.open(SOURCE_PDF_PATH)
    pages = {}
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text("text").strip()
        pages[page_num] = text
    return pages


def display_results(results, start, batch_size):
    end = min(start + batch_size, len(results))
    c = canvas.Canvas(RESULTS_PDF_PATH, pagesize=letter)
    c.setTitle("Search Results")

    for i in range(start, end):
        if i != start:
            c.showPage()
        print(results[i])
        save_to_pdf(c, results[i])

    c.save()
    print("Results have been saved to pdf file.")


def save_to_pdf(c, content):
    text_object = c.beginText(40, 750)
    text_object.setFont("Helvetica", 9)

    lines = content.split('\n')

    for line in lines:
        parts = parse_highlight(line)
        for text, color in parts:
            if color == yellow:
                text_width = c.stringWidth(text, "Helvetica", 9)
                c.setFillColor(yellow)
                c.rect(text_object.getX() - 2, text_object.getY() - 2, text_width + 4, 12, fill=1)
                c.setFillColor(black)
            text_object.textOut(text)
        text_object.textLine("")

    c.drawText(text_object)


def parse_highlight(text):
    parts = []
    while text:
        if text.startswith("\033[91m"):
            text = text[5:]
            end = text.find("\033[0m")
            if end == -1:
                parts.append((text, yellow))
                break
            parts.append((text[:end], yellow))
            text = text[end + 4:]
        else:
            end = text.find("\033[91m")
            if end == -1:
                parts.append((text, black))
                break
            parts.append((text[:end], black))
            text = text[end:]
    return parts
