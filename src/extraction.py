# Contains functions that deal with the extraction of documents from a text file (see PR01)

import json
import os
import string
import re

from document import Document 



def extract_terms(text_lines):
    '''terms = []
    for line in text_lines:
        words = line.split()
        for word in words:
            # Remove punctuation from the word
            word = word.translate(str.maketrans('', '', string.punctuation)).lower()
            terms.append(word)'''
    terms = []
    for line in text_lines:
        # Convert to lowercase
        line = line.lower()
        
        # Remove possessive "'s" but keep contractions
        line = re.sub(r"\b's\b", '', line)
        
        # Remove punctuation except apostrophes in contractions
        line = re.sub(r"[^\w\s']", '', line)
        
        # Split line into words and add to terms list
        words = line.split()
        terms.extend(words)
    return terms


'''def extract_terms(text_lines):
    terms = []
    for line in text_lines:
        words = line.split()
        terms.extend(words)
    return terms'''

def extract_collection(source_file_path: str) -> list[Document]:
    """
    Loads a text file (aesopa10.txt) and extracts each of the listed fables/stories from the file.
    :param source_file_name: File name of the file that contains the fables
    :return: List of Document objects
    """
    catalog = []  # This dictionary will store the document raw_data.
    
    # Create the subfolder 'collection_original' if it doesn't exist
    if not os.path.exists('collection_original'):
        os.makedirs('collection_original')

    with open(source_file_path, "r") as file:
        file_content = file.read()

    # Split the file into separated lines
    lines = file_content.split('\n')

    #initialize variables
    fables = []
    current_fable = []
    blank_line_count = 0


    # Extract the fables
    for line in lines:
        if line.strip() == "":
            # find blank line
            blank_line_count += 1
            if blank_line_count == 3:
                # Add this fable to the list of fables
                fables.append({
                    'document_id': len(fables)-2,
                    'title': current_fable[0].strip(),
                    'raw_text': '\n'.join(current_fable[2:]),
                    'terms': extract_terms(current_fable[2:])
                })
                current_fable = []
                blank_line_count = 0
            else:
                current_fable.append(line)
        else:
            # No blank line found, so it reset the blank line count
            blank_line_count = 0
            current_fable.append(line)

    # Add the last fable
    if current_fable:
        fables.append({
            'document_id': len(fables)-2,
            'title': current_fable[0].strip(),
            'raw_text': '\n'.join(current_fable[2:]),
            'terms': extract_terms(current_fable[2:])
        })


    for entry in fables[2:]:
        # Create a new Document object and put all the fables in it
        document = Document()
        document.document_id = entry['document_id']
        document.title = entry['title']
        document.raw_text = entry['raw_text']
        document.terms = entry['terms']
        # Append the Document object to the list of documents-catalog
        catalog.append(document)

    return catalog


def save_collection_as_json(collection: list[Document], file_path: str) -> None:
    """
    Saves the collection to a JSON file.
    :param collection: The collection to store (= a list of Document objects)
    :param file_path: Path of the JSON file
    """

    serializable_collection = []
    for document in collection:
        serializable_collection += [{
            'document_id': document.document_id,
            'title': document.title,
            'raw_text': document.raw_text,
            'terms': document.terms,
            'filtered_terms': document.filtered_terms,
            'stemmed_terms': document.stemmed_terms
        }]

    with open(file_path, "w") as json_file:
        json.dump(serializable_collection, json_file)


def load_collection_from_json(file_path: str) -> list[Document]:
    """
    Loads the collection from a JSON file.
    :param file_path: Path of the JSON file
    :return: list of Document objects
    """
    try:
        with open(file_path, "r") as json_file:
            json_collection = json.load(json_file)

        collection = []
        for doc_dict in json_collection:
            document = Document()
            document.document_id = doc_dict.get('document_id')
            document.title = doc_dict.get('title')
            document.raw_text = doc_dict.get('raw_text')
            document.terms = doc_dict.get('terms')
            document.filtered_terms = doc_dict.get('filtered_terms')
            document.stemmed_terms = doc_dict.get('stemmed_terms')
            collection += [document]

        return collection
    except FileNotFoundError:
        print('No collection was found. Creating empty one.')
        return []
