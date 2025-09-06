#!/usr/bin/env python3
"""
Comprehensive verification script for AI Testing Platform setup
"""

import subprocess
import sys
import os
import time
import requests
from pathlib import Path

def run_command(command, description):
    """Run a command and return success status"""
    print(f"🔍 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} - SUCCESS")
            return True
        else:
            print(f"❌ {description} - FAILED")
            print(f"Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ {description} - ERROR: {str(e)}")
        return False

def check_docker_services():
    """Check if Docker services are running"""
    print("\n🐳 Checking Docker Services...")
    
    services = [
        ("postgres", "PostgreSQL Database"),
        ("qdrant", "Qdrant Vector Database"),
        ("minio", "MinIO Object Storage"),
        ("redis", "Redis Cache")
    ]
    
    all_running = True
    for service, description in services:
        result = subprocess.run(
            f"docker ps --filter name={service} --format '{{{{.Names}}}}'",
            shell=True, capture_output=True, text=True
        )
        if service in result.stdout:
            print(f"✅ {description} is running")
        else:
            print(f"❌ {description} is not running")
            all_running = False
    
    return all_running

def check_ports():
    """Check if required ports are accessible"""
    print("\n🔌 Checking Port Accessibility...")
    
    ports = [
        (5432, "PostgreSQL"),
        (6333, "Qdrant"),
        (9000, "MinIO"),
        (6379, "Redis")
    ]
    
    all_accessible = True
    for port, service in ports:
        try:
            response = requests.get(f"http://localhost:{port}", timeout=2)
            print(f"✅ {service} (port {port}) is accessible")
        except:
            try:
                # Try TCP connection for PostgreSQL
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex(('localhost', port))
                sock.close()
                if result == 0:
                    print(f"✅ {service} (port {port}) is accessible")
                else:
                    print(f"❌ {service} (port {port}) is not accessible")
                    all_accessible = False
            except:
                print(f"❌ {service} (port {port}) is not accessible")
                all_accessible = False
    
    return all_accessible

def check_python_environment():
    """Check Python environment and dependencies"""
    print("\n🐍 Checking Python Environment...")
    
    checks = [
        ("python3 --version", "Python 3.x installation"),
        ("pip --version", "Pip installation"),
        ("python3 -c 'import torch; print(f\"PyTorch {torch.__version__}\")'", "PyTorch installation"),
        ("python3 -c 'import transformers; print(f\"Transformers {transformers.__version__}\")'", "Transformers installation"),
        ("python3 -c 'import sentence_transformers; print(\"Sentence Transformers OK\")'", "Sentence Transformers installation"),
        ("python3 -c 'import qdrant_client; print(\"Qdrant Client OK\")'", "Qdrant Client installation"),
        ("python3 -c 'import playwright; print(\"Playwright OK\")'", "Playwright installation"),
    ]
    
    all_passed = True
    for command, description in checks:
        if not run_command(command, description):
            all_passed = False
    
    return all_passed

def check_angular_environment():
    """Check Angular environment"""
    print("\n🅰️ Checking Angular Environment...")
    
    checks = [
        ("node --version", "Node.js installation"),
        ("npm --version", "NPM installation"),
        ("ng version", "Angular CLI installation"),
    ]
    
    all_passed = True
    for command, description in checks:
        if not run_command(command, description):
            all_passed = True  # Angular is optional for backend testing
    
    return all_passed

def run_backend_tests():
    """Run backend verification tests"""
    print("\n🧪 Running Backend Tests...")
    
    # Change to backend directory
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return False
    
    os.chdir(backend_dir)
    
    # Run embedding test
    print("🔍 Testing Embeddings and Qdrant...")
    embedding_result = run_command(
        "python tests/test_embeddings_qdrant.py",
        "Embeddings and Qdrant integration"
    )
    
    # Run LLM test
    print("🔍 Testing Small LLM...")
    llm_result = run_command(
        "python tests/test_small_llm.py",
        "Small LLM generation"
    )
    
    # Run test runner test
    print("🔍 Testing Playwright Test Runner...")
    runner_result = run_command(
        "python tests/test_runner_test.py",
        "Playwright Test Runner"
    )
    
    # Run diff analysis test
    print("🔍 Testing Diff Analysis & Test Generation...")
    diff_result = run_command(
        "python tests/test_diff_analysis.py",
        "Diff Analysis & Test Generation"
    )
    
    os.chdir("..")
    
    return embedding_result and llm_result and runner_result and diff_result

def main():
    """Main verification function"""
    print("🚀 AI Testing Platform - Setup Verification")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("infra/docker-compose.yml").exists():
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Overall status tracking
    all_passed = True
    
    # Check Docker services
    if not check_docker_services():
        print("⚠️ Some Docker services are not running. Run: cd infra && docker-compose up -d")
        all_passed = False
    
    # Check ports
    if not check_ports():
        print("⚠️ Some ports are not accessible. Check Docker services.")
        all_passed = False
    
    # Check Python environment
    if not check_python_environment():
        print("⚠️ Python environment issues detected. Check virtual environment and dependencies.")
        all_passed = False
    
    # Check Angular environment (optional)
    check_angular_environment()
    
    # Run backend tests
    if not run_backend_tests():
        print("⚠️ Backend tests failed. Check logs above.")
        all_passed = False
    
    # Final summary
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All verifications passed! Your setup is ready.")
        print("\nNext steps:")
        print("1. Start the backend API: cd backend && python -m uvicorn app.main:app --reload")
        print("2. Start the frontend: cd frontend && ng serve")
        print("3. Access the application at http://localhost:4200")
    else:
        print("❌ Some verifications failed. Please check the issues above.")
        print("\nTroubleshooting:")
        print("1. Ensure Docker is running")
        print("2. Run: cd infra && docker-compose up -d")
        print("3. Activate virtual environment: source .venv/bin/activate")
        print("4. Install dependencies: pip install -r backend/requirements.txt")
        sys.exit(1)

if __name__ == "__main__":
    main()
