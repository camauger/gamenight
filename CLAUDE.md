# Claude Code Documentation for GameNight

This document provides guidance for working with Claude Code on the GameNight backend API project.

## Project Overview

GameNight is a Flask-based REST API for managing tabletop gaming sessions. The project features:

- JWT-based authentication system
- Game session CRUD operations with pagination
- SQLAlchemy ORM for database operations
- Comprehensive test suite (90%+ coverage, 86 tests)
- Security-first design with input validation

## Project Architecture

### Core Files

| File | Purpose | Key Functions |
|------|---------|---------------|
| `app.py` | Application factory, configuration, CORS setup | `create_app()` |
| `models.py` | Database models (User, GameSession) | User password hashing, model definitions |
| `auth.py` | Authentication routes and JWT handling | `/register`, `/login`, token generation |
| `routes.py` | Game session API endpoints | CRUD operations, pagination |
| `sessions.py` | Database seeding and sample data | `seed_database()` |

### Test Files

| File | Purpose | Coverage |
|------|---------|----------|
| `tests/conftest.py` | Pytest fixtures and test configuration | App, client, DB setup |
| `tests/test_models.py` | Database model tests | 54 tests |
| `tests/test_auth.py` | Authentication flow tests | 33 tests |
| `tests/test_routes.py` | API endpoint tests | 22 tests |

### Database Schema

**User Model** (`models.py:9-35`)
- `id`: Primary key
- `username`: Unique, validated (3-50 chars, alphanumeric)
- `password_hash`: bcrypt hashed password
- Methods: `set_password()`, `check_password()`

**GameSession Model** (`models.py:38-49`)
- `id`: Primary key
- `title`: Required (1-200 chars)
- `date`: DateTime field (ISO 8601 format)
- `description`: Optional text (max 1000 chars)

## Development Workflow with Claude

### Setting Up Development Environment

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp env.example .env
# Edit .env with your JWT_SECRET_KEY

# Initialize database
python app.py
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_auth.py -v

# Run tests matching keyword
pytest -k "password"

# Stop on first failure (useful for debugging)
pytest -x
```

### Common Development Tasks

#### Adding a New API Endpoint

1. Define route in `routes.py`
2. Add input validation
3. Implement business logic
4. Add error handling with try/except
5. Return appropriate JSON response
6. Write tests in `tests/test_routes.py`
7. Run tests: `pytest tests/test_routes.py -v`

#### Adding a New Model Field

1. Update model in `models.py`
2. Update serialization method
3. Update validation in routes
4. Update tests in `tests/test_models.py`
5. Consider migration (if using production DB)
6. Run full test suite: `pytest`

#### Modifying Authentication

1. Update logic in `auth.py`
2. Update validation rules
3. Update tests in `tests/test_auth.py`
4. Test JWT token generation/validation
5. Verify security implications

### Code Patterns and Best Practices

#### Error Handling Pattern

```python
try:
    # Database operations
    db.session.add(object)
    db.session.commit()
    return jsonify({"message": "Success"}), 201
except Exception as e:
    db.session.rollback()
    return jsonify({"error": "Operation failed"}), 500
```

#### Authentication Required Pattern

```python
from flask_jwt_extended import jwt_required, get_jwt_identity

@app.route('/protected')
@jwt_required()
def protected():
    user_id = get_jwt_identity()
    # Implementation
```

#### Input Validation Pattern

```python
# Validate required fields
if not data.get('field'):
    return jsonify({"error": "Field is required"}), 400

# Validate field length
if len(data['field']) > MAX_LENGTH:
    return jsonify({"error": "Field too long"}), 400

# Validate format
if not re.match(r'^[a-zA-Z0-9_]+$', data['field']):
    return jsonify({"error": "Invalid format"}), 400
```

#### Pagination Pattern

```python
page = request.args.get('page', 1, type=int)
per_page = min(request.args.get('per_page', 20, type=int), 100)

pagination = Model.query.paginate(
    page=page,
    per_page=per_page,
    error_out=False
)

return jsonify({
    "items": [item.to_dict() for item in pagination.items],
    "pagination": {
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total": pagination.total,
        "pages": pagination.pages,
        "has_next": pagination.has_next,
        "has_prev": pagination.has_prev
    }
})
```

## Testing Guidelines

### Test Structure

Tests follow this pattern:
1. **Arrange**: Set up test data and fixtures
2. **Act**: Execute the function/endpoint being tested
3. **Assert**: Verify expected outcomes

### Key Test Fixtures (from `conftest.py`)

- `app`: Flask application instance with test config
- `client`: Test client for making HTTP requests
- `auth_headers`: JWT authentication headers
- `sample_user`: Pre-created user for testing
- `sample_session`: Pre-created game session for testing

### Running Tests Efficiently

```bash
# Quick validation (runs fast tests first)
pytest tests/test_models.py tests/test_auth.py tests/test_routes.py

# Coverage threshold enforcement
pytest --cov=. --cov-fail-under=85

# Generate HTML coverage report
pytest --cov=. --cov-report=html && open htmlcov/index.html
```

### What to Test

- **Authentication**: Registration, login, token validation, edge cases
- **Models**: CRUD operations, constraints, relationships, validation
- **Routes**: HTTP methods, status codes, response format, authentication requirements
- **Edge Cases**: Empty inputs, invalid data, boundary conditions
- **Security**: SQL injection attempts, XSS, authentication bypass attempts

## Security Considerations

### Current Security Features

- JWT tokens for stateless authentication
- Password hashing with werkzeug (pbkdf2:sha256)
- Input validation on all endpoints
- Password strength requirements (8+ chars, upper/lower/digit)
- CORS configuration
- SQL injection protection via SQLAlchemy ORM
- Transaction rollback on errors

### Security Checklist for Changes

- [ ] Validate all user inputs
- [ ] Use parameterized queries (ORM handles this)
- [ ] Never store passwords in plaintext
- [ ] Return generic error messages (don't leak implementation details)
- [ ] Require authentication for sensitive operations
- [ ] Validate JWT tokens on protected endpoints
- [ ] Use HTTPS in production
- [ ] Set strong JWT_SECRET_KEY
- [ ] Consider rate limiting for production

## Common Issues and Solutions

### Database Issues

**Problem**: Database locked or corrupted
```bash
# Solution: Reset database
rm instance/tabletop.db
python app.py
python sessions.py  # Re-seed if needed
```

### Test Failures

**Problem**: Tests fail due to database state
```bash
# Solution: Each test uses isolated database (conftest.py handles this)
# If issues persist, check conftest.py fixture setup
```

### CORS Issues

**Problem**: Frontend can't connect
```bash
# Solution: Update CORS_ORIGINS in .env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### JWT Issues

**Problem**: Invalid token errors
```bash
# Solution: Ensure JWT_SECRET_KEY is consistent
# Generate new key if needed:
python -c "import secrets; print(secrets.token_hex(32))"
```

## Working with Claude Code

### Effective Prompts

**Good Prompts**:
- "Add a new endpoint for updating game session status"
- "Add input validation for date field to prevent past dates"
- "Write tests for the new status update endpoint"
- "Refactor the pagination logic into a helper function"

**Less Effective Prompts**:
- "Fix everything" (too vague)
- "Make it better" (unclear objectives)
- "Add features" (no specific requirements)

### Providing Context

When asking Claude to modify code:
1. Specify the file(s) involved
2. Describe the expected behavior
3. Mention any constraints (e.g., "maintain backward compatibility")
4. Reference related tests that should pass

### Review Checklist

After Claude makes changes:
- [ ] Run full test suite: `pytest`
- [ ] Check coverage: `pytest --cov=.`
- [ ] Review security implications
- [ ] Verify error handling
- [ ] Test manually with curl or Postman
- [ ] Check git diff for unexpected changes

## Git Workflow

```bash
# Check current status
git status

# Create feature branch
git checkout -b feature/your-feature-name

# Make changes with Claude
# ...

# Run tests
pytest

# Stage changes
git add .

# Commit with descriptive message
git commit -m "Add feature: description"

# Push to remote
git push -u origin feature/your-feature-name
```

## API Testing Examples

### Register User

```bash
curl -X POST http://127.0.0.1:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "SecurePass123"}'
```

### Login

```bash
curl -X POST http://127.0.0.1:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "SecurePass123"}'
```

### Create Session (Authenticated)

```bash
TOKEN="your_jwt_token_here"
curl -X POST http://127.0.0.1:5000/api/sessions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"title": "Game Night", "date": "2025-12-01T19:00:00", "description": "Fun times"}'
```

### Get Sessions with Pagination

```bash
curl "http://127.0.0.1:5000/api/sessions?page=1&per_page=10"
```

## Environment Variables

Required variables in `.env`:

```bash
# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True

# Security
JWT_SECRET_KEY=your-secret-key-here

# Database (optional, defaults to SQLite)
DATABASE_URL=sqlite:///instance/tabletop.db

# CORS (comma-separated origins)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

## Resources

### Documentation Files

- `README.md` - Setup and API reference
- `TESTING_GUIDE.md` - Comprehensive testing documentation
- `TESTING_IMPLEMENTATION_SUMMARY.md` - Testing implementation details
- `SETUP_AND_TEST.md` - Step-by-step testing guide
- `PHASE1_CHANGES_SUMMARY.md` - Initial refactoring details
- `DOCUMENTATION_SUMMARY.md` - Documentation overview

### External Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Flask-JWT-Extended](https://flask-jwt-extended.readthedocs.io/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Flask Testing](https://flask.palletsprojects.com/en/latest/testing/)

## Quick Reference

### Dependencies

- Flask 3.0.0 - Web framework
- SQLAlchemy - ORM
- Flask-JWT-Extended - JWT authentication
- Flask-CORS - CORS handling
- pytest - Testing framework
- python-dotenv - Environment variable management

### Port Configuration

- Development server: `http://127.0.0.1:5000`
- Test server: Uses random available port
- Production: Configure with Gunicorn

### Database Location

- Development: `instance/tabletop.db`
- Test: In-memory SQLite database
- Production: Configure via `DATABASE_URL`

---

**Last Updated**: 2025-11-20
**Project Version**: Phase 1 Complete
**Test Coverage**: 90.85%
