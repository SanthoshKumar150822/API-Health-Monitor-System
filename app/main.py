# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from app.config import settings
# from app.database.base import Base
# from app.database.session import engine
# from app.api.endpoints import monitors, health

# app = FastAPI(
#     title=settings.APP_NAME,
#     version=settings.APP_VERSION,
#     description="API Health Monitoring System",
#     docs_url="/docs",
#     redoc_url="/redoc"
# )

# # Create tables AFTER app starts
# @app.on_event("startup")
# def startup():
#     Base.metadata.create_all(bind=engine)

# # CORS
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Routers
# app.include_router(monitors.router)
# app.include_router(health.router)


# @app.get("/")
# async def root():
#     return {
#         "message": "API Health Monitor",
#         "version": settings.APP_VERSION,
#         "docs": "/docs"
#     }


# @app.get("/healthz")
# async def healthz():
#     return {"status": "healthy"}


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database.base import Base
from app.database.session import engine
from app.api.endpoints import monitors, health, system
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

# Create tables ONCE at startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API Health Monitoring System",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(monitors.router)
app.include_router(health.router)
app.include_router(system.router)


@app.on_event("startup")
async def startup_event():
    logger.info(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} started")
    logger.info(
        f"📊 DB: {settings.DB_USER}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
    )


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("👋 Shutting down")


@app.get("/")
async def root():
    return {
        "message": f"{settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/healthz",
    }


@app.get("/healthz")
async def healthz():
    return {"status": "healthy"}