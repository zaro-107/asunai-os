"""
AsunAI API Application Entry Point

This is the main FastAPI application for the AsunAI OS platform.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AsunAI API",
    description="Main API for AsunAI OS Platform",
    version="0.1.0"
)

# Add CORS middleware
# TODO: Configure allowed origins from environment
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Should be restricted in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "AsunAI API is running"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    # TODO: Load configuration from environment
    uvicorn.run(app, host="0.0.0.0", port=8000)
