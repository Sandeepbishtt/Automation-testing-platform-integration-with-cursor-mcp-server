# API Documentation

## Overview

The AI Testing Platform API provides endpoints for analyzing code changes and generating automated tests. The API is built with FastAPI and supports both synchronous and asynchronous operations.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. In production, you should implement proper authentication and authorization.

## Endpoints

### Diff Analysis

#### POST `/api/diff/analyze`

Analyze code changes between branches or commits.

**Request Body:**
```json
{
  "repository_url": "https://github.com/user/repo.git",
  "base_branch": "main",
  "feature_branch": "feature/new-feature",
  "from_commit": null,
  "to_commit": null,
  "include_ast_analysis": true
}
```

**Parameters:**
- `repository_url` (string, required): Git repository URL
- `base_branch` (string, default: "main"): Base branch for comparison
- `feature_branch` (string, optional): Feature branch to compare against base
- `from_commit` (string, optional): Starting commit hash
- `to_commit` (string, optional): Ending commit hash
- `include_ast_analysis` (boolean, default: true): Whether to perform AST analysis

**Response:**
```json
{
  "repository_info": {
    "url": "https://github.com/user/repo.git",
    "branch": "main",
    "commit_hash": "abc123...",
    "local_path": "/tmp/ai-testing-repos/repo_main"
  },
  "code_changes": [
    {
      "file_path": "src/calculator.py",
      "change_type": "modified",
      "diff_content": "@@ -1,3 +1,5 @@\n def add(a, b):\n     return a + b\n+\n+def subtract(a, b):\n+    return a - b",
      "language": "python",
      "lines_added": 2,
      "lines_deleted": 0,
      "commit_hash": "def456...",
      "commit_message": "Add subtract function"
    }
  ],
  "testable_elements": [
    {
      "name": "add",
      "type": "function",
      "file_path": "src/calculator.py",
      "line_start": 1,
      "line_end": 3,
      "language": "python",
      "test_cases": [
        {
          "type": "unit_test",
          "description": "Test add function",
          "test_name": "test_add",
          "priority": "medium"
        }
      ],
      "metadata": {
        "args": ["a", "b"],
        "docstring": "Add two numbers"
      }
    }
  ],
  "summary": {
    "total_files_changed": 1,
    "total_lines_added": 2,
    "total_lines_deleted": 0,
    "languages": ["python"],
    "change_types": ["modified"],
    "testable_elements_count": 1
  },
  "analysis_id": "uuid-1234-5678-90ab"
}
```

#### POST `/api/diff/repository-info`

Get basic repository information and recent commits.

**Request Body:**
```json
{
  "repository_url": "https://github.com/user/repo.git",
  "branch": "main"
}
```

**Response:**
```json
{
  "repository": {
    "url": "https://github.com/user/repo.git",
    "branch": "main",
    "commit_hash": "abc123...",
    "local_path": "/tmp/ai-testing-repos/repo_main"
  },
  "recent_commits": [
    {
      "hash": "abc123...",
      "message": "Add new feature",
      "author": "John Doe",
      "date": "2024-01-15T10:30:00"
    }
  ]
}
```

#### POST `/api/diff/analyze/background`

Start background diff analysis (asynchronous).

**Request Body:** Same as `/api/diff/analyze`

**Response:**
```json
{
  "analysis_id": "uuid-1234-5678-90ab",
  "status": "started",
  "message": "Analysis started in background"
}
```

#### DELETE `/api/diff/cleanup/{analysis_id}`

Clean up temporary files for an analysis.

**Response:**
```json
{
  "analysis_id": "uuid-1234-5678-90ab",
  "status": "cleaned",
  "message": "Temporary files cleaned up"
}
```

### Test Generation

#### POST `/api/generate/tests`

Generate tests based on code changes and testable elements.

**Request Body:**
```json
{
  "code_changes": [
    {
      "file_path": "src/calculator.py",
      "change_type": "modified",
      "language": "python",
      "lines_added": 2,
      "lines_deleted": 0
    }
  ],
  "testable_elements": [
    {
      "name": "add",
      "type": "function",
      "language": "python",
      "file_path": "src/calculator.py",
      "line_start": 1,
      "line_end": 3
    }
  ],
  "test_type": "unit",
  "framework": "pytest",
  "language": "python",
  "model_name": "distilgpt2",
  "use_gpu": false
}
```

**Parameters:**
- `code_changes` (array, required): List of code changes from diff analysis
- `testable_elements` (array, required): List of testable elements from AST analysis
- `test_type` (string, default: "ui"): Type of tests to generate ("unit", "integration", "ui", "e2e")
- `framework` (string, default: "playwright"): Test framework ("playwright", "pytest", "jest")
- `language` (string, default: "python"): Programming language ("python", "javascript", "typescript")
- `model_name` (string, optional): LLM model to use for generation
- `use_gpu` (boolean, default: false): Whether to use GPU acceleration

**Response:**
```json
{
  "generated_tests": [
    {
      "test_name": "test_add_unit",
      "test_code": "def test_add():\n    assert add(2, 3) == 5\n    assert add(-1, 1) == 0",
      "test_type": "unit",
      "description": "Unit test for add function",
      "priority": "medium",
      "estimated_duration": 10,
      "dependencies": ["pytest"],
      "metadata": {
        "element": {...},
        "framework": "pytest"
      }
    }
  ],
  "test_suite": "import pytest\n\ndef test_add():\n    assert add(2, 3) == 5\n\ndef test_subtract():\n    assert subtract(5, 3) == 2",
  "summary": {
    "total_tests": 2,
    "test_types": ["unit"],
    "total_duration": 20,
    "framework": "pytest",
    "language": "python"
  },
  "generation_id": "uuid-5678-90ab-cdef"
}
```

#### POST `/api/generate/tests/background`

Start background test generation (asynchronous).

**Request Body:** Same as `/api/generate/tests`

**Response:**
```json
{
  "generation_id": "uuid-5678-90ab-cdef",
  "status": "started",
  "message": "Test generation started in background"
}
```

#### POST `/api/generate/execute`

Execute a single test.

**Request Body:**
```json
{
  "test_code": "def test_add():\n    assert add(2, 3) == 5",
  "test_name": "test_add",
  "framework": "pytest",
  "headless": true,
  "timeout": 30000
}
```

**Response:**
```json
{
  "test_name": "test_add",
  "status": "success",
  "duration": 1.5,
  "output": "test_add PASSED",
  "screenshots": [],
  "error_message": null
}
```

#### POST `/api/generate/execute/suite`

Execute multiple tests as a suite.

**Request Body:**
```json
[
  {
    "test_code": "def test_add():\n    assert add(2, 3) == 5",
    "test_name": "test_add",
    "framework": "pytest"
  },
  {
    "test_code": "def test_subtract():\n    assert subtract(5, 3) == 2",
    "test_name": "test_subtract",
    "framework": "pytest"
  }
]
```

**Response:**
```json
{
  "suite_results": [
    {
      "test_name": "test_add",
      "status": "success",
      "duration": 1.5,
      "output": "test_add PASSED",
      "screenshots": [],
      "error_message": null
    },
    {
      "test_name": "test_subtract",
      "status": "success",
      "duration": 1.2,
      "output": "test_subtract PASSED",
      "screenshots": [],
      "error_message": null
    }
  ],
  "summary": {
    "total_tests": 2,
    "passed": 2,
    "failed": 0,
    "total_duration": 2.7
  }
}
```

#### POST `/api/generate/tests/validate`

Validate generated test code.

**Request Body:**
```json
{
  "test_code": "def test_add():\n    assert add(2, 3) == 5",
  "framework": "pytest"
}
```

**Response:**
```json
{
  "is_valid": true,
  "errors": [],
  "warnings": [],
  "framework": "pytest"
}
```

#### POST `/api/generate/tests/optimize`

Optimize generated test code.

**Request Body:**
```json
{
  "test_code": "# Test add function\ndef test_add():\n    # Test basic addition\n    assert add(2, 3) == 5",
  "framework": "pytest"
}
```

**Response:**
```json
{
  "original_code": "# Test add function\ndef test_add():\n    # Test basic addition\n    assert add(2, 3) == 5",
  "optimized_code": "def test_add():\n    assert add(2, 3) == 5",
  "optimizations_applied": [
    "Removed unnecessary comments",
    "Cleaned up whitespace",
    "Formatted code"
  ]
}
```

## Error Responses

All endpoints return standard HTTP status codes:

- `200 OK`: Success
- `400 Bad Request`: Invalid request parameters
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Error responses include a detail message:

```json
{
  "detail": "Error message describing what went wrong"
}
```

## Rate Limiting

Currently, there are no rate limits implemented. In production, you should implement appropriate rate limiting.

## Examples

### Complete Workflow Example

1. **Analyze code changes:**
```bash
curl -X POST "http://localhost:8000/api/diff/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "repository_url": "https://github.com/user/repo.git",
    "base_branch": "main",
    "feature_branch": "feature/new-feature"
  }'
```

2. **Generate tests:**
```bash
curl -X POST "http://localhost:8000/api/generate/tests" \
  -H "Content-Type: application/json" \
  -d '{
    "code_changes": [...],
    "testable_elements": [...],
    "test_type": "unit",
    "framework": "pytest",
    "language": "python"
  }'
```

3. **Execute tests:**
```bash
curl -X POST "http://localhost:8000/api/generate/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "test_code": "def test_add():\n    assert add(2, 3) == 5",
    "test_name": "test_add",
    "framework": "pytest"
  }'
```

## Testing

You can test the API using the provided test scripts:

```bash
# Test diff analysis functionality
cd backend
python tests/test_diff_analysis.py

# Test the complete API
python -m uvicorn app.main:app --reload
```

Then visit `http://localhost:8000/docs` for interactive API documentation.
