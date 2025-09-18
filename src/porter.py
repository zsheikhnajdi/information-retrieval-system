# Contains all functions related to the porter stemming algorithm.

from document import Document
import re



def get_measure(term: str) -> int:
    """
    Returns the measure m of a given term [C](VC){m}[V].
    :param term: Given term/word
    :return: Measure value m
    """
    # Define a string of vowels
    vowels = "aeiou"
    
    # Convert the term to lowercase to handle case-insensitivity
    term = term.lower()
    
    # Initialize the measure value to 0
    measure = 0
    
    # Variable to track if the previous character was a vowel
    previous_char_is_vowel = False

    # Iterate through each character in the term
    for char in term:
        # Check if the current character is a vowel
        if char in vowels:
            # If the previous character was not a vowel, set the flag to True
            if not previous_char_is_vowel:
                previous_char_is_vowel = True
        else:
            # If the current character is 'y' and the previous character was not a vowel, set the flag to True
            if char == 'y':
                if not previous_char_is_vowel:
                    previous_char_is_vowel = True
            else:
                # If the current character is a consonant and the previous character was a vowel,
                # it indicates a 'VC' transition, so increment the measure and set the flag to False
                if previous_char_is_vowel:
                    measure += 1
                previous_char_is_vowel = False
    
    # Return the calculated measure
    return measure

# Sample usage and testing
'''print(get_measure("OATEN"))  # Output: 2
print(get_measure("troubles")) 
print(get_measure("ORRERY"))     
print(get_measure("trees"))    
print(get_measure("ivy"))      
print(get_measure("rryz"))    '''



def condition_v(stem: str) -> bool:
    """
    Returns whether condition *v* is true for a given stem (= the stem contains a vowel).
    :param stem: Word stem to check
    :return: True if the condition *v* holds
    """
    # Define a string of vowels
    vowels = "aeiou"
    
    # Convert the stem to lowercase to handle case-insensitivity
    stem = stem.lower()
    
    # Check if any character in the stem is a vowel
    for char in stem:
        if char in vowels:
            return True
    
    # If no vowel is found, return False
    return False



def condition_d(stem: str) -> bool:
    """
    Returns whether condition *d is true for a given stem (= the stem ends with a double consonant (e.g. -TT, -SS)).
    :param stem: Word stem to check
    :return: True if the condition *d holds
    """
    # Check if the stem has at least two characters
    if len(stem) >= 2:
        # Check if the last two characters are the same and consonants
        if stem[-1] == stem[-2] and stem[-1] not in "aeiouy":
            return True
    return False


def cond_o(stem: str) -> bool:
    """
    Returns whether condition *o is true for a given stem (= the stem ends cvc, where the second c is not W, X or Y
    (e.g. -WIL, -HOP)).
    :param stem: Word stem to check
    :return: True if the condition *o holds
    """
    # Convert the stem to lowercase to handle case-insensitivity
    stem = stem.lower()
    
    if len(stem) >= 3:
        if stem[-1] not in "aeiouwxy" and stem[-2] in "aeiou" and stem[-3] not in "aeiou":
            return True
    return False



def stem_term(term: str) -> str:
    """
    Stems a given term of the English language using the Porter stemming algorithm.
    :param term:
    :return:
    """
    # Convert the stem to lowercase to handle case-insensitivity
    term = term.lower()
    
    # Step 1a
    term = step_1a(term)
    
    # Step 1b
    term = step_1b(term)
    
    # Step 1c
    term = step_1c(term)
    
    # Step 2
    term = step_2(term)
    
    # Step 3
    term = step_3(term)
    
    # Step 4
    term = step_4(term)
    
    # Step 5a
    term = step_5a(term)
    
    # Step 5b
    term = step_5b(term)
    
    return term

def step_1a(term: str) -> str:
    """
    Apply step 1a of the Porter stemming algorithm.
    """
    if term.endswith("sses") :
        return term[:-2]
    elif term.endswith("ies"):
        return term[:-2]
    elif term.endswith("ss"):
        return term
    elif term.endswith("s") and not term.endswith("ss"):
        return term[:-1]
    return term

def step_1b(term: str) -> str:
    """
    Apply step 1b of the Porter stemming algorithm.
    """
    def apply_additional_transformations(stem):
        if stem.endswith(("at", "bl", "iz")):
            return stem + "e"
        elif condition_d(stem) and not stem[-1] in "lsz":
            return stem[:-1]
        elif get_measure(stem) == 1 and cond_o(stem):
            return stem + "e"
        return stem
    # Define suffixes and corresponding replacements
    replacements = [
        ("eed", "ee"),
        ("ed", ""),
        ("ing", "")
    ]
    for suffix, replacement in replacements:
        if term.endswith(suffix):
            stem = term[:-len(suffix)]
            if suffix == "eed" and get_measure(stem) > 0:
                return stem + replacement
            elif suffix == "ed" and condition_v(stem):
                stem = stem + replacement
                term = apply_additional_transformations(stem)
            elif suffix == "ing" and condition_v(stem):
                stem = stem + replacement
                term = apply_additional_transformations(stem)
            else:
                return term
    return term

#print(step_1b("bled")) 



def step_1c(term: str) -> str:
    """
    Apply step 1c of the Porter stemming algorithm.
    """
    if term.endswith("y") and condition_v(term[:-1]):
        return term[:-1] + "i"
    return term

#print(step_1c("happy")) 


def step_2(term: str) -> str:
    """
    Apply step 2 of the Porter stemming algorithm.
    """
    replacements = [
        ("ational", "ate"),
        ("tional", "tion"),
        ("enci", "ence"),
        ("anci", "ance"),
        ("izer", "ize"),
        ("abli", "able"),
        ("alli", "al"),
        ("entli", "ent"),
        ("eli", "e"),
        ("ousli", "ous"),
        ("ization", "ize"),
        ("ation", "ate"),
        ("ator", "ate"),
        ("alism", "al"),
        ("iveness", "ive"),
        ("fulness", "ful"),
        ("ousness", "ous"),
        ("aliti", "al"),
        ("iviti", "ive"),
        ("biliti", "ble"),
        ("xflurti","xti")
    ]

    for suffix, replacement in replacements:
        if term.endswith(suffix):
            stem = term[:-len(suffix)]
            if get_measure(stem) > 0:
                return stem + replacement

    return term

#print(step_2("conformabli")) 


def step_3(term: str) -> str:
    """
    Apply step 3 of the Porter stemming algorithm.
    """
    replacements = [
        ("icate", "ic"),
        ("ative", ""),
        ("alize", "al"),
        ("iciti", "ic"),
        ("ical", "ic"),
        ("ful", ""),
        ("ness", "")
    ]
    for suffix, replacement in replacements:
        if term.endswith(suffix):
            stem = term[:-len(suffix)]
            if get_measure(stem) > 0:
                return stem + replacement

    return term


def step_4(term: str) -> str:
    """
    Apply step 4 of the Porter stemming algorithm.
    """
    suffixes = [
        "al",
        "ance",
        "ence",
        "er",
        "ic",
        "able",
        "ible",
        "ant",
        "ement",
        "ment",
        "ent",
        "ou",
        "ism",
        "ate",
        "iti",
        "ous",
        "ive",
        "ize"
    ]
    for suffix in suffixes:
        if term.endswith(suffix):
            stem = term[:-len(suffix)]
            if get_measure(stem) > 1:
                return stem
    
    # Special case for ION
    if term.endswith("ion"):
        stem = term[:-3]
        if get_measure(stem) > 1 and (stem.endswith("s") or stem.endswith("t")):
            return stem
    return term


def step_5a(term: str) -> str:
    """
    Apply step 5a of the Porter stemming algorithm.
    """
    if term.endswith("e"):
        stem = term[:-1]
        m = get_measure(stem)
        if m > 1 or (m == 1 and not cond_o(stem)):
            return stem
    return term

def step_5b(term: str) -> str:
    """
    Apply step 5b of the Porter stemming algorithm.
    """
    if get_measure(term) > 1 and condition_d(term) and term.endswith("ll"):
        return term[:-1]
    return term

#print(step_5a("cease")) 
#print(step_5b("controll")) 




def stem_all_documents(collection: list[Document]):
    """
    For each document in the given collection, this method uses the stem_term() function on all terms in its term list.
    Warning: The result is NOT saved in the document's term list, but in the extra field stemmed_terms!
    :param collection: Document collection to process
    """
    # For each document in the collection
    for document in collection:
        # Stem each term in the document's term list
        stemmed_terms = [stem_term(term) for term in document.terms]
        # Store the stemmed terms in the document's extra field
        document.stemmed_terms = stemmed_terms


def stem_query_terms(query: str) -> str:
    """
    Stems all terms in the provided query string.
    :param query: User query, may contain Boolean operators and spaces.
    :return: Query with stemmed terms
    """
    # Split the query into individual terms
    query_terms = query.split()
    
    # Stem each term in the query and join them back into a single string
    stemmed_query = ' '.join([stem_term(term) for term in query_terms])
    
    return stemmed_query

