#!/usr/bin/env python3
"""
Test script for diff analysis and test generation functionality
"""

import sys
import os
import asyncio
import tempfile
import shutil
from pathlib import Path

# Add the parent directory to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.git_service import GitService, CodeChange
from app.services.ast_parser import ASTParser
from app.services.test_generator import TestGenerator, TestGenerationRequest

def create_test_repository():
    """Create a temporary test repository with sample code"""
    temp_dir = tempfile.mkdtemp()
    repo_path = os.path.join(temp_dir, "test-repo")
    
    # Create git repository
    import git
    repo = git.Repo.init(repo_path)
    
    # Create sample Python file
    python_file = os.path.join(repo_path, "calculator.py")
    with open(python_file, 'w') as f:
        f.write("""
def add(a, b):
    \"\"\"Add two numbers\"\"\"
    return a + b

def subtract(a, b):
    \"\"\"Subtract b from a\"\"\"
    return a - b

def multiply(a, b):
    \"\"\"Multiply two numbers\"\"\"
    return a * b

class Calculator:
    \"\"\"Simple calculator class\"\"\"
    
    def __init__(self):
        self.history = []
    
    def calculate(self, operation, a, b):
        \"\"\"Perform calculation and store in history\"\"\"
        if operation == 'add':
            result = add(a, b)
        elif operation == 'subtract':
            result = subtract(a, b)
        elif operation == 'multiply':
            result = multiply(a, b)
        else:
            raise ValueError(f"Unknown operation: {operation}")
        
        self.history.append({
            'operation': operation,
            'a': a,
            'b': b,
            'result': result
        })
        return result
""")
    
    # Create sample JavaScript file
    js_file = os.path.join(repo_path, "app.js")
    with open(js_file, 'w') as f:
        f.write("""
function greetUser(name) {
    return `Hello, ${name}!`;
}

const UserComponent = (props) => {
    const { name, age } = props;
    return (
        <div className="user-card">
            <h2>{name}</h2>
            <p>Age: {age}</p>
            <button className="edit-btn" onClick={() => editUser(name)}>
                Edit
            </button>
        </div>
    );
};

function editUser(name) {
    console.log(`Editing user: ${name}`);
}
""")
    
    # Add files to git
    repo.index.add([python_file, js_file])
    repo.index.commit("Initial commit")
    
    # Create a branch and make changes
    repo.create_head('feature-branch')
    repo.heads.feature_branch.checkout()
    
    # Modify Python file
    with open(python_file, 'a') as f:
        f.write("""

def divide(a, b):
    \"\"\"Divide a by b\"\"\"
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b

def power(a, b):
    \"\"\"Raise a to the power of b\"\"\"
    return a ** b
""")
    
    # Modify JavaScript file
    with open(js_file, 'a') as f:
        f.write("""

function deleteUser(id) {
    return fetch(`/api/users/${id}`, {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json'
        }
    });
}

const DeleteButton = ({ userId, onDelete }) => {
    return (
        <button 
            className="delete-btn" 
            data-testid="delete-button"
            onClick={() => onDelete(userId)}
        >
            Delete
        </button>
    );
};
""")
    
    # Commit changes
    repo.index.add([python_file, js_file])
    repo.index.commit("Add new features")
    
    return repo_path, temp_dir

def test_git_service():
    """Test Git service functionality"""
    print("🧪 Testing Git Service...")
    
    try:
        # Create test repository
        repo_path, temp_dir = create_test_repository()
        
        # Test Git service
        git_service = GitService()
        
        # Test diff between branches
        changes = git_service.get_diff_between_branches(
            repo_path, 'main', 'feature-branch'
        )
        
        print(f"✅ Found {len(changes)} changes between branches")
        
        for change in changes:
            print(f"  - {change.file_path}: {change.change_type} ({change.lines_added} added, {change.lines_deleted} deleted)")
        
        # Cleanup
        shutil.rmtree(temp_dir)
        
        return changes
        
    except Exception as e:
        print(f"❌ Git service test failed: {str(e)}")
        return []

def test_ast_parser():
    """Test AST parser functionality"""
    print("\n🧪 Testing AST Parser...")
    
    try:
        # Create test repository
        repo_path, temp_dir = create_test_repository()
        
        # Test AST parser
        ast_parser = ASTParser()
        
        # Parse Python file
        python_file = os.path.join(repo_path, "calculator.py")
        python_snippets = ast_parser.parse_file(python_file, "python")
        
        print(f"✅ Found {len(python_snippets)} snippets in Python file")
        for snippet in python_snippets:
            print(f"  - {snippet.name} ({snippet.snippet_type})")
        
        # Parse JavaScript file
        js_file = os.path.join(repo_path, "app.js")
        js_snippets = ast_parser.parse_file(js_file, "javascript")
        
        print(f"✅ Found {len(js_snippets)} snippets in JavaScript file")
        for snippet in js_snippets:
            print(f"  - {snippet.name} ({snippet.snippet_type})")
        
        # Extract testable elements
        all_snippets = python_snippets + js_snippets
        testable_elements = ast_parser.extract_testable_elements(all_snippets)
        
        print(f"✅ Found {len(testable_elements)} testable elements")
        
        # Cleanup
        shutil.rmtree(temp_dir)
        
        return testable_elements
        
    except Exception as e:
        print(f"❌ AST parser test failed: {str(e)}")
        return []

def test_test_generator():
    """Test test generator functionality"""
    print("\n🧪 Testing Test Generator...")
    
    try:
        # Create test data
        code_changes = [
            {
                "file_path": "calculator.py",
                "change_type": "modified",
                "language": "python",
                "lines_added": 10,
                "lines_deleted": 0
            }
        ]
        
        testable_elements = [
            {
                "name": "add",
                "type": "function",
                "language": "python",
                "file_path": "calculator.py",
                "line_start": 2,
                "line_end": 5
            },
            {
                "name": "Calculator",
                "type": "class",
                "language": "python",
                "file_path": "calculator.py",
                "line_start": 10,
                "line_end": 30
            }
        ]
        
        # Test test generator
        generator = TestGenerator(model_name="distilgpt2")
        
        request = TestGenerationRequest(
            code_changes=code_changes,
            testable_elements=testable_elements,
            test_type="unit",
            framework="pytest",
            language="python"
        )
        
        generated_tests = generator.generate_tests(request)
        
        print(f"✅ Generated {len(generated_tests)} tests")
        
        for test in generated_tests:
            print(f"  - {test.test_name} ({test.test_type})")
            print(f"    Description: {test.description}")
            print(f"    Duration: {test.estimated_duration}s")
        
        return generated_tests
        
    except Exception as e:
        print(f"❌ Test generator test failed: {str(e)}")
        return []

def main():
    """Main test function"""
    print("🚀 Testing Diff Analysis & Test Generation")
    print("=" * 50)
    
    # Test Git service
    changes = test_git_service()
    
    # Test AST parser
    testable_elements = test_ast_parser()
    
    # Test test generator
    generated_tests = test_test_generator()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    print(f"  - Code changes found: {len(changes)}")
    print(f"  - Testable elements: {len(testable_elements)}")
    print(f"  - Generated tests: {len(generated_tests)}")
    
    if changes and testable_elements and generated_tests:
        print("🎉 All tests passed! Diff analysis and test generation are working.")
    else:
        print("⚠️ Some tests failed. Check the output above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
