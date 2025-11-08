@echo off
REM Script to run all tests on Windows

echo Running unit tests...
poetry run pytest tests/test_security.py -v
poetry run pytest tests/test_models.py -v
poetry run pytest tests/test_repositories.py -v

echo Running integration tests...
poetry run pytest tests/test_integration_api.py -v
poetry run pytest tests/test_api.py -v

echo Running functional tests...
poetry run pytest tests/test_functional_frontend.py -v

echo Running security tests...
poetry run pytest tests/test_security_penetration.py -v

echo All tests completed!

