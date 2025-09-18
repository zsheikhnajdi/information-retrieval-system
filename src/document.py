# Contains a unified class definition for a document.

class Document(object):
    def __init__(self):
        self.document_id = None  # Unique document ID
        self.title = ''  # Title of document
        self.raw_text = ''  # Holds complete text of document.
        self.terms = []  # Holds all terms.
        self.filtered_terms = []  # Holds terms without stopwords.
        self.stemmed_terms = []  # Holds terms that were stemmed with Porter algorithm. (Only relevant in PR03!)
        self.stemmed_filtered_terms=[] # hold terms were stemmed from filtered terms
        # Note: See PR02 task description for instructions regarding these properties.


    """def __str__(self):
        shortened_content = self.raw_text[:10] + "..." if len(self.raw_text) > 10 else self.raw_text
        return 'D' + str(self.document_id).zfill(2) + ': ' + self.title + '("' + shortened_content + '")'
"""
    def __str__(self):
        # Strip leading/trailing newlines and replace internal newlines with spaces
        clean_title = self.title.strip().replace('\n', ' ')
        clean_raw_text = self.raw_text.strip().replace('\n', ' ')
        
        # Shorten the raw_text if necessary
        shortened_content = clean_raw_text[:10] + "..." if len(clean_raw_text) > 10 else clean_raw_text
        
        return f'D{str(self.document_id).zfill(2)}: {clean_title} ("{shortened_content}")'
