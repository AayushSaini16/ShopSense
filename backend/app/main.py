from fastapi import FastAPI

from app.api.products import router as product_router


app = FastAPI(
    title="ShopSense API",
    description=(
        "Backend API for the ShopSense e-commerce "
        "and recommendation platform."
    ),
    version="1.0.0",
)


# Register product routes

app.include_router(
    product_router,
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