"""
Configuration file for the PDF Search Engine.
Contains paths and constants used throughout the application.
"""
import os

# Get the project root directory
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Data paths
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
SERIALIZED_DATA_DIR = os.path.join(PROJECT_ROOT, 'serialized_data')

# PDF paths
SOURCE_PDF_PATH = os.path.join(DATA_DIR, 'Data Structures and Algorithms in Python.pdf')
RESULTS_PDF_PATH = os.path.join(DATA_DIR, 'results.pdf')

# Serialized data paths
TRIE_FILE_PATH = os.path.join(SERIALIZED_DATA_DIR, 'trie.pkl')
PAGERANK_FILE_PATH = os.path.join(SERIALIZED_DATA_DIR, 'pagerank.pkl')
PAGES_FILE_PATH = os.path.join(SERIALIZED_DATA_DIR, 'pages.pkl')

# PageRank constants
DAMPING_FACTOR = 0.85
MAX_ITERATIONS = 100
TOLERANCE = 1.0e-6
PAGE_OFFSET = 23  # PDF page numbers are offset by this amount

# Display settings
RESULTS_BATCH_SIZE = 5
CONTEXT_WORDS = 10  # Number of words to show before and after match
