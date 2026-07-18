"""
AsunAI Gateway Application Entry Point

API Gateway for routing and load balancing.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AsunAI Gateway",
    description="API Gateway for AsunAI OS Platform",
    version="0.1.0"
)

# Add CORS middleware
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
    return {"message": "AsunAI Gateway is running"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


# TODO: Implement:
# - Request routing
# - Load balancing
# - Rate limiting
# - Authentication middleware
# - Service discovery integration
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
