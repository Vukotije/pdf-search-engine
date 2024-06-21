import re
import numpy as np
from collections import defaultdict
from src.config import DAMPING_FACTOR, MAX_ITERATIONS, TOLERANCE, PAGE_OFFSET


class PageRank:
    """
    PageRank algorithm implementation for ranking PDF pages.
    Analyzes internal page references to determine page importance.
    """
    def __init__(self, documents, damping_factor=DAMPING_FACTOR, max_iterations=MAX_ITERATIONS, 
                 tol=TOLERANCE, offset=PAGE_OFFSET):
        """
        Initialize PageRank with document collection.
        
        Args:
            documents (dict): Dictionary of {page_num: text_content}
            damping_factor (float): Probability of following a link (default: 0.85)
            max_iterations (int): Maximum iterations for convergence
            tol (float): Convergence tolerance
            offset (int): Page number offset in PDF
        """
        self.documents = documents
        self.damping_factor = damping_factor
        self.max_iterations = max_iterations
        self.tol = tol
        self.offset = offset
        self.ranks = np.ones(len(documents)) / len(documents)
        self.links = self.parse_links()
        self.term_frequencies = self.calculate_term_frequencies()

    def parse_links(self):
        """
        Extract internal page references from document content.
        
        Returns:
            dict: Dictionary mapping page numbers to lists of linked pages
        """
        link_pattern = re.compile(r'page[s]? (\d+)')
        links = defaultdict(list)
        for page, content in self.documents.items():
            linked_pages = link_pattern.findall(content)
            for linked_page in linked_pages:
                adjusted_page = int(linked_page) + self.offset
                if adjusted_page in self.documents:
                    links[page].append(adjusted_page)
        return links

    def calculate_term_frequencies(self):
        """
        Calculate term frequencies for each page.
        
        Returns:
            dict: Dictionary mapping page numbers to term frequency dictionaries
        """
        term_frequencies = {}
        for page, content in self.documents.items():
            words = re.findall(r'\w+', content.lower())
            term_count = defaultdict(int)
            for word in words:
                term_count[word] += 1
            term_frequencies[page] = term_count
        return term_frequencies

    def calculate_page_rank(self, query_locations):
        """
        Calculate page ranks based on query term occurrences and linked pages.
        
        Args:
            query_locations (dict): Dictionary mapping page numbers to position lists
            
        Returns:
            dict: Dictionary mapping page numbers to rank scores
        """
        pages = list(self.documents.keys())
        query_counts = {page: 0 for page in pages}

        for page, positions in query_locations.items():
            query_counts[page] += len(positions)

        for page in pages:
            for linked_page in self.links.get(page, []):
                if linked_page in query_counts:
                    query_counts[page] += len(query_locations.get(linked_page, []))

        return {page: query_counts[page] for page in pages}

    def create_transition_matrix(self):
        pages = list(self.documents.keys())
        N = len(pages)
        page_index = {page: i for i, page in enumerate(pages)}
        M = np.zeros((N, N))

        for page, outlinks in self.links.items():
            if outlinks:
                for linked_page in outlinks:
                    M[page_index[linked_page], page_index[page]] = 1.0 / len(outlinks)
            else:
                M[:, page_index[page]] = 1.0 / N

        return M, page_index

    def calculate_ranks(self):
        pages = list(self.documents.keys())
        N = len(pages)
        M, page_index = self.create_transition_matrix()

        ranks = np.ones(N) / N
        teleport = np.ones(N) / N

        for iteration in range(self.max_iterations):
            new_ranks = (1 - self.damping_factor) * teleport + self.damping_factor * M @ ranks

            if np.linalg.norm(new_ranks - ranks) < self.tol:
                break
            ranks = new_ranks

        self.ranks = {pages[i]: rank for i, rank in enumerate(ranks)}

    def get_ranks(self):
        return self.ranks
