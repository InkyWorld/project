"""Main FastAPI application"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from datetime import datetime, timezone
import traceback

from app.database import init_db
from app.core.config import settings
from app.routers import auth, tasks, categories, tags

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    init_db()
    yield
    # Shutdown (if needed)

app = FastAPI(
    title="Task Manager API",
    description="API прототипу системи управління задачами з авторизацією",
    version="2.0.0",
    lifespan=lifespan
)

# CORS middleware - має бути ПЕРШИМ middleware
# Обробляємо CORS_ORIGINS правильно
cors_origins = settings.CORS_ORIGINS
if isinstance(cors_origins, str):
    cors_origins = [cors_origins] if cors_origins != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Обробник для HTTPException (від FastAPI) - забезпечує CORS заголовки
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTPException with CORS headers"""
    headers = dict(exc.headers) if exc.headers else {}
    headers.update({
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "*",
        "Access-Control-Allow-Headers": "*",
    })
    
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=headers
    )

# Глобальний обробник винятків для забезпечення CORS заголовків
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler that ensures CORS headers are always added"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": f"Internal server error: {str(exc)}"},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*",
        }
    )

# Обробник помилок валідації
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with CORS headers"""
    # exc.errors() returns the validation errors, which are JSON serializable
    # We don't need to include the body in the response
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors()},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*",
        }
    )

# Include routers
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(categories.router)
app.include_router(tags.router)
from app.routers import comments, kanban, users
app.include_router(comments.router)
app.include_router(kanban.router)
app.include_router(users.router)

@app.get("/")
async def root():
    """Кореневий ендпоінт"""
    return {
        "message": "Task Manager API",
        "version": "2.0.0",
        "features": [
            "Authentication (JWT) with roles",
            "Tasks with categories and tags",
            "Comments on tasks",
            "Task assignment to users",
            "Subtasks support",
            "Kanban board view",
            "Search and filtering",
            "Sorting",
            "Statistics",
            "Projects for team collaboration"
        ],
        "endpoints": {
            "auth": "/api/auth",
            "tasks": "/api/tasks",
            "categories": "/api/categories",
            "tags": "/api/tags",
            "comments": "/api/comments",
            "kanban": "/api/kanban",
            "users": "/api/users",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Перевірка стану сервісу"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
