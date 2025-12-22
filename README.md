# 🚗 Online Car Shopping Platform

> A production-grade, full-stack car marketplace application with enterprise-level authentication, advanced search capabilities, and comprehensive vehicle management.

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.0-green.svg)](https://www.djangoproject.com/)
[![React](https://img.shields.io/badge/React-18-blue.svg)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-blue.svg)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue.svg)](https://www.postgresql.org/)

## 🌐 Live Deployment

- **Backend API**: [http://13.53.73.97:8009](http://13.53.73.97:8009)
- **Frontend App**: [http://13.53.73.97:8013](http://13.53.73.97:8013)
- **Admin Panel**: [http://13.53.73.97:8009/admin](http://13.53.73.97:8009/admin)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Backend Architecture](#-backend-architecture)
- [Frontend Architecture](#-frontend-architecture)
- [Key Features](#-key-features)
- [Tech Stack](#-tech-stack)
- [Security Features](#-security-features)
- [Performance Optimizations](#-performance-optimizations)
- [DevOps & Deployment](#-devops--deployment)
- [API Documentation](#-api-documentation)

---

## 🎯 Overview

A comprehensive car marketplace platform featuring:
- 🔐 **Enterprise-grade authentication** with JWT, MFA, and Redis-backed OTP
- 🚙 **Advanced vehicle management** with 30+ technical specifications
- 🔍 **Intelligent search** using PostgreSQL trigram similarity
- 💖 **User engagement** through favourites and personalized listings
- 📱 **Responsive design** optimized for all devices
- 🎨 **Beautiful admin interface** powered by Django Unfold
- 🚀 **Production-ready** with Docker, CI/CD, and VPS deployment

---

## 🏗️ Backend Architecture

### Core Technologies

```python
# Django 6.0 (Latest) with Python 3.13
# Django REST Framework 3.16.1
# PostgreSQL 16 with pg_trgm extension
# Redis 7 for caching & OTP storage
# Celery 5.5.3 for async tasks
# Gunicorn 23.0.0 for production server
```

### 🔐 Authentication System

#### **JWT Token Management**
- ✅ Custom JWT implementation with `PyJWT`
- ✅ Dual-token system (Access: 15 days, Refresh: 60 days)
- ✅ Automatic token rotation with blacklisting
- ✅ UUID-based JTI for unique token identification
- ✅ Redis-backed token blacklist for instant revocation
- ✅ Issued token tracking with expiration management

```python
# Key Features:
JWT_SECRET = SECRET_KEY
JWT_ALGORITHM = "HS256"
JWT_ACCESS_LIFETIME = timedelta(days=15)
JWT_REFRESH_LIFETIME = timedelta(days=60)
JWT_REFRESH_ROTATE = True  # Auto-rotate on refresh
```

#### **Multi-Factor Authentication (MFA)**
- ✅ OTP generation with cryptographic hashing
- ✅ Redis-based OTP storage with TTL (5 minutes)
- ✅ Maximum attempt counter (5 attempts)
- ✅ Automatic code expiration
- ✅ Beautiful email templates (HTML + plain text)

```python
# OTP Implementation:
OTP_LEN = 6
TTL_SECONDS = 300
MAX_ATTEMPTS = 5
# Stored in Redis with automatic cleanup
```

#### **Email Verification Flows**
1. **Registration Flow**
   - User submits registration → OTP sent to email
   - User verifies OTP → Account activated + Auto-login

2. **Login Flow**
   - Standard: Email + Password → Instant login
   - MFA Enabled: Email + Password → OTP sent → Verify OTP → Login

3. **Password Reset Flow**
   - Request reset → OTP sent → Verify OTP → UID/Token generated → New password set

4. **Email Change Flow**
   - Request change → OTP sent to NEW email → Verify → Email updated

5. **Invitation System**
   - Admin creates user → Invitation email with UID/Token link
   - User sets initial password → Account activated

#### **Session Management**
- ✅ Logout single device (blacklists access + refresh tokens)
- ✅ Logout all devices (revokes all refresh tokens)
- ✅ Automatic token cleanup on account deletion

### 🚗 Vehicle Management System

#### **Car Model** (30+ Fields)
```python
# Basic Information
- make, model, year
- category (ForeignKey to CarCategory)
- condition (Excellent, Very Good, Good, Fair, Poor)
- price, currency
- description

# Technical Specifications
- mileage (kilometers)
- fuel_type (Gasoline, Diesel, Electric, Hybrid, etc.)
- transmission (Manual, Automatic, CVT, Semi-Automatic)
- drive_type (FWD, RWD, AWD, 4WD)
- engine_size, horsepower, torque, cylinders

# Physical Attributes
- seats, doors, color
- vin (Vehicle Identification Number)
- registration_number

# Features & Amenities (ManyToMany)
- Built-in features (system-defined)
- Custom features (user-created)

# Metadata
- views_count (tracking)
- is_featured (highlighting)
- seller (ForeignKey to User)
- photos (OneToMany with CarPhoto)
```

#### **Advanced Search & Filtering**

**PostgreSQL Trigram Similarity**
```python
# Enabled pg_trgm extension
CREATE EXTENSION IF NOT EXISTS pg_trgm;

# Search with similarity scoring
queryset.annotate(
    similarity=TrigramSimilarity("make", query) +
               TrigramSimilarity("model", query) +
               TrigramSimilarity("description", query)
).filter(
    Q(similarity__gt=0.1) | Q(make__icontains=query) | ...
).order_by("-similarity", "-created_at")
```

**Comprehensive Filters** (django-filter)
- ✅ Make/Model (case-insensitive contains)
- ✅ Year range (min/max)
- ✅ Price range (min/max)
- ✅ Mileage range (min/max)
- ✅ Fuel type, Transmission, Drive type
- ✅ Condition
- ✅ Category (by ID or slug)
- ✅ Torque, Horsepower, Engine size ranges
- ✅ Seats range
- ✅ Color search
- ✅ Features (by ID)
- ✅ Seller (by ID)
- ✅ Is Featured flag

**Ordering Options**
- Price (ascending/descending)
- Year (newest/oldest)
- Mileage (lowest/highest)
- Created date (newest/oldest)
- Views count (most/least viewed)

#### **Listing Management**
```python
# Listing Status Flow
DRAFT → PUBLISHED → SOLD | DISABLED

# Features:
- Automatic timestamp tracking (published_at, sold_at)
- Override contact information (phone, email)
- Only published listings visible to public
- Owners can see their draft listings
```

#### **Photo Management**
- ✅ Multiple photos per car
- ✅ Primary photo designation (automatic enforcement)
- ✅ Manual ordering capability
- ✅ Validation: JPG, JPEG, PNG, WEBP (max 8MB)
- ✅ **Django Cleanup**: Automatic deletion of orphaned files
- ✅ Unique file paths with timestamps + UUID

```python
# Automatic file cleanup on model deletion/update
INSTALLED_APPS = [
    'django_cleanup.apps.CleanupConfig',  # Must be last
]
```

#### **Categories & Features**
- ✅ Pre-defined categories with icons/emojis
- ✅ Built-in features (system-managed)
- ✅ Custom features (user-created with slug generation)
- ✅ Feature usage tracking

#### **Favourites System**
- ✅ User can favourite multiple cars
- ✅ Toggle favourite status
- ✅ Unique constraint (user + car)
- ✅ Optimized queries with indexes

### 👥 User Management

#### **User Model**
```python
# Custom User with AbstractUser
- email (unique, used as USERNAME_FIELD)
- first_name, last_name, middle_name
- email_verified (email confirmation)
- must_set_password (invitation flag)
- mfa_enabled (2FA toggle)
- role (Guest, User, Manager, Admin)
- is_active (soft delete)
```

#### **User Profile**
- ✅ One-to-one with User
- ✅ Profile photo upload with validation
- ✅ Birth date, Phone number (unique when set)
- ✅ Interface language preference
- ✅ Auto-created via Django signals

#### **Rate Limiting**
```python
# Throttle sensitive endpoints
"anon": "20/min",
"user": "50/min",
"auth_login": "10/min",
"auth_verify_registration": "6/min",
"auth_verify_password_reset": "6/min",
```

### 📊 Admin Interface - Django Unfold

#### **Stunning Visual Design**
- ✅ Custom purple gradient theme
- ✅ Material Design icons
- ✅ Dashboard with live statistics
- ✅ Organized sidebar navigation
- ✅ Search in sidebar
- ✅ Dark mode support
- ✅ Custom login background

#### **Enhanced Car Admin**
```python
# Custom displays with HTML formatting
- car_showcase (photo + make/model + year)
- price_display (colored based on value)
- specs_summary (fuel type, transmission, mileage badges)
- condition_badge (color-coded)
- engagement_metrics (views + favourites)
- seller_info (avatar + name)
- status_indicators (featured, listing status, photo count)

# Bulk Actions
- Mark as featured / Remove featured
- Reset view count
```

#### **User Admin**
```python
# Advanced user management
- user_card (photo + name + ID)
- email_with_verification (verified indicator)
- role_badge (colored by role)
- status_indicators (active, MFA, password status)
- last_login_display (human-readable)

# Custom User Creation
- Let user set password (invitation email)
- OR Admin sets password directly
- Beautiful password setup form
```

#### **Listing Admin**
```python
# Listing management
- listing_showcase (car photo + details)
- status_badge (gradient badges)
- seller_card (avatar + info)
- dates_timeline (created, published, sold)
- contact_info (phone, email overrides)

# Bulk Actions
- Publish listings
- Mark as sold
- Disable listings
- Revert to draft
```

#### **Dynamic Badges**
- ✅ Active user count in sidebar
- ✅ Total cars count
- ✅ Active listings count (published)
- ✅ Environment indicator (Dev/Staging/Prod)

### 📧 Email System - Celery + Redis

#### **Beautiful Email Templates**
- ✅ HTML emails with gradient headers
- ✅ Responsive design
- ✅ Plain text fallback
- ✅ Branded with logo/colors
- ✅ Russian language support

**Email Types:**
1. **Registration Verification** (Purple gradient)
2. **Password Reset** (Orange/Red gradient)
3. **Email Change** (Cyan/Blue gradient)
4. **Invitation** (Green gradient)
5. **MFA/OTP Code** (Purple gradient)

#### **Async Processing**
```python
# Celery worker with Redis broker
CELERY_BROKER_URL = redis://redis:6379/0
CELERY_RESULT_BACKEND = redis://redis:6379/0

# Features:
- Task retries (max 3 attempts)
- Exponential backoff
- Structured logging
```

### 🗄️ Database Design

#### **Optimizations**
```python
# Indexes on frequently queried fields
Car:
  - (make, model)
  - year, price, mileage
  - fuel_type, condition, category, seller

Favourite:
  - user_id, car_id
  - Unique constraint: (user, car)

Listing:
  - status, seller, published_at

User:
  - (role, is_active)
  - (email, first_name, last_name)
```

#### **Caching Strategy**
```python
# Django Redis Cache
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://redis:6379/2",
    }
}

# Use cases:
- OTP storage (TTL-based)
- Token blacklist
- Session data
```

### 📝 Logging System

#### **Database Logger**
```python
# Custom handler logs to database
class DatabaseHandler(logging.Handler):
    # Stores: timestamp, level, logger_name, message, 
    #         pathname, line_no, exception
    
# Log levels:
- INFO: App events, user actions
- WARNING: Client errors (400s)
- ERROR: Server errors (500s)
```

#### **Multi-destination Logging**
- Console (WARNING+)
- File (INFO+): `app.log`
- Database (INFO+): `Logs` table
- Structured JSON format

### 🛠️ Development Tools

#### **Code Quality**
```python
# Pre-commit hooks
- black (code formatting, line-length=100)
- isort (import sorting)
- flake8 (linting)
- trailing whitespace removal
- end-of-file fixer
```

#### **Testing**
```python
# pytest + pytest-django
- Authentication tests (login, MFA, tokens)
- Registration flow tests
- Password reset tests
- Email change tests
- Profile management tests
- Account deletion tests
- Throttling tests

# Test configuration
- SQLite in-memory database
- Local memory cache
- Celery eager mode (synchronous)
- Email backend: locmem
```

### 📚 API Documentation

#### **drf-spectacular**
- ✅ OpenAPI 3.0 schema
- ✅ Interactive Swagger UI at `/`
- ✅ Schema endpoint at `/schema/`
- ✅ Automatic endpoint documentation
- ✅ Request/response examples
- ✅ Bearer token authentication

**Features:**
- Persistent authorization
- Organized by tags (Auth, User, Cars, Categories, Features, Listings, Favourites)
- Security schemes configuration

---

## 💻 Frontend Architecture

### Core Technologies

```typescript
// React 18 with TypeScript
// React Router v6 (client-side routing)
// Tailwind CSS (utility-first styling)
// Radix UI (accessible components)
// Axios (HTTP client)
// Lucide React (icons)
```

### 🎨 Pages & Routes

#### **Public Pages**
1. **Home Page** (`/`)
   - Hero section with search
   - Featured cars showcase
   - Latest listings grid
   - Category browsing

2. **Search Page** (`/search`)
   - Advanced filtering sidebar
   - Real-time filter application
   - Sorting options
   - Results grid with pagination

3. **Cars Listing** (`/cars`)
   - All published cars
   - Filter by category
   - Price/year/mileage filters

4. **Car Detail** (`/car/:id`)
   - Full car specifications
   - Photo gallery
   - Seller contact info
   - Favourite toggle
   - Similar cars suggestions

#### **Authentication Pages**
1. **Auth Page** (`/auth/:mode`)
   - Animated sliding panel design
   - Sign In form
   - Sign Up form
   - Smooth transitions

2. **Verify Registration** (`/auth/verify-registration`)
   - 6-digit OTP input
   - Beautiful OTP component
   - Auto-focus behavior

3. **Verify MFA** (`/auth/verify-mfa`)
   - 2FA code verification
   - Session state management

4. **Forgot Password** (`/auth/forgot-password`)
   - Email input
   - Code request

5. **Verify Password Reset** (`/auth/verify-password-reset`)
   - OTP verification
   - Token generation

6. **Reset Password** (`/auth/reset-password`)
   - New password form
   - Password strength validation

7. **Change Email** (`/auth/change-email`)
   - Two-step process
   - Current email display
   - New email verification

#### **Protected Pages** (Require Authentication)
1. **Profile Page** (`/profile`)
   - User information display
   - Edit profile modal
   - Change email link
   - MFA toggle
   - Logout/Delete account actions

2. **Create Car** (`/cars/create`)
   - Multi-step form
   - Photo upload (multiple)
   - Feature selection
   - Technical specifications
   - Contact information

3. **Edit Car** (`/cars/:id/edit`)
   - Pre-filled form
   - Update capabilities
   - Photo management

4. **My Listings** (`/cars/my-listings`)
   - User's created cars
   - Status filters (draft, published, sold)
   - Quick actions (edit, delete)

5. **Favourites** (`/favourites`)
   - Saved cars list
   - Remove from favourites
   - Quick view/details

### 🧩 Key Components

#### **Authentication Components**
```typescript
// SignInForm: Email + Password with MFA support
// SignUpForm: Registration with validation
// Protected Route: Auth guard wrapper
```

#### **UI Components** (Radix + Tailwind)
- Button (with variants: default, outline, ghost)
- Card (CardHeader, CardContent, CardDescription)
- Input (with validation states)
- InputOTP (beautiful 6-digit input)
- Field (Label, Description, FieldGroup)
- Dialog/Modal
- Toast notifications

#### **Layout Components**
- MainLayout: Header + Sidebar + Content + Footer
- Header: Logo, Search, User menu
- Sidebar: Navigation links
- Footer: Copyright, Links

### 🔄 State Management

#### **Context API**
```typescript
// AuthContext
- user (current user data)
- isAuthenticated (boolean)
- login, logout, register, verifyRegistration
- refreshUser (reload user data)
- Token management (localStorage)

// FavouriteContext
- favourites (user's favourited cars)
- toggleFavourite
- isFavourited (check function)
- Loading states
```

### 🎯 Features

#### **Authentication Flow**
1. User enters credentials
2. If MFA enabled → Navigate to verify-mfa
3. Else → Store tokens → Navigate to home
4. Automatic token refresh
5. Protected routes redirect to signin

#### **Car Management**
1. Create car with photos
2. Auto-save to "draft" status
3. Edit anytime (owner only)
4. Publish/unpublish listing
5. Track views

#### **Favourites**
1. Heart icon on car cards
2. Toggle favourite status
3. Persist in backend
4. View all in dedicated page

#### **Search & Filter**
1. Text search (trigram similarity)
2. Category filter
3. Price range
4. Year range
5. Mileage range
6. Multiple technical filters
7. Real-time results update

### 🎨 Design System

#### **Color Palette**
```css
/* Primary: Blue gradient */
--primary: 220 14% 96%;
--primary-foreground: 220.9 39.3% 11%;

/* Accent: Purple */
--accent: 220 14% 96%;
--accent-foreground: 220.9 39.3% 11%;

/* Gradients */
bg-gradient-to-br from-blue-500 to-indigo-600
bg-gradient-to-br from-purple-500 to-pink-600
```

#### **Typography**
- Font Family: `font-bodyFont` (system fonts)
- Responsive sizing
- Semantic HTML

#### **Responsive Design**
- Mobile-first approach
- Breakpoints: sm, md, lg, xl, 2xl
- Touch-friendly interactions

### 🚀 Performance Optimizations

#### **Code Splitting**
```typescript
// Lazy loading pages
const HomePage = lazy(() => import("@/pages/main/HomePage"))
```

#### **Image Optimization**
- Lazy loading images
- Responsive images
- WebP support

#### **API Optimization**
- Request caching
- Debounced search
- Pagination

---

## 🎯 Key Features Summary

### Backend
✅ JWT authentication with rotation & blacklisting  
✅ MFA/OTP with Redis storage & crypto hashing  
✅ Comprehensive car model (30+ fields)  
✅ PostgreSQL trigram similarity search  
✅ Advanced filtering (15+ filter options)  
✅ Photo management with django-cleanup  
✅ Beautiful Django Unfold admin  
✅ Celery async tasks  
✅ Email templates (HTML + plain text)  
✅ Rate limiting on sensitive endpoints  
✅ Soft delete with data preservation  
✅ Database logging  
✅ OpenAPI documentation  
✅ Pre-commit hooks  
✅ pytest test suite  
✅ Docker containerization  

### Frontend
✅ React 18 with TypeScript  
✅ Protected routes with auth guards  
✅ Context API state management  
✅ Radix UI components  
✅ Tailwind CSS styling  
✅ OTP input component  
✅ Photo upload with preview  
✅ Favourites management  
✅ Advanced search & filtering  
✅ Responsive design  
✅ Toast notifications  
✅ Loading states  
✅ Error handling  

---

## 🔒 Security Features

### Authentication
- ✅ UUID-based token JTI (no sequential IDs)
- ✅ Cryptographic password hashing (PBKDF2)
- ✅ OTP codes hashed before storage
- ✅ Token blacklisting in Redis
- ✅ Automatic token expiration
- ✅ Session tracking
- ✅ Rate limiting per endpoint

### API Security
- ✅ CORS configuration
- ✅ CSRF protection
- ✅ SQL injection prevention (ORM)
- ✅ XSS protection
- ✅ Secure password validation
- ✅ Input sanitization

### Infrastructure
- ✅ Environment variables for secrets
- ✅ Separate database credentials
- ✅ Redis connection security
- ✅ HTTPS ready (reverse proxy)

---

## ⚡ Performance Optimizations

### Database
- ✅ Indexes on frequently queried fields
- ✅ select_related for foreign keys
- ✅ prefetch_related for many-to-many
- ✅ Query optimization in viewsets
- ✅ Database connection pooling ready

### Caching
- ✅ Redis for OTP storage
- ✅ Redis for token blacklist
- ✅ Query result caching potential
- ✅ Static file caching (Whitenoise)

### API
- ✅ Pagination on list endpoints
- ✅ Efficient serializers
- ✅ Lazy loading relations
- ✅ Filtering at database level

### Frontend
- ✅ Code splitting
- ✅ Lazy loading components
- ✅ Debounced search
- ✅ Image optimization
- ✅ Minimal bundle size

---

## 🚀 DevOps & Deployment

### Docker Configuration

```yaml
# Multi-container setup
services:
  - redis (Redis 7)
  - web (Django + Gunicorn)
  - worker (Celery)

# Features:
- Multi-stage builds
- Layer caching
- Health checks
- Volume mounts
- Environment variables
- Network configuration
```

### CI/CD Pipeline

```yaml
# GitHub Actions
CI:
  - Checkout code
  - Setup Python 3.13
  - Install uv (fast package manager)
  - Install dependencies (frozen)
  - Run pytest

CD (on CI success):
  - SSH to VPS
  - Pull latest code
  - Docker compose down
  - Docker compose build
  - Docker compose up -d
  - Auto-migrate database
  - Auto-create superuser
```

### Production Configuration

```bash
# Gunicorn
- Workers: 4
- Threads: 2
- Timeout: 120s
- Port: 8010

# Environment
- DEBUG = False
- SECRET_KEY from .env
- Database: PostgreSQL on host
- Redis: Containerized
- Static files: Whitenoise
- Media files: Volume mount
```

### Deployment Architecture

```
┌─────────────────────────────────────────┐
│          VPS (13.53.73.97)             │
│                                         │
│  ┌─────────┐  ┌──────────┐  ┌────────┐│
│  │  Redis  │  │   Web    │  │ Worker ││
│  │  :6379  │  │  :8010   │  │ Celery ││
│  └────┬────┘  └────┬─────┘  └───┬────┘│
│       │            │             │     │
│       └────────────┴─────────────┘     │
│                    │                   │
│              ┌─────▼──────┐            │
│              │ PostgreSQL │            │
│              │ (Host DB)  │            │
│              └────────────┘            │
│                                         │
│  Frontend: http://13.53.73.97:8013    │
│  Backend:  http://13.53.73.97:8009    │
└─────────────────────────────────────────┘
```

### Monitoring & Logs

```bash
# Application logs
- File: app.log (INFO+)
- Database: Logs table
- Console: WARNING+

# Docker logs
docker compose logs -f web
docker compose logs -f worker

# Celery monitoring
celery -A core inspect active
celery -A core inspect stats
```

---

## 📚 API Documentation

### Base URLs
```
Backend:  http://13.53.73.97:8009
Frontend: http://13.53.73.97:8013
```

### Authentication Endpoints
```
POST /api/accounts/auth/login/
POST /api/accounts/auth/register/
POST /api/accounts/auth/refresh/
POST /api/accounts/auth/verify-registration/
POST /api/accounts/auth/forgot-password/
POST /api/accounts/auth/verify-password-reset/
POST /api/accounts/auth/reset-password/
POST /api/accounts/auth/logout/
POST /api/accounts/auth/logout-of-all-devices/
POST /api/accounts/auth/set-initial-password/
POST /api/accounts/auth/validate-invitation/
```

### User Endpoints
```
GET    /api/accounts/users/profile/
PUT    /api/accounts/users/update-profile/
POST   /api/accounts/users/request-email-change/
POST   /api/accounts/users/confirm-email-change/
DELETE /api/accounts/users/delete-account/
```

### Car Endpoints
```
GET    /api/cars/cars/              # List all cars
GET    /api/cars/cars/{id}/          # Car detail
POST   /api/cars/cars/              # Create car
PUT    /api/cars/cars/{id}/          # Update car
DELETE /api/cars/cars/{id}/          # Delete car
POST   /api/cars/cars/{id}/toggle_favourite/
GET    /api/cars/cars/my_cars/
GET    /api/cars/cars/latest/
```

### Listing Endpoints
```
GET   /api/cars/listings/
GET   /api/cars/listings/{id}/
PATCH /api/cars/listings/{id}/update-status/
PATCH /api/cars/listings/{id}/update-contact/
GET   /api/cars/listings/my_listings/
```

### Category & Feature Endpoints
```
GET /api/cars/categories/
GET /api/cars/categories/{slug}/
GET /api/cars/features/
GET /api/cars/features/builtin/
```

### Favourite Endpoints
```
GET    /api/cars/favourites/
POST   /api/cars/favourites/
DELETE /api/cars/favourites/{id}/
```

---

## 🛠️ Tech Stack Summary

### Backend
| Category | Technology | Version |
|----------|-----------|---------|
| Language | Python | 3.13 |
| Framework | Django | 6.0 |
| API | Django REST Framework | 3.16.1 |
| Database | PostgreSQL | 16 |
| Cache | Redis | 7 |
| Task Queue | Celery | 5.5.3 |
| Server | Gunicorn | 23.0.0 |
| Docs | drf-spectacular | 0.28.0 |
| Admin | django-unfold | 0.71.0 |
| Cleanup | django-cleanup | 9.0.0 |
| Auth | PyJWT | 2.10.1 |

### Frontend
| Category | Technology | Version |
|----------|-----------|---------|
| Language | TypeScript | 5 |
| Framework | React | 18 |
| Router | React Router | v6 |
| Styling | Tailwind CSS | Latest |
| UI Library | Radix UI | Latest |
| HTTP Client | Axios | Latest |
| Icons | Lucide React | Latest |

### DevOps
| Category | Technology |
|----------|-----------|
| Containerization | Docker + Docker Compose |
| CI/CD | GitHub Actions |
| Deployment | VPS (Ubuntu) |
| Process Manager | Gunicorn |
| Reverse Proxy | Nginx (Ready) |
| Package Manager | uv (Backend), npm (Frontend) |

---

## 📈 Project Statistics

```
Backend:
- Python Modules: 100+
- API Endpoints: 40+
- Database Models: 15
- Admin Panels: 6 (Custom styled)
- Test Cases: 20+
- Lines of Code: 10,000+

Frontend:
- TypeScript Files: 50+
- React Components: 40+
- Pages: 15+
- Context Providers: 2
- Lines of Code: 8,000+
```

---

## 🎓 Learning Outcomes

This project demonstrates mastery in:

1. **Full-Stack Development**: End-to-end application development
2. **Authentication & Security**: JWT, MFA, OTP, Token management
3. **Database Design**: Complex relationships, indexing, optimization
4. **API Development**: RESTful design, documentation, versioning
5. **Async Processing**: Celery tasks, Redis queues
6. **DevOps**: Docker, CI/CD, VPS deployment
7. **UI/UX Design**: Responsive, accessible, beautiful interfaces
8. **Testing**: Unit tests, integration tests
9. **Code Quality**: Pre-commit hooks, linting, formatting
10. **Documentation**: Comprehensive README, inline comments

---

## 🚀 Future Enhancements

- [ ] Real-time notifications (WebSockets)
- [ ] Payment integration (Stripe/PayPal)
- [ ] Advanced analytics dashboard
- [ ] Mobile app (React Native)
- [ ] AI-powered car recommendations
- [ ] VIN decoder integration
- [ ] Insurance quotes API
- [ ] Comparison tool
- [ ] Virtual car tours (360° photos)
- [ ] Chatbot for inquiries

---

## 📝 License

This project showcases professional-grade development capabilities and is available for portfolio demonstration purposes.

---

<div align="center">

**Built with ❤️ using Django, React, and modern web technologies**

[View Live Site](http://13.53.73.97:8013) • [API Documentation](http://13.53.73.97:8009) • [Admin Panel](http://13.53.73.97:8009/admin)

</div>