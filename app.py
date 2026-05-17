from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import json
import os
import re
import math
from collections import Counter

app = Flask(__name__)
CORS(app)

# ─── Load FAQ Data ─────────────────────────────────────────
FAQ_FILE = os.path.join(os.path.dirname(__file__), 'faqs.json')

with open(FAQ_FILE, 'r', encoding='utf-8') as f:
    faqs = json.load(f)

# ─── Simple NLP Helpers ────────────────────────────────────

STOPWORDS = {
    'a', 'an', 'the', 'is', 'are', 'was', 'were', 'be', 'been',
    'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
    'would', 'could', 'should', 'may', 'might', 'shall', 'can',
    'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
    'i', 'me', 'my', 'we', 'our', 'you', 'your', 'it', 'its',
    'this', 'that', 'and', 'or', 'but', 'not', 'what', 'how',
    'when', 'where', 'who', 'which', 'there', 'about', 'any'
}

def preprocess(text):
    """Lowercase, remove punctuation, tokenize, remove stopwords."""
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOPWORDS and len(t) > 1]
    return tokens

def get_tf(tokens):
    """Compute Term Frequency for a list of tokens."""
    count = Counter(tokens)
    total = len(tokens) if tokens else 1
    return {word: freq / total for word, freq in count.items()}

def cosine_similarity(vec1, vec2):
    """Compute cosine similarity between two TF dicts."""
    if not vec1 or not vec2:
        return 0.0
    
    # Intersection of keys
    common = set(vec1.keys()) & set(vec2.keys())
    if not common:
        return 0.0

    dot_product = sum(vec1[w] * vec2[w] for w in common)
    mag1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
    mag2 = math.sqrt(sum(v ** 2 for v in vec2.values()))

    if mag1 == 0 or mag2 == 0:
        return 0.0

    return dot_product / (mag1 * mag2)

# ─── Preprocess all FAQ questions at startup ──────────────
faq_vectors = []
for faq in faqs:
    tokens = preprocess(faq['question'])
    faq_vectors.append(get_tf(tokens))

# ─── Find Best Match ───────────────────────────────────────
def find_best_match(user_query):
    """Find the FAQ with highest cosine similarity to user query."""
    query_tokens = preprocess(user_query)
    query_vec    = get_tf(query_tokens)

    best_score = 0.0
    best_index = -1

    for i, faq_vec in enumerate(faq_vectors):
        score = cosine_similarity(query_vec, faq_vec)
        if score > best_score:
            best_score = score
            best_index = i

    # Threshold: if similarity too low, return fallback
    if best_score < 0.1 or best_index == -1:
        return None, best_score

    return faqs[best_index], best_score

# ─── Routes ───────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    data = request.get_json()

    if not data or 'question' not in data:
        return jsonify({'error': 'No question provided'}), 400

    user_question = data['question'].strip()

    if not user_question:
        return jsonify({'error': 'Question is empty'}), 400

    matched_faq, score = find_best_match(user_question)

    if matched_faq is None:
        return jsonify({
            'answer': "I'm sorry, I couldn't find a relevant answer to your question. Please try rephrasing or contact the admissions office directly.",
            'matched_question': None,
            'confidence': round(score * 100, 1)
        })

    return jsonify({
        'answer': matched_faq['answer'],
        'matched_question': matched_faq['question'],
        'confidence': round(score * 100, 1)
    })

@app.route('/faqs', methods=['GET'])
def get_faqs():
    """Return list of all FAQ questions (for suggestions)."""
    questions = [faq['question'] for faq in faqs]
    return jsonify({'questions': questions})

# ─── Run ──────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))