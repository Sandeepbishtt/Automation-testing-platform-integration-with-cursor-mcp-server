from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
from ..services.jira_service import JiraService, JiraIssue, AcceptanceCriteria

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/jira", tags=["jira-integration"])

class JiraConfig(BaseModel):
    """Jira configuration"""
    jira_url: str
    username: str
    api_token: str

class IssueRequest(BaseModel):
    """Request for Jira issue"""
    issue_key: str

class IssueResponse(BaseModel):
    """Response for Jira issue"""
    issue: Dict[str, Any]
    acceptance_criteria: Dict[str, Any]
    rag_context: str
    related_issues: List[Dict[str, Any]]

class SearchRequest(BaseModel):
    """Request for Jira search"""
    jql: str
    max_results: int = 50

# Global Jira service instance (in production, use proper dependency injection)
jira_service = None

def get_jira_service() -> JiraService:
    """Get Jira service instance"""
    if jira_service is None:
        raise HTTPException(status_code=400, detail="Jira service not configured")
    return jira_service

@router.post("/configure")
async def configure_jira(config: JiraConfig):
    """
    Configure Jira integration
    
    Args:
        config: Jira configuration
        
    Returns:
        Configuration status
    """
    try:
        global jira_service
        jira_service = JiraService(config.jira_url, config.username, config.api_token)
        
        # Test connection by searching for issues
        test_issues = jira_service.search_issues("project IS NOT EMPTY", max_results=1)
        
        return {
            "status": "configured",
            "message": f"Successfully connected to Jira. Found {len(test_issues)} test issues.",
            "jira_url": config.jira_url,
            "username": config.username
        }
        
    except Exception as e:
        logger.error(f"Failed to configure Jira: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/issues/{issue_key}")
async def get_issue(issue_key: str):
    """
    Get Jira issue details and create RAG context
    
    Args:
        issue_key: Jira issue key (e.g., 'PROJ-123')
        
    Returns:
        Issue details with RAG context
    """
    try:
        service = get_jira_service()
        
        # Get issue
        issue = service.get_issue(issue_key)
        
        # Extract acceptance criteria
        acceptance_criteria = service.extract_acceptance_criteria(issue)
        
        # Create RAG context
        rag_context = service.create_rag_context(issue, acceptance_criteria)
        
        # Get related issues
        related_issues = service.get_related_issues(issue_key)
        
        return IssueResponse(
            issue={
                "key": issue.key,
                "summary": issue.summary,
                "description": issue.description,
                "issue_type": issue.issue_type,
                "priority": issue.priority,
                "status": issue.status,
                "assignee": issue.assignee,
                "reporter": issue.reporter,
                "created_date": issue.created_date,
                "updated_date": issue.updated_date,
                "labels": issue.labels,
                "components": issue.components
            },
            acceptance_criteria={
                "criteria": acceptance_criteria.criteria,
                "user_stories": acceptance_criteria.user_stories,
                "business_rules": acceptance_criteria.business_rules,
                "edge_cases": acceptance_criteria.edge_cases
            },
            rag_context=rag_context,
            related_issues=[
                {
                    "key": related.key,
                    "summary": related.summary,
                    "issue_type": related.issue_type,
                    "status": related.status
                }
                for related in related_issues
            ]
        )
        
    except Exception as e:
        logger.error(f"Failed to get Jira issue {issue_key}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search")
async def search_issues(request: SearchRequest):
    """
    Search Jira issues using JQL
    
    Args:
        request: Search request with JQL
        
    Returns:
        List of matching issues
    """
    try:
        service = get_jira_service()
        issues = service.search_issues(request.jql, request.max_results)
        
        issues_data = []
        for issue in issues:
            issues_data.append({
                "key": issue.key,
                "summary": issue.summary,
                "issue_type": issue.issue_type,
                "priority": issue.priority,
                "status": issue.status,
                "assignee": issue.assignee,
                "reporter": issue.reporter,
                "created_date": issue.created_date,
                "labels": issue.labels,
                "components": issue.components
            })
        
        return {
            "jql": request.jql,
            "issues": issues_data,
            "total": len(issues_data)
        }
        
    except Exception as e:
        logger.error(f"Failed to search issues: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/issues/{issue_key}/history")
async def get_issue_history(issue_key: str):
    """
    Get issue change history
    
    Args:
        issue_key: Jira issue key
        
    Returns:
        Issue history
    """
    try:
        service = get_jira_service()
        history = service.get_issue_history(issue_key)
        
        return {
            "issue_key": issue_key,
            "history": history
        }
        
    except Exception as e:
        logger.error(f"Failed to get issue history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/issues/{issue_key}/related")
async def get_related_issues(issue_key: str):
    """
    Get related issues
    
    Args:
        issue_key: Jira issue key
        
    Returns:
        List of related issues
    """
    try:
        service = get_jira_service()
        related_issues = service.get_related_issues(issue_key)
        
        related_data = []
        for issue in related_issues:
            related_data.append({
                "key": issue.key,
                "summary": issue.summary,
                "issue_type": issue.issue_type,
                "priority": issue.priority,
                "status": issue.status,
                "assignee": issue.assignee
            })
        
        return {
            "issue_key": issue_key,
            "related_issues": related_data,
            "total": len(related_data)
        }
        
    except Exception as e:
        logger.error(f"Failed to get related issues: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/issues/{issue_key}/rag-context")
async def create_rag_context(issue_key: str):
    """
    Create RAG context for an issue
    
    Args:
        issue_key: Jira issue key
        
    Returns:
        RAG context string
    """
    try:
        service = get_jira_service()
        
        # Get issue
        issue = service.get_issue(issue_key)
        
        # Extract acceptance criteria
        acceptance_criteria = service.extract_acceptance_criteria(issue)
        
        # Create RAG context
        rag_context = service.create_rag_context(issue, acceptance_criteria)
        
        return {
            "issue_key": issue_key,
            "rag_context": rag_context,
            "acceptance_criteria_count": len(acceptance_criteria.criteria),
            "user_stories_count": len(acceptance_criteria.user_stories),
            "business_rules_count": len(acceptance_criteria.business_rules),
            "edge_cases_count": len(acceptance_criteria.edge_cases)
        }
        
    except Exception as e:
        logger.error(f"Failed to create RAG context: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/projects")
async def get_projects():
    """
    Get available Jira projects
    
    Returns:
        List of projects
    """
    try:
        service = get_jira_service()
        
        # Search for projects
        projects_query = "project IS NOT EMPTY ORDER BY key ASC"
        issues = service.search_issues(projects_query, max_results=100)
        
        # Extract unique projects
        projects = {}
        for issue in issues:
            project_key = issue.key.split('-')[0]
            if project_key not in projects:
                projects[project_key] = {
                    "key": project_key,
                    "name": f"Project {project_key}",
                    "issue_count": 0
                }
            projects[project_key]["issue_count"] += 1
        
        return {
            "projects": list(projects.values()),
            "total": len(projects)
        }
        
    except Exception as e:
        logger.error(f"Failed to get projects: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
