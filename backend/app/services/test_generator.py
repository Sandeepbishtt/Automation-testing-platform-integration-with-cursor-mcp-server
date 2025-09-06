import os
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging
from .mcp_client import MCPService

logger = logging.getLogger(__name__)

@dataclass
class TestGenerationRequest:
    """Request for test generation"""
    code_changes: List[Dict[str, Any]]
    testable_elements: List[Dict[str, Any]]
    test_type: str  # 'unit', 'integration', 'ui', 'e2e'
    framework: str  # 'playwright', 'pytest', 'jest'
    language: str  # 'python', 'javascript', 'typescript'
    rag_context: Optional[str] = None  # Jira ticket context
    jira_issue_key: Optional[str] = None  # Jira issue key

@dataclass
class GeneratedTest:
    """Generated test with metadata"""
    test_name: str
    test_code: str
    test_type: str
    description: str
    priority: str
    estimated_duration: int
    dependencies: List[str]
    metadata: Dict[str, Any]

class TestGenerator:
    """Service for generating tests using MCP server"""
    
    def __init__(self, mcp_config_file: str = None):
        self.mcp_service = MCPService(mcp_config_file)
        self.is_initialized = False
    
    async def _ensure_initialized(self):
        """Ensure MCP service is initialized"""
        if not self.is_initialized:
            self.is_initialized = await self.mcp_service.initialize()
            if not self.is_initialized:
                raise Exception("Failed to initialize MCP service")
    
    async def generate_tests(self, request: TestGenerationRequest) -> List[GeneratedTest]:
        """
        Generate tests based on code changes and testable elements
        
        Args:
            request: TestGenerationRequest with code changes and elements
            
        Returns:
            List of GeneratedTest objects
        """
        await self._ensure_initialized()
        
        generated_tests = []
        
        try:
            for element in request.testable_elements:
                if request.test_type == 'ui':
                    test = await self._generate_ui_test(element, request)
                elif request.test_type == 'unit':
                    test = await self._generate_unit_test(element, request)
                elif request.test_type == 'integration':
                    test = await self._generate_integration_test(element, request)
                else:
                    test = await self._generate_e2e_test(element, request)
                
                if test:
                    generated_tests.append(test)
            
            return generated_tests
            
        except Exception as e:
            logger.error(f"Failed to generate tests: {str(e)}")
            raise
    
    async def _generate_ui_test(self, element: Dict[str, Any], request: TestGenerationRequest) -> Optional[GeneratedTest]:
        """Generate UI test using MCP server"""
        
        # Create prompt for UI test generation
        rag_context = request.rag_context or "No additional context provided."
        
        prompt = f"""
Generate a comprehensive Playwright UI test for the following element, considering the Jira ticket context:

Element Name: {element.get('name', 'Unknown')}
Element Type: {element.get('type', 'Unknown')}
Language: {request.language}
Framework: {request.framework}

JIRA TICKET CONTEXT:
{rag_context}

Write a complete Playwright test that:
1. Navigates to the page
2. Locates the element using robust selectors
3. Performs appropriate actions based on the acceptance criteria
4. Asserts expected behavior from the user stories
5. Includes edge case testing from the business rules
6. Handles error scenarios properly
7. Follows accessibility best practices

Consider the acceptance criteria and user stories when designing test scenarios.

Test Code:
"""
        
        try:
            context = {
                "element": element,
                "test_type": "ui",
                "framework": request.framework,
                "language": request.language,
                "jira_issue": request.jira_issue_key
            }
            
            test_code = await self.mcp_service.generate_test_code(prompt, context)
            
            if test_code:
                # Clean up the response
                test_code = self._clean_generated_code(test_code)
                
                return GeneratedTest(
                    test_name=f"test_{element.get('name', 'element')}_ui",
                    test_code=test_code,
                    test_type="ui",
                    description=f"UI test for {element.get('name', 'element')}",
                    priority="high",
                    estimated_duration=30,
                    dependencies=["playwright"],
                    metadata={
                        "element": element,
                        "framework": request.framework,
                        "jira_issue": request.jira_issue_key
                    }
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to generate UI test: {str(e)}")
            return None
    
    async def _generate_unit_test(self, element: Dict[str, Any], request: TestGenerationRequest) -> Optional[GeneratedTest]:
        """Generate unit test using MCP server"""
        
        rag_context = request.rag_context or "No additional context provided."
        
        prompt = f"""
Generate a comprehensive unit test for the following code element, considering the Jira ticket context:

Element Name: {element.get('name', 'Unknown')}
Element Type: {element.get('type', 'Unknown')}
Language: {request.language}
Framework: {request.framework}

JIRA TICKET CONTEXT:
{rag_context}

Write a complete unit test that:
1. Tests the function/component in isolation
2. Includes multiple test cases based on acceptance criteria
3. Covers edge cases from business rules
4. Uses proper assertions
5. Follows testing best practices
6. Validates user story requirements

Test Code:
"""
        
        try:
            context = {
                "element": element,
                "test_type": "unit",
                "framework": request.framework,
                "language": request.language,
                "jira_issue": request.jira_issue_key
            }
            
            test_code = await self.mcp_service.generate_test_code(prompt, context)
            
            if test_code:
                test_code = self._clean_generated_code(test_code)
                
                return GeneratedTest(
                    test_name=f"test_{element.get('name', 'element')}_unit",
                    test_code=test_code,
                    test_type="unit",
                    description=f"Unit test for {element.get('name', 'element')}",
                    priority="medium",
                    estimated_duration=10,
                    dependencies=["pytest" if request.language == "python" else "jest"],
                    metadata={
                        "element": element,
                        "framework": request.framework,
                        "jira_issue": request.jira_issue_key
                    }
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to generate unit test: {str(e)}")
            return None
    
    async def _generate_integration_test(self, element: Dict[str, Any], request: TestGenerationRequest) -> Optional[GeneratedTest]:
        """Generate integration test using MCP server"""
        
        rag_context = request.rag_context or "No additional context provided."
        
        # Summarize code changes
        changes_summary = self._summarize_changes(request.code_changes)
        
        prompt = f"""
Generate a comprehensive integration test for the following code element, considering recent changes and Jira ticket context:

Element Name: {element.get('name', 'Unknown')}
Element Type: {element.get('type', 'Unknown')}
Language: {request.language}
Framework: {request.framework}
Recent Changes: {changes_summary}

JIRA TICKET CONTEXT:
{rag_context}

Write a complete integration test that:
1. Tests the interaction between components
2. Verifies the recent changes work correctly
3. Validates acceptance criteria from the Jira ticket
4. Includes proper setup and teardown
5. Tests the complete workflow
6. Covers business rules and edge cases

Test Code:
"""
        
        try:
            context = {
                "element": element,
                "test_type": "integration",
                "framework": request.framework,
                "language": request.language,
                "changes": request.code_changes,
                "jira_issue": request.jira_issue_key
            }
            
            test_code = await self.mcp_service.generate_test_code(prompt, context)
            
            if test_code:
                test_code = self._clean_generated_code(test_code)
                
                return GeneratedTest(
                    test_name=f"test_{element.get('name', 'element')}_integration",
                    test_code=test_code,
                    test_type="integration",
                    description=f"Integration test for {element.get('name', 'element')}",
                    priority="high",
                    estimated_duration=60,
                    dependencies=["pytest", "playwright"],
                    metadata={
                        "element": element,
                        "framework": request.framework,
                        "changes": request.code_changes,
                        "jira_issue": request.jira_issue_key
                    }
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to generate integration test: {str(e)}")
            return None
    
    async def _generate_e2e_test(self, element: Dict[str, Any], request: TestGenerationRequest) -> Optional[GeneratedTest]:
        """Generate end-to-end test using MCP server"""
        
        rag_context = request.rag_context or "No additional context provided."
        
        prompt = f"""
Generate a comprehensive end-to-end test for the following element, considering the Jira ticket context:

Element Name: {element.get('name', 'Unknown')}
Element Type: {element.get('type', 'Unknown')}
Language: {request.language}
Framework: {request.framework}

JIRA TICKET CONTEXT:
{rag_context}

Write a complete E2E test that:
1. Tests the complete user journey based on user stories
2. Validates all acceptance criteria
3. Includes multiple scenarios from business rules
4. Tests from user perspective
5. Includes proper assertions and error handling
6. Covers edge cases and error scenarios

Test Code:
"""
        
        try:
            context = {
                "element": element,
                "test_type": "e2e",
                "framework": request.framework,
                "language": request.language,
                "jira_issue": request.jira_issue_key
            }
            
            test_code = await self.mcp_service.generate_test_code(prompt, context)
            
            if test_code:
                test_code = self._clean_generated_code(test_code)
                
                return GeneratedTest(
                    test_name=f"test_{element.get('name', 'element')}_e2e",
                    test_code=test_code,
                    test_type="e2e",
                    description=f"E2E test for {element.get('name', 'element')}",
                    priority="high",
                    estimated_duration=120,
                    dependencies=["playwright"],
                    metadata={
                        "element": element,
                        "framework": request.framework,
                        "jira_issue": request.jira_issue_key
                    }
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to generate E2E test: {str(e)}")
            return None
    
    def _clean_generated_code(self, code: str) -> str:
        """Clean and format generated code"""
        # Remove extra whitespace and format
        lines = code.strip().split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _summarize_changes(self, changes: List[Dict[str, Any]]) -> str:
        """Summarize code changes for test generation"""
        summary = []
        
        for change in changes:
            summary.append(f"- {change.get('file_path', 'Unknown')}: {change.get('change_type', 'Unknown')}")
        
        return '\n'.join(summary) if summary else "No specific changes"
    
    def generate_test_suite(self, tests: List[GeneratedTest], framework: str) -> str:
        """Generate a complete test suite file"""
        
        if framework == "playwright":
            return self._generate_playwright_suite(tests)
        elif framework == "pytest":
            return self._generate_pytest_suite(tests)
        else:
            return self._generate_generic_suite(tests)
    
    def _generate_playwright_suite(self, tests: List[GeneratedTest]) -> str:
        """Generate Playwright test suite"""
        
        suite_code = """import { test, expect } from '@playwright/test';

"""
        
        for test_item in tests:
            suite_code += f"""
{test_item.test_code}

"""
        
        return suite_code
    
    def _generate_pytest_suite(self, tests: List[GeneratedTest]) -> str:
        """Generate pytest test suite"""
        
        suite_code = """import pytest

"""
        
        for test_item in tests:
            suite_code += f"""
{test_item.test_code}

"""
        
        return suite_code
    
    def _generate_generic_suite(self, tests: List[GeneratedTest]) -> str:
        """Generate generic test suite"""
        
        suite_code = f"""// Generated test suite
// Framework: {tests[0].metadata.get('framework', 'Unknown') if tests else 'Unknown'}

"""
        
        for test_item in tests:
            suite_code += f"""
{test_item.test_code}

"""
        
        return suite_code
    
    async def shutdown(self) -> None:
        """Shutdown the test generator and MCP service"""
        try:
            await self.mcp_service.shutdown()
            logger.info("Test generator shutdown complete")
        except Exception as e:
            logger.error(f"Error during test generator shutdown: {str(e)}")
