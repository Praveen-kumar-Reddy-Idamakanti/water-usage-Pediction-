"""
Simple test app to verify FastAPI setup
"""

from fastapi import FastAPI

# Create FastAPI application
app = FastAPI(
    title="Water Usage Prediction API - Test",
    description="Test version of the water usage prediction API",
    version="1.0.0"
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Water Usage Prediction API - Test Version",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Backend is working!"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
