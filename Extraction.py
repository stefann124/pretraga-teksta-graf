import fitz  # PyMuPDF
import Graph
import pickle
import Searcher
import time
import Displayer
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import yellow, black


def options():
    print("choose an option:")
    print("1. make a search")
    print("2. edit the pagination")
    print("3. save the graph")
    print("4. quit")


def saving(graph):
    with open("graph.pkl", "wb") as file:
        pickle.dump(graph, file)


def input_check():
    while True:
        try:
            choice = int(input())
            if choice < 1 or choice > 4:
                print("Invalid choice, try again")
            else:
                return choice
        except ValueError:
            print("Invalid choice, try again")


def extract_text_from_pdf(pdf_path):
    
    # Open the PDF file
    document = fitz.open(pdf_path)
    print(f"Opened PDF file: {pdf_path}")

    pages = {}
    for page_num in range(len(document)):
        page = document.load_page(page_num)
        print(f"Loaded page {page_num + 1}")

        text = page.get_text()
        print(f"Extracted text from page {page_num + 1}")
        
        # Store the text in the dictionary with 1-based page number
        pages[page_num + 1] = text

    document.close()
    print(f"Closed PDF file: {pdf_path}")
    
    return pages


pdf_path = 'Data Structures and Algorithms in Python.pdf'
output_pdf_path = 'output.pdf'


def build_graph_from_text(pages_text):

    graph = Graph.Graph()
    graph.initialize_vertices(pages_text)
    return graph


if __name__ == "__main__":

    pdf_path = 'Data Structures and Algorithms in Python.pdf'
    pages_text = extract_text_from_pdf(pdf_path)

    graph = build_graph_from_text(pages_text)
    graph.initialize_edges()
    
    searcher = Searcher.Searcher(graph)
    displayer = Displayer.Displayer(searcher)
    query = "are sequence types in python, representing"
    start = time.time()
    results = searcher.search_upper(query)
    end = time.time()
    print("elapsed time: ", end - start)

    saving(graph)
    options()
    choice = input_check()


def loading():
    with open("graph.pkl", "rb") as file:
        loaded_graph = pickle.load(file)
    return loaded_graph


def saving(graph):
    with open("graph.pkl", "wb") as file:
        pickle.dump(graph, file)


def edit_paginator():
    print("Enter the new value for the paginator")
    try:
        new_value = int(input())
    except ValueError:
        print("Invalid input, try again")
        return
    displayer.pagination = new_value
    print("Paginator changed to: ", new_value)


def create_highlighted_pdf(vertices, output_pdf_path):
    c = canvas.Canvas(output_pdf_path, pagesize=letter)
    page_width, page_height = letter
    x_start, y_start, line_height = 50, page_height - 50, 14

    for vertex, indices in vertices.items():
        text = vertex._element
        words = text.split()
        x, y = x_start, y_start - line_height

        for i, word in enumerate(words):
            word_width = c.stringWidth(word, "Helvetica", 12)

            if x + word_width > page_width - x_start:  # Check if word exceeds the page width
                x = x_start  # Reset X
                y -= line_height  # Move to the next line

            if i in indices:
                # Adjust highlight position and size
                highlight_x_adjust = 1
                highlight_y_adjust = 9
                c.setFillColor(yellow)
                c.rect(x - highlight_x_adjust, y + highlight_y_adjust,
                       word_width + 2, -line_height + 2, stroke=0, fill=1)
                c.setFillColor(black)

            c.drawString(x, y, word)
            x += word_width + 5

            if y < 50:  # Check if we need a new page
                c.showPage()
                x, y = x_start, y_start
        c.showPage()
    c.save()
