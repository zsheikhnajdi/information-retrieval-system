# Information Retrieval System

A Python-based **Information Retrieval System** built as part of my AI/Master studies.  
It implements document extraction, stopword removal, stemming, and different retrieval models (Boolean, Inverted List, Signature-based, Vector Space with TF-IDF).

---

## 📂 Project Structure
```
src/
cleanup.py # stopword removal & frequency-based stopword generator
document.py # Document class (id, title, text, terms)
extraction.py # Extracts documents from raw text, save/load JSON
ir_system.py # Main CLI system (menu, search, evaluation)
models.py # Retrieval models: Boolean, Inverted List, Signature-based, Vector Space
porter.py # Porter stemming algorithm
data/
my_collection.json # saved document collection (auto-generated)
stopwords.json # stopword list (auto-generated)
raw_data/
aesopa10.txt # source text
englishST.txt # stopword list
ground_truth.txt # ground truth for evaluation
```



---

## ▶️ How to Run
1. Clone the repository  
2. Create and activate a virtual environment  
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies
```powershell
pip install -r requirements.txt
```

4. Run the system
```powershell
python src\ir_system.py
```


## 🔍 Features
Document extraction from raw text (aesopa10.txt)
Stopword filtering (englishST.txt)
Porter stemming
Search with different models:
Boolean (Linear, Inverted List, Signature-based)
Vector Space (TF-IDF, Buckley-Lewit γ=5)
Evaluation with precision and recall using ground_truth.txt

## ⚙️ Requirements
Python 3.10 or higher
Libraries: pyparsing

## 📌 Note
Raw datasets are excluded from the repository via .gitignore.
Only essential code and configs are included.