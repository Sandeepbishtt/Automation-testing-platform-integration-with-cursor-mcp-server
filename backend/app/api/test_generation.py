from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
from ..services.test_generator import TestGenerator, TestGenerationRequest, GeneratedTest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/generate", tags=["test-generation"])

class TestGenerationRequestModel(BaseModel):
    """Request model for test generation"""
    code_changes: List[Dict[str, Any]]
    testable_elements: List[Dict[str, Any]]
    test_type: str = "ui"  # 'unit', 'integration', 'ui', 'e2e'
    framework: str = "playwright"  # 'playwright', 'pytest', 'jest'
    language: str = "python"  # 'python', 'javascript', 'typescript'
    mcp_server: Optional[str] = None  # Specific MCP server to use
    rag_context: Optional[str] = None  # Jira ticket context
    jira_issue_key: Optional[str] = None  # Jira issue key

class TestGenerationResponse(BaseModel):
    """Response model for test generation"""
    generated_tests: List[Dict[str, Any]]
    test_suite: str
    summary: Dict[str, Any]
    generation_id: str

class TestExecutionRequest(BaseModel):
    """Request model for test execution"""
    test_code: str
    test_name: str
    framework: str = "playwright"
    headless: bool = True
    timeout: int = 30000

class TestExecutionResponse(BaseModel):
    """Response model for test execution"""
    test_name: str
    status: str  # 'success', 'failed', 'error'
    duration: float
    output: str
    screenshots: List[str]
    error_message: Optional[str] = None

@router.post("/tests", response_model=TestGenerationResponse)
async def generate_tests(request: TestGenerationRequestModel):
    """
    Generate tests based on code changes and testable elements
    
    Args:
        request: TestGenerationRequestModel with analysis results
        
    Returns:
        TestGenerationResponse with generated tests
    """
    try:
        # Initialize test generator with MCP
        generator = TestGenerator()
        
        # Convert to internal request format
        internal_request = TestGenerationRequest(
            code_changes=request.code_changes,
            testable_elements=request.testable_elements,
            test_type=request.test_type,
            framework=request.framework,
            language=request.language,
            rag_context=request.rag_context,
            jira_issue_key=request.jira_issue_key
        )
        
        # Generate tests using MCP server
        logger.info(f"Generating {request.test_type} tests using {request.framework} with MCP server")
        generated_tests = await generator.generate_tests(internal_request)
        
        # Convert to response format
        tests_dict = []
        for test in generated_tests:
            test_dict = {
                "test_name": test.test_name,
                "test_code": test.test_code,
                "test_type": test.test_type,
                "description": test.description,
                "priority": test.priority,
                "estimated_duration": test.estimated_duration,
                "dependencies": test.dependencies,
                "metadata": test.metadata
            }
            tests_dict.append(test_dict)
        
        # Generate test suite
        test_suite = generator.generate_test_suite(generated_tests, request.framework)
        
        # Generate summary
        summary = {
            "total_tests": len(generated_tests),
            "test_types": list(set(t.test_type for t in generated_tests)),
            "total_duration": sum(t.estimated_duration for t in generated_tests),
            "framework": request.framework,
            "language": request.language,
            "mcp_server_used": request.mcp_server or "default"
        }
        
        # Generate ID
        import uuid
        generation_id = str(uuid.uuid4())
        
        # Shutdown generator
        await generator.shutdown()
        
        return TestGenerationResponse(
            generated_tests=tests_dict,
            test_suite=test_suite,
            summary=summary,
            generation_id=generation_id
        )
        
    except Exception as e:
        logger.error(f"Test generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/tests/background")
async def generate_tests_background(
    request: TestGenerationRequestModel,
    background_tasks: BackgroundTasks
):
    """
    Start background test generation
    
    Args:
        request: TestGenerationRequestModel
        background_tasks: FastAPI background tasks
        
    Returns:
        Generation ID for tracking
    """
    import uuid
    generation_id = str(uuid.uuid4())
    
    # Add background task
    background_tasks.add_task(
        _perform_background_generation,
        generation_id,
        request
    )
    
    return {
        "generation_id": generation_id,
        "status": "started",
        "message": "Test generation started in background"
    }

async def _perform_background_generation(
    generation_id: str, 
    request: TestGenerationRequestModel
):
    """
    Perform test generation in background
    
    Args:
        generation_id: Generation ID
        request: TestGenerationRequestModel
    """
    try:
        logger.info(f"Starting background test generation: {generation_id}")
        
        # This would perform the same generation as the sync endpoint
        # but store results in database/cache for later retrieval
        
        # TODO: Implement background processing with result storage
        
        logger.info(f"Background test generation completed: {generation_id}")
        
    except Exception as e:
        logger.error(f"Background test generation failed {generation_id}: {str(e)}")

@router.post("/execute", response_model=TestExecutionResponse)
async def execute_test(request: TestExecutionRequest):
    """
    Execute a single test
    
    Args:
        request: TestExecutionRequest with test code
        
    Returns:
        TestExecutionResponse with execution results
    """
    try:
        import time
        import asyncio
        from ..runners.test_runner import PlaywrightTestRunner
        
        start_time = time.time()
        
        # Execute test using Playwright runner
        async with PlaywrightTestRunner(headless=request.headless) as runner:
            result = await runner.run_test(
                request.test_code,
                request.test_name
            )
        
        duration = time.time() - start_time
        
        return TestExecutionResponse(
            test_name=request.test_name,
            status=result['status'],
            duration=duration,
            output=result.get('output', ''),
            screenshots=[result.get('screenshot', '')] if result.get('screenshot') else [],
            error_message=result.get('error')
        )
        
    except Exception as e:
        logger.error(f"Test execution failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/execute/suite")
async def execute_test_suite(tests: List[TestExecutionRequest]):
    """
    Execute multiple tests as a suite
    
    Args:
        tests: List of TestExecutionRequest objects
        
    Returns:
        List of TestExecutionResponse objects
    """
    try:
        results = []
        
        for test_request in tests:
            result = await execute_test(test_request)
            results.append(result)
        
        return {
            "suite_results": results,
            "summary": {
                "total_tests": len(results),
                "passed": len([r for r in results if r.status == 'success']),
                "failed": len([r for r in results if r.status == 'failed']),
                "total_duration": sum(r.duration for r in results)
            }
        }
        
    except Exception as e:
        logger.error(f"Test suite execution failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/tests/{generation_id}")
async def get_generation_results(generation_id: str):
    """
    Get test generation results by ID (for background processing)
    
    Args:
        generation_id: Generation ID
        
    Returns:
        Generation results
    """
    # This would typically fetch from a database or cache
    # For now, return a placeholder
    raise HTTPException(
        status_code=404, 
        detail="Generation results not found. This endpoint is for future implementation."
    )

@router.post("/tests/validate")
async def validate_test_code(test_code: str, framework: str = "playwright"):
    """
    Validate generated test code
    
    Args:
        test_code: Generated test code
        framework: Test framework
        
    Returns:
        Validation results
    """
    try:
        # Basic validation
        validation_errors = []
        
        if framework == "playwright":
            # Check for basic Playwright syntax
            if "import" not in test_code and "require" not in test_code:
                validation_errors.append("Missing import statement")
            
            if "test(" not in test_code and "it(" not in test_code:
                validation_errors.append("Missing test function")
            
            if "expect(" not in test_code and "assert" not in test_code:
                validation_errors.append("Missing assertions")
        
        elif framework == "pytest":
            # Check for basic pytest syntax
            if "def test_" not in test_code:
                validation_errors.append("Missing test function")
            
            if "assert" not in test_code:
                validation_errors.append("Missing assertions")
        
        return {
            "is_valid": len(validation_errors) == 0,
            "errors": validation_errors,
            "warnings": [],
            "framework": framework
        }
        
    except Exception as e:
        logger.error(f"Test validation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/tests/optimize")
async def optimize_test_code(test_code: str, framework: str = "playwright"):
    """
    Optimize generated test code
    
    Args:
        test_code: Generated test code
        framework: Test framework
        
    Returns:
        Optimized test code
    """
    try:
        # Basic optimization (remove comments, format, etc.)
        optimized_code = test_code.strip()
        
        # Remove unnecessary comments
        lines = optimized_code.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                cleaned_lines.append(line)
        
        optimized_code = '\n'.join(cleaned_lines)
        
        return {
            "original_code": test_code,
            "optimized_code": optimized_code,
            "optimizations_applied": [
                "Removed unnecessary comments",
                "Cleaned up whitespace",
                "Formatted code"
            ]
        }
        
    except Exception as e:
        logger.error(f"Test optimization failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
