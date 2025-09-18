# Contains all functions that deal with stop word removal.

from document import Document
from collections import Counter
import os
import re


def remove_symbols(text_string: str) -> str:
    """
    Removes all punctuation marks and similar symbols from a given string.
    Occurrences of "'s" are removed as well.
    :param text:
    :return:
    """
    
    # Convert to lowercase
    text_string = text_string.lower()
    
    # Remove line breaks
    text_string = text_string.replace('\n', ' ').replace('\r', ' ')
    
    # Remove possessive "'s" but keep contractions (e.g., "don't", "won't")
    text_string = re.sub(r"\b's\b", '', text_string)
    
    # Remove all punctuation except apostrophes
    cleaned_text = re.sub(r"[^\w\s']", '', text_string)
    
    return cleaned_text


def is_stop_word(term: str, stop_word_list: list[str]) -> bool:
    """
    Checks if a given term is a stop word.
    :param stop_word_list: List of all considered stop words.
    :param term: The term to be checked.
    :return: True if the term is a stop word.
    """
    return term.lower() in stop_word_list



def remove_stop_words_from_term_list(term_list: list[str]) -> list[str]:
    """
    Takes a list of terms and removes all terms that are stop words.
    :param term_list: List that contains the terms
    :return: List of terms without stop words
    """
    # Hint:  Implement the functions remove_symbols() and is_stop_word() first and use them here.
    stop_word_list=load_stop_word_list(os.path.join('raw_data', 'englishST.txt'))
    """cleaned_terms = [term for term in term_list if not is_stop_word(remove_symbols(term), stop_word_list)]
    return cleaned_terms"""
    cleaned_terms = []
    for term in term_list:
        cleaned_term = remove_symbols(term)
        if not is_stop_word(cleaned_term, stop_word_list):
            cleaned_terms.append(term)  # Append original term to preserve order
    return cleaned_terms


def filter_collection(collection: list[Document]):
    """
    For each document in the given collection, this method takes the term list and filters out the stop words.
    Warning: The result is NOT saved in the documents term list, but in an extra field called filtered_terms.
    :param collection: Document collection to process
    """
    # Hint:  Implement remove_stop_words_from_term_list first and use it here.
    for document in collection:
        document.filtered_terms = remove_stop_words_from_term_list(document.terms)


def load_stop_word_list(raw_file_path: str) -> list[str]:
    """
    Loads a text file that contains stop words and saves it as a list. The text file is expected to be formatted so that
    each stop word is in a new line, e. g. like englishST.txt
    :param raw_file_path: Path to the text file that contains the stop words
    :return: List of stop words
    """
    with open(raw_file_path, "r") as file:
        stop_word_list = [line.strip() for line in file]
    return stop_word_list


def create_stop_word_list_by_frequency(collection: list[Document]) -> list[str]:
    """
    Uses the method of J. C. Crouch (1990) to generate a stop word list by finding high and low frequency terms in the
    provided collection.
    :param collection: Collection to process
    :return: List of stop words
    """
    # Step 1: Calculate term frequencies
    term_counter = Counter()
    total_terms = 0
    for document in collection:
        term_counter.update(document.terms)
        total_terms += len(document.terms)
    
    # Step 2: Sort terms by frequency
    sorted_terms = sorted(term_counter.items(), key=lambda item: item[1])
    
    # Step 3: Select high and low frequency terms as stop words
    stop_words = set()
    low_threshold = int(0.01 * total_terms)
    high_threshold = int(0.1 * total_terms)
    
    for term, frequency in sorted_terms:
        if frequency <= low_threshold or frequency >= high_threshold:
            stop_words.add(term)
    return list(stop_words)