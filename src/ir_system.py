# --------------------------------------------------------------------------------
# Information Retrieval SS2024 - Practical Assignment Template
# --------------------------------------------------------------------------------
# This Python template is provided as a starting point for your assignments PR02-04.
# It serves as a base for a very rudimentary text-based information retrieval system.
#
# Please keep all instructions from the task description in mind.
# Especially, avoid changing the base structure, function or class names or the
# underlying program logic. This is necessary to run automated tests on your code.
#
# Instructions:
# 1. Read through the whole template to understand the expected workflow and outputs.
# 2. Implement the required functions and classes, filling in your code where indicated.
# 3. Test your code to ensure functionality and correct handling of edge cases.
#
# Good luck!



import json
import os
import time
import re
from pyparsing import Word, alphas, infixNotation, opAssoc
import cleanup
import extraction
import models
import porter
from document import Document

# Important paths:
RAW_DATA_PATH = 'raw_data'
DATA_PATH = 'data'
COLLECTION_PATH = os.path.join(DATA_PATH, 'my_collection.json')
STOPWORD_FILE_PATH = os.path.join(DATA_PATH, 'stopwords.json')
GROUND_TRUTH_FILE_PATH = os.path.join(RAW_DATA_PATH, 'ground_truth.txt')


# Menu choices:
(CHOICE_LIST, CHOICE_SEARCH, CHOICE_EXTRACT, CHOICE_UPDATE_STOP_WORDS, CHOICE_SET_MODEL, CHOICE_SHOW_DOCUMENT,
 CHOICE_EXIT) = 1, 2, 3, 4, 5, 6, 9
MODEL_BOOL_LIN, MODEL_BOOL_INV, MODEL_BOOL_SIG, MODEL_FUZZY, MODEL_VECTOR = 1, 2, 3, 4, 5
SW_METHOD_LIST, SW_METHOD_CROUCH = 1, 2



class InformationRetrievalSystem(object):
        
    

    def __init__(self):
        if not os.path.isdir(DATA_PATH):
            os.makedirs(DATA_PATH)
        self.last_query_terms = []
        self.ground_truth = self.load_ground_truth(os.path.join(RAW_DATA_PATH, 'ground_truth.txt'))
        
        # Collection of documents, initially empty.
        try:
            self.collection = extraction.load_collection_from_json(COLLECTION_PATH)
        except FileNotFoundError:
            print('No previous collection was found. Creating empty one.')
            self.collection = []

        # Stopword list, initially empty.
        try:
            with open(STOPWORD_FILE_PATH, 'r') as f:
                self.stop_word_list = json.load(f)
        except FileNotFoundError:
            print('No stopword list was found.')
            self.stop_word_list = []

        self.model = None  # Saves the current IR model in use.
        self.output_k = 5  # Controls how many results should be shown for a query.
        
        
    def custom_split(self, input_string):
        # Convert the input string to lowercase
        input_string = input_string.lower()
        # Remove line breaks
        input_string = input_string.replace('\n', ' ').replace('\r', ' ')
        input_string = re.sub(r"[^\w\s'&|()\-]", '', input_string)
        input_string = re.sub(r"\b's\b", '', input_string)  # Remove possessive 's
        input_string = re.sub(r"\b'(?=\s|$)", '', input_string)  # Remove standalone apostrophes
        input_string = re.sub(r"'\b$", '', input_string)
        
        
        # Remove all punctuation except specified characters and apostrophes in contractions
        input_string = re.sub(r"[^\w\s'&|()\-]", '', input_string)
        # Remove digits
        cleaned_string = re.sub(r"\d+", '', input_string)
        
        # Remove unbalanced parentheses
        while '(' in cleaned_string and ')' not in cleaned_string:
            cleaned_string = cleaned_string.replace('(', '')
        while ')' in cleaned_string and '(' not in cleaned_string:
            cleaned_string = cleaned_string.replace(')', '')
        return cleaned_string
    
    # Read ground_truth.txt file and make a set of it
    def load_ground_truth(self, file_path: str) -> dict:
        """
        Loads the ground truth data from the specified file.
        :param file_path: Path to the ground truth file
        :return: Dictionary where the key is the search term and the value is a set of relevant document IDs
        """
        ground_truth = {}
        with open(file_path, 'r') as f:
            for line in f:
                parts = line.strip().split(' - ')
                if len(parts) != 2:
                    print(f"Skipping malformed line: {line.strip()}")
                    continue

                term, docs = parts
                try:
                    doc_ids = set(map(int, docs.split(', ')))
                    ground_truth[term] = doc_ids
                except ValueError as e:
                    print(f"Skipping line with invalid document IDs: {line.strip()}")
                    continue

        return ground_truth


    def main_menu(self):
        """
        Provides the main loop of the CLI menu that the user interacts with.
        """
        while True:
            try:
                print(f'Current retrieval model: {self.model}')
                print(f'Current collection: {len(self.collection)} documents')
                print()
                print('Please choose an option:')
                print(f'{CHOICE_LIST} - List documents')
                print(f'{CHOICE_SEARCH} - Search for term')
                print(f'{CHOICE_EXTRACT} - Build collection')
                print(f'{CHOICE_UPDATE_STOP_WORDS} - Rebuild stopword list')
                print(f'{CHOICE_SET_MODEL} - Set model')
                print(f'{CHOICE_SHOW_DOCUMENT} - Show a specific document')
                print(f'{CHOICE_EXIT} - Exit')
                action_choice = int(input('Enter choice: '))

                if action_choice == CHOICE_LIST:
                    # List documents in CLI.
                    if self.collection:
                        for document in self.collection:
                            print(document)
                    else:
                        print('No documents.')
                    print()

                elif action_choice == CHOICE_SEARCH:
                    # Read a query string from the CLI and search for it.
                    # Check if the model is initialized- I added this part to avoid error
                    if self.model is None:
                        print("Please set a retrieval model first.")
                        continue

                    # Determine desired search parameters:
                    SEARCH_NORMAL, SEARCH_SW, SEARCH_STEM, SEARCH_SW_STEM = 1, 2, 3, 4
                    print('Search options:')
                    print(f'{SEARCH_NORMAL} - Standard search (default)')
                    print(f'{SEARCH_SW} - Search documents with removed stopwords')
                    print(f'{SEARCH_STEM} - Search documents with stemmed terms')
                    print(f'{SEARCH_SW_STEM} - Search documents with removed stopwords AND stemmed terms')
                    search_mode = int(input('Enter choice: '))
                    stop_word_filtering = (search_mode == SEARCH_SW) or (search_mode == SEARCH_SW_STEM)
                    stemming = (search_mode == SEARCH_STEM) or (search_mode == SEARCH_SW_STEM)

                    # Actual query processing begins here:
                    query = input('Query: ')
                    query = self.custom_split(query)
                    if stemming:
                        query = porter.stem_query_terms(query)
                        query = self.custom_split(query)

                    
                    #task3
                    start_time = time.time()


                    if isinstance(self.model, models.InvertedListBooleanModel):
                        results = self.inverted_list_search(query, stemming, stop_word_filtering)
                    elif isinstance(self.model, models.VectorSpaceModel):
                        results = self.buckley_lewit_search(query, stemming, stop_word_filtering)
                    elif isinstance(self.model, models.SignatureBasedBooleanModel):
                        results = self.signature_search(query, stemming, stop_word_filtering)
                    else:
                        results = self.basic_query_search(query, stemming, stop_word_filtering)
                    
                    #task3
                    end_time = time.time()
                    elapsed_time = (end_time - start_time) * 1000

                    # Output of results:
                    for (score, document) in results:
                        print(f'{score}: {document}')

                    # Output of quality metrics:
                    print()
                    print(f'precision: {self.calculate_precision(results)}')
                    print(f'recall: {self.calculate_recall(results)}')
                    #task3
                    print(f'Time taken: {elapsed_time:.2f} ms')



                elif action_choice == CHOICE_EXTRACT:
                    # Extract document collection from text file.

                    raw_collection_file = os.path.join(RAW_DATA_PATH, 'aesopa10.txt')
                    self.collection = extraction.extract_collection(raw_collection_file)
                    assert isinstance(self.collection, list)
                    assert all(isinstance(d, Document) for d in self.collection)

                    if input('Should stopwords be filtered? [y/N]: ') == 'y':
                        cleanup.filter_collection(self.collection)

                    if input('Should stemming be performed? [y/N]: ') == 'y':
                        porter.stem_all_documents(self.collection)

                    extraction.save_collection_as_json(self.collection, COLLECTION_PATH)
                    print('Done.\n')

                elif action_choice == CHOICE_UPDATE_STOP_WORDS:
                    # Rebuild the stop word list, using one out of two methods.

                    print('Available options:')
                    print(f'{SW_METHOD_LIST} - Load stopword list from file')
                    print(f"{SW_METHOD_CROUCH} - Generate stopword list using Crouch's method")

                    method_choice = int(input('Enter choice: '))
                    if method_choice in (SW_METHOD_LIST, SW_METHOD_CROUCH):
                        # Load stop words using the desired method:
                        if method_choice == SW_METHOD_LIST:
                            self.stop_word_list = cleanup.load_stop_word_list(os.path.join(RAW_DATA_PATH, 'englishST.txt'))
                            print('Done.\n')
                        elif method_choice == SW_METHOD_CROUCH:
                            self.stop_word_list = cleanup.create_stop_word_list_by_frequency(self.collection)
                            print('Done.\n')

                        # Save new stopword list into file:
                        with open(STOPWORD_FILE_PATH, 'w') as f:
                            json.dump(self.stop_word_list, f)
                    else:
                        print('Invalid choice.')

                elif action_choice == CHOICE_SET_MODEL:
                    # Choose and set the retrieval model to use for searches.

                    print()
                    print('Available models:')
                    print(f'{MODEL_BOOL_LIN} - Boolean model with linear search')
                    print(f'{MODEL_BOOL_INV} - Boolean model with inverted lists')
                    print(f'{MODEL_BOOL_SIG} - Boolean model with signature-based search')
                    print(f'{MODEL_FUZZY} - Fuzzy set model')
                    print(f'{MODEL_VECTOR} - Vector space model')
                    model_choice = int(input('Enter choice: '))
                    if model_choice == MODEL_BOOL_LIN:
                        self.model = models.LinearBooleanModel()
                    elif model_choice == MODEL_BOOL_INV:
                        self.model = models.InvertedListBooleanModel()
                    elif model_choice == MODEL_BOOL_SIG:
                        self.model = models.SignatureBasedBooleanModel()
                    elif model_choice == MODEL_FUZZY:
                        self.model = models.FuzzySetModel()
                    elif model_choice == MODEL_VECTOR:
                        self.model = models.VectorSpaceModel()
                    else:
                        print('Invalid choice.')

                elif action_choice == CHOICE_SHOW_DOCUMENT:
                    target_id = int(input('ID of the desired document:'))
                    found = False
                    for document in self.collection:
                        if document.document_id == target_id:
                            print(document.title)
                            print('-' * len(document.title))
                            print(document.raw_text)
                            found = True

                    if not found:
                        print(f'Document #{target_id} not found!')

                elif action_choice == CHOICE_EXIT:
                    break
                else:
                    print('Invalid choice.')

                print()
                input('Press ENTER to continue...')
                print()
                
            except ValueError:
                print("Invalid input. Please enter a valid number.")
            except IndexError:
                print("Index out of range. Please make a valid selection.")
            except Exception as e:
                print(f"An unexpected error occurred: {e}")

    def basic_query_search(self, query: str, stemming: bool, stop_word_filtering: bool) -> list:
        """
        Searches the collection for a query string. This method is "basic" in that it does not use any special algorithm
        to accelerate the search. It simply calculates all representations and matches them, returning a sorted list of
        the k most relevant documents and their scores.
        :param query: Query string
        :param stemming: Controls, whether stemming is used
        :param stop_word_filtering: Controls, whether stop-words are ignored in the search
        :return: List of tuples, where the first element is the relevance score and the second the corresponding
        document
        """
        query_representation = self.model.query_to_representation(query)
        self.last_query_terms = query_representation

        document_representations = [self.model.document_to_representation(d, stop_word_filtering, stemming)
                                    for d in self.collection]
        scores = [self.model.match(dr, query_representation) for dr in document_representations]
        ranked_collection = sorted(zip(scores, self.collection), key=lambda x: x[0], reverse=True)
        #results = ranked_collection[:self.output_k]
        # Find all documents with a score of 1
        results = [doc for doc in ranked_collection if doc[0] == 1.0]

        return results



    def inverted_list_search(self, query: str, stemming: bool, stop_word_filtering: bool) -> list:
        """
        Fast Boolean query search for inverted lists.
        :param query: Query string
        :param stemming: Controls, whether stemming is used
        :param stop_word_filtering: Controls, whether stop-words are ignored in the search
        :return: List of tuples, where the first element is the relevance score and the second the corresponding
        document
        """
        # Clear the inverted list
        self.model.inverted_list.clear()
        # Build inverted list if not initialized
        if not self.model.inverted_list:
            self.model.build_inverted_list(self.collection, stop_word_filtering, stemming)  # Pass the collection to the model

        # Parse the query
        query_representation  = self.model.query_to_representation(query)
        self.last_query_terms = query_representation
        
        # Perform the search based on the query representation
        matched_doc_ids = self.model.boolean_search(query_representation)
        
        #matched_doc_ids = self.model.boolean_search(query_to_representation , self.collection, stop_word_filtering, stemming)    
        matched_docs = [self.collection[doc_id] for doc_id in matched_doc_ids]
        return [(1, doc) for doc in matched_docs]
        



    def buckley_lewit_search(self, query: str, stemming: bool, stop_word_filtering: bool) -> list:
        """
        Fast query search for the Vector Space Model using the algorithm by Buckley & Lewit.
        :param query: Query string
        :param stemming: Controls, whether stemming is used
        :param stop_word_filtering: Controls, whether stop-words are ignored in the search
        :return: List of tuples, where the first element is the relevance score and the second the corresponding
        document
        """
        # Clear the inverted list
        self.model.inverted_list.clear()
        # Build the inverted list and compute TF-IDF weights
        if not self.model.inverted_list:
            self.model.build_inverted_list(self.collection, stop_word_filtering, stemming)
        
        # Parse the query
        query_logic  = self.model.query_in_logic_form(query)
        self.last_query_terms = query_logic
        
        # Perform the search using the Vector Space Model
        gamma = 5  # Set the gamma value as required
        results = self.model.search(query, gamma, stop_word_filtering, stemming)

        return results

    def signature_search(self, query: str, stemming: bool, stop_word_filtering: bool) -> list:
        """
        Fast Boolean query search using signatures for quicker processing.
        :param query: Query string
        :param stemming: Controls, whether stemming is used
        :param stop_word_filtering: Controls, whether stop-words are ignored in the search
        :return: List of tuples, where the first element is the relevance score and the second the corresponding
        document
        """
    
        # Initialize the signature model
        signature_model = models.SignatureBasedBooleanModel()

        # Create block signatures for the documents in the collection
        block_signatures = signature_model.create_block_signatures(self.collection, stop_word_filtering, stemming)
        
        # Parse the query and create its signature
        query_representation = signature_model.query_to_representation(query)
        self.last_query_terms = query_representation

        # Evaluate the query against the block signatures to find matching documents
        results = signature_model.evaluate_query(query_representation, block_signatures, self.collection)
        
        #Handling false drops by checking with linear boolean model
        # Save the current model
        original_model = self.model
        # Set the model to LinearBooleanModel for the basic query search
        self.model = models.LinearBooleanModel()
        results_from_linear_search = self.basic_query_search(query, stemming, stop_word_filtering)
        # Restore the original model
        self.model = original_model
        # Extract documents from linear search results
        linear_search_docs = {doc[1] for doc in results_from_linear_search}
        # Filter results to include only documents present in linear search results
        filtered_results = [doc for doc in results if doc[1] in linear_search_docs]
        
        

        return filtered_results
    

    
        
    
    def calculate_precision(self, result_list: list[tuple]) -> float:
        """
        Calculate the precision of the search results.
        Precision is defined as the number of relevant documents retrieved divided by the total number of documents retrieved.
        :param result_list: The list of search results
        :return: Precision value
        """
        
        # Find relevant documents for the query terms
        relevant_documents = set()
        
        relevant_documents = self.model.evaluate_ground_truth(self.last_query_terms, self.ground_truth)
            
        if not relevant_documents:
            return -1.0

        retrieved_documents = {(doc.document_id)+1 for score, doc in result_list}
        if not retrieved_documents:
            return -1.0

        true_positives = len(relevant_documents & retrieved_documents)
        
        if not true_positives:
            return -1.0

        precision = true_positives / len(retrieved_documents)
        return precision

    def calculate_recall(self, result_list: list[tuple]) -> float:
        """
        Calculate the recall of the search results.
        Recall is defined as the number of relevant documents retrieved divided by the total number of relevant documents.
        :param result_list: The list of search results
        :return: Recall value
        """
        
        # Find relevant documents for the query terms
        relevant_documents = None
        '''for term in self.last_query_terms:
            if term in self.ground_truth:
                term_relevant_docs = set(self.ground_truth[term])
                if relevant_documents is None:
                    relevant_documents = term_relevant_docs
                else:
                    relevant_documents &= term_relevant_docs'''
            
        relevant_documents = self.model.evaluate_ground_truth(self.last_query_terms, self.ground_truth)

        
        if not relevant_documents:
            return -1.0

        retrieved_documents = {(doc.document_id)+1 for score, doc in result_list}

        if not relevant_documents:
            return -1.0

        true_positives = len(relevant_documents & retrieved_documents)
        
        if not true_positives:
            return -1.0

        recall = true_positives / len(relevant_documents)
        return recall




if __name__ == '__main__':
    irs = InformationRetrievalSystem()
    irs.main_menu()
    exit(0)
