# 🎓 UniBot — College FAQ Chatbot

A Flask-based FAQ chatbot for college/university queries using NLP (TF-IDF + Cosine Similarity).

## 📁 Project Structure
```
faq-chatbot/
├── app.py               ← Flask backend (NLP logic)
├── faqs.json            ← FAQ database (questions + answers)
├── requirements.txt     ← Python dependencies
├── templates/
│   └── index.html       ← Chat UI frontend
└── README.md
```

## 🚀 How to Run

### Step 1 — Install Python (3.8+)
Download from https://www.python.org/downloads/

### Step 2 — Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### Step 3 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Run the App
```bash
python app.py
```

### Step 5 — Open in Browser
Visit: http://127.0.0.1:5000

## 🧠 How It Works
1. FAQs are loaded from `faqs.json`
2. User question is preprocessed (lowercase, remove stopwords)
3. TF-IDF vectors are computed for user query and all FAQs
4. Cosine similarity finds the closest matching FAQ
5. Best match answer is returned as chatbot response

## ✨ Features
- 18 college FAQs (admissions, fees, hostel, placement, etc.)
- WhatsApp-style chat UI
- Typing indicator animation
- Quick suggestion chips
- Fallback response for unknown questions
- Matched question shown below answer