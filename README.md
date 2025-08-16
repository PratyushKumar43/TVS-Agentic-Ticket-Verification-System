# Backend Implementation Requirements
## Agentic Ticket Generation System

**Document Version:** 1.0  
**Date:** August 11, 2025  
**Target Audience:** Backend Developers, Technical Lead  

---

## Table of Contents

1. [Environment Setup](#environment-setup)
2. [Project Structure](#project-structure)
3. [Core Dependencies](#core-dependencies)
4. [Database Implementation](#database-implementation)
5. [API Design and Implementation](#api-design-and-implementation)
6. [AI Integration (Google Gemini)](#ai-integration-google-gemini)
7. [WhatsApp Integration](#whatsapp-integration)
8. [LangGraph Workflow Implementation](#langgraph-workflow-implementation)
9. [Authentication and Security](#authentication-and-security)
10. [Testing Implementation](#testing-implementation)
11. [Deployment Setup](#deployment-setup)

---

## Environment Setup

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 6+
- Git
- Docker (optional but recommended)

### Step 1: Initial Project Setup

```bash
# Create project directory
mkdir tvs-backend
cd tvs-backend

# Initialize Git repository
git init

# Create Python virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Create initial project structure
mkdir app
mkdir app/api
mkdir app/core
mkdir app/models
mkdir app/services
mkdir app/utils
mkdir app/tests
mkdir scripts
mkdir alembic
```

### Step 2: Environment Configuration

Create `.env` file:
```env
# Database
DATABASE_URL=postgresql://username:password@localhost:5432/tvs_db
POSTGRES_USER=username
POSTGRES_PASSWORD=password
POSTGRES_DB=tvs_db

# Redis
REDIS_URL=redis://localhost:6379/0

# Google Gemini AI
GOOGLE_AI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-pro

# WhatsApp Business API
WHATSAPP_ACCESS_TOKEN=your_whatsapp_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id
WHATSAPP_WEBHOOK_VERIFY_TOKEN=your_webhook_verify_token

# Security
SECRET_KEY=your-super-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application Settings
APP_NAME=TVS Backend API
DEBUG=True
API_V1_STR=/api/v1
```

---

## Project Structure

```
tvs-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py              # Configuration settings
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py            # API dependencies
│   │   ├── main.py            # API router setup
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── auth.py        # Authentication endpoints
│   │       ├── tickets.py     # Ticket management endpoints
│   │       ├── webhooks.py    # WhatsApp webhook endpoints
│   │       ├── analytics.py   # Analytics and reporting
│   │       └── admin.py       # Admin configuration endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── database.py        # Database connection
│   │   ├── security.py        # Authentication utilities
│   │   └── redis.py           # Redis connection
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py            # SQLAlchemy base model
│   │   ├── user.py            # User model
│   │   ├── ticket.py          # Ticket model
│   │   ├── message.py         # WhatsApp message model
│   │   └── workflow.py        # Workflow execution model
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai_service.py      # Google Gemini integration
│   │   ├── whatsapp_service.py# WhatsApp API service
│   │   ├── ticket_service.py  # Ticket management logic
│   │   ├── workflow_service.py# LangGraph workflow orchestration
│   │   └── notification_service.py # Email/SMS notifications
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── helpers.py         # Utility functions
│   │   ├── validators.py      # Input validation
│   │   └── exceptions.py      # Custom exceptions
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py        # Test configuration
│       ├── test_api/          # API endpoint tests
│       ├── test_services/     # Service layer tests
│       └── test_models/       # Model tests
├── alembic/                   # Database migrations
├── scripts/                   # Utility scripts
├── requirements.txt           # Python dependencies
├── pyproject.toml            # Project configuration
├── Dockerfile                # Docker configuration
└── docker-compose.yml        # Local development setup
```

---

## Core Dependencies

### Step 3: Install Dependencies

Create `requirements.txt`:
```txt
# Web Framework
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0

# Database
sqlalchemy==2.0.25
alembic==1.13.1
psycopg2-binary==2.9.9

# Redis & Caching
redis==5.0.1
celery==5.3.4

# Authentication & Security
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6

# AI Integration
google-generativeai==0.3.2
langgraph==0.0.62
langchain==0.1.0
langchain-google-genai==0.0.8

# HTTP Requests
httpx==0.25.2
requests==2.31.0

# Utilities
python-dotenv==1.0.0
email-validator==2.1.0
pydantic-extra-types==2.4.0
python-dateutil==2.8.2

# Development & Testing
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
black==23.11.0
isort==5.13.2
flake8==6.1.0
```

Install dependencies:
```bash
pip install -r requirements.txt
```

---

## Database Implementation

### Step 4: Database Models

#### Base Model (`app/models/base.py`)
```python
from sqlalchemy import Column, DateTime, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import UUID
import uuid

Base = declarative_base()

class BaseModel(Base):
    __abstract__ = True
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

#### User Model (`app/models/user.py`)
```python
from sqlalchemy import Column, String, Boolean, Enum
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    AGENT = "agent"
    VIEWER = "viewer"

class User(BaseModel):
    __tablename__ = "users"
    
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(20), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    role = Column(Enum(UserRole), default=UserRole.AGENT)
    department = Column(String(100), nullable=True)
    
    # Relationships
    assigned_tickets = relationship("Ticket", back_populates="assignee")
```

#### Message Model (`app/models/message.py`)
```python
from sqlalchemy import Column, String, Text, JSON, Boolean, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from .base import BaseModel
import enum

class MessageStatus(str, enum.Enum):
    RECEIVED = "received"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"
    IGNORED = "ignored"

class Message(BaseModel):
    __tablename__ = "messages"
    
    whatsapp_id = Column(String(100), unique=True, index=True, nullable=False)
    sender_phone = Column(String(20), nullable=False, index=True)
    sender_name = Column(String(100), nullable=True)
    content = Column(Text, nullable=False)
    message_type = Column(String(20), default="text")  # text, image, document, voice
    attachments = Column(JSON, nullable=True)
    timestamp = Column(DateTime, nullable=False)
    status = Column(Enum(MessageStatus), default=MessageStatus.RECEIVED)
    confidence_score = Column(String(10), nullable=True)
    processing_notes = Column(Text, nullable=True)
    
    # Foreign Keys
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id"), nullable=True)
    
    # Relationships
    ticket = relationship("Ticket", back_populates="messages")
```

#### Ticket Model (`app/models/ticket.py`)
```python
from sqlalchemy import Column, String, Text, Enum, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from .base import BaseModel
import enum

class TicketCategory(str, enum.Enum):
    HARDWARE = "hardware"
    SOFTWARE = "software"
    NETWORK = "network"
    ACCESS = "access"
    SECURITY = "security"
    INFRASTRUCTURE = "infrastructure"
    OTHER = "other"

class TicketPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class TicketStatus(str, enum.Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    PENDING = "pending"
    RESOLVED = "resolved"
    CLOSED = "closed"
    CANCELLED = "cancelled"

class Ticket(BaseModel):
    __tablename__ = "tickets"
    
    ticket_id = Column(String(20), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(Enum(TicketCategory), nullable=False)
    priority = Column(Enum(TicketPriority), nullable=False)
    status = Column(Enum(TicketStatus), default=TicketStatus.NEW)
    
    # User Information
    reporter_name = Column(String(100), nullable=False)
    reporter_phone = Column(String(20), nullable=False)
    reporter_department = Column(String(100), nullable=True)
    
    # Assignment
    assignee_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    team = Column(String(50), nullable=True)
    
    # Metadata
    tags = Column(JSON, nullable=True)  # List of tags
    estimated_resolution_time = Column(String(50), nullable=True)
    sla_deadline = Column(DateTime, nullable=True)
    resolution_notes = Column(Text, nullable=True)
    
    # AI Processing Info
    ai_confidence_score = Column(String(10), nullable=True)
    ai_processing_notes = Column(Text, nullable=True)
    
    # Relationships
    assignee = relationship("User", back_populates="assigned_tickets")
    messages = relationship("Message", back_populates="ticket")
```

#### Workflow Model (`app/models/workflow.py`)
```python
from sqlalchemy import Column, String, Text, JSON, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from .base import BaseModel
import enum

class WorkflowStatus(str, enum.Enum):
    STARTED = "started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class WorkflowExecution(BaseModel):
    __tablename__ = "workflow_executions"
    
    execution_id = Column(String(100), unique=True, index=True, nullable=False)
    workflow_name = Column(String(100), nullable=False)
    status = Column(Enum(WorkflowStatus), default=WorkflowStatus.STARTED)
    
    # Input/Output
    input_data = Column(JSON, nullable=False)
    output_data = Column(JSON, nullable=True)
    error_details = Column(Text, nullable=True)
    
    # Execution Details
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    execution_time_ms = Column(String(20), nullable=True)
    
    # Relationships
    message_id = Column(UUID(as_uuid=True), ForeignKey("messages.id"), nullable=True)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id"), nullable=True)
```

### Step 5: Database Configuration

#### Database Connection (`app/core/database.py`)
```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """Database dependency for FastAPI"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database tables"""
    from app.models import user, message, ticket, workflow
    Base.metadata.create_all(bind=engine)
```

#### Redis Configuration (`app/core/redis.py`)
```python
import redis
from app.config import settings

redis_client = redis.from_url(
    settings.REDIS_URL,
    encoding="utf-8",
    decode_responses=True
)

def get_redis():
    """Redis dependency for FastAPI"""
    return redis_client

# Cache utilities
class CacheManager:
    def __init__(self, redis_client):
        self.redis = redis_client
        self.default_ttl = 3600  # 1 hour
    
    async def get(self, key: str):
        return self.redis.get(key)
    
    async def set(self, key: str, value: str, ttl: int = None):
        return self.redis.setex(key, ttl or self.default_ttl, value)
    
    async def delete(self, key: str):
        return self.redis.delete(key)

cache = CacheManager(redis_client)
```

### Step 6: Database Migrations

#### Alembic Configuration (`alembic.ini`)
```ini
[alembic]
script_location = alembic
prepend_sys_path = .
version_path_separator = os
sqlalchemy.url = postgresql://username:password@localhost:5432/tvs_db

[post_write_hooks]
hooks = black
black.type = console_scripts
black.entrypoint = black
black.options = -l 79 REVISION_SCRIPT_FILENAME

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
```

Initialize Alembic:
```bash
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

---

## API Design and Implementation

### Step 7: FastAPI Application Setup

#### Main Application (`app/main.py`)
```python
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.api.main import api_router
from app.core.database import init_db
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Agentic Ticket Generation System Backend API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.on_event("startup")
async def startup_event():
    """Initialize database and other startup tasks"""
    logger.info("Starting up TVS Backend API...")
    init_db()
    logger.info("Database initialized")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup tasks on shutdown"""
    logger.info("Shutting down TVS Backend API...")

@app.get("/")
async def root():
    return {"message": "TVS Backend API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "API is running"}

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception handler caught: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
```

#### API Router Setup (`app/api/main.py`)
```python
from fastapi import APIRouter
from app.api.routes import auth, tickets, webhooks, analytics, admin

api_router = APIRouter()

# Include all route modules
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
api_router.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
```

#### Dependencies (`app/api/deps.py`)
```python
from typing import Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_token
from app.models.user import User
import logging

logger = logging.getLogger(__name__)

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user"""
    try:
        payload = verify_token(credentials.credentials)
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is disabled"
            )
        
        return user
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )

def get_current_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current user and verify admin privileges"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user
```

### Step 8: API Endpoints Implementation

#### Authentication Endpoints (`app/api/routes/auth.py`)
```python
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.core.security import create_access_token, verify_password, get_password_hash
from app.models.user import User
from app.config import settings
from pydantic import BaseModel, EmailStr

router = APIRouter()

# Pydantic models
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: str | None = None
    department: str | None = None

class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: str | None
    department: str | None
    role: str
    is_active: bool
    
    class Config:
        from_attributes = True

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """User login endpoint"""
    user = db.query(User).filter(User.email == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is disabled"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.post("/register", response_model=UserResponse)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """User registration endpoint"""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    user = User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hashed_password,
        phone=user_data.phone,
        department=user_data.department
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current user information"""
    return current_user

@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user information"""
    current_user.name = user_update.name
    current_user.phone = user_update.phone
    current_user.department = user_update.department
    
    if user_update.password:
        current_user.hashed_password = get_password_hash(user_update.password)
    
    db.commit()
    db.refresh(current_user)
    
    return current_user
```

#### Ticket Management Endpoints (`app/api/routes/tickets.py`)
```python
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.api.deps import get_db, get_current_user
from app.models.ticket import Ticket, TicketStatus, TicketPriority, TicketCategory
from app.models.user import User
from app.services.ticket_service import TicketService
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

# Pydantic models
class TicketCreate(BaseModel):
    title: str
    description: str
    category: TicketCategory
    priority: TicketPriority
    reporter_name: str
    reporter_phone: str
    reporter_department: str | None = None
    tags: List[str] | None = None

class TicketUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: TicketStatus | None = None
    assignee_id: str | None = None
    resolution_notes: str | None = None
    tags: List[str] | None = None

class TicketResponse(BaseModel):
    id: str
    ticket_id: str
    title: str
    description: str
    category: TicketCategory
    priority: TicketPriority
    status: TicketStatus
    reporter_name: str
    reporter_phone: str
    reporter_department: str | None
    assignee: Optional[dict] = None
    tags: List[str] | None
    created_at: datetime
    updated_at: datetime | None
    
    class Config:
        from_attributes = True

class TicketFilters(BaseModel):
    status: List[TicketStatus] | None = None
    priority: List[TicketPriority] | None = None
    category: List[TicketCategory] | None = None
    assignee_id: str | None = None
    search: str | None = None

@router.get("/", response_model=List[TicketResponse])
async def get_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: List[TicketStatus] | None = Query(None),
    priority: List[TicketPriority] | None = Query(None),
    category: List[TicketCategory] | None = Query(None),
    assignee_id: str | None = Query(None),
    search: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get tickets with filtering and pagination"""
    query = db.query(Ticket)
    
    # Apply filters
    if status:
        query = query.filter(Ticket.status.in_(status))
    
    if priority:
        query = query.filter(Ticket.priority.in_(priority))
    
    if category:
        query = query.filter(Ticket.category.in_(category))
    
    if assignee_id:
        query = query.filter(Ticket.assignee_id == assignee_id)
    
    if search:
        search_filter = or_(
            Ticket.title.ilike(f"%{search}%"),
            Ticket.description.ilike(f"%{search}%"),
            Ticket.reporter_name.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    # Apply pagination and ordering
    tickets = query.order_by(Ticket.created_at.desc()).offset(skip).limit(limit).all()
    
    return tickets

@router.post("/", response_model=TicketResponse)
async def create_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new ticket manually"""
    ticket_service = TicketService(db)
    ticket = await ticket_service.create_ticket_from_manual_input(ticket_data)
    return ticket

@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific ticket by ID"""
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    return ticket

@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: str,
    ticket_update: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a ticket"""
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Update fields
    update_data = ticket_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)
    
    db.commit()
    db.refresh(ticket)
    
    return ticket

@router.delete("/{ticket_id}")
async def delete_ticket(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete/Archive a ticket"""
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Soft delete - update status instead of actually deleting
    ticket.status = TicketStatus.CANCELLED
    db.commit()
    
    return {"message": "Ticket archived successfully"}

@router.get("/{ticket_id}/messages")
async def get_ticket_messages(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all messages related to a ticket"""
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    return ticket.messages
```

#### WhatsApp Webhook Endpoints (`app/api/routes/webhooks.py`)
```python
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.services.whatsapp_service import WhatsAppService
from app.services.workflow_service import WorkflowService
from app.config import settings
import hashlib
import hmac
import json
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/whatsapp")
async def verify_webhook(
    hub_mode: str = None,
    hub_verify_token: str = None,
    hub_challenge: str = None
):
    """Verify WhatsApp webhook (GET request)"""
    if (hub_mode == "subscribe" and 
        hub_verify_token == settings.WHATSAPP_WEBHOOK_VERIFY_TOKEN):
        return int(hub_challenge)
    
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Invalid verify token"
    )

@router.post("/whatsapp")
async def handle_whatsapp_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    """Handle incoming WhatsApp messages (POST request)"""
    try:
        # Verify webhook signature
        body = await request.body()
        signature = request.headers.get("X-Hub-Signature-256", "")
        
        if not verify_webhook_signature(body, signature):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid webhook signature"
            )
        
        # Parse webhook data
        webhook_data = json.loads(body.decode())
        logger.info(f"Received WhatsApp webhook: {webhook_data}")
        
        # Process each entry in the webhook
        whatsapp_service = WhatsAppService()
        workflow_service = WorkflowService(db)
        
        for entry in webhook_data.get("entry", []):
            for change in entry.get("changes", []):
                if change.get("field") == "messages":
                    value = change.get("value", {})
                    
                    # Process incoming messages
                    for message in value.get("messages", []):
                        await process_incoming_message(
                            message, 
                            value.get("contacts", []),
                            whatsapp_service,
                            workflow_service,
                            db
                        )
        
        return {"status": "success"}
    
    except Exception as e:
        logger.error(f"Error processing WhatsApp webhook: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing webhook"
        )

def verify_webhook_signature(body: bytes, signature: str) -> bool:
    """Verify WhatsApp webhook signature"""
    try:
        expected_signature = hmac.new(
            settings.WHATSAPP_WEBHOOK_VERIFY_TOKEN.encode(),
            body,
            hashlib.sha256
        ).hexdigest()
        
        received_signature = signature.replace("sha256=", "")
        return hmac.compare_digest(expected_signature, received_signature)
    
    except Exception as e:
        logger.error(f"Error verifying webhook signature: {e}")
        return False

async def process_incoming_message(
    message_data: dict,
    contacts: list,
    whatsapp_service: WhatsAppService,
    workflow_service: WorkflowService,
    db: Session
):
    """Process a single incoming WhatsApp message"""
    try:
        # Extract message details
        whatsapp_id = message_data.get("id")
        sender_phone = message_data.get("from")
        message_type = message_data.get("type", "text")
        timestamp = message_data.get("timestamp")
        
        # Get sender contact info
        sender_name = None
        for contact in contacts:
            if contact.get("wa_id") == sender_phone:
                sender_name = contact.get("profile", {}).get("name")
                break
        
        # Extract message content based on type
        content = ""
        attachments = None
        
        if message_type == "text":
            content = message_data.get("text", {}).get("body", "")
        elif message_type == "image":
            image_data = message_data.get("image", {})
            content = image_data.get("caption", "Image received")
            attachments = {"type": "image", "id": image_data.get("id")}
        elif message_type == "document":
            doc_data = message_data.get("document", {})
            content = f"Document received: {doc_data.get('filename', 'Unknown')}"
            attachments = {"type": "document", "id": doc_data.get("id")}
        elif message_type == "voice":
            voice_data = message_data.get("voice", {})
            content = "Voice message received"
            attachments = {"type": "voice", "id": voice_data.get("id")}
        
        # Save message to database
        from app.models.message import Message, MessageStatus
        message = Message(
            whatsapp_id=whatsapp_id,
            sender_phone=sender_phone,
            sender_name=sender_name,
            content=content,
            message_type=message_type,
            attachments=attachments,
            timestamp=timestamp,
            status=MessageStatus.RECEIVED
        )
        
        db.add(message)
        db.commit()
        db.refresh(message)
        
        # Send acknowledgment
        await whatsapp_service.send_message(
            sender_phone,
            "Message received! We're processing your request and will create a ticket if needed."
        )
        
        # Start workflow processing
        await workflow_service.process_message(message)
        
        logger.info(f"Successfully processed message {whatsapp_id}")
    
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise
```

---

## AI Integration (Google Gemini)

### Step 9: Google Gemini Service Implementation

#### AI Service (`app/services/ai_service.py`)
```python
import google.generativeai as genai
from typing import Dict, List, Optional, Tuple
from app.config import settings
from app.models.ticket import TicketCategory, TicketPriority
import json
import logging
import asyncio

logger = logging.getLogger(__name__)

class GeminiAIService:
    def __init__(self):
        genai.configure(api_key=settings.GOOGLE_AI_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
        
    async def analyze_message(self, message_content: str, sender_info: dict = None) -> Dict:
        """Analyze WhatsApp message and extract IT issue information"""
        try:
            prompt = self._build_analysis_prompt(message_content, sender_info)
            response = await self._generate_response(prompt)
            return self._parse_analysis_response(response)
        
        except Exception as e:
            logger.error(f"Error analyzing message with Gemini: {e}")
            return self._get_default_analysis()
    
    async def classify_issue(self, message_content: str) -> Tuple[TicketCategory, float]:
        """Classify IT issue category with confidence score"""
        try:
            prompt = self._build_classification_prompt(message_content)
            response = await self._generate_response(prompt)
            return self._parse_classification_response(response)
        
        except Exception as e:
            logger.error(f"Error classifying issue: {e}")
            return TicketCategory.OTHER, 0.5
    
    async def determine_priority(self, message_content: str, category: TicketCategory) -> Tuple[TicketPriority, float]:
        """Determine issue priority with confidence score"""
        try:
            prompt = self._build_priority_prompt(message_content, category)
            response = await self._generate_response(prompt)
            return self._parse_priority_response(response)
        
        except Exception as e:
            logger.error(f"Error determining priority: {e}")
            return TicketPriority.MEDIUM, 0.5
    
    async def generate_ticket_title(self, message_content: str, category: TicketCategory) -> str:
        """Generate a concise ticket title"""
        try:
            prompt = f"""
            Based on the following IT issue message and category, generate a clear and concise ticket title (maximum 100 characters):
            
            Category: {category.value}
            Message: {message_content}
            
            Requirements:
            - Be specific and actionable
            - Include key technical terms
            - Keep under 100 characters
            - Format: [Category] - Brief Description
            
            Title:"""
            
            response = await self._generate_response(prompt)
            title = response.strip().replace('"', '').replace("'", "")
            return title[:100] if len(title) > 100 else title
        
        except Exception as e:
            logger.error(f"Error generating ticket title: {e}")
            return f"[{category.value.title()}] - IT Support Request"
    
    async def extract_technical_details(self, message_content: str) -> Dict:
        """Extract technical details from message"""
        try:
            prompt = self._build_extraction_prompt(message_content)
            response = await self._generate_response(prompt)
            return self._parse_extraction_response(response)
        
        except Exception as e:
            logger.error(f"Error extracting technical details: {e}")
            return {}
    
    def _build_analysis_prompt(self, message_content: str, sender_info: dict = None) -> str:
        """Build comprehensive analysis prompt"""
        sender_context = ""
        if sender_info:
            sender_context = f"Sender: {sender_info.get('name', 'Unknown')} ({sender_info.get('phone', 'Unknown')})\n"
        
        return f"""
        You are an expert IT support analyst. Analyze the following WhatsApp message to determine if it contains a valid IT support issue.
        
        {sender_context}Message: {message_content}
        
        Analyze and respond with a JSON object containing:
        {{
            "is_valid_issue": boolean,
            "confidence": float (0.0-1.0),
            "category": string (hardware/software/network/access/security/infrastructure/other),
            "priority": string (low/medium/high/critical),
            "title": "concise ticket title",
            "description": "detailed description",
            "technical_details": {{
                "device": "device/system mentioned",
                "error_message": "error message if any",
                "steps_to_reproduce": "steps if provided",
                "impact": "business impact assessment"
            }},
            "tags": ["relevant", "tags"],
            "estimated_resolution_time": "time estimate",
            "reasoning": "explanation of classification"
        }}
        
        Guidelines:
        - Only classify as valid IT issue if it's a genuine technical problem
        - Consider urgency indicators like "urgent", "down", "broken"
        - Look for specific technical terms and error descriptions
        - Assess business impact (users affected, systems down, etc.)
        
        Response (JSON only):"""
    
    def _build_classification_prompt(self, message_content: str) -> str:
        """Build issue classification prompt"""
        return f"""
        Classify this IT support message into one of these categories:
        
        Categories:
        - hardware: Physical devices, printers, computers, peripherals
        - software: Applications, programs, licenses, updates
        - network: Internet, WiFi, VPN, connectivity issues
        - access: Login, passwords, permissions, accounts
        - security: Malware, suspicious activity, data breaches
        - infrastructure: Servers, databases, cloud services
        - other: General inquiries or non-technical issues
        
        Message: {message_content}
        
        Respond with JSON:
        {{
            "category": "category_name",
            "confidence": 0.0-1.0,
            "reasoning": "brief explanation"
        }}"""
    
    def _build_priority_prompt(self, message_content: str, category: TicketCategory) -> str:
        """Build priority determination prompt"""
        return f"""
        Determine the priority of this IT issue:
        
        Priority Levels:
        - critical: System down, security breach, data loss, multiple users affected
        - high: Major functionality impacted, business operations affected
        - medium: Minor functionality issues, single user impact
        - low: Enhancement requests, general questions
        
        Category: {category.value}
        Message: {message_content}
        
        Look for urgency indicators:
        - Words like "urgent", "emergency", "down", "broken", "critical"
        - Number of users affected
        - Business impact statements
        - Time sensitivity
        
        Respond with JSON:
        {{
            "priority": "priority_level",
            "confidence": 0.0-1.0,
            "reasoning": "brief explanation"
        }}"""
    
    def _build_extraction_prompt(self, message_content: str) -> str:
        """Build technical details extraction prompt"""
        return f"""
        Extract technical details from this IT support message:
        
        Message: {message_content}
        
        Extract and respond with JSON:
        {{
            "device_info": "device/computer/system mentioned",
            "error_messages": ["any error messages or codes"],
            "software_mentioned": ["applications or programs mentioned"],
            "steps_taken": ["any troubleshooting steps user mentioned"],
            "symptoms": ["described symptoms or behaviors"],
            "when_occurred": "time/date information if mentioned",
            "frequency": "how often the issue occurs",
            "users_affected": "number of users affected",
            "business_impact": "impact on business operations"
        }}
        
        If any field is not mentioned, use null or empty array as appropriate."""
    
    async def _generate_response(self, prompt: str) -> str:
        """Generate response from Gemini with retry logic"""
        max_retries = 3
        retry_delay = 1
        
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(prompt)
                return response.text
            
            except Exception as e:
                if attempt < max_retries - 1:
                    logger.warning(f"Gemini API attempt {attempt + 1} failed: {e}. Retrying in {retry_delay} seconds...")
                    await asyncio.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    logger.error(f"All Gemini API attempts failed: {e}")
                    raise
    
    def _parse_analysis_response(self, response: str) -> Dict:
        """Parse comprehensive analysis response"""
        try:
            # Extract JSON from response
            response = response.strip()
            if response.startswith('```json'):
                response = response[7:]
            if response.endswith('```'):
                response = response[:-3]
            
            data = json.loads(response)
            
            # Validate and set defaults
            return {
                "is_valid_issue": data.get("is_valid_issue", False),
                "confidence": max(0.0, min(1.0, data.get("confidence", 0.5))),
                "category": data.get("category", "other"),
                "priority": data.get("priority", "medium"),
                "title": data.get("title", "IT Support Request"),
                "description": data.get("description", ""),
                "technical_details": data.get("technical_details", {}),
                "tags": data.get("tags", []),
                "estimated_resolution_time": data.get("estimated_resolution_time", "Unknown"),
                "reasoning": data.get("reasoning", "")
            }
        
        except Exception as e:
            logger.error(f"Error parsing analysis response: {e}")
            return self._get_default_analysis()
    
    def _parse_classification_response(self, response: str) -> Tuple[TicketCategory, float]:
        """Parse classification response"""
        try:
            data = json.loads(response.strip())
            category_str = data.get("category", "other").lower()
            confidence = max(0.0, min(1.0, data.get("confidence", 0.5)))
            
            # Map string to enum
            category_mapping = {
                "hardware": TicketCategory.HARDWARE,
                "software": TicketCategory.SOFTWARE,
                "network": TicketCategory.NETWORK,
                "access": TicketCategory.ACCESS,
                "security": TicketCategory.SECURITY,
                "infrastructure": TicketCategory.INFRASTRUCTURE,
                "other": TicketCategory.OTHER
            }
            
            category = category_mapping.get(category_str, TicketCategory.OTHER)
            return category, confidence
        
        except Exception as e:
            logger.error(f"Error parsing classification response: {e}")
            return TicketCategory.OTHER, 0.5
    
    def _parse_priority_response(self, response: str) -> Tuple[TicketPriority, float]:
        """Parse priority response"""
        try:
            data = json.loads(response.strip())
            priority_str = data.get("priority", "medium").lower()
            confidence = max(0.0, min(1.0, data.get("confidence", 0.5)))
            
            # Map string to enum
            priority_mapping = {
                "low": TicketPriority.LOW,
                "medium": TicketPriority.MEDIUM,
                "high": TicketPriority.HIGH,
                "critical": TicketPriority.CRITICAL
            }
            
            priority = priority_mapping.get(priority_str, TicketPriority.MEDIUM)
            return priority, confidence
        
        except Exception as e:
            logger.error(f"Error parsing priority response: {e}")
            return TicketPriority.MEDIUM, 0.5
    
    def _parse_extraction_response(self, response: str) -> Dict:
        """Parse technical details extraction response"""
        try:
            return json.loads(response.strip())
        except Exception as e:
            logger.error(f"Error parsing extraction response: {e}")
            return {}
    
    def _get_default_analysis(self) -> Dict:
        """Get default analysis when AI processing fails"""
        return {
            "is_valid_issue": True,
            "confidence": 0.3,
            "category": "other",
            "priority": "medium",
            "title": "IT Support Request - Manual Review Required",
            "description": "Message received but requires manual review for classification.",
            "technical_details": {},
            "tags": ["manual-review"],
            "estimated_resolution_time": "Unknown",
            "reasoning": "AI processing failed - manual review required"
        }

# Initialize global AI service instance
ai_service = GeminiAIService()
```

---

## WhatsApp Integration

### Step 10: WhatsApp Service Implementation

#### WhatsApp Service (`app/services/whatsapp_service.py`)
```python
import httpx
import logging
from typing import Dict, Optional, List
from app.config import settings

logger = logging.getLogger(__name__)

class WhatsAppService:
    def __init__(self):
        self.base_url = f"https://graph.facebook.com/v18.0/{settings.WHATSAPP_PHONE_NUMBER_ID}"
        self.headers = {
            "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def send_message(self, to_phone: str, message: str, message_type: str = "text") -> bool:
        """Send a text message via WhatsApp"""
        try:
            payload = {
                "messaging_product": "whatsapp",
                "to": to_phone,
                "type": "text",
                "text": {
                    "body": message
                }
            }
            
            response = await self.client.post(
                f"{self.base_url}/messages",
                headers=self.headers,
                json=payload
            )
            
            if response.status_code == 200:
                logger.info(f"Message sent successfully to {to_phone}")
                return True
            else:
                logger.error(f"Failed to send message: {response.status_code} - {response.text}")
                return False
        
        except Exception as e:
            logger.error(f"Error sending WhatsApp message: {e}")
            return False
    
    async def send_ticket_created_notification(self, to_phone: str, ticket_id: str, title: str) -> bool:
        """Send ticket creation notification"""
        message = f"""
🎫 *Ticket Created Successfully*

*Ticket ID:* {ticket_id}
*Title:* {title}

Your IT support request has been received and a ticket has been created. Our team will review and respond shortly.

You can reference this ticket ID for any follow-up questions.

Thank you for contacting IT Support! 🛠️
        """.strip()
        
        return await self.send_message(to_phone, message)
    
    async def send_ticket_update_notification(
        self, 
        to_phone: str, 
        ticket_id: str, 
        status: str, 
        update_message: str = None
    ) -> bool:
        """Send ticket status update notification"""
        message = f"""
🔄 *Ticket Update*

*Ticket ID:* {ticket_id}
*New Status:* {status.title()}

{update_message or "Your ticket status has been updated. Our team is working on your request."}

If you have any questions, please reference your ticket ID.
        """.strip()
        
        return await self.send_message(to_phone, message)
    
    async def send_ticket_resolved_notification(
        self, 
        to_phone: str, 
        ticket_id: str, 
        resolution_notes: str = None
    ) -> bool:
        """Send ticket resolution notification"""
        message = f"""
✅ *Ticket Resolved*

*Ticket ID:* {ticket_id}
*Status:* Resolved

{resolution_notes or "Your IT support request has been resolved."}

If you're satisfied with the resolution, no further action is needed. If you need additional assistance, please create a new request.

Thank you for using IT Support! 🎉
        """.strip()
        
        return await self.send_message(to_phone, message)
    
    async def download_media(self, media_id: str) -> Optional[bytes]:
        """Download media file from WhatsApp"""
        try:
            # First, get the media URL
            media_response = await self.client.get(
                f"https://graph.facebook.com/v18.0/{media_id}",
                headers=self.headers
            )
            
            if media_response.status_code != 200:
                logger.error(f"Failed to get media info: {media_response.status_code}")
                return None
            
            media_data = media_response.json()
            media_url = media_data.get("url")
            
            if not media_url:
                logger.error("No media URL found")
                return None
            
            # Download the actual media file
            file_response = await self.client.get(
                media_url,
                headers=self.headers
            )
            
            if file_response.status_code == 200:
                return file_response.content
            else:
                logger.error(f"Failed to download media: {file_response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error downloading media: {e}")
            return None
    
    async def mark_message_as_read(self, message_id: str) -> bool:
        """Mark a message as read"""
        try:
            payload = {
                "messaging_product": "whatsapp",
                "status": "read",
                "message_id": message_id
            }
            
            response = await self.client.post(
                f"{self.base_url}/messages",
                headers=self.headers,
                json=payload
            )
            
            return response.status_code == 200
        
        except Exception as e:
            logger.error(f"Error marking message as read: {e}")
            return False
    
    async def get_phone_number_info(self) -> Optional[Dict]:
        """Get WhatsApp Business phone number information"""
        try:
            response = await self.client.get(
                f"https://graph.facebook.com/v18.0/{settings.WHATSAPP_PHONE_NUMBER_ID}",
                headers=self.headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get phone number info: {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error getting phone number info: {e}")
            return None
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
```

---

## LangGraph Workflow Implementation

### Step 11: Workflow Service Implementation

#### Workflow Service (`app/services/workflow_service.py`)
```python
from typing import Dict, Any, List
from langgraph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from sqlalchemy.orm import Session
from app.models.message import Message, MessageStatus
from app.models.ticket import Ticket, TicketStatus
from app.models.workflow import WorkflowExecution, WorkflowStatus
from app.services.ai_service import ai_service
from app.services.whatsapp_service import WhatsAppService
from app.services.ticket_service import TicketService
import logging
import json
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

class MessageProcessingState:
    """State object for LangGraph workflow"""
    def __init__(self, message: Message):
        self.message = message
        self.is_valid_issue = False
        self.confidence_score = 0.0
        self.analysis_result = {}
        self.ticket = None
        self.error_message = None
        self.processing_steps = []
        
    def add_step(self, step_name: str, result: Any):
        """Add a processing step to the workflow"""
        self.processing_steps.append({
            "step": step_name,
            "timestamp": datetime.utcnow().isoformat(),
            "result": str(result)[:500]  # Limit result size
        })

class WorkflowService:
    def __init__(self, db: Session):
        self.db = db
        self.whatsapp_service = WhatsAppService()
        self.ticket_service = TicketService(db)
        self.workflow = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for message processing"""
        workflow = StateGraph(MessageProcessingState)
        
        # Add workflow nodes
        workflow.add_node("validate_message", self.validate_message)
        workflow.add_node("extract_content", self.extract_content)
        workflow.add_node("detect_issue", self.detect_issue)
        workflow.add_node("classify_issue", self.classify_issue)
        workflow.add_node("generate_ticket", self.generate_ticket)
        workflow.add_node("route_ticket", self.route_ticket)
        workflow.add_node("send_notification", self.send_notification)
        workflow.add_node("handle_non_issue", self.handle_non_issue)
        workflow.add_node("handle_error", self.handle_error)
        
        # Define workflow edges and conditions
        workflow.set_entry_point("validate_message")
        
        # From validate_message
        workflow.add_conditional_edges(
            "validate_message",
            self.should_continue_processing,
            {
                "continue": "extract_content",
                "error": "handle_error"
            }
        )
        
        # From extract_content
        workflow.add_edge("extract_content", "detect_issue")
        
        # From detect_issue
        workflow.add_conditional_edges(
            "detect_issue",
            self.is_valid_issue_detected,
            {
                "valid_issue": "classify_issue",
                "not_issue": "handle_non_issue",
                "error": "handle_error"
            }
        )
        
        # From classify_issue
        workflow.add_conditional_edges(
            "classify_issue",
            self.should_create_ticket,
            {
                "create_ticket": "generate_ticket",
                "error": "handle_error"
            }
        )
        
        # From generate_ticket
        workflow.add_edge("generate_ticket", "route_ticket")
        
        # From route_ticket
        workflow.add_edge("route_ticket", "send_notification")
        
        # Terminal nodes
        workflow.add_edge("send_notification", END)
        workflow.add_edge("handle_non_issue", END)
        workflow.add_edge("handle_error", END)
        
        return workflow.compile()
    
    async def process_message(self, message: Message) -> Dict[str, Any]:
        """Process a WhatsApp message through the workflow"""
        try:
            # Create workflow execution record
            execution = WorkflowExecution(
                execution_id=str(uuid.uuid4()),
                workflow_name="message_processing",
                input_data={"message_id": str(message.id)},
                started_at=datetime.utcnow(),
                message_id=message.id
            )
            self.db.add(execution)
            self.db.commit()
            
            # Update message status
            message.status = MessageStatus.PROCESSING
            self.db.commit()
            
            # Create initial state
            state = MessageProcessingState(message)
            
            # Execute workflow
            result = await self.workflow.ainvoke(state)
            
            # Update execution record
            execution.status = WorkflowStatus.COMPLETED
            execution.completed_at = datetime.utcnow()
            execution.output_data = {
                "ticket_created": result.ticket is not None,
                "confidence_score": result.confidence_score,
                "processing_steps": result.processing_steps
            }
            
            # Calculate execution time
            if execution.completed_at and execution.started_at:
                delta = execution.completed_at - execution.started_at
                execution.execution_time_ms = str(int(delta.total_seconds() * 1000))
            
            self.db.commit()
            
            return {
                "success": True,
                "ticket_created": result.ticket is not None,
                "ticket_id": result.ticket.ticket_id if result.ticket else None,
                "execution_id": execution.execution_id
            }
        
        except Exception as e:
            logger.error(f"Error processing message workflow: {e}")
            
            # Update execution record with error
            if 'execution' in locals():
                execution.status = WorkflowStatus.FAILED
                execution.error_details = str(e)
                execution.completed_at = datetime.utcnow()
                self.db.commit()
            
            # Update message status
            message.status = MessageStatus.FAILED
            message.processing_notes = f"Workflow error: {str(e)}"
            self.db.commit()
            
            return {"success": False, "error": str(e)}
    
    # Workflow node implementations
    
    async def validate_message(self, state: MessageProcessingState) -> MessageProcessingState:
        """Validate incoming message"""
        try:
            message = state.message
            
            # Basic validation
            if not message.content or len(message.content.strip()) < 5:
                state.error_message = "Message content too short or empty"
                state.add_step("validate_message", "Failed - insufficient content")
                return state
            
            # Check if message is too old (older than 24 hours)
            age_hours = (datetime.utcnow() - message.created_at).total_seconds() / 3600
            if age_hours > 24:
                state.error_message = "Message too old to process"
                state.add_step("validate_message", "Failed - message too old")
                return state
            
            state.add_step("validate_message", "Success - message validated")
            return state
        
        except Exception as e:
            state.error_message = f"Validation error: {str(e)}"
            state.add_step("validate_message", f"Error: {str(e)}")
            return state
    
    async def extract_content(self, state: MessageProcessingState) -> MessageProcessingState:
        """Extract and prepare content for analysis"""
        try:
            message = state.message
            
            # For text messages, content is already available
            if message.message_type == "text":
                # Clean and prepare text
                content = message.content.strip()
                state.analysis_content = content
            
            # For media messages, we might need to process attachments
            elif message.message_type in ["image", "document", "voice"]:
                # For now, use the caption or default description
                state.analysis_content = message.content
                
                # TODO: Implement media processing (OCR for images, transcription for voice)
                # This would require additional services and is beyond basic implementation
            
            state.add_step("extract_content", f"Extracted {len(state.analysis_content)} characters")
            return state
        
        except Exception as e:
            state.error_message = f"Content extraction error: {str(e)}"
            state.add_step("extract_content", f"Error: {str(e)}")
            return state
    
    async def detect_issue(self, state: MessageProcessingState) -> MessageProcessingState:
        """Detect if message contains a valid IT issue"""
        try:
            content = getattr(state, 'analysis_content', state.message.content)
            
            # Use AI to analyze the message
            analysis_result = await ai_service.analyze_message(
                content,
                {
                    "name": state.message.sender_name,
                    "phone": state.message.sender_phone
                }
            )
            
            state.analysis_result = analysis_result
            state.is_valid_issue = analysis_result.get("is_valid_issue", False)
            state.confidence_score = analysis_result.get("confidence", 0.0)
            
            result_msg = f"Valid issue: {state.is_valid_issue}, Confidence: {state.confidence_score}"
            state.add_step("detect_issue", result_msg)
            
            return state
        
        except Exception as e:
            state.error_message = f"Issue detection error: {str(e)}"
            state.add_step("detect_issue", f"Error: {str(e)}")
            return state
    
    async def classify_issue(self, state: MessageProcessingState) -> MessageProcessingState:
        """Classify the IT issue in detail"""
        try:
            if not state.is_valid_issue:
                return state
            
            content = getattr(state, 'analysis_content', state.message.content)
            
            # Get detailed classification
            category, category_confidence = await ai_service.classify_issue(content)
            priority, priority_confidence = await ai_service.determine_priority(content, category)
            title = await ai_service.generate_ticket_title(content, category)
            technical_details = await ai_service.extract_technical_details(content)
            
            # Update analysis result with detailed classification
            state.analysis_result.update({
                "detailed_category": category,
                "detailed_priority": priority,
                "generated_title": title,
                "category_confidence": category_confidence,
                "priority_confidence": priority_confidence,
                "technical_details": technical_details
            })
            
            state.add_step("classify_issue", f"Category: {category.value}, Priority: {priority.value}")
            return state
        
        except Exception as e:
            state.error_message = f"Classification error: {str(e)}"
            state.add_step("classify_issue", f"Error: {str(e)}")
            return state
    
    async def generate_ticket(self, state: MessageProcessingState) -> MessageProcessingState:
        """Generate a support ticket from the analyzed message"""
        try:
            analysis = state.analysis_result
            message = state.message
            
            # Create ticket using the ticket service
            ticket = await self.ticket_service.create_ticket_from_message(message, analysis)
            state.ticket = ticket
            
            # Update message with ticket reference
            message.ticket_id = ticket.id
            message.status = MessageStatus.PROCESSED
            message.confidence_score = str(state.confidence_score)
            message.processing_notes = f"Ticket {ticket.ticket_id} created successfully"
            
            self.db.commit()
            
            state.add_step("generate_ticket", f"Ticket {ticket.ticket_id} created")
            return state
        
        except Exception as e:
            state.error_message = f"Ticket generation error: {str(e)}"
            state.add_step("generate_ticket", f"Error: {str(e)}")
            return state
    
    async def route_ticket(self, state: MessageProcessingState) -> MessageProcessingState:
        """Route ticket to appropriate team/assignee"""
        try:
            if not state.ticket:
                return state
            
            # Simple routing logic based on category
            # In a real implementation, this would be more sophisticated
            ticket = state.ticket
            
            team_mapping = {
                "hardware": "Hardware Support",
                "software": "Software Support", 
                "network": "Network Team",
                "access": "Identity & Access",
                "security": "Security Team",
                "infrastructure": "Infrastructure Team"
            }
            
            ticket.team = team_mapping.get(ticket.category.value, "General Support")
            
            # TODO: Implement more sophisticated routing logic
            # - Consider current workloads
            # - Check team availability
            # - Apply business rules
            
            self.db.commit()
            
            state.add_step("route_ticket", f"Routed to {ticket.team}")
            return state
        
        except Exception as e:
            state.error_message = f"Routing error: {str(e)}"
            state.add_step("route_ticket", f"Error: {str(e)}")
            return state
    
    async def send_notification(self, state: MessageProcessingState) -> MessageProcessingState:
        """Send notification to user about ticket creation"""
        try:
            if not state.ticket:
                return state
            
            ticket = state.ticket
            message = state.message
            
            # Send WhatsApp notification
            success = await self.whatsapp_service.send_ticket_created_notification(
                message.sender_phone,
                ticket.ticket_id,
                ticket.title
            )
            
            if success:
                state.add_step("send_notification", "WhatsApp notification sent")
            else:
                state.add_step("send_notification", "Failed to send WhatsApp notification")
            
            return state
        
        except Exception as e:
            state.error_message = f"Notification error: {str(e)}"
            state.add_step("send_notification", f"Error: {str(e)}")
            return state
    
    async def handle_non_issue(self, state: MessageProcessingState) -> MessageProcessingState:
        """Handle messages that are not IT issues"""
        try:
            message = state.message
            
            # Update message status
            message.status = MessageStatus.IGNORED
            message.processing_notes = "Not classified as IT issue"
            message.confidence_score = str(state.confidence_score)
            self.db.commit()
            
            # Send polite response
            response_message = """
Thank you for your message. This doesn't appear to be an IT support request.

If you need IT support, please describe your technical issue clearly, including:
- What problem you're experiencing
- What device/system is affected
- Any error messages you're seeing

For general inquiries, please contact the appropriate department.
            """.strip()
            
            await self.whatsapp_service.send_message(
                message.sender_phone,
                response_message
            )
            
            state.add_step("handle_non_issue", "Non-issue handled with polite response")
            return state
        
        except Exception as e:
            logger.error(f"Error handling non-issue: {e}")
            state.add_step("handle_non_issue", f"Error: {str(e)}")
            return state
    
    async def handle_error(self, state: MessageProcessingState) -> MessageProcessingState:
        """Handle workflow errors"""
        try:
            message = state.message
            
            # Update message status
            message.status = MessageStatus.FAILED
            message.processing_notes = state.error_message or "Unknown processing error"
            self.db.commit()
            
            # Send error response to user
            error_response = """
We received your message but encountered a technical issue while processing it. 

Our IT team has been notified and will review your request manually. You should receive a response within 4 hours during business hours.

We apologize for the inconvenience.
            """.strip()
            
            await self.whatsapp_service.send_message(
                message.sender_phone,
                error_response
            )
            
            state.add_step("handle_error", f"Error handled: {state.error_message}")
            return state
        
        except Exception as e:
            logger.error(f"Error in error handler: {e}")
            return state
    
    # Workflow condition functions
    
    def should_continue_processing(self, state: MessageProcessingState) -> str:
        """Determine if message processing should continue"""
        return "error" if state.error_message else "continue"
    
    def is_valid_issue_detected(self, state: MessageProcessingState) -> str:
        """Check if a valid issue was detected"""
        if state.error_message:
            return "error"
        elif state.is_valid_issue and state.confidence_score > 0.3:
            return "valid_issue"
        else:
            return "not_issue"
    
    def should_create_ticket(self, state: MessageProcessingState) -> str:
        """Determine if ticket should be created"""
        if state.error_message:
            return "error"
        else:
            return "create_ticket"

# Global workflow service will be initialized per request with DB session

---

## Ticket Service Implementation

### Step 12: Ticket Service

#### Ticket Service (`app/services/ticket_service.py`)
```python
from typing import Dict, Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.ticket import Ticket, TicketStatus, TicketCategory, TicketPriority
from app.models.message import Message
from app.models.user import User
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class TicketService:
    def __init__(self, db: Session):
        self.db = db
    
    async def create_ticket_from_message(self, message: Message, analysis_result: Dict) -> Ticket:
        """Create a ticket from WhatsApp message and AI analysis"""
        try:
            # Generate unique ticket ID
            ticket_id = await self._generate_ticket_id()
            
            # Extract information from analysis
            category_str = analysis_result.get("detailed_category") or analysis_result.get("category", "other")
            priority_str = analysis_result.get("detailed_priority") or analysis_result.get("priority", "medium")
            
            # Convert strings to enums if needed
            if isinstance(category_str, str):
                category = self._string_to_category(category_str)
            else:
                category = category_str
            
            if isinstance(priority_str, str):
                priority = self._string_to_priority(priority_str)
            else:
                priority = priority_str
            
            # Create ticket
            ticket = Ticket(
                ticket_id=ticket_id,
                title=analysis_result.get("generated_title", analysis_result.get("title", "IT Support Request")),
                description=analysis_result.get("description", message.content),
                category=category,
                priority=priority,
                reporter_name=message.sender_name or "WhatsApp User",
                reporter_phone=message.sender_phone,
                reporter_department=None,  # Could be extracted from user profile
                tags=analysis_result.get("tags", []),
                estimated_resolution_time=analysis_result.get("estimated_resolution_time"),
                ai_confidence_score=str(analysis_result.get("confidence", 0.0)),
                ai_processing_notes=analysis_result.get("reasoning", "")
            )
            
            # Set SLA deadline based on priority
            ticket.sla_deadline = self._calculate_sla_deadline(priority)
            
            # Save to database
            self.db.add(ticket)
            self.db.commit()
            self.db.refresh(ticket)
            
            logger.info(f"Created ticket {ticket_id} from message {message.whatsapp_id}")
            return ticket
        
        except Exception as e:
            logger.error(f"Error creating ticket from message: {e}")
            self.db.rollback()
            raise
    
    async def create_ticket_from_manual_input(self, ticket_data) -> Ticket:
        """Create ticket from manual input (API endpoint)"""
        try:
            ticket_id = await self._generate_ticket_id()
            
            ticket = Ticket(
                ticket_id=ticket_id,
                title=ticket_data.title,
                description=ticket_data.description,
                category=ticket_data.category,
                priority=ticket_data.priority,
                reporter_name=ticket_data.reporter_name,
                reporter_phone=ticket_data.reporter_phone,
                reporter_department=ticket_data.reporter_department,
                tags=ticket_data.tags or []
            )
            
            # Set SLA deadline
            ticket.sla_deadline = self._calculate_sla_deadline(ticket.priority)
            
            self.db.add(ticket)
            self.db.commit()
            self.db.refresh(ticket)
            
            logger.info(f"Created manual ticket {ticket_id}")
            return ticket
        
        except Exception as e:
            logger.error(f"Error creating manual ticket: {e}")
            self.db.rollback()
            raise
    
    async def update_ticket_status(
        self, 
        ticket_id: str, 
        new_status: TicketStatus, 
        assignee_id: Optional[str] = None,
        resolution_notes: Optional[str] = None
    ) -> Optional[Ticket]:
        """Update ticket status and optionally assign to user"""
        try:
            ticket = self.db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
            
            if not ticket:
                logger.warning(f"Ticket {ticket_id} not found for status update")
                return None
            
            old_status = ticket.status
            ticket.status = new_status
            
            if assignee_id:
                # Verify assignee exists
                assignee = self.db.query(User).filter(User.id == assignee_id).first()
                if assignee:
                    ticket.assignee_id = assignee_id
                else:
                    logger.warning(f"Assignee {assignee_id} not found")
            
            if resolution_notes:
                ticket.resolution_notes = resolution_notes
            
            self.db.commit()
            self.db.refresh(ticket)
            
            logger.info(f"Updated ticket {ticket_id} status: {old_status} -> {new_status}")
            return ticket
        
        except Exception as e:
            logger.error(f"Error updating ticket status: {e}")
            self.db.rollback()
            raise
    
    async def assign_ticket(self, ticket_id: str, assignee_id: str) -> Optional[Ticket]:
        """Assign ticket to a user"""
        try:
            ticket = self.db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
            assignee = self.db.query(User).filter(User.id == assignee_id).first()
            
            if not ticket:
                logger.warning(f"Ticket {ticket_id} not found for assignment")
                return None
            
            if not assignee:
                logger.warning(f"Assignee {assignee_id} not found")
                return None
            
            ticket.assignee_id = assignee_id
            
            # Update status if it's still new
            if ticket.status == TicketStatus.NEW:
                ticket.status = TicketStatus.IN_PROGRESS
            
            self.db.commit()
            self.db.refresh(ticket)
            
            logger.info(f"Assigned ticket {ticket_id} to user {assignee_id}")
            return ticket
        
        except Exception as e:
            logger.error(f"Error assigning ticket: {e}")
            self.db.rollback()
            raise
    
    async def get_ticket_statistics(self) -> Dict:
        """Get ticket statistics for dashboard"""
        try:
            # Count tickets by status
            status_counts = (
                self.db.query(Ticket.status, func.count(Ticket.id))
                .group_by(Ticket.status)
                .all()
            )
            
            # Count tickets by priority
            priority_counts = (
                self.db.query(Ticket.priority, func.count(Ticket.id))
                .group_by(Ticket.priority)
                .all()
            )
            
            # Count tickets by category
            category_counts = (
                self.db.query(Ticket.category, func.count(Ticket.id))
                .group_by(Ticket.category)
                .all()
            )
            
            # Get recent tickets (last 7 days)
            week_ago = datetime.utcnow() - timedelta(days=7)
            recent_tickets = (
                self.db.query(func.count(Ticket.id))
                .filter(Ticket.created_at >= week_ago)
                .scalar()
            )
            
            # Calculate average resolution time for resolved tickets
            resolved_tickets = (
                self.db.query(Ticket)
                .filter(Ticket.status == TicketStatus.RESOLVED)
                .filter(Ticket.created_at.isnot(None))
                .filter(Ticket.updated_at.isnot(None))
                .all()
            )
            
            if resolved_tickets:
                resolution_times = [
                    (ticket.updated_at - ticket.created_at).total_seconds() / 3600
                    for ticket in resolved_tickets
                ]
                avg_resolution_hours = sum(resolution_times) / len(resolution_times)
            else:
                avg_resolution_hours = 0
            
            return {
                "status_distribution": dict(status_counts),
                "priority_distribution": dict(priority_counts),
                "category_distribution": dict(category_counts),
                "recent_tickets_count": recent_tickets,
                "average_resolution_hours": round(avg_resolution_hours, 2),
                "total_tickets": self.db.query(func.count(Ticket.id)).scalar()
            }
        
        except Exception as e:
            logger.error(f"Error getting ticket statistics: {e}")
            return {}
    
    async def get_overdue_tickets(self) -> List[Ticket]:
        """Get tickets that are past their SLA deadline"""
        try:
            now = datetime.utcnow()
            overdue_tickets = (
                self.db.query(Ticket)
                .filter(Ticket.sla_deadline < now)
                .filter(Ticket.status.in_([TicketStatus.NEW, TicketStatus.IN_PROGRESS]))
                .order_by(Ticket.sla_deadline.asc())
                .all()
            )
            
            return overdue_tickets
        
        except Exception as e:
            logger.error(f"Error getting overdue tickets: {e}")
            return []
    
    async def _generate_ticket_id(self) -> str:
        """Generate a unique ticket ID"""
        # Format: YYYY-MM-DD-XXXX
        today = datetime.utcnow().strftime("%Y-%m-%d")
        
        # Get count of tickets created today
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        
        today_count = (
            self.db.query(func.count(Ticket.id))
            .filter(Ticket.created_at >= today_start)
            .filter(Ticket.created_at < today_end)
            .scalar()
        )
        
        sequence_number = (today_count or 0) + 1
        ticket_id = f"{today}-{sequence_number:04d}"
        
        return ticket_id
    
    def _string_to_category(self, category_str: str) -> TicketCategory:
        """Convert string to TicketCategory enum"""
        category_mapping = {
            "hardware": TicketCategory.HARDWARE,
            "software": TicketCategory.SOFTWARE,
            "network": TicketCategory.NETWORK,
            "access": TicketCategory.ACCESS,
            "security": TicketCategory.SECURITY,
            "infrastructure": TicketCategory.INFRASTRUCTURE,
        }
        return category_mapping.get(category_str.lower(), TicketCategory.OTHER)
    
    def _string_to_priority(self, priority_str: str) -> TicketPriority:
        """Convert string to TicketPriority enum"""
        priority_mapping = {
            "low": TicketPriority.LOW,
            "medium": TicketPriority.MEDIUM,
            "high": TicketPriority.HIGH,
            "critical": TicketPriority.CRITICAL,
        }
        return priority_mapping.get(priority_str.lower(), TicketPriority.MEDIUM)
    
    def _calculate_sla_deadline(self, priority: TicketPriority) -> datetime:
        """Calculate SLA deadline based on priority"""
        now = datetime.utcnow()
        
        # SLA hours by priority
        sla_hours = {
            TicketPriority.CRITICAL: 4,    # 4 hours
            TicketPriority.HIGH: 24,       # 1 day
            TicketPriority.MEDIUM: 72,     # 3 days
            TicketPriority.LOW: 168,       # 7 days
        }
        
        hours = sla_hours.get(priority, 72)  # Default to 3 days
        return now + timedelta(hours=hours)

---

## Authentication and Security

### Step 13: Security Implementation

#### Security Configuration (`app/core/security.py`)
```python
from datetime import datetime, timedelta
from typing import Optional, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded_jwt

def verify_token(token: str) -> dict:
    """Verify JWT token and return payload"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return payload
    except JWTError as e:
        logger.error(f"JWT verification failed: {e}")
        raise

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

# Input validation and sanitization
def sanitize_input(input_string: str, max_length: int = 1000) -> str:
    """Basic input sanitization"""
    if not input_string:
        return ""
    
    # Remove potential XSS characters
    dangerous_chars = ['<', '>', '"', "'", '&', 'javascript:', 'script', 'onload', 'onerror']
    sanitized = input_string
    
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, "")
    
    # Limit length
    return sanitized[:max_length].strip()

def validate_phone_number(phone: str) -> bool:
    """Basic phone number validation"""
    import re
    # Simple regex for international phone numbers
    pattern = r'^\+?[1-9]\d{1,14}$'
    return bool(re.match(pattern, phone.replace(' ', '').replace('-', '')))

def validate_email(email: str) -> bool:
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))
```

#### Configuration (`app/config.py`)
```python
from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "TVS Backend API"
    DEBUG: bool = False
    API_V1_STR: str = "/api/v1"
    
    # Database
    DATABASE_URL: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Security
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Google AI
    GOOGLE_AI_API_KEY: str
    GEMINI_MODEL: str = "gemini-pro"
    
    # WhatsApp
    WHATSAPP_ACCESS_TOKEN: str
    WHATSAPP_PHONE_NUMBER_ID: str
    WHATSAPP_WEBHOOK_VERIFY_TOKEN: str
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

---

## Analytics and Reporting

### Step 14: Analytics Endpoints

#### Analytics Routes (`app/api/routes/analytics.py`)
```python
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from app.api.deps import get_db, get_current_user
from app.models.ticket import Ticket, TicketStatus, TicketPriority, TicketCategory
from app.models.message import Message, MessageStatus
from app.models.user import User
from app.services.ticket_service import TicketService
from datetime import datetime, timedelta
from pydantic import BaseModel

router = APIRouter()

class DashboardMetrics(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    average_resolution_hours: float
    recent_tickets_count: int
    overdue_tickets_count: int
    message_processing_success_rate: float

class TicketTrend(BaseModel):
    date: str
    count: int

@router.get("/dashboard", response_model=DashboardMetrics)
async def get_dashboard_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get key metrics for dashboard"""
    
    ticket_service = TicketService(db)
    stats = await ticket_service.get_ticket_statistics()
    
    # Count open tickets
    open_statuses = [TicketStatus.NEW, TicketStatus.IN_PROGRESS, TicketStatus.PENDING]
    open_tickets = db.query(func.count(Ticket.id)).filter(
        Ticket.status.in_(open_statuses)
    ).scalar()
    
    # Count resolved tickets
    resolved_tickets = db.query(func.count(Ticket.id)).filter(
        Ticket.status == TicketStatus.RESOLVED
    ).scalar()
    
    # Count overdue tickets
    overdue_tickets = await ticket_service.get_overdue_tickets()
    overdue_count = len(overdue_tickets)
    
    # Calculate message processing success rate
    total_messages = db.query(func.count(Message.id)).scalar()
    processed_messages = db.query(func.count(Message.id)).filter(
        Message.status.in_([MessageStatus.PROCESSED, MessageStatus.IGNORED])
    ).scalar()
    
    success_rate = (processed_messages / total_messages * 100) if total_messages > 0 else 0
    
    return DashboardMetrics(
        total_tickets=stats.get("total_tickets", 0),
        open_tickets=open_tickets or 0,
        resolved_tickets=resolved_tickets or 0,
        average_resolution_hours=stats.get("average_resolution_hours", 0),
        recent_tickets_count=stats.get("recent_tickets_count", 0),
        overdue_tickets_count=overdue_count,
        message_processing_success_rate=round(success_rate, 2)
    )

@router.get("/ticket-trends")
async def get_ticket_trends(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get ticket creation trends over time"""
    
    # Get ticket counts by day for the specified period
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Query tickets grouped by date
    results = (
        db.query(
            func.date(Ticket.created_at).label('date'),
            func.count(Ticket.id).label('count')
        )
        .filter(Ticket.created_at >= start_date)
        .group_by(func.date(Ticket.created_at))
        .order_by(func.date(Ticket.created_at))
        .all()
    )
    
    # Fill in missing dates with 0 counts
    trends = []
    current_date = start_date.date()
    end_date = datetime.utcnow().date()
    
    result_dict = {result.date: result.count for result in results}
    
    while current_date <= end_date:
        trends.append(TicketTrend(
            date=current_date.isoformat(),
            count=result_dict.get(current_date, 0)
        ))
        current_date += timedelta(days=1)
    
    return trends

@router.get("/category-distribution")
async def get_category_distribution(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get distribution of tickets by category"""
    
    results = (
        db.query(Ticket.category, func.count(Ticket.id))
        .group_by(Ticket.category)
        .all()
    )
    
    return [{"category": cat.value, "count": count} for cat, count in results]

@router.get("/priority-distribution")
async def get_priority_distribution(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get distribution of tickets by priority"""
    
    results = (
        db.query(Ticket.priority, func.count(Ticket.id))
        .group_by(Ticket.priority)
        .all()
    )
    
    return [{"priority": priority.value, "count": count} for priority, count in results]

@router.get("/team-performance")
async def get_team_performance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get performance metrics by team"""
    
    # Get ticket counts by team
    team_stats = (
        db.query(
            Ticket.team,
            func.count(Ticket.id).label('total_tickets'),
            func.count(func.nullif(Ticket.status != TicketStatus.RESOLVED, True)).label('resolved_tickets')
        )
        .filter(Ticket.team.isnot(None))
        .group_by(Ticket.team)
        .all()
    )
    
    performance_data = []
    for stat in team_stats:
        resolution_rate = (stat.resolved_tickets / stat.total_tickets * 100) if stat.total_tickets > 0 else 0
        
        performance_data.append({
            "team": stat.team,
            "total_tickets": stat.total_tickets,
            "resolved_tickets": stat.resolved_tickets,
            "resolution_rate": round(resolution_rate, 2)
        })
    
    return performance_data

@router.get("/sla-compliance")
async def get_sla_compliance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get SLA compliance metrics"""
    
    # Count tickets within SLA
    total_tickets = db.query(func.count(Ticket.id)).scalar()
    
    # Count resolved tickets that met SLA
    within_sla = (
        db.query(func.count(Ticket.id))
        .filter(Ticket.status == TicketStatus.RESOLVED)
        .filter(Ticket.updated_at <= Ticket.sla_deadline)
        .scalar()
    )
    
    # Count currently overdue tickets
    overdue = (
        db.query(func.count(Ticket.id))
        .filter(Ticket.sla_deadline < datetime.utcnow())
        .filter(Ticket.status.in_([TicketStatus.NEW, TicketStatus.IN_PROGRESS]))
        .scalar()
    )
    
    compliance_rate = (within_sla / total_tickets * 100) if total_tickets > 0 else 0
    
    return {
        "total_tickets": total_tickets or 0,
        "within_sla": within_sla or 0,
        "overdue": overdue or 0,
        "compliance_rate": round(compliance_rate, 2)
    }

@router.get("/ai-performance")
async def get_ai_performance_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get AI model performance metrics"""
    
    # Message processing statistics
    total_messages = db.query(func.count(Message.id)).scalar()
    processed_messages = db.query(func.count(Message.id)).filter(
        Message.status == MessageStatus.PROCESSED
    ).scalar()
    failed_messages = db.query(func.count(Message.id)).filter(
        Message.status == MessageStatus.FAILED
    ).scalar()
    ignored_messages = db.query(func.count(Message.id)).filter(
        Message.status == MessageStatus.IGNORED
    ).scalar()
    
    # Average confidence scores
    avg_confidence = (
        db.query(func.avg(func.cast(Message.confidence_score, db.Float)))
        .filter(Message.confidence_score.isnot(None))
        .scalar()
    ) or 0
    
    # Tickets created from AI processing
    ai_created_tickets = (
        db.query(func.count(Ticket.id))
        .filter(Ticket.ai_confidence_score.isnot(None))
        .scalar()
    )
    
    return {
        "total_messages": total_messages or 0,
        "processed_messages": processed_messages or 0,
        "failed_messages": failed_messages or 0,
        "ignored_messages": ignored_messages or 0,
        "processing_success_rate": round((processed_messages / total_messages * 100) if total_messages > 0 else 0, 2),
        "average_confidence_score": round(float(avg_confidence), 3),
        "ai_created_tickets": ai_created_tickets or 0
    }

@router.get("/export-report")
async def export_report(
    format: str = Query("json", regex="^(json|csv)$"),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Export tickets data for reporting"""
    
    # Build query with date filters
    query = db.query(Ticket)
    
    if start_date:
        query = query.filter(Ticket.created_at >= start_date)
    if end_date:
        query = query.filter(Ticket.created_at <= end_date)
    
    tickets = query.order_by(Ticket.created_at.desc()).all()
    
    # Convert to dictionary format
    ticket_data = []
    for ticket in tickets:
        ticket_data.append({
            "ticket_id": ticket.ticket_id,
            "title": ticket.title,
            "category": ticket.category.value,
            "priority": ticket.priority.value,
            "status": ticket.status.value,
            "reporter_name": ticket.reporter_name,
            "reporter_phone": ticket.reporter_phone,
            "assignee": ticket.assignee.name if ticket.assignee else None,
            "team": ticket.team,
            "created_at": ticket.created_at.isoformat(),
            "updated_at": ticket.updated_at.isoformat() if ticket.updated_at else None,
            "sla_deadline": ticket.sla_deadline.isoformat() if ticket.sla_deadline else None,
            "resolution_notes": ticket.resolution_notes
        })
    
    if format == "csv":
        # For CSV format, you might want to use a proper CSV library
        # For now, returning JSON with a note
        return {
            "format": "json",
            "note": "CSV export would require additional CSV processing",
            "data": ticket_data,
            "count": len(ticket_data)
        }
    
    return {
        "format": "json",
        "data": ticket_data,
        "count": len(ticket_data),
        "exported_at": datetime.utcnow().isoformat()
    }
```

---

## Testing Implementation

### Step 15: Testing Setup

#### Test Configuration (`app/tests/conftest.py`)
```python
import pytest
import asyncio
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.core.database import get_db, Base
from app.models import user, message, ticket, workflow
from app.core.security import get_password_hash

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    poolclass=StaticPool,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client() -> Generator:
    """Create a test client"""
    with TestClient(app) as c:
        yield c

@pytest.fixture
def test_user(db_session):
    """Create a test user"""
    from app.models.user import User, UserRole
    user = User(
        name="Test User",
        email="test@example.com",
        hashed_password=get_password_hash("testpassword"),
        phone="+1234567890",
        role=UserRole.AGENT,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def admin_user(db_session):
    """Create an admin test user"""
    from app.models.user import User, UserRole
    user = User(
        name="Admin User",
        email="admin@example.com",
        hashed_password=get_password_hash("adminpassword"),
        phone="+1234567891",
        role=UserRole.ADMIN,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def auth_headers(client, test_user):
    """Get authentication headers for test user"""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": test_user.email, "password": "testpassword"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def admin_auth_headers(client, admin_user):
    """Get authentication headers for admin user"""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": admin_user.email, "password": "adminpassword"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def sample_message(db_session):
    """Create a sample WhatsApp message"""
    from app.models.message import Message, MessageStatus
    message = Message(
        whatsapp_id="test_message_123",
        sender_phone="+1234567890",
        sender_name="Test User",
        content="My laptop is not working. It shows a blue screen error.",
        message_type="text",
        timestamp=datetime.utcnow(),
        status=MessageStatus.RECEIVED
    )
    db_session.add(message)
    db_session.commit()
    db_session.refresh(message)
    return message

@pytest.fixture
def sample_ticket(db_session, test_user):
    """Create a sample ticket"""
    from app.models.ticket import Ticket, TicketCategory, TicketPriority, TicketStatus
    from datetime import datetime, timedelta
    
    ticket = Ticket(
        ticket_id="2025-08-11-0001",
        title="Laptop Blue Screen Error",
        description="User reports laptop showing blue screen error",
        category=TicketCategory.HARDWARE,
        priority=TicketPriority.HIGH,
        status=TicketStatus.NEW,
        reporter_name="Test User",
        reporter_phone="+1234567890",
        assignee_id=test_user.id,
        sla_deadline=datetime.utcnow() + timedelta(hours=24)
    )
    db_session.add(ticket)
    db_session.commit()
    db_session.refresh(ticket)
    return ticket
```

#### API Tests (`app/tests/test_api/test_tickets.py`)
```python
import pytest
from datetime import datetime
from fastapi.testclient import TestClient

def test_get_tickets(client: TestClient, auth_headers: dict, sample_ticket):
    """Test getting tickets list"""
    response = client.get("/api/v1/tickets/", headers=auth_headers)
    
    assert response.status_code == 200
    tickets = response.json()
    assert len(tickets) >= 1
    assert tickets[0]["ticket_id"] == sample_ticket.ticket_id

def test_create_ticket(client: TestClient, auth_headers: dict):
    """Test creating a new ticket"""
    ticket_data = {
        "title": "Test Ticket",
        "description": "This is a test ticket",
        "category": "software",
        "priority": "medium",
        "reporter_name": "Test Reporter",
        "reporter_phone": "+1234567890",
        "tags": ["test", "api"]
    }
    
    response = client.post("/api/v1/tickets/", json=ticket_data, headers=auth_headers)
    
    assert response.status_code == 200
    ticket = response.json()
    assert ticket["title"] == ticket_data["title"]
    assert ticket["category"] == ticket_data["category"]
    assert "ticket_id" in ticket

def test_get_single_ticket(client: TestClient, auth_headers: dict, sample_ticket):
    """Test getting a single ticket"""
    response = client.get(f"/api/v1/tickets/{sample_ticket.ticket_id}", headers=auth_headers)
    
    assert response.status_code == 200
    ticket = response.json()
    assert ticket["ticket_id"] == sample_ticket.ticket_id
    assert ticket["title"] == sample_ticket.title

def test_update_ticket(client: TestClient, auth_headers: dict, sample_ticket):
    """Test updating a ticket"""
    update_data = {
        "status": "in_progress",
        "resolution_notes": "Working on this issue"
    }
    
    response = client.put(
        f"/api/v1/tickets/{sample_ticket.ticket_id}", 
        json=update_data, 
        headers=auth_headers
    )
    
    assert response.status_code == 200
    ticket = response.json()
    assert ticket["status"] == "in_progress"
    assert ticket["resolution_notes"] == "Working on this issue"

def test_delete_ticket(client: TestClient, auth_headers: dict, sample_ticket):
    """Test deleting/archiving a ticket"""
    response = client.delete(f"/api/v1/tickets/{sample_ticket.ticket_id}", headers=auth_headers)
    
    assert response.status_code == 200
    assert "archived successfully" in response.json()["message"]

def test_get_ticket_not_found(client: TestClient, auth_headers: dict):
    """Test getting a non-existent ticket"""
    response = client.get("/api/v1/tickets/nonexistent-ticket", headers=auth_headers)
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]

def test_tickets_pagination(client: TestClient, auth_headers: dict, db_session):
    """Test ticket pagination"""
    # Create multiple tickets for pagination test
    from app.models.ticket import Ticket, TicketCategory, TicketPriority
    
    for i in range(5):
        ticket = Ticket(
            ticket_id=f"2025-08-11-{i:04d}",
            title=f"Test Ticket {i}",
            description=f"Description for ticket {i}",
            category=TicketCategory.SOFTWARE,
            priority=TicketPriority.MEDIUM,
            reporter_name="Test User",
            reporter_phone="+1234567890"
        )
        db_session.add(ticket)
    
    db_session.commit()
    
    # Test pagination
    response = client.get("/api/v1/tickets/?skip=0&limit=3", headers=auth_headers)
    assert response.status_code == 200
    tickets = response.json()
    assert len(tickets) <= 3

def test_tickets_filtering(client: TestClient, auth_headers: dict, db_session):
    """Test ticket filtering"""
    # Create tickets with different categories
    from app.models.ticket import Ticket, TicketCategory, TicketPriority
    
    hardware_ticket = Ticket(
        ticket_id="2025-08-11-HW01",
        title="Hardware Issue",
        description="Hardware problem",
        category=TicketCategory.HARDWARE,
        priority=TicketPriority.HIGH,
        reporter_name="Test User",
        reporter_phone="+1234567890"
    )
    
    software_ticket = Ticket(
        ticket_id="2025-08-11-SW01",
        title="Software Issue",
        description="Software problem",
        category=TicketCategory.SOFTWARE,
        priority=TicketPriority.MEDIUM,
        reporter_name="Test User",
        reporter_phone="+1234567890"
    )
    
    db_session.add_all([hardware_ticket, software_ticket])
    db_session.commit()
    
    # Test category filtering
    response = client.get("/api/v1/tickets/?category=hardware", headers=auth_headers)
    assert response.status_code == 200
    tickets = response.json()
    
    # Should only return hardware tickets
    for ticket in tickets:
        assert ticket["category"] == "hardware"

def test_unauthorized_access(client: TestClient):
    """Test access without authentication"""
    response = client.get("/api/v1/tickets/")
    assert response.status_code == 401
```

---

## Deployment Setup

### Step 16: Docker and Deployment

#### Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY ./app /app/app
COPY ./alembic /app/alembic
COPY ./alembic.ini /app/
COPY ./scripts /app/scripts

# Make scripts executable
RUN chmod +x /app/scripts/*.sh

# Create non-root user
RUN useradd --create-home --shell /bin/bash app
RUN chown -R app:app /app
USER app

# Default command
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Docker Compose (`docker-compose.yml`)
```yaml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@db:5432/${POSTGRES_DB}
      - REDIS_URL=redis://redis:6379/0
    env_file:
      - .env
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - ./app:/app/app
      - ./alembic:/app/alembic
    command: >
      sh -c "
        alembic upgrade head &&
        uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
      "

  worker:
    build: .
    environment:
      - DATABASE_URL=postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@db:5432/${POSTGRES_DB}
      - REDIS_URL=redis://redis:6379/0
    env_file:
      - .env
    depends_on:
      - db
      - redis
    command: celery -A app.worker worker --loglevel=info

volumes:
  postgres_data:
  redis_data:
```

#### Production Deployment Script (`scripts/deploy.sh`)
```bash
#!/bin/bash

set -e

echo "Starting deployment..."

# Build and tag the image
docker build -t tvs-backend:latest .

# Stop existing containers
docker-compose down

# Start services
docker-compose up -d

# Wait for services to be ready
echo "Waiting for services to be ready..."
sleep 30

# Run database migrations
docker-compose exec backend alembic upgrade head

# Verify deployment
echo "Verifying deployment..."
if docker-compose exec backend curl -f http://localhost:8000/health; then
    echo "Deployment successful!"
else
    echo "Deployment failed!"
    exit 1
fi
```

#### Development Setup Script (`scripts/setup-dev.sh`)
```bash
#!/bin/bash

set -e

echo "Setting up development environment..."

# Create virtual environment
python -m venv venv

# Activate virtual environment (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup pre-commit hooks (optional)
pre-commit install

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file - please update with your configuration"
fi

# Start development services
docker-compose -f docker-compose.dev.yml up -d db redis

# Wait for database
echo "Waiting for database..."
sleep 10

# Run migrations
alembic upgrade head

echo "Development environment ready!"
echo "Run 'uvicorn app.main:app --reload' to start the development server"
```

#### Development Docker Compose (`docker-compose.dev.yml`)
```yaml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_USER: tvs_user
      POSTGRES_PASSWORD: tvs_password
      POSTGRES_DB: tvs_dev
    volumes:
      - postgres_dev_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_dev_data:/data

volumes:
  postgres_dev_data:
  redis_dev_data:
```

---

## Final Implementation Checklist

### Step 17: Implementation Checklist

#### Phase 1: Foundation ✅
- [ ] Set up development environment
- [ ] Install dependencies and create project structure
- [ ] Configure database (PostgreSQL) and Redis
- [ ] Set up environment variables
- [ ] Create base models and database schema
- [ ] Implement database migrations with Alembic
- [ ] Set up FastAPI application structure

#### Phase 2: Core API Development ✅
- [ ] Implement authentication system (JWT)
- [ ] Create user management endpoints
- [ ] Implement ticket CRUD operations
- [ ] Set up WhatsApp webhook endpoints
- [ ] Create API route structure
- [ ] Implement request/response models with Pydantic
- [ ] Add input validation and error handling

#### Phase 3: AI Integration ✅
- [ ] Set up Google Gemini API integration
- [ ] Implement message analysis service
- [ ] Create issue classification logic
- [ ] Build priority determination system
- [ ] Implement ticket generation from AI analysis
- [ ] Add confidence scoring
- [ ] Create fallback mechanisms for AI failures

#### Phase 4: Workflow Implementation ✅
- [ ] Implement LangGraph workflow engine
- [ ] Create message processing pipeline
- [ ] Build workflow state management
- [ ] Implement conditional routing logic
- [ ] Add error handling and retry mechanisms
- [ ] Create workflow execution tracking

#### Phase 5: Services and Business Logic ✅
- [ ] Implement WhatsApp service for notifications
- [ ] Create ticket service for business logic
- [ ] Build analytics and reporting endpoints
- [ ] Implement SLA tracking
- [ ] Add team assignment logic
- [ ] Create notification system

#### Phase 6: Testing ✅
- [ ] Set up testing framework (pytest)
- [ ] Create test database configuration
- [ ] Write unit tests for services
- [ ] Implement API endpoint tests
- [ ] Add integration tests
- [ ] Create test fixtures and utilities

#### Phase 7: Deployment ✅
- [ ] Create Dockerfile for containerization
- [ ] Set up Docker Compose for development
- [ ] Create production deployment configuration
- [ ] Implement health check endpoints
- [ ] Add monitoring and logging
- [ ] Create deployment scripts

### Environment Variables Checklist
```env
# Required Environment Variables
DATABASE_URL=postgresql://username:password@localhost:5432/tvs_db
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-here
GOOGLE_AI_API_KEY=your-gemini-api-key
WHATSAPP_ACCESS_TOKEN=your-whatsapp-token
WHATSAPP_PHONE_NUMBER_ID=your-phone-number-id
WHATSAPP_WEBHOOK_VERIFY_TOKEN=your-webhook-verify-token
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=False
```

### Final Notes

1. **Security**: Ensure all environment variables are properly secured in production
2. **Monitoring**: Consider adding application monitoring (e.g., Sentry for error tracking)
3. **Logging**: Implement structured logging for better debugging
4. **Documentation**: Keep API documentation updated using FastAPI's automatic docs
5. **Performance**: Monitor API response times and optimize database queries
6. **Scalability**: Consider implementing caching strategies for frequently accessed data
7. **Backup**: Set up regular database backups in production
8. **Testing**: Run tests regularly and maintain good test coverage

This completes the comprehensive backend implementation requirements document. The system is designed to be scalable, maintainable, and follows best practices for FastAPI development.
```

This completes the core backend implementation requirements with AI integration, WhatsApp service, and LangGraph workflow. 

give me complete series of prompts how to build this from scratch step by step

