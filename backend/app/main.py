from fastapi import FastAPI

from app.api.products import router as product_router

from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router

from app.api.recommendations import (
    router as recommendation_router,
)

from app.api.interactions import (
    router as interaction_router,
)

from app.api.lab import router as lab_router


app = FastAPI(
    title="ShopSense API",
    description=(
        "Backend API for the ShopSense e-commerce "
        "and recommendation platform."
    ),
    version="1.0.0",
)

# Allowed frontend origins

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://shop-sense-omega.vercel.app",
]


# Configure CORS middleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "Accept",
    ],
)

# Register product routes

app.include_router(
    product_router,
    prefix="/api/v1",
)

app.include_router(
    auth_router,
    prefix="/api/v1",
)

# Register recommendation routes

app.include_router(
    recommendation_router,
    prefix="/api/v1",
)

app.include_router(
    interaction_router,
    prefix="/api/v1",
)

# ML Recommendation Lab

app.include_router(
    lab_router,
    prefix="/api/v1",
)



@app.get("/", tags=["General"])
def root():

    return {
        "message": "Welcome to ShopSense API",
        "version": "1.0.0",
        "documentation": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():

    return {
        "status": "healthy",
        "service": "ShopSense Backend",
    }