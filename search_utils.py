"""Shared TF-IDF search tokenization and query-term coverage."""
import re

STOP_WORDS = set(["the","and","with","for","from","this","that","are","was","have","has","in","on","of","to","a","an"])
ALIASES = {"headphones":"headphone","earbuds":"headphone","earbud":"headphone","earphones":"headphone","earphone":"headphone","headsets":"headphone","headset":"headphone"}

def tokenize(text):
    return [ALIASES.get(word, word) for word in re.findall(r"[a-z0-9]+", str(text).lower())
            if len(word) > 1 and word not in STOP_WORDS]

def matches_query(text, query):
    terms = set(tokenize(query))
    return bool(terms) and terms.issubset(set(tokenize(text)))
