import os
import sys

from src.config import TRIE_FILE_PATH, RESULTS_BATCH_SIZE
from src.utils import *
from src.trie import Trie
from src.pagerank import *
from src.search_engine import *


def main():
    """
    Main entry point for the PDF search engine.
    Handles user interaction, query processing, and result display.
    """
    # Check if serialized data exists and load it
    if os.path.exists(TRIE_FILE_PATH):
        print("Loading serialized data...")
        pages = deserialize_hashmap()
        trie = deserialize_trie()
        pagerank = deserialize_pagerank()
    else:
        # Parse PDF and build data structures
        print("Parsing PDF and building data structures...")
        pages = parse_pdf()

        trie = Trie()
        trie.populate_trie(pages)
        pagerank = PageRank(pages)

    print("""
Search engine for Data Structure and Algorithms in Python is ready.
You can now input your queries.
    - Use '*' at the end of your query to get autocompletions.
    - You can use "AND", "OR" and "NOT" operators in your query.
    - Use "()" to group the query logic, use spaces between the operator and the parenthesis. 
""")
    while True:
        query = input("Input your query: ").strip()
        if not query:
            print("Please provide a query.")
            continue
        if query[-1] == "*":
            _, autocompletions = trie.search(query)
            print("Autocompletions:")
            for autocompletion in autocompletions:
                print(autocompletion)
            continue
        results, suggestion = search_documents(query, trie, pagerank, pages)
        if not results:
            print(f"No results found for '{query}'. Did you mean to search for '{suggestion}'?")
            user_choice = input(f"Do you want to search for '{suggestion}'? [Y(default)/N]: ")
            if user_choice.lower() != 'n':
                query = suggestion
                results, _ = search_documents(query, trie, pagerank, pages)

        if results:
            current_position = 0
            batch_size = RESULTS_BATCH_SIZE
            while current_position < len(results):
                display_results(results, current_position, batch_size)
                current_position += batch_size
                if current_position < len(results):
                    more = input("Do you want to see more results? [Y(default)/N]: ")
                    if more.lower() == 'n':
                        break

        choice = input("Do you want to search again? [Y(default)/N]: ")
        if choice.lower() == 'n':
            # Serialize data structures and exit
            serialize_hashmap(pages)
            serialize_trie(trie)
            serialize_pagerank(pagerank)
            sys.exit(0)


if __name__ == "__main__":
    main()
