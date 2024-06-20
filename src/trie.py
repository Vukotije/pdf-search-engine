import random


class TrieNode:
    """
    Node in a Trie data structure.
    Each node contains references to child nodes and tracks word positions.
    """
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False
        self.positions = {}  # {page_num: [position1, position2, ...]}


class Trie:
    """
    Trie (prefix tree) data structure for efficient word search.
    Supports insertion, search, autocomplete, and suggestions.
    """
    def __init__(self):
        self.root = TrieNode()

    def populate_trie(self, pages):
        """
        Populate the trie with words from all pages.
        
        Args:
            pages (dict): Dictionary of {page_num: text_content}
        """
        for page_num, text in pages.items():
            for position, word in enumerate(text.split()):
                refined_word = word.lower()
                # Remove trailing punctuation
                if refined_word and refined_word[-1] in ".,?!;:":
                    refined_word = refined_word[:-1]
                if refined_word:  # Only insert non-empty words
                    self.insert(refined_word, page_num, position)

    def insert(self, word, page_num, position):
        """
        Insert a word into the trie with its page number and position.
        
        Args:
            word (str): The word to insert
            page_num (int): Page number where the word appears
            position (int): Position of the word on the page
        """
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end_of_word = True
        if page_num not in node.positions:
            node.positions[page_num] = []
        node.positions[page_num].append(position)

    def search(self, word):
        """
        Search for a word in the trie.
        
        Args:
            word (str): The word to search for (may end with '*' for autocomplete)
            
        Returns:
            tuple: (positions_dict, suggestion) where positions_dict maps page numbers 
                   to position lists, and suggestion is either autocomplete list or 
                   a suggestion for mistyped words
        """
        chars_valid = []
        node = self.root
        for char in word:
            if char == "*":
                return None, self.get_all_combinations(node, "".join(chars_valid))
            if char not in node.children.keys():
                return None, self.get_suggestion(node, "".join(chars_valid))
            chars_valid.append(char)
            node = node.children[char]
        return (node.positions, None) if node.is_end_of_word else (None, self.get_suggestion(node, "".join(chars_valid))
                                                                   )

    def get_suggestion(self, node, valid_word):
        possible_suggestions = self.get_all_combinations(node, valid_word)
        return random.choice(possible_suggestions)

    def get_all_combinations(self, node, prefix):
        combinations = []
        for char, child_node in node.children.items():
            if child_node.is_end_of_word:
                combinations.append(prefix + char)
            combinations.extend(self.get_all_combinations(child_node, prefix + char))
        valid_combinations = []
        for i in range(len(combinations)):
            if combinations[i].isalnum() and not valid_combinations.__contains__(combinations[i]):
                valid_combinations.append(combinations[i])
        return valid_combinations
