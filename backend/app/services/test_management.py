import uuid
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class TestStatus(Enum):
    """Test execution status"""
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    SKIPPED = "skipped"

class BugStatus(Enum):
    """Bug status"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"

@dataclass
class TestExecution:
    """Test execution record"""
    id: str
    test_name: str
    test_type: str
    status: TestStatus
    start_time: datetime
    end_time: Optional[datetime]
    duration: Optional[float]
    output: str
    error_message: Optional[str]
    screenshots: List[str]
    metadata: Dict[str, Any]

@dataclass
class TestSuite:
    """Test suite record"""
    id: str
    name: str
    jira_issue_key: Optional[str]
    gitlab_project_id: Optional[int]
    base_branch: str
    feature_branch: str
    created_at: datetime
    tests: List[TestExecution]
    summary: Dict[str, Any]

@dataclass
class Bug:
    """Bug record"""
    id: str
    title: str
    description: str
    severity: str
    status: BugStatus
    test_execution_id: str
    jira_issue_key: Optional[str]
    assigned_to: Optional[str]
    created_at: datetime
    updated_at: datetime

class TestManagementService:
    """Service for managing test execution and results"""
    
    def __init__(self):
        self.test_suites: Dict[str, TestSuite] = {}
        self.test_executions: Dict[str, TestExecution] = {}
        self.bugs: Dict[str, Bug] = {}
    
    def create_test_suite(self, name: str, jira_issue_key: Optional[str] = None,
                         gitlab_project_id: Optional[int] = None,
                         base_branch: str = "main", feature_branch: str = "feature") -> TestSuite:
        """Create a new test suite"""
        suite_id = str(uuid.uuid4())
        suite = TestSuite(
            id=suite_id,
            name=name,
            jira_issue_key=jira_issue_key,
            gitlab_project_id=gitlab_project_id,
            base_branch=base_branch,
            feature_branch=feature_branch,
            created_at=datetime.now(),
            tests=[],
            summary={
                "total": 0,
                "passed": 0,
                "failed": 0,
                "error": 0,
                "skipped": 0,
                "duration": 0.0
            }
        )
        
        self.test_suites[suite_id] = suite
        logger.info(f"Created test suite: {suite_id}")
        
        return suite
    
    def add_test_execution(self, suite_id: str, test_name: str, test_type: str,
                          metadata: Dict[str, Any]) -> TestExecution:
        """Add a test execution to a suite"""
        if suite_id not in self.test_suites:
            raise ValueError(f"Test suite {suite_id} not found")
        
        execution_id = str(uuid.uuid4())
        execution = TestExecution(
            id=execution_id,
            test_name=test_name,
            test_type=test_type,
            status=TestStatus.PENDING,
            start_time=datetime.now(),
            end_time=None,
            duration=None,
            output="",
            error_message=None,
            screenshots=[],
            metadata=metadata
        )
        
        self.test_executions[execution_id] = execution
        self.test_suites[suite_id].tests.append(execution)
        
        logger.info(f"Added test execution: {execution_id} to suite: {suite_id}")
        
        return execution
    
    def update_test_status(self, execution_id: str, status: TestStatus,
                          output: str = "", error_message: Optional[str] = None,
                          screenshots: List[str] = None, duration: Optional[float] = None):
        """Update test execution status"""
        if execution_id not in self.test_executions:
            raise ValueError(f"Test execution {execution_id} not found")
        
        execution = self.test_executions[execution_id]
        execution.status = status
        execution.output = output
        execution.error_message = error_message
        
        if screenshots:
            execution.screenshots = screenshots
        
        if duration:
            execution.duration = duration
        
        if status in [TestStatus.PASSED, TestStatus.FAILED, TestStatus.ERROR, TestStatus.SKIPPED]:
            execution.end_time = datetime.now()
        
        # Update suite summary
        self._update_suite_summary(execution)
        
        logger.info(f"Updated test execution {execution_id} status to {status}")
    
    def _update_suite_summary(self, execution: TestExecution):
        """Update test suite summary"""
        for suite in self.test_suites.values():
            if execution in suite.tests:
                summary = suite.summary
                summary["total"] = len(suite.tests)
                summary["passed"] = len([t for t in suite.tests if t.status == TestStatus.PASSED])
                summary["failed"] = len([t for t in suite.tests if t.status == TestStatus.FAILED])
                summary["error"] = len([t for t in suite.tests if t.status == TestStatus.ERROR])
                summary["skipped"] = len([t for t in suite.tests if t.status == TestStatus.SKIPPED])
                summary["duration"] = sum([t.duration or 0 for t in suite.tests])
                break
    
    def create_bug(self, title: str, description: str, test_execution_id: str,
                  severity: str = "medium", jira_issue_key: Optional[str] = None,
                  assigned_to: Optional[str] = None) -> Bug:
        """Create a bug from failed test"""
        if test_execution_id not in self.test_executions:
            raise ValueError(f"Test execution {test_execution_id} not found")
        
        bug_id = str(uuid.uuid4())
        now = datetime.now()
        
        bug = Bug(
            id=bug_id,
            title=title,
            description=description,
            severity=severity,
            status=BugStatus.OPEN,
            test_execution_id=test_execution_id,
            jira_issue_key=jira_issue_key,
            assigned_to=assigned_to,
            created_at=now,
            updated_at=now
        )
        
        self.bugs[bug_id] = bug
        logger.info(f"Created bug: {bug_id} for test execution: {test_execution_id}")
        
        return bug
    
    def get_test_suite(self, suite_id: str) -> Optional[TestSuite]:
        """Get test suite by ID"""
        return self.test_suites.get(suite_id)
    
    def get_test_execution(self, execution_id: str) -> Optional[TestExecution]:
        """Get test execution by ID"""
        return self.test_executions.get(execution_id)
    
    def get_bug(self, bug_id: str) -> Optional[Bug]:
        """Get bug by ID"""
        return self.bugs.get(bug_id)
    
    def get_test_suites_by_jira_issue(self, jira_issue_key: str) -> List[TestSuite]:
        """Get test suites for a Jira issue"""
        return [suite for suite in self.test_suites.values() 
                if suite.jira_issue_key == jira_issue_key]
    
    def get_failed_tests(self, suite_id: str) -> List[TestExecution]:
        """Get failed tests from a suite"""
        if suite_id not in self.test_suites:
            return []
        
        suite = self.test_suites[suite_id]
        return [test for test in suite.tests 
                if test.status in [TestStatus.FAILED, TestStatus.ERROR]]
    
    def get_bugs_by_test_execution(self, test_execution_id: str) -> List[Bug]:
        """Get bugs for a test execution"""
        return [bug for bug in self.bugs.values() 
                if bug.test_execution_id == test_execution_id]
    
    def get_test_suite_summary(self, suite_id: str) -> Dict[str, Any]:
        """Get test suite summary"""
        if suite_id not in self.test_suites:
            return {}
        
        suite = self.test_suites[suite_id]
        return {
            "suite_id": suite.id,
            "name": suite.name,
            "jira_issue_key": suite.jira_issue_key,
            "gitlab_project_id": suite.gitlab_project_id,
            "base_branch": suite.base_branch,
            "feature_branch": suite.feature_branch,
            "created_at": suite.created_at.isoformat(),
            "summary": suite.summary,
            "test_count": len(suite.tests),
            "failed_tests": len([t for t in suite.tests if t.status in [TestStatus.FAILED, TestStatus.ERROR]]),
            "bugs": len([b for b in self.bugs.values() if b.test_execution_id in [t.id for t in suite.tests]])
        }
