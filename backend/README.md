# FashionAI Backend (FastAPI + MongoDB)

## Structure

```
backend/
  app/
    core/       # Settings and config
    controllers/# Business logic
    db/         # Mongo connection
    models/     # Request model definitions
    routes/     # API routes
    schemas/    # API response/request schemas
    utils/      # Helpers
    main.py     # FastAPI app entry
  requirements.txt
  .env.example
```

## Setup

1. Create virtual environment and activate it.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy environment file:

```bash
cp .env.example .env
```

Default database name is `ecomfashion`.

`BACKEND_BASE_URL` is used to generate image URLs in seeded products.

4. Run the API:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- `GET /` - Basic server check
- `GET /api/health` - Health check with Mongo ping
- `GET /api/products?category=store` - List products
- `GET /api/products?section=weather-store&temperature=18&weather=cold&style=casual&limit=50` - Filter products by tags
- `GET /api/products/recommendation-candidates?temperature=22&weather=warm&limit=50` - Get prefiltered items for AI outfit recommendation
- `GET /api/products/{product_id}` - Get one product
- `POST /api/products` - Create product
- `POST /api/products/seed` - Seed products from `frontend/public/images/products`
- `GET /api/profile?user_id=default-user` - Get user profile for virtual try-on
- `PUT /api/profile` - Create/update user profile (name, gender, age, weight, location, and photos)
- `POST /api/recommendations/weather-outfit` - 4-component outfit recommendation (top, bottom, shoes, accessory)

Recommendation endpoint uses Groq model `llama-3.3-70b-versatile` when `GROQ_API_KEY` is set.
If key is missing or LLM output is invalid, backend returns a deterministic weather-filter fallback.

Images are served by backend at `GET /media/products/<filename>`.

## Product Tag Schema

Each product now includes structured recommendation fields:

- `section`: navigation bucket (`store`, `quick-store`, `weather-store`, `wardrobe`, `ai-style`)
- `category`: item type (`jacket`, `tshirt`, `pants`, `shoes`, etc.)
- `season`: list of seasons
- `weather`: list of weather tags
- `temperature_range`: `[min, max]`
- `style`: list of style tags
- `color`: normalized color tag
- `temp_min` and `temp_max`: indexed numeric fields used for fast range queries
