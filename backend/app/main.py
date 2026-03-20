from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import auth, temples, reviews


def create_app() -> FastAPI:
    app = FastAPI(title="Tirtham API", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
    app.include_router(temples.router, prefix="/api/v1/temples", tags=["temples"])
    app.include_router(reviews.router, prefix="/api/v1/reviews", tags=["reviews"])

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app


app = create_app()
