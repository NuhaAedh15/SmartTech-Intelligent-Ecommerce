# -*- coding: utf-8 -*-
import os
import pandas as pd
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from search_utils import tokenize, matches_query

# PART 1: APRIORI - ASSOCIATION RULE MINING
print("\n========== APRIORI ==========\n")

def get_valid_filepath(filename):
    if os.path.exists(filename):
        return filename
    elif os.path.exists(filename + ".csv"):
        return filename + ".csv"
    raise FileNotFoundError(f"Could not find {filename}")

part1 = pd.read_csv(get_valid_filepath("Apriori_Part1.csv"))
part2 = pd.read_csv(get_valid_filepath("Apriori_Part2.csv"))
data = pd.concat([part1, part2], ignore_index=True)
data = data.sort_values("order_id").reset_index(drop=True)
print("Total orders:", len(data))
print("Unique orders:", data["order_id"].nunique())
transactions = data["products"].fillna("").apply(
    lambda x: [product.strip() for product in x.split("|") if product.strip()]
).tolist()
encoder = TransactionEncoder()
encoded = encoder.fit(transactions).transform(transactions)
basket = pd.DataFrame(encoded, columns=encoder.columns_)
print("Number of transactions:", len(basket))
print("Number of products:", len(basket.columns))
frequent_itemsets = apriori(basket, min_support=0.015, use_colnames=True)
frequent_itemsets = frequent_itemsets.sort_values("support", ascending=False)
print("\nFrequent Itemsets:", len(frequent_itemsets))
print(frequent_itemsets.head(10))
rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=0.25)
if rules.empty:
    print("\nNo association rules found.")
else:
    rules = rules.sort_values(["lift", "confidence"], ascending=False).copy()
    results = rules[["antecedents", "consequents", "support", "confidence", "lift"]].copy()
    results["antecedents"] = results["antecedents"].apply(lambda x: ", ".join(sorted(x)))
    results["consequents"] = results["consequents"].apply(lambda x: ", ".join(sorted(x)))
    print("\nNumber of Rules:", len(results))
    print("\nTop 10 Association Rules:")
    print(results.head(10).round(3).to_string(index=False))
    results.to_csv("Apriori_Rules.csv", index=False)
    print("\nApriori results saved to Apriori_Rules.csv")

# PART 2: TF-IDF - CONTENT-BASED PRODUCT SEARCH
print("\n========== PRODUCT SEARCH ==========\n")
df = pd.read_csv("products.csv")
df = df.dropna(subset=["description"]).copy()
df["description"] = df["description"].astype(str)
search_text = df["product_name"].fillna("").astype(str) + " " + df["description"]
tfidf = TfidfVectorizer(analyzer=tokenize)
tfidf_matrix = tfidf.fit_transform(search_text)
query = input("\nEnter your product search query: ").strip()
if not query:
    print("Please enter a search query.")
else:
    query_vector = tfidf.transform([query])
    similarity_scores = cosine_similarity(query_vector, tfidf_matrix).flatten()
    search_results = df.copy()
    search_results["similarity_score"] = similarity_scores
    search_results = search_results[(search_results["similarity_score"] > 0) & search_text.map(lambda text: matches_query(text, query))]
    search_results = search_results.sort_values(by="similarity_score", ascending=False)
    if search_results.empty:
        print("\nNo matching products found.")
    else:
        print("\nTop 5 Search Results:\n")
        print(search_results[["product_id", "product_name", "similarity_score"]].head(5).to_string(index=False))
print("\n========== PROGRAM COMPLETED ==========\n")
