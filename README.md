# ShopSense — Intelligent E-Commerce & Recommendation Platform

An end-to-end e-commerce platform featuring personalized product
recommendations, user interaction tracking, REST APIs and an interactive
machine learning recommendation laboratory.

[Live Website](https://shop-sense-omega.vercel.app/) |
[ML Recommendation Lab](https://shop-sense-omega.vercel.app/recommendation-lab) |
[API Documentation](https://shopsense-l8uu.onrender.com/docs)

## Project Highlights

- Processed 541,909 historical retail transaction records.
- Built and evaluated four recommendation algorithms.
- Improved Precision@10 by 127.36% over the popularity baseline.
- Achieved 44.79% Hit Rate@10 across 1,440 eligible evaluation customers.
- Recorded 6.64 ms average local model inference latency.
- Implemented authenticated REST APIs with FastAPI and PostgreSQL.
- Containerized the application using Docker Compose.

## Features

### E-Commerce

- Product search and category filtering
- Price, rating and discount filters
- Product sorting and pagination
- Shopping cart and wishlist
- Recently viewed products
- Personalized product recommendations
- Similar product recommendations
- User authentication and session management

### Recommendation Lab

- Interactive customer profile selection
- Historical purchase visualization
- Four recommendation algorithms
- Dynamic hybrid model weights
- Model comparison and evaluation metrics
- Configurable Top-K recommendations
- Cold-start handling

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, JavaScript, Tailwind CSS, Vite |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy, Alembic |
| Machine Learning | Scikit-learn, NumPy, Pandas, SciPy |
| Authentication | JWT, Argon2, Refresh Tokens |
| Testing | Pytest, ESLint |
| Containerization | Docker, Docker Compose, Nginx |
| Deployment | Vercel, Render, Neon |

## System Architecture

```mermaid
flowchart TD
    A[React Frontend] --> B[FastAPI Backend]
    B --> C[Authentication Service]
    B --> D[Product Service]
    B --> E[Recommendation Service]
    B --> F[Recommendation Lab]

    C --> G[(PostgreSQL)]
    D --> G
    E --> G

    E --> H[TF-IDF and Cosine Similarity]

    F --> I[ML Inference Engine]
    I --> J[Exported Model Artifacts]

    K[UCI Online Retail Dataset] --> L[Preprocessing and Training]
    L --> M[Offline Evaluation]
    L --> J
```

## Recommendation Architecture

ShopSense implements two independent recommendation environments.

### 1. Storefront Recommendation Engine

The storefront operates on the application's own product catalogue
and customer interactions stored in PostgreSQL.

Product features include name, brand, category and description.

User preferences are constructed using weighted interaction signals.

| Interaction | Weight |
|---|---:|
| Product View | 1 |
| Wishlist | 3 |
| Add to Cart | 5 |

The engine generates a weighted user preference vector and ranks
candidate products using cosine similarity against TF-IDF product
representations.

Customers without sufficient interaction history receive fallback
recommendations.

### 2. Machine Learning Recommendation Lab

The Recommendation Lab uses historical transactions from the
UCI Online Retail dataset to demonstrate and compare recommendation
algorithms at a larger scale.

The trained model artifacts are exported into compressed NumPy
and JSON files for backend inference.

This allows users to explore recommendations without retraining
the models for each request.

## Dataset

Source: [UCI Online Retail Dataset](https://doi.org/10.24432/C5BW33)

| Metric | Value |
|---|---:|
| Original records | 541,909 |
| Cleaned records | 391,150 |
| Training records | 311,248 |
| Testing records | 79,902 |
| Training customers | 3,970 |
| Training products | 3,607 |
| Unique interactions | 220,880 |
| Interaction matrix sparsity | 98.46% |

### Data Preprocessing

- Removed duplicate transactions.
- Removed invalid quantities and prices.
- Excluded missing customer identifiers.
- Removed cancelled transactions.
- Normalized product descriptions.
- Performed chronological train-test splitting.

## Machine Learning Models

### Popularity-Based Filtering

Ranks products according to the number of distinct customers
who purchased them.

Provides a baseline and supports new customers with no purchase history.

### Content-Based Filtering

Uses TF-IDF vectorization and cosine similarity to identify
products with similar textual characteristics.

- Vocabulary size of 8,298
- TF-IDF matrix dimensions of 3,607 × 8,298
- Matrix sparsity of 99.91%

### Collaborative Filtering

Uses Truncated Singular Value Decomposition to learn latent
customer and product representations from historical interactions.

- Sparse user-item interaction matrix
- 64 latent dimensions
- 42.08% explained variance
- Personalized ranking using latent factor scores

### Hybrid Recommendation System

Combines normalized collaborative, content-based and popularity
scores using dynamic weights based on customer history.

| Purchase History | Collaborative | Content | Popularity |
|---|---:|---:|---:|
| New customer | 0% | 0% | 100% |
| 1–4 products | 20% | 50% | 30% |
| 5–19 products | 45% | 40% | 15% |
| 20+ products | 60% | 30% | 10% |

The weighting strategy increases reliance on collaborative
filtering as more customer history becomes available.

## Model Evaluation

Models were evaluated using a chronological holdout dataset
across 1,440 eligible returning customers and 32,800 eligible
future customer-product pairs.

Previously purchased products and products unavailable in the
training catalogue were excluded from the discovery evaluation.

| Model | Precision@10 | Recall@10 | HitRate@10 | NDCG@10 | Coverage@10 |
|---|---:|---:|---:|---:|---:|
| Popularity | 0.0345 | 0.0192 | 0.2542 | 0.0378 | 1.97% |
| Content-Based | 0.0642 | 0.0545 | 0.3715 | 0.0806 | **45.91%** |
| Collaborative | 0.0749 | 0.0578 | 0.4361 | 0.0941 | 20.93% |
| **Hybrid** | **0.0785** | **0.0616** | **0.4479** | **0.0974** | 30.11% |

### Hybrid Improvement Over Popularity Baseline

| Metric | Relative Improvement |
|---|---:|
| Precision@10 | +127.36% |
| Recall@10 | +221.85% |
| HitRate@10 | +76.23% |
| NDCG@10 | +157.45% |

The hybrid model achieved the highest ranking quality across
four evaluation metrics. Content-based filtering achieved the
highest catalogue coverage.

These results represent offline evaluation on historical UCI
transactions. Production conversion rates have not been measured.

## Inference Performance

Local Python inference benchmark across 200 requests.

| Metric | Latency |
|---|---:|
| Mean | 6.64 ms |
| Median | 5.40 ms |
| P95 | 12.46 ms |
| P99 | 14.43 ms |

Measurements exclude network latency, HTTP processing and database
access.

## Backend Engineering

- RESTful API architecture
- Repository and service layers
- Request and response validation
- JWT authentication
- Refresh token rotation
- Password hashing
- Database migrations
- Indexed interaction tracking
- Foreign key and uniqueness constraints
- Automated API testing

## API Endpoints

| Method | Endpoint | Function |
|---|---|---|
| GET | `/api/v1/products` | Retrieve products |
| GET | `/api/v1/products/{id}` | Product details |
| POST | `/api/v1/products` | Create product |
| PUT | `/api/v1/products/{id}` | Replace product |
| PATCH | `/api/v1/products/{id}` | Update product |
| DELETE | `/api/v1/products/{id}` | Delete product |
| POST | `/api/v1/interactions` | Track interactions |
| GET | `/api/v1/recommendations/personalized` | Personalized recommendations |
| GET | `/api/v1/recommendations/similar/{product_id}` | Similar products |
| GET | `/api/v1/lab/statistics` | Dataset statistics |
| GET | `/api/v1/lab/profiles` | Demo customer profiles |
| GET | `/api/v1/lab/evaluation` | Model evaluation results |
| GET | `/health` | Health check |

## Repository Structure

```text
ShopSense/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── ml_artifacts/
│   ├── alembic/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   └── package.json
├── ml/
│   ├── src/
│   ├── reports/
│   └── requirements.txt
└── README.md
```

## Running Locally

### Prerequisites

- Git
- Docker Desktop
- Docker Compose

### Clone the repository

```bash
git clone https://github.com/AayushSaini16/ShopSense.git
cd ShopSense
```

### Configure environment variables

Copy `.env.docker.example` to `.env.docker` and configure
the database password and JWT secret.

Use a randomly generated JWT secret of at least 64 characters.
Keep credentials outside version control.

### Start the application

```bash
docker compose --env-file .env.docker up -d --build
```

### Seed the initial product catalogue

Run once for a new database.

```bash
docker compose --env-file .env.docker exec backend python -m app.seed.seed_products
```

### Local services

| Service | URL |
|---|---|
| Frontend | http://127.0.0.1:5173 |
| Backend | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |

### Stop the application

```bash
docker compose --env-file .env.docker down
```

## Reproducing the ML Pipeline

Download the original UCI Online Retail dataset and place it
at `ml/data/raw/Online Retail.xlsx`.

Create and activate a Python 3.12 virtual environment.

```bash
cd ml
python -m pip install -r requirements.txt

python src/preprocess.py
python src/eda.py
python src/popularity.py
python src/content_based.py
python src/collaborative.py
python src/hybrid.py
python src/evaluate.py
python src/inference.py
python src/export_lab.py
python src/verify_lab.py
```

## Deployment

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| PostgreSQL | Neon |
| ML Inference | FastAPI backend |

The backend uses a free hosting instance and may require additional
startup time after periods of inactivity.

## Limitations

- The storefront contains 12 seeded demonstration products.
- The Recommendation Lab uses a separate historical retail dataset.
- Offline evaluation focuses on returning customers.
- Hybrid weights are heuristic and could be optimized using validation data.
- Payment processing is outside the current project scope.

## Dataset Attribution

Chen, D. (2015). Online Retail. UCI Machine Learning Repository.

https://doi.org/10.24432/C5BW33

Licensed under Creative Commons Attribution 4.0 International.
The dataset was cleaned and transformed for recommendation modelling.

## Author

**Aayush Saini**

Netaji Subhas University of Technology

[GitHub](https://github.com/AayushSaini16)