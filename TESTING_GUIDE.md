
# Testing Guide - GameNight Application

Complete guide for running and writing tests for the GameNight backend API.

---

## 📋 Table of Contents

1. [Test Suite Overview](#test-suite-overview)
2. [Installation](#installation)
3. [Running Tests](#running-tests)
4. [Test Coverage](#test-coverage)
5. [Test Structure](#test-structure)
6. [Writing New Tests](#writing-new-tests)
7. [CI/CD Integration](#cicd-integration)

---

## 🎯 Test Suite Overview

### Test Statistics

- **Total Test Files:** 3
- **Test Classes:** 16+
- **Test Functions:** 100+
- **Target Coverage:** 80%+
- **Testing Framework:** pytest

### What's Tested

✅ **Models (`test_models.py`)**
- User model creation and validation
- GameSession model operations
- Database operations and transactions
- Model relationships and constraints

✅ **Authentication (`test_auth.py`)**
- User registration with validation
- Login and JWT token generation
- Password strength requirements
- Username format validation
- Token authentication and authorization

✅ **API Routes (`test_routes.py`)**
- Session CRUD operations
- Pagination functionality
- Input validation
- Authentication requirements
- Error handling

---

## 📦 Installation

### 1. Install Test Dependencies

```bash
# Make sure virtual environment is activated
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install all dependencies including test tools
pip install -r requirements.txt
```

This installs:
- `pytest` - Testing framework
- `pytest-cov` - Coverage plugin
- `pytest-flask` - Flask testing helpers
- `coverage` - Coverage measurement

### 2. Verify Installation

```bash
pytest --version
```

Expected output:
```
pytest 7.4.3
```

---

## 🚀 Running Tests

### Run All Tests

```bash
pytest
```

### Run Specific Test File

```bash
pytest tests/test_models.py
pytest tests/test_auth.py
pytest tests/test_routes.py
```

### Run Specific Test Class

```bash
pytest tests/test_auth.py::TestRegisterEndpoint
pytest tests/test_routes.py::TestPagination
```

### Run Specific Test Function

```bash
pytest tests/test_auth.py::TestRegisterEndpoint::test_register_success
pytest tests/test_models.py::TestUserModel::test_user_creation
```

### Run Tests by Keyword

```bash
# Run all tests with "password" in the name
pytest -k password

# Run all tests with "pagination" in the name
pytest -k pagination

# Run tests that match multiple keywords
pytest -k "register or login"
```

### Verbose Output

```bash
# Show detailed test output
pytest -v

# Show even more detail
pytest -vv

# Show print statements
pytest -s
```

### Stop on First Failure

```bash
pytest -x
```

### Run Last Failed Tests

```bash
# Only run tests that failed last time
pytest --lf

# Run failed tests first, then all others
pytest --ff
```

---

## 📊 Test Coverage

### Generate Coverage Report

```bash
# Run tests with coverage (configured in pytest.ini)
pytest

# Or explicitly:
pytest --cov=. --cov-report=html --cov-report=term
```

### View Coverage in Terminal

After running tests, you'll see:

```
---------- coverage: platform win32, python 3.11.9 -----------
Name                 Stmts   Miss  Cover   Missing
--------------------------------------------------
app.py                  87      5    94%   45-47, 89
auth.py                 52      2    96%   78-79
models.py               28      0   100%
routes.py               65      3    95%   98, 112-113
sessions.py             45     45     0%   (not tested)
--------------------------------------------------
TOTAL                  277     55    80%
```

### View HTML Coverage Report

```bash
# Open coverage report in browser
# Windows:
start htmlcov/index.html

# macOS:
open htmlcov/index.html

# Linux:
xdg-open htmlcov/index.html
```

The HTML report shows:
- Overall coverage percentage
- Line-by-line coverage visualization
- Missing lines highlighted in red
- Covered lines in green

### Coverage Requirements

The project is configured to **fail if coverage drops below 80%**.

To change this threshold, edit `pytest.ini`:
```ini
--cov-fail-under=80  # Change this number
```

---

## 📁 Test Structure

### Directory Layout

```
gamenight/
├── tests/
│   ├── __init__.py           # Makes tests a package
│   ├── conftest.py           # Shared fixtures and configuration
│   ├── test_models.py        # Database model tests
│   ├── test_auth.py          # Authentication endpoint tests
│   └── test_routes.py        # API route tests
├── pytest.ini                # Pytest configuration
└── requirements.txt          # Including test dependencies
```

### Test File Naming

- Test files: `test_*.py` or `*_test.py`
- Test classes: `Test*` (e.g., `TestUserModel`)
- Test functions: `test_*` (e.g., `test_user_creation`)

### Fixtures (`conftest.py`)

Available fixtures for all tests:

**Application Fixtures:**
- `app` - Flask application instance with test config
- `client` - Test client for making HTTP requests
- `runner` - CLI runner for testing Flask commands

**Database Fixtures:**
- `sample_user` - Single user in database
- `sample_users` - Multiple users (admin, player1, player2)
- `sample_session` - Single game session
- `sample_sessions` - Multiple game sessions (5 items)

**Authentication Fixtures:**
- `auth_token` - Valid JWT token for testuser
- `auth_headers` - Authorization headers with Bearer token
- `multiple_auth_tokens` - Tokens for multiple users

### Example Usage

```python
def test_something(client, auth_headers):
    """Test using client and auth fixtures."""
    response = client.post(
        "/api/sessions",
        headers=auth_headers,
        json={"title": "Test", "date": "2025-12-01T19:00:00"}
    )
    assert response.status_code == 201
```

---

## ✍️ Writing New Tests

### Basic Test Structure

```python
def test_descriptive_name(client):
    """
    Test description explaining what this tests.

    This should clearly describe the expected behavior.
    """
    # Arrange - Set up test data
    data = {"key": "value"}

    # Act - Perform the action
    response = client.post("/api/endpoint", json=data)

    # Assert - Check the results
    assert response.status_code == 200
    assert response.json["key"] == "expected_value"
```

### Testing GET Endpoints

```python
def test_get_endpoint(client, sample_session):
    """Test getting data from endpoint."""
    response = client.get("/api/sessions")

    assert response.status_code == 200
    assert len(response.json["sessions"]) > 0
```

### Testing POST Endpoints

```python
def test_post_endpoint(client, auth_headers):
    """Test creating resource."""
    response = client.post(
        "/api/sessions",
        headers=auth_headers,
        json={
            "title": "New Session",
            "date": "2025-12-01T19:00:00"
        }
    )

    assert response.status_code == 201
    assert "session" in response.json
```

### Testing Error Cases

```python
def test_error_case(client, auth_headers):
    """Test that invalid input returns error."""
    response = client.post(
        "/api/sessions",
        headers=auth_headers,
        json={"title": ""}  # Empty title (invalid)
    )

    assert response.status_code == 400
    assert "error" in response.json
    assert "title" in response.json["error"].lower()
```

### Testing Database Operations

```python
def test_database_operation(app):
    """Test database interaction."""
    with app.app_context():
        from models import User, db

        user = User(username="testuser", password_hash="hash")
        db.session.add(user)
        db.session.commit()

        assert user.id is not None

        # Query the user
        found_user = User.query.filter_by(username="testuser").first()
        assert found_user is not None
```

### Using Parametrize for Multiple Test Cases

```python
import pytest

@pytest.mark.parametrize("username,password,expected_status", [
    ("valid_user", "ValidPass123", 201),
    ("ab", "ValidPass123", 400),  # Too short
    ("toolongusername" * 10, "ValidPass123", 400),  # Too long
])
def test_multiple_cases(client, username, password, expected_status):
    """Test multiple input combinations."""
    response = client.post(
        "/api/auth/register",
        json={"username": username, "password": password}
    )
    assert response.status_code == expected_status
```

### Creating Custom Fixtures

```python
# In conftest.py or test file
@pytest.fixture
def custom_fixture(app):
    """Custom fixture for specific tests."""
    with app.app_context():
        # Set up
        data = setup_test_data()
        yield data
        # Tear down
        cleanup_test_data(data)
```

---

## 🔄 CI/CD Integration

### GitHub Actions

Create `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt

    - name: Run tests
      run: pytest
      env:
        JWT_SECRET_KEY: test-secret-key

    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
```

### Running Tests Locally Like CI

```bash
# Clean environment
rm -rf .pytest_cache htmlcov .coverage

# Run tests exactly as CI would
JWT_SECRET_KEY=test-key pytest
```

---

## 📈 Test Coverage Goals

### Current Coverage

Run `pytest` to see current coverage:

```
TOTAL                  277     55    80%
```

### Areas to Improve

Focus on testing:
1. **Error handling** - All exception paths
2. **Edge cases** - Boundary values, empty inputs
3. **Integration** - Multiple components working together
4. **Security** - Authentication, authorization, input validation

### Coverage Best Practices

✅ **DO:**
- Test happy path (normal operation)
- Test error cases (invalid input)
- Test edge cases (boundaries, nulls)
- Test security (auth, permissions)
- Test database operations

❌ **DON'T:**
- Test framework code (Flask, SQLAlchemy)
- Test third-party libraries
- Aim for 100% coverage at the expense of quality
- Write tests that don't assert anything

---

## 🐛 Debugging Failed Tests

### Show More Detail

```bash
# Show local variables in failed tests
pytest --showlocals

# Show full diff for assertions
pytest -vv

# Show print statements
pytest -s
```

### Debug Single Test

```bash
# Run one test with maximum verbosity
pytest -vv -s tests/test_auth.py::TestLoginEndpoint::test_login_success
```

### Use pytest Debugger

```python
def test_something(client):
    response = client.get("/api/sessions")

    # Drop into debugger
    import pdb; pdb.set_trace()

    assert response.status_code == 200
```

Then run:
```bash
pytest -s  # -s flag needed for debugger
```

---

## 📝 Test Checklist

When adding a new feature, ensure you have tests for:

- [ ] Happy path (normal operation)
- [ ] Missing required fields
- [ ] Invalid field formats
- [ ] Field length limits (min/max)
- [ ] Authentication requirements
- [ ] Authorization (if applicable)
- [ ] Database persistence
- [ ] Error messages
- [ ] Edge cases

---

## 🎓 Additional Resources

### Pytest Documentation
- [Official Docs](https://docs.pytest.org/)
- [Fixtures](https://docs.pytest.org/en/latest/fixture.html)
- [Parametrize](https://docs.pytest.org/en/latest/parametrize.html)

### Flask Testing
- [Flask Testing Docs](https://flask.palletsprojects.com/en/latest/testing/)
- [pytest-flask](https://pytest-flask.readthedocs.io/)

### Coverage
- [Coverage.py Docs](https://coverage.readthedocs.io/)
- [pytest-cov](https://pytest-cov.readthedocs.io/)

---

## 🚀 Quick Reference

```bash
# Most common commands:
pytest                          # Run all tests
pytest -v                       # Verbose output
pytest -x                       # Stop on first failure
pytest -k "test_name"           # Run tests matching keyword
pytest --lf                     # Run last failed
pytest tests/test_auth.py       # Run specific file
pytest --cov-report=html        # Generate HTML coverage report

# Coverage:
pytest --cov=.                  # Run with coverage
open htmlcov/index.html         # View coverage report
```

---

**Happy Testing! 🎉**

For questions or issues with tests, check the test output carefully and refer to the fixtures in `conftest.py`.

