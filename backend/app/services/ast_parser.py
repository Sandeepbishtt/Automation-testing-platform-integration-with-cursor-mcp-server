import ast
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class CodeSnippet:
    """Represents a code snippet with metadata"""
    file_path: str
    language: str
    snippet_type: str  # 'function', 'class', 'component', 'selector', 'locator'
    name: str
    content: str
    line_start: int
    line_end: int
    metadata: Dict[str, Any]

@dataclass
class UIElement:
    """Represents a UI element found in code"""
    selector: str
    element_type: str  # 'button', 'input', 'link', 'div', etc.
    attributes: Dict[str, str]
    text_content: Optional[str]
    file_path: str
    line_number: int

class ASTParser:
    """Abstract Syntax Tree parser for different programming languages"""
    
    def __init__(self):
        self.supported_languages = ['python', 'javascript', 'typescript']
    
    def parse_file(self, file_path: str, language: str) -> List[CodeSnippet]:
        """
        Parse a file and extract code snippets
        
        Args:
            file_path: Path to the file
            language: Programming language
            
        Returns:
            List of CodeSnippet objects
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if language == 'python':
                return self._parse_python(content, file_path)
            elif language in ['javascript', 'typescript']:
                return self._parse_javascript(content, file_path)
            else:
                logger.warning(f"Unsupported language: {language}")
                return []
                
        except Exception as e:
            logger.error(f"Failed to parse file {file_path}: {str(e)}")
            return []
    
    def _parse_python(self, content: str, file_path: str) -> List[CodeSnippet]:
        """Parse Python code and extract functions, classes, and UI elements"""
        snippets = []
        
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    snippet = CodeSnippet(
                        file_path=file_path,
                        language='python',
                        snippet_type='function',
                        name=node.name,
                        content=ast.unparse(node),
                        line_start=node.lineno,
                        line_end=node.end_lineno,
                        metadata={
                            'args': [arg.arg for arg in node.args.args],
                            'decorators': [ast.unparse(d) for d in node.decorator_list],
                            'docstring': ast.get_docstring(node)
                        }
                    )
                    snippets.append(snippet)
                
                elif isinstance(node, ast.ClassDef):
                    snippet = CodeSnippet(
                        file_path=file_path,
                        language='python',
                        snippet_type='class',
                        name=node.name,
                        content=ast.unparse(node),
                        line_start=node.lineno,
                        line_end=node.end_lineno,
                        metadata={
                            'bases': [ast.unparse(base) for base in node.bases],
                            'docstring': ast.get_docstring(node)
                        }
                    )
                    snippets.append(snippet)
                
                # Look for UI-related patterns (e.g., Playwright selectors)
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Attribute):
                        if node.func.attr in ['click', 'fill', 'type', 'select_option']:
                            # This might be a UI interaction
                            selector = self._extract_selector_from_call(node)
                            if selector:
                                ui_element = UIElement(
                                    selector=selector,
                                    element_type='interaction',
                                    attributes={},
                                    text_content=None,
                                    file_path=file_path,
                                    line_number=node.lineno
                                )
                                # Convert to snippet
                                snippet = CodeSnippet(
                                    file_path=file_path,
                                    language='python',
                                    snippet_type='ui_interaction',
                                    name=f"ui_interaction_{node.lineno}",
                                    content=ast.unparse(node),
                                    line_start=node.lineno,
                                    line_end=node.end_lineno,
                                    metadata={'ui_element': ui_element}
                                )
                                snippets.append(snippet)
        
        except SyntaxError as e:
            logger.warning(f"Syntax error in Python file {file_path}: {str(e)}")
        
        return snippets
    
    def _parse_javascript(self, content: str, file_path: str) -> List[CodeSnippet]:
        """Parse JavaScript/TypeScript code and extract functions, components, and UI elements"""
        snippets = []
        
        # Extract functions using regex (simplified approach)
        function_patterns = [
            r'function\s+(\w+)\s*\([^)]*\)\s*\{[^}]*\}',
            r'const\s+(\w+)\s*=\s*\([^)]*\)\s*=>\s*\{[^}]*\}',
            r'let\s+(\w+)\s*=\s*\([^)]*\)\s*=>\s*\{[^}]*\}',
            r'var\s+(\w+)\s*=\s*\([^)]*\)\s*=>\s*\{[^}]*\}'
        ]
        
        for pattern in function_patterns:
            matches = re.finditer(pattern, content, re.MULTILINE | re.DOTALL)
            for match in matches:
                function_name = match.group(1)
                function_content = match.group(0)
                
                # Count lines
                lines_before = content[:match.start()].count('\n')
                line_start = lines_before + 1
                line_end = line_start + function_content.count('\n')
                
                snippet = CodeSnippet(
                    file_path=file_path,
                    language='javascript',
                    snippet_type='function',
                    name=function_name,
                    content=function_content,
                    line_start=line_start,
                    line_end=line_end,
                    metadata={}
                )
                snippets.append(snippet)
        
        # Extract React components
        component_patterns = [
            r'function\s+(\w+)\s*\([^)]*\)\s*\{[^}]*return\s*\([^)]*\)[^}]*\}',
            r'const\s+(\w+)\s*=\s*\([^)]*\)\s*=>\s*\{[^}]*return\s*\([^)]*\)[^}]*\}'
        ]
        
        for pattern in component_patterns:
            matches = re.finditer(pattern, content, re.MULTILINE | re.DOTALL)
            for match in matches:
                component_name = match.group(1)
                component_content = match.group(0)
                
                lines_before = content[:match.start()].count('\n')
                line_start = lines_before + 1
                line_end = line_start + component_content.count('\n')
                
                snippet = CodeSnippet(
                    file_path=file_path,
                    language='javascript',
                    snippet_type='component',
                    name=component_name,
                    content=component_content,
                    line_start=line_start,
                    line_end=line_end,
                    metadata={}
                )
                snippets.append(snippet)
        
        # Extract UI elements (CSS selectors, data attributes, etc.)
        ui_elements = self._extract_ui_elements_from_js(content, file_path)
        for element in ui_elements:
            snippet = CodeSnippet(
                file_path=file_path,
                language='javascript',
                snippet_type='ui_element',
                name=f"ui_element_{element.line_number}",
                content=element.selector,
                line_start=element.line_number,
                line_end=element.line_number,
                metadata={'ui_element': element}
            )
            snippets.append(snippet)
        
        return snippets
    
    def _extract_selector_from_call(self, node: ast.Call) -> Optional[str]:
        """Extract selector from a Playwright call"""
        try:
            if node.args:
                first_arg = node.args[0]
                if isinstance(first_arg, ast.Constant):
                    return first_arg.value
                elif isinstance(first_arg, ast.Str):
                    return first_arg.s
        except:
            pass
        return None
    
    def _extract_ui_elements_from_js(self, content: str, file_path: str) -> List[UIElement]:
        """Extract UI elements from JavaScript/TypeScript code"""
        elements = []
        
        # Look for CSS selectors
        selector_patterns = [
            r'["\']([^"\']*\.css[^"\']*)["\']',
            r'["\']([^"\']*\[data-[^"\']*\][^"\']*)["\']',
            r'["\']([^"\']*#[^"\']*)["\']',
            r'["\']([^"\']*\.[^"\']*)["\']'
        ]
        
        for pattern in selector_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                selector = match.group(1)
                line_number = content[:match.start()].count('\n') + 1
                
                # Determine element type from selector
                element_type = self._determine_element_type(selector)
                
                element = UIElement(
                    selector=selector,
                    element_type=element_type,
                    attributes={},
                    text_content=None,
                    file_path=file_path,
                    line_number=line_number
                )
                elements.append(element)
        
        return elements
    
    def _determine_element_type(self, selector: str) -> str:
        """Determine UI element type from CSS selector"""
        if 'button' in selector.lower():
            return 'button'
        elif 'input' in selector.lower():
            return 'input'
        elif 'link' in selector.lower() or 'a[' in selector:
            return 'link'
        elif 'form' in selector.lower():
            return 'form'
        elif 'table' in selector.lower():
            return 'table'
        else:
            return 'div'
    
    def extract_testable_elements(self, snippets: List[CodeSnippet]) -> List[Dict[str, Any]]:
        """
        Extract elements that can be tested from code snippets
        
        Args:
            snippets: List of CodeSnippet objects
            
        Returns:
            List of testable elements with metadata
        """
        testable_elements = []
        
        for snippet in snippets:
            if snippet.snippet_type in ['function', 'component']:
                # Extract potential test cases
                test_cases = self._generate_test_cases(snippet)
                
                element = {
                    'name': snippet.name,
                    'type': snippet.snippet_type,
                    'file_path': snippet.file_path,
                    'line_start': snippet.line_start,
                    'line_end': snippet.line_end,
                    'language': snippet.language,
                    'test_cases': test_cases,
                    'metadata': snippet.metadata
                }
                testable_elements.append(element)
            
            elif snippet.snippet_type in ['ui_element', 'ui_interaction']:
                # Extract UI test scenarios
                ui_tests = self._generate_ui_test_scenarios(snippet)
                
                element = {
                    'name': snippet.name,
                    'type': snippet.snippet_type,
                    'file_path': snippet.file_path,
                    'line_start': snippet.line_start,
                    'line_end': snippet.line_end,
                    'language': snippet.language,
                    'test_cases': ui_tests,
                    'metadata': snippet.metadata
                }
                testable_elements.append(element)
        
        return testable_elements
    
    def _generate_test_cases(self, snippet: CodeSnippet) -> List[Dict[str, Any]]:
        """Generate potential test cases for a code snippet"""
        test_cases = []
        
        if snippet.language == 'python':
            # For Python functions, generate unit test cases
            if snippet.snippet_type == 'function':
                test_cases.append({
                    'type': 'unit_test',
                    'description': f'Test {snippet.name} function',
                    'test_name': f'test_{snippet.name}',
                    'priority': 'medium'
                })
        
        elif snippet.language in ['javascript', 'typescript']:
            # For JS/TS components, generate component tests
            if snippet.snippet_type == 'component':
                test_cases.append({
                    'type': 'component_test',
                    'description': f'Test {snippet.name} component rendering',
                    'test_name': f'test_{snippet.name}_rendering',
                    'priority': 'high'
                })
        
        return test_cases
    
    def _generate_ui_test_scenarios(self, snippet: CodeSnippet) -> List[Dict[str, Any]]:
        """Generate UI test scenarios for UI elements"""
        test_scenarios = []
        
        if 'ui_element' in snippet.metadata:
            ui_element = snippet.metadata['ui_element']
            
            if ui_element.element_type == 'button':
                test_scenarios.append({
                    'type': 'ui_test',
                    'description': f'Test button click on {ui_element.selector}',
                    'test_name': f'test_button_click_{ui_element.line_number}',
                    'selector': ui_element.selector,
                    'action': 'click',
                    'priority': 'high'
                })
            
            elif ui_element.element_type == 'input':
                test_scenarios.append({
                    'type': 'ui_test',
                    'description': f'Test input field {ui_element.selector}',
                    'test_name': f'test_input_field_{ui_element.line_number}',
                    'selector': ui_element.selector,
                    'action': 'fill',
                    'priority': 'high'
                })
        
        return test_scenarios
