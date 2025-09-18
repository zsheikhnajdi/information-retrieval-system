# Contains all retrieval models.

from abc import ABC, abstractmethod
from pyparsing import Word, alphas, oneOf, infixNotation, opAssoc, ParseResults,ParserElement, alphanums

from document import Document
import shlex
from collections import defaultdict
import porter
import re
import string
import functools
import hashlib
from concurrent.futures import ThreadPoolExecutor
import math
from collections import Counter, defaultdict
import heapq





# Define the parsing grammar
class BoolOperand:
    def __init__(self, t):
        self.term = t[0]
    def __repr__(self):
        return f"BoolOperand({self.term})"

class BoolBinOp:
    def __init__(self, tokens):
        self.operands = tokens[0][0::2]
        self.op = tokens[0][1]
    def __repr__(self):
        return f"({self.op} {' '.join(map(str, self.operands))})"

class BoolNot:
    def __init__(self, tokens):
        #self.operand = tokens[0][1]
        self.operand = tokens[0][1] if isinstance(tokens[0][1], BoolOperand) else BoolOperand([tokens[0][1]])
    def __repr__(self):
        return f"(-{self.operand})"

#term = Word(alphas)
# Enable packrat parsing for efficiency
ParserElement.enablePackrat()

# Define the basic term, allowing for apostrophes in words
term = Word(alphas + alphanums + "'")

# Define grammar for boolean expressions
boolExpr = infixNotation(term,
    [
        ('-', 1, opAssoc.RIGHT, BoolNot),
        ('&', 2, opAssoc.LEFT, BoolBinOp),
        ('|', 2, opAssoc.LEFT, BoolBinOp),
    ])



def parse_query(query):
    return boolExpr.parseString(query)[0]

def evaluate_expression(expression, document_terms):
    if isinstance(expression, BoolOperand):
        return expression.term in document_terms
    elif isinstance(expression, BoolNot):
        return not evaluate_expression(expression.operand, document_terms)
    elif isinstance(expression, BoolBinOp):
        if expression.op == '&':
            return all(evaluate_expression(op, document_terms) for op in expression.operands)
        elif expression.op == '|':
            return any(evaluate_expression(op, document_terms) for op in expression.operands)
    else:
        # Handling for simple terms not parsed into BoolOperand
        #print(f"Checking Simple Term: {expression} in {document_terms}")
        return expression in document_terms
    return False

def evaluate_ground_truth(expression, ground_truth):
        """
        Evaluate the ground truth based on a boolean expression.
        """
        if isinstance(expression, BoolOperand):
            # If it's a single term, return the set of document IDs for that term
            term = expression.term
            return set(ground_truth.get(term, set()))
        elif isinstance(expression, BoolNot):
            # If it's a negation, return all document IDs except those for the negated term
            negated_term = expression.operand.term
            all_doc_ids = set(range(1, 83))
            return all_doc_ids - ground_truth.get(negated_term, set())
        elif isinstance(expression, BoolBinOp):
            # If it's a binary operation, recursively evaluate the operands
            if expression.op == '&':
                # For AND operation, return the intersection of document IDs for all operands
                return set.intersection(*(evaluate_ground_truth(op, ground_truth) for op in expression.operands))
            elif expression.op == '|':
                # For OR operation, return the union of document IDs for all operands
                return set.union(*(evaluate_ground_truth(op, ground_truth) for op in expression.operands))
        else:
            # Handling for simple terms not parsed into BoolOperand
            term = expression
            return set(ground_truth.get(term, set())) if term in ground_truth else set()


def remove_punctuation(term):
    # Remove punctuation using regex
    return re.sub(f'[{re.escape(string.punctuation)}]', '', term)


class RetrievalModel(ABC):
    
    def evaluate_ground_truth(self, expression, ground_truth):
        return evaluate_ground_truth(expression, ground_truth)
    
    
    @abstractmethod
    def document_to_representation(self, document: Document, stopword_filtering=False, stemming=False):
        """
        Converts a document into its model-specific representation.
        This is an abstract method and not meant to be edited. Implement it in the subclasses!
        :param document: Document object to be represented
        :param stopword_filtering: Controls, whether the document should first be freed of stopwords
        :param stemming: Controls, whether stemming is used on the document's terms
        :return: A representation of the document. Data type and content depend on the implemented model.
        """
        raise NotImplementedError()

    @abstractmethod
    def query_to_representation(self, query: str):
        """
        Determines the representation of a query according to the model's concept.
        :param query: Search query of the user
        :return: Query representation in whatever data type or format is required by the model.
        """
        raise NotImplementedError()

    @abstractmethod
    def match(self, document_representation, query_representation) -> float:
        """
        Matches the query and document presentation according to the model's concept.
        :param document_representation: Data that describes one document
        :param query_representation:  Data that describes a query
        :return: Numerical approximation of the similarity between the query and document representation. Higher is
        "more relevant", lower is "less relevant".
        """
        raise NotImplementedError()


'''class LinearBooleanModel(RetrievalModel):
    # TODO: Implement all abstract methods and __init__() in this class. (PR02)
    def __init__(self):
        raise NotImplementedError()  # TODO: Remove this line and implement the function.

    def __str__(self):
        return 'Boolean Model (Linear)'
'''

class LinearBooleanModel(RetrievalModel):
    def __init__(self):
        self.__str__
        pass  # No initialization required

    def document_to_representation(self, document: Document, stop_word_filtering, stemming):
        """
        Converts a document into its model-specific representation.
        For a linear boolean search, it might just return whether the search term is contained in the document.
        """
                # Split the document's raw text into terms
        if not stop_word_filtering and not stemming:
            terms=document.terms
            
        #if stop_word_filtering is enabled
        if stop_word_filtering and not stemming:
            terms=document.filtered_terms
            
        # If stemming is enabled, stem each term
        if not stop_word_filtering and stemming:
            terms=document.stemmed_terms
        
        #if both stemming and stop_word_filterig are enabled 
        if stop_word_filtering and stemming:
            # Stem each term in the document's term list
            stemmed_filtered_terms= [porter.stem_term(term) for term in document.filtered_terms]
            # Store the stemmed terms in the document's extra field
            document.stemmed_filtered_terms = stemmed_filtered_terms
            terms=document.stemmed_filtered_terms
        
        return set(terms)
        #return document.terms  # Return the terms of the document

    def query_to_representation(self, query: str):
        """
        Determines the representation of a query according to the model's concept.
        For a linear boolean search, the representation might just be the search term itself.
        """
        # Check if the query contains spaces
        query=query.lower()
        if ' ' in query:
            # Split the query into terms and join them with ' & ' (AND)
            conjunction_query = ' & '.join(query.split())
            return parse_query(conjunction_query)
        
        # If no spaces are found, parse the query normally
        return parse_query(query)
        
        #return query.lower()  # Return the search term

    def match(self, document_representation, query_representation) -> float:
        """
        Matches the query and document representation according to the model's concept.
        For a linear boolean search, return 1 if the search term is found in the document, 0 otherwise.
        """
        result = evaluate_expression(query_representation, document_representation)
        return 1.0 if result else 0.0


    def __str__(self):
        return 'Boolean Model (Linear)'


class InvertedListBooleanModel(RetrievalModel):
    def __init__(self):
        self.inverted_list = defaultdict(list)  # Initialize an empty dictionary to hold inverted lists

    def document_to_representation(self, document: Document, stop_word_filtering, stemming):
        """
        Converts a document into its model-specific representation.
        """
        # Split the document's raw text into terms
        if not stop_word_filtering and not stemming:
            terms=document.terms
            
        #if stop_word_filtering is enabled
        if stop_word_filtering and not stemming:
            terms=document.filtered_terms
            
        # If stemming is enabled, stem each term
        if not stop_word_filtering and stemming:
            terms=document.stemmed_terms
        
        #if both stemming and stop_word_filterig are enabled 
        if stop_word_filtering and stemming:
            # Stem each term in the document's term list
            stemmed_filtered_terms= [porter.stem_term(term) for term in document.filtered_terms]
            # Store the stemmed terms in the document's extra field
            document.stemmed_filtered_terms = stemmed_filtered_terms
            terms=document.stemmed_filtered_terms
        
        return set(terms)
    
    
    def build_inverted_list(self, documents, stop_word_filtering, stemming):
        """
        Builds an inverted list from the given documents.

        Args:
            documents (list): List of document texts.
        """
        for doc_id, doc in enumerate(documents):
            terms=self.document_to_representation(doc, stop_word_filtering, stemming)
            for term in terms:
                self.inverted_list[term].append(doc_id)
    
    def query_to_representation(self, query: str):
        """
        Determines the representation of a query according to the model's concept.
        """
        # Check if the query contains spaces
        query=query.lower()
        if ' ' in query:
            # Split the query into terms and join them with ' & ' (AND)
            conjunction_query = ' & '.join(query.split())
            return parse_query(conjunction_query)
        
        # If no spaces are found, parse the query normally
        return parse_query(query)
        
    
    
    def match(self, document_representation, query_representation) -> float:
        """
        Matches the query and document presentation according to the model's concept.
        """
        # For Boolean retrieval, we're not calculating a relevance score, so simply return 1 if there's a match
        result = evaluate_expression(query_representation, document_representation)
        return 1.0 if result else 0.
    
    def __str__(self):
        return 'Boolean Model (Inverted List)'
    
    def boolean_search(self, query_representation) -> set:
        """
        Perform a boolean search using the inverted list.
        """
        return list(evaluate_ground_truth(query_representation, self.inverted_list))
    
    """def boolean_search(self, query_representation, collection, stop_word_filtering, stemming) -> list:
        matched_doc_ids = [
            doc_id for doc_id in range(len(collection))
            if self.match(self.document_to_representation(collection[doc_id], stop_word_filtering, stemming), query_representation)
        ]
        return matched_doc_ids"""
    
class SignatureBasedBooleanModel(RetrievalModel):
    def __init__(self):
        """
        Initialize parameters for the signature-based boolean model.
        """
        self.signature_length = 64  # Length of the signature (number of bits)
        self.overlay_factor = 4     # Number of words per block
        self.signature_weight = 9   # Number of bits set to 1 in the word signature
        # List of prime numbers for hash functions
        self.hash_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]

    def __str__(self):
        return 'Boolean Model (Signatures)'
    
    
    def create_signature(self, block):
            """
            Create a signature for a block of words.
            :param block: List of words in the block
            :return: Integer representing the block signature
            """
            signature = 0
            for word in block:
                word_signature = self.hash_word(word)
                signature |= word_signature  # Combine the word signature into the block signature
            return signature
        
    
    @functools.lru_cache(maxsize=None)
    def hash_word(self, word):
        bits_set = set()  # To keep track of which bits have been set

        # Use multiple hash functions to generate unique bit positions
        i = 0
        while len(bits_set) < self.signature_weight:
            bit_position = self.deterministic_hash(word, i) % self.signature_length
            bits_set.add(bit_position)
            i += 1
            if i > 1000:  # Fail-safe to prevent infinite loop
                raise ValueError(f"Cannot generate enough unique hash values for word: {word}")

        # Create the word signature from the unique bit positions
        word_signature = 0
        for bit in bits_set:
            word_signature |= (1 << bit)

        return word_signature  # Return the final word signature

    def deterministic_hash(self, word, seed):
        """
        Deterministic hash function to compute a value for a word using a given seed.
        :param word: The word to hash
        :param seed: The seed to use in the hash function
        :return: Integer hash value
        """
        hash_object = hashlib.md5((word + str(seed)).encode())
        hash_val = int(hash_object.hexdigest(), 16)
        return hash_val

    """@functools.lru_cache(maxsize=None)
    def hash_word(self, word):
        word_signature = 0  # Initialize the word signature to 0
        bits_set = set()  # To keep track of which bits have been set

        i = 0
        attempts = 0  # Count attempts to avoid infinite loop
        max_attempts = 100  # Arbitrary number to prevent infinite loop

        while len(bits_set) < self.signature_weight:
            prime = self.hash_primes[i % len(self.hash_primes)]  # Select a prime number
            hash_val = self.hash_function(word, prime, self.signature_length)  # Compute hash value

            if hash_val not in bits_set:
                bits_set.add(hash_val)  # Add the hash value to the set of bits

            i += 1  # Increment the index to use the next prime number
            attempts += 1

            if attempts >= max_attempts:
                raise ValueError(f"Cannot generate enough unique hash values for word: {word}")

        for bit in bits_set:
            word_signature |= (1 << bit)  # Set the bit at the hash value position

        return word_signature  # Return the final word signature
    """

    """def hash_function(self, word, prime, F):
        hash_val = 0
        for char in word:
            hash_val = (hash_val + ord(char)) * prime
        hash_val = hash_val % F
        return hash_val"""
    
    def create_block_signatures(self, documents, stop_word_filtering, stemming):
        """
        Create block signatures for all documents in the collection.
        :param documents: List of Document objects
        :param stop_word_filtering: Whether to apply stop word filtering
        :param stemming: Whether to apply stemming
        :return: List of tuples, where each tuple contains a document identifier and its block signatures
        """
        block_signatures = []
        for doc_id, doc in enumerate(documents):
            terms = self.document_to_representation(doc, stop_word_filtering, stemming)
            # Divide the document into blocks
            blocks = [list(terms)[i:i+self.overlay_factor] for i in range(0, len(terms), self.overlay_factor)]
            #blocks = [terms[i:i+self.overlay_factor] for i in range(0, len(terms), self.overlay_factor)]

            # Create a signature for each block
            doc_signatures = [self.create_signature(block) for block in blocks]
            #print(f"Document ID: {doc_id}, Doc Signatures: {doc_signatures}")  # Debug statement to check signatures

            block_signatures.append((doc_id, blocks, doc_signatures))
        return block_signatures
    
    def document_to_representation(self, document: Document, stop_word_filtering, stemming):
        """
        Convert a document to its representation (list of word signatures).
        :param document: Document object to be represented
        :param stop_word_filtering: Whether to apply stop word filtering
        :param stemming: Whether to apply stemming
        :return: Set of terms in the document
        """
        if not stop_word_filtering and not stemming:
            terms = []
            for term in document.terms:
                terms.append(term)
            #terms = document.terms
        elif stop_word_filtering and not stemming:
            terms = []
            for term in document.filtered_terms:
                terms.append(term)
            #terms = document.filtered_terms
        elif not stop_word_filtering and stemming:
            terms = []
            for term in document.stemmed_terms:
                terms.append(term)
            #terms = document.stemmed_terms
        elif stop_word_filtering and stemming:
            stemmed_filtered_terms = [porter.stem_term(term) for term in document.filtered_terms]
            document.stemmed_filtered_terms = stemmed_filtered_terms
            terms = document.stemmed_filtered_terms
        return terms
    
    def query_to_representation(self, query: str):
        """
        Parse the query into its representation using a parsing library.
        Also, create the corresponding query signature.
        :param query: Query string
        :return: Tuple containing the parsed query representation and its signature
        """
        query_representation = parse_query(query)
        
        # Check for NOT operations and raise an exception if found
        if self.contains_not(query_representation):
            raise ValueError("This model just works for queries with & and |, please enter a valid query.")
        
        if ' ' in query:
            # Split the query into terms and join them with ' & ' (AND)
            conjunction_query = ' & '.join(query.split())
            return parse_query(conjunction_query)
        
        return query_representation

    def contains_not(self, query_representation):
        """
        Recursively check if the query representation contains a NOT operation.
        :param query_representation: Representation of the query
        :return: True if a NOT operation is found, False otherwise
        """
        if isinstance(query_representation, BoolNot):
            return True
        elif isinstance(query_representation, BoolBinOp):
            return any(self.contains_not(operand) for operand in query_representation.operands)
        return False
    
    
    def match(self, block_signature, query_signature) -> bool:
        """
        Check if the block signature matches the query signature.
        :param block_signature: Integer representing the block signature
        :param query_signature: Integer representing the query signature
        :return: True if the block signature matches the query signature, False otherwise
        """
        return (block_signature & query_signature) == query_signature

    
    def search(self, block_signatures, query_signatures, documents):
        """
        Perform a search for the given list of query signatures.
        :param block_signatures: List of tuples, where each tuple contains a document identifier and its block signatures
        :param query_signatures: List of query signatures to search for
        :param documents: List of Document objects
        :return: List of tuples (score, document) for matching documents
        """
        results = []
        for doc_id, blocks, doc_signatures in block_signatures:
            for block_signature in doc_signatures:
                if any(self.match(block_signature, query_signature) for query_signature in query_signatures):
                    results.append((1, documents[doc_id]))
                    break
        return results
    
    
    
    def evaluate_query(self, query_representation, block_signatures, documents) -> list:
        """
        Evaluate the query representation to perform the appropriate search.
        :param query_representation: Representation of the query
        :param block_signatures: List of tuples, where each tuple contains a document identifier and its block signatures
        :param documents: List of Document objects
        :return: List of tuples (score, document) for matching documents
        """
        query_signatures = self.collect_query_signatures(query_representation)
        return self.search(block_signatures, query_signatures, documents)
    
    def collect_query_signatures(self, query_representation):
        """
        Collect a list of query signatures for the given query representation.
        :param query_representation: Representation of the query
        :return: List of query signatures
        """
        if isinstance(query_representation, BoolOperand):
            return [self.hash_word(query_representation.term)]
        elif isinstance(query_representation, BoolBinOp):
            if query_representation.op == '&':
                # Perform AND operation: bitwise OR between each operand
                # Initialize the combined signatures with the first operand's signatures
                combined_signatures = self.collect_query_signatures(query_representation.operands[0])
                # Iterate over the rest of the operands
                for operand in query_representation.operands[1:]:
                    operand_signatures = self.collect_query_signatures(operand)
                    # Perform bitwise OR between each of the combined signatures and the current operand signatures
                    new_combined_signatures = []
                    for combined_signature in combined_signatures:
                        for sig in operand_signatures:
                            new_combined_signatures.append(combined_signature | sig)
                    combined_signatures = new_combined_signatures
                return combined_signatures
                """combined_signature = 0
                for operand in query_representation.operands:
                    operand_signatures = self.collect_query_signatures(operand)
                    for sig in operand_signatures:
                        combined_signature |= sig
                return [combined_signature]"""
            elif query_representation.op == '|':
                # Perform OR operation: add all signatures of the operands
                all_signatures = []
                for operand in query_representation.operands:
                    operand_signatures = self.collect_query_signatures(operand)
                    all_signatures.extend(operand_signatures)
                return all_signatures
        return [self.hash_word(query_representation)]





class VectorSpaceModel(RetrievalModel):
    def __init__(self):
        self.document_count = 0
        self.term_document_frequency = defaultdict(int)
        self.inverted_list = defaultdict(list)  # Initialize an empty dictionary to hold inverted lists
        self.documents = []


    def __str__(self):
        return 'Vector Space Model'

    def document_to_representation(self, document: Document, stop_word_filtering, stemming):
        #returns frequency of each term in a document
        if not stop_word_filtering and not stemming:
            terms = []
            for term in document.terms:
                terms.append(term)
        elif stop_word_filtering and not stemming:
            terms = []
            for term in document.filtered_terms:
                terms.append(term)
        elif not stop_word_filtering and stemming:
            terms = []
            for term in document.stemmed_terms:
                terms.append(term)
        elif stop_word_filtering and stemming:
            stemmed_filtered_terms = [porter.stem_term(term) for term in document.filtered_terms]
            document.stemmed_filtered_terms = stemmed_filtered_terms
            terms = document.stemmed_filtered_terms
        term_frequencies=Counter(terms)
        
        return term_frequencies
    
    
    def build_inverted_list(self, documents, stop_word_filtering, stemming):
        """
        Builds an inverted list from the given documents and calculates document frequencies for all terms.
        """
        self.documents = documents
        self.document_count = len(documents)

        for doc_id, doc in enumerate(documents):
            terms = self.document_to_representation(doc, stop_word_filtering, stemming)
            #unique_terms = set(terms)
            for term in terms:
                self.inverted_list[term].append(doc_id)
        # Calculate document frequencies (DF) for all terms
        for term in self.inverted_list:
            self.term_document_frequency[term] = len(self.inverted_list[term])
    
    
    def compute_tf_idf_weights(self, stop_word_filtering, stemming):
        tf_idf_matrix = []

        for doc in self.documents:
            term_frequencies = self.document_to_representation(doc, stop_word_filtering, stemming)
            tf_idf_vector = {}
            for term, tf in term_frequencies.items():
                idf = math.log(self.document_count / (1 + self.term_document_frequency[term]))
                tf_idf_vector[term] = tf * idf
            tf_idf_matrix.append(self.normalize(tf_idf_vector))
        
        return tf_idf_matrix
    
    
    def normalize(self, tf_idf_vector):
        norm = math.sqrt(sum(weight**2 for weight in tf_idf_vector.values()))
        if norm == 0:
            return tf_idf_vector
        return {term: weight / norm for term, weight in tf_idf_vector.items()}
    
    def query_to_representation(self, query: str):
        # Remove special characters (&, |, -)
        query = re.sub(r'[&|\-]', ' ', query)
        terms = query.split()
        term_frequencies = Counter(terms)
        max_tf = max(term_frequencies.values())
        query_vector = {}

        for term, tf in term_frequencies.items():
            if term in self.term_document_frequency:
                idf = math.log(self.document_count / (1 + self.term_document_frequency[term]))
                weight = (0.5 + 0.5 * tf / max_tf) * idf
                query_vector[term] = weight
            else:
                query_vector[term] = 0
        
        return query_vector
    
    
    def query_in_logic_form(self, query: str):
        """
        Determines the representation of a query according to the model's concept.
        """
        # Check if the query contains spaces
        query=query.lower()
        if ' ' in query:
            # Split the query into terms and join them with ' & ' (AND)
            conjunction_query = ' & '.join(query.split())
            return parse_query(conjunction_query)
        
        # If no spaces are found, parse the query normally
        return parse_query(query)
    
    def search(self, query, gamma, stop_word_filtering, stemming):
        self.tf_idf_matrix = self.compute_tf_idf_weights(stop_word_filtering, stemming)
        query_rep = self.query_to_representation(query)

        # Sort query terms by their weights in descending order
        sorted_terms = sorted(query_rep.items(), key=lambda x: x[1], reverse=True)

        doc_scores = defaultdict(float)
        top_docs = []

        def max_remaining_weight(sorted_terms, processed_terms_count):
            return sum(weight for term, weight in sorted_terms[processed_terms_count:])

        processed_terms_count = 0
        
        for term, weight in sorted_terms:
            if term in self.inverted_list:
                for doc_id in self.inverted_list[term]:
                    if term in self.tf_idf_matrix[doc_id]:
                        doc_weight = self.tf_idf_matrix[doc_id][term]
                        doc_scores[doc_id] += weight * doc_weight

                processed_terms_count += 1

                # Calculate MaxRemainingWeight
                remaining_weight = max_remaining_weight(sorted_terms, processed_terms_count)

                # Collect all documents with their scores
                all_docs = [(score, doc_id) for doc_id, score in doc_scores.items()]

                # Sort documents by their scores in descending order
                all_docs = sorted(all_docs, key=lambda x: x[0], reverse=True)

                # Select the top γ + 1 documents
                top_docs = all_docs[:gamma + 1]

                # Terminate early if condition is met
                if len(top_docs) > gamma and top_docs[gamma][0] + remaining_weight <= top_docs[gamma-1][0]:
                    break

        return [(score, self.documents[doc_id]) for score, doc_id in top_docs[:gamma]]    
    
    
    
    #I do not use this function anymore
    def search2(self, query, stop_word_filtering, stemming):
        query_rep = self.query_to_representation(query)
        tf_idf_matrix = self.compute_tf_idf_weights()

        results = []
        for doc_id, doc_rep in enumerate(tf_idf_matrix):
            score = self.match(doc_rep, query_rep)
            results.append((score, self.documents[doc_id]))
        
        results.sort(key=lambda x: x[0], reverse=True)
        return results
    #I do not use this function anymore
    def match(self, document_representation, query_representation) -> float:
        query_vector = query_representation
        document_vector = document_representation
        
        intersection = set(query_vector.keys()) & set(document_vector.keys())
        numerator = sum([query_vector[x] * document_vector[x] for x in intersection])
        
        sum1 = sum([query_vector[x]**2 for x in query_vector.keys()])
        sum2 = sum([document_vector[x]**2 for x in document_vector.keys()])
        denominator = math.sqrt(sum1) * math.sqrt(sum2)
        
        
        if not denominator:
            return 0.0
        else:
            return float(numerator) / denominator




class FuzzySetModel(RetrievalModel):
    # TODO: Implement all abstract methods. (PR04)
    def __init__(self):
        raise NotImplementedError()  # TODO: Remove this line and implement the function.

    def __str__(self):
        return 'Fuzzy Set Model'
