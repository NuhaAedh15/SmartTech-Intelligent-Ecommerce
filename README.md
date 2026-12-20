# SmartTech | Intelligent E-Commerce Database System

A team-based Advanced Database course project that explores intelligent product retrieval, association rule mining, and relational query optimization through an interactive e-commerce prototype.

**[Open the live SmartTech demo](https://nuhaaedh15.github.io/SmartTech-Intelligent-Ecommerce/)**

## Features

- TF-IDF and cosine similarity product search (Python and browser fallback)
- Apriori association rule mining using sample transactions (Python backend and precomputed single-product rules in the static demo)
- Range, Top-N, price-based KNN, join and aggregation queries
- B-tree indexing and execution-plan comparison with `EXPLAIN ANALYZE`
- Logical partitioning experiment using `UNION ALL`
- Database roles and secure views
- Product catalogue, filtering, details, best sellers and a demo shopping cart

## Run the portfolio demo

Open `index.html` in a browser. The catalogue uses 50 sample products and local SVG illustrations. Search and filters run locally. TF-IDF/cosine similarity ranks results after requiring all meaningful query terms to match product names or descriptions. A small audio synonym dictionary treats headphones, earbuds, earphones and headsets as related terms. For example, `wireless headphones` excludes products matching only `wireless`. The Python scripts share the same matching rules in `search_utils.py`. This is lexical retrieval with a small synonym dictionary, not general semantic search. Best sellers and price-nearest alternatives are calculated from sample data. The standalone demo does not submit real orders or connect to a live database. The static demo displays precomputed single-item association rules from the sample order baskets (minimum support 1.5%, confidence 25%), including confidence and lift. When no rule applies, suggestions are explicitly labeled as same-category fallback. The hosted website runs without Flask or a live database.

## Run the Python backend

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python server.py
```

Visit `http://127.0.0.1:5000`. The backend uses the included CSV data by default and provides `/api/search?q=...` and `/api/recommend/<product_id>`. For optional Supabase data retrieval, set `SUPABASE_URL` and `SUPABASE_ANON_KEY` as environment variables before starting the server; never commit live credentials. The public UI intentionally remains a sample-data demo.

Run `python Analytics_Mining_IR.py` for the standalone Apriori and information retrieval experiments. The two transaction CSVs were reconstructed from the included order-item data.

## Database experiments

`Schema_and_Data.sql` contains the relational schema and anonymized seed data. `Advanced_Queries_and_Data.sql` contains the course queries, optimization experiment, logical partitioning experiment and access-control demonstrations. Run sections separately in an isolated PostgreSQL/Supabase test database; the final access-denied query is intentional. The partitioning experiment is logical, not a benchmark of multiple database nodes.

## Technology stack

PostgreSQL · Supabase · SQL · Python · Flask · pandas · scikit-learn · mlxtend · HTML · CSS · JavaScript

## Project context

Developed collaboratively as an academic project. This repository is a portfolio version with local illustrative assets and anonymized seed data, rather than a production storefront. The academic report is excluded to protect student information. The static GitHub Pages homepage has been confirmed to load. Live Supabase permissions and backend deployment have not been verified.

The GitHub copy includes recreated local product illustrations and the sanitized SQL seed reassembled from the portfolio data. The Python code preserves the course algorithms, with JSON null handling for browser API responses. All example data is intended for a disposable demo database, not production use.
