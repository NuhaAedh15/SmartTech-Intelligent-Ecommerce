import os
from flask import Flask, request, jsonify, send_file, send_from_directory
import pandas as pd
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from search_utils import tokenize, matches_query
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules

app = Flask(__name__)
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "")
HEADERS = {"apikey": SUPABASE_ANON_KEY, "Authorization": f"Bearer {SUPABASE_ANON_KEY}"}

def load_table(table_name, fallback_csv=None):
    try:
        if not SUPABASE_URL or not SUPABASE_ANON_KEY:
            raise ValueError("Using local demo data")
        res = requests.get(f"{SUPABASE_URL}/rest/v1/{table_name}?select=*", headers=HEADERS, timeout=10)
        if res.status_code == 200 and res.json():
            return pd.DataFrame(res.json())
    except Exception:
        pass
    return pd.read_csv(fallback_csv) if (fallback_csv and os.path.exists(fallback_csv)) else pd.DataFrame()

df_products = load_table("product", "products.csv")
df_products = df_products.dropna(subset=["description"]).copy()
df_products["description"] = df_products["description"].astype(str)
search_text = df_products["product_name"].fillna("").astype(str) + " " + df_products["description"]
tfidf = TfidfVectorizer(analyzer=tokenize)
tfidf_matrix = tfidf.fit_transform(search_text)

def load_apriori_rules():
    if os.path.exists("Apriori_Rules.csv"):
        return pd.read_csv("Apriori_Rules.csv")
    transactions = []
    if os.path.exists("Apriori_Part1.csv") and os.path.exists("Apriori_Part2.csv"):
        p1 = pd.read_csv("Apriori_Part1.csv")
        p2 = pd.read_csv("Apriori_Part2.csv")
        data = pd.concat([p1, p2], ignore_index=True)
        transactions = data["products"].fillna("").apply(
            lambda x: [item.strip() for item in x.split(" | ") if item.strip()]
        ).tolist()
    else:
        df_items = load_table("order_item", "order_items.csv")
        if not df_items.empty and not df_products.empty:
            merged = df_items.merge(df_products[["product_id", "product_name"]], on="product_id")
            transactions = merged.groupby("order_id")["product_name"].apply(list).tolist()
    if not transactions:
        return pd.DataFrame()
    encoder = TransactionEncoder()
    encoded = encoder.fit(transactions).transform(transactions)
    basket = pd.DataFrame(encoded, columns=encoder.columns_)
    frequent_itemsets = apriori(basket, min_support=0.015, use_colnames=True)
    if frequent_itemsets.empty:
        return pd.DataFrame()
    rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=0.25)
    if rules.empty:
        return pd.DataFrame()
    rules = rules.sort_values(["lift", "confidence"], ascending=False).copy()
    rules["antecedents"] = rules["antecedents"].apply(lambda x: ", ".join(sorted(x)))
    rules["consequents"] = rules["consequents"].apply(lambda x: ", ".join(sorted(x)))
    return rules[["antecedents", "consequents", "support", "confidence", "lift"]]

rules_df = load_apriori_rules()

def records(df):
    return df.astype(object).where(pd.notna(df), None).to_dict(orient="records")

@app.route("/")
def home():
    return send_file("index.html")

@app.route("/api/search")
def search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify(records(df_products))
    query_vector = tfidf.transform([query])
    similarity_scores = cosine_similarity(query_vector, tfidf_matrix).flatten()
    results = df_products.copy()
    results["similarity_score"] = similarity_scores
    results = results[(results["similarity_score"] > 0) & search_text.map(lambda text: matches_query(text, query))].sort_values(
        by="similarity_score", ascending=False
    )
    return jsonify(records(results))

@app.route("/api/recommend/<int:product_id>")
def recommend(product_id):
    product_row = df_products[df_products["product_id"] == product_id]
    if product_row.empty or rules_df.empty:
        return jsonify([])
    target_name = product_row.iloc[0]["product_name"].strip()
    matched_names = set()
    for _, row in rules_df.iterrows():
        antecedents = [item.strip() for item in str(row["antecedents"]).split(",")]
        consequents = [item.strip() for item in str(row["consequents"]).split(",")]
        if antecedents == [target_name]:
            matched_names.update(consequents)
    recs = df_products[df_products["product_name"].isin(matched_names) & (df_products["product_id"] != product_id)]
    return jsonify(records(recs))

@app.route("/demo-data.js")
def demo_data():
    return send_file("demo-data.js", mimetype="application/javascript")

@app.route("/images/<path:filename>")
def serve_images(filename):
    return send_from_directory("images", filename)

if __name__ == "__main__":
    app.run(debug=False, port=int(os.getenv("PORT", "5000")))
