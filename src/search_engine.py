import re
import numpy
from src.stack_and_postfix import *
from src.config import CONTEXT_WORDS


logical_operators = {
    'AND': '&',
    'OR': '|',
    'NOT': '_'
}


def make_query_list(query_list):
    """
    Process query tokens and insert implicit OR operators between consecutive words.
    
    Args:
        query_list (list): List of query tokens
        
    Returns:
        list: Processed query list with logical operators
    """
    new_query_list = []
    for i, word in enumerate(query_list):
        if word in logical_operators:
            new_query_list.append(logical_operators[word])
        else:
            new_query_list.append(word)
        if i < len(query_list) - 1:
            if (word not in logical_operators.keys() and word not in "()" and
                    query_list[i+1] not in logical_operators.keys() and query_list[i+1] not in "()"):
                new_query_list.append('|')
    return new_query_list


def search_documents(query, trie, pagerank, pages):
    """
    Search for documents matching the query and rank results.
    
    Args:
        query (str): User search query
        trie (Trie): Trie data structure containing indexed words
        pagerank (PageRank): PageRank instance for ranking
        pages (dict): Dictionary of page contents
        
    Returns:
        tuple: (formatted_results, suggestion) where formatted_results is a list 
               of formatted result strings and suggestion is a spelling suggestion
    """
    query_list = make_query_list(query.split())
    # print(query_list)

    if len(query_list) == 1:
        query_positions, suggestion = trie.search(query)
        # print(query_positions)
        if not query_positions:
            return None, suggestion

    else:
        query = infix_to_postfix(query_list)
        # print(query)
        query_positions = calculate_postfix(query, trie)
        # print(query_positions)

    ranks = pagerank.calculate_page_rank(query_positions)
    sorted_ranks = sorted(ranks.items(), key=lambda item: item[1], reverse=True)
    # print("Sored ranks")
    # print(sorted_ranks)
    pages_by_rank = [page for page, rank in sorted_ranks if not numpy.isclose(rank, numpy.float64(0.0))]
    # print("Pages by rank")
    # print(pages_by_rank)

    return format_results(query_positions, pages_by_rank, query, pages), None


def format_results(query_positions, ranked_pages, query, pages):
    formatted_results = []
    for result_index, page_index in enumerate(ranked_pages):
        if page_index not in query_positions:
            continue
        page_text = pages[page_index]
        snippet_positions = query_positions[page_index]
        snippets = [get_context(page_text, position, query) for position in snippet_positions]

        formatted_results.append(f"""
{"_" * 140}
{" " * 100}Page {page_index}, Result number: {result_index + 1}

 ...{"...".join(snippets)}...

{"_" * 140}
""")
    return formatted_results


def get_context(page_text, position, query):

    words_with_positions = list(re.finditer(r'\S+', page_text))

    start_index = max(0, position - CONTEXT_WORDS)
    end_index = min(len(words_with_positions), position + CONTEXT_WORDS)

    snippet = page_text[words_with_positions[start_index].start():words_with_positions[end_index-1].end()]

    highlighted_snippet = None
    if isinstance(query, list):
        for word in query:
            if word not in logical_operators.values():
                highlighted_snippet = re.sub(f'({word})', r'\033[91m\1\033[0m', snippet, flags=re.IGNORECASE)
                snippet = highlighted_snippet
    else:
        highlighted_snippet = re.sub(f'({query})', r'\033[91m\1\033[0m', snippet, flags=re.IGNORECASE)

    return highlighted_snippet
