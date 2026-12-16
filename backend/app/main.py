from fastapi import FastAPI


app = FastAPI(
    title="ShopSense API",
    description="Backend API for the ShopSense e-commerce and recommendation platform.",
    version="1.0.0",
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