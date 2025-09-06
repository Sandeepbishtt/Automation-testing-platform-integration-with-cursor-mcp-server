from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
from ..services.gitlab_service import GitLabService, GitLabRepository, GitLabBranch

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/gitlab", tags=["gitlab-integration"])

class GitLabConfig(BaseModel):
    """GitLab configuration"""
    gitlab_url: str
    access_token: str
    group_id: Optional[int] = None

class RepositorySelectionRequest(BaseModel):
    """Request for repository selection"""
    project_id: int
    base_branch: str
    feature_branch: str

class RepositorySelectionResponse(BaseModel):
    """Response for repository selection"""
    repository: Dict[str, Any]
    branches: List[Dict[str, Any]]
    commits: List[Dict[str, Any]]
    diff_summary: Dict[str, Any]

# Global GitLab service instance (in production, use proper dependency injection)
gitlab_service = None

def get_gitlab_service() -> GitLabService:
    """Get GitLab service instance"""
    if gitlab_service is None:
        raise HTTPException(status_code=400, detail="GitLab service not configured")
    return gitlab_service

@router.post("/configure")
async def configure_gitlab(config: GitLabConfig):
    """
    Configure GitLab integration
    
    Args:
        config: GitLab configuration
        
    Returns:
        Configuration status
    """
    try:
        global gitlab_service
        gitlab_service = GitLabService(config.gitlab_url, config.access_token)
        
        # Test connection by getting repositories
        repos = gitlab_service.get_repositories(config.group_id)
        
        return {
            "status": "configured",
            "message": f"Successfully connected to GitLab. Found {len(repos)} repositories.",
            "gitlab_url": config.gitlab_url,
            "group_id": config.group_id
        }
        
    except Exception as e:
        logger.error(f"Failed to configure GitLab: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/repositories")
async def get_repositories(group_id: Optional[int] = None):
    """
    Get available repositories
    
    Args:
        group_id: Optional group ID to filter repositories
        
    Returns:
        List of repositories
    """
    try:
        service = get_gitlab_service()
        repos = service.get_repositories(group_id)
        
        repos_data = []
        for repo in repos:
            repos_data.append({
                "id": repo.id,
                "name": repo.name,
                "path": repo.path,
                "web_url": repo.web_url,
                "default_branch": repo.default_branch,
                "description": repo.description
            })
        
        return {
            "repositories": repos_data,
            "total": len(repos_data)
        }
        
    except Exception as e:
        logger.error(f"Failed to get repositories: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/repositories/{project_id}/branches")
async def get_branches(project_id: int):
    """
    Get branches for a project
    
    Args:
        project_id: GitLab project ID
        
    Returns:
        List of branches
    """
    try:
        service = get_gitlab_service()
        branches = service.get_branches(project_id)
        
        branches_data = []
        for branch in branches:
            branches_data.append({
                "name": branch.name,
                "commit_id": branch.commit_id,
                "commit_message": branch.commit_message,
                "commit_date": branch.commit_date,
                "protected": branch.protected
            })
        
        return {
            "project_id": project_id,
            "branches": branches_data,
            "total": len(branches_data)
        }
        
    except Exception as e:
        logger.error(f"Failed to get branches: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/repositories/{project_id}/commits")
async def get_commits(project_id: int, branch: str, limit: int = 10):
    """
    Get commits for a branch
    
    Args:
        project_id: GitLab project ID
        branch: Branch name
        limit: Number of commits to return
        
    Returns:
        List of commits
    """
    try:
        service = get_gitlab_service()
        commits = service.get_commits(project_id, branch, limit)
        
        return {
            "project_id": project_id,
            "branch": branch,
            "commits": commits,
            "total": len(commits)
        }
        
    except Exception as e:
        logger.error(f"Failed to get commits: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze-changes")
async def analyze_changes(request: RepositorySelectionRequest):
    """
    Analyze changes between branches
    
    Args:
        request: Repository selection request
        
    Returns:
        Analysis results
    """
    try:
        service = get_gitlab_service()
        
        # Get project info
        project_info = service.get_project_info(request.project_id)
        
        # Get branches
        branches = service.get_branches(request.project_id)
        
        # Get recent commits
        base_commits = service.get_commits(request.project_id, request.base_branch, 5)
        feature_commits = service.get_commits(request.project_id, request.feature_branch, 5)
        
        # Get diff
        diff_content = service.get_diff(request.project_id, request.base_branch, request.feature_branch)
        
        # Analyze diff content
        diff_lines = diff_content.split('\n') if diff_content else []
        files_changed = len([line for line in diff_lines if line.startswith('diff --git')])
        lines_added = len([line for line in diff_lines if line.startswith('+') and not line.startswith('+++')])
        lines_deleted = len([line for line in diff_lines if line.startswith('-') and not line.startswith('---')])
        
        return RepositorySelectionResponse(
            repository={
                "id": project_info['id'],
                "name": project_info['name'],
                "path": project_info['path'],
                "web_url": project_info['web_url'],
                "default_branch": project_info['default_branch']
            },
            branches=[
                {
                    "name": branch.name,
                    "commit_id": branch.commit_id,
                    "commit_message": branch.commit_message,
                    "protected": branch.protected
                }
                for branch in branches
            ],
            commits=feature_commits,
            diff_summary={
                "files_changed": files_changed,
                "lines_added": lines_added,
                "lines_deleted": lines_deleted,
                "total_changes": lines_added + lines_deleted
            }
        )
        
    except Exception as e:
        logger.error(f"Failed to analyze changes: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/repositories/{project_id}/info")
async def get_project_info(project_id: int):
    """
    Get detailed project information
    
    Args:
        project_id: GitLab project ID
        
    Returns:
        Project information
    """
    try:
        service = get_gitlab_service()
        project_info = service.get_project_info(project_id)
        
        return {
            "project": project_info
        }
        
    except Exception as e:
        logger.error(f"Failed to get project info: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/repositories/{project_id}/clone")
async def clone_repository(project_id: int, branch: str = "main"):
    """
    Clone repository to temporary directory
    
    Args:
        project_id: GitLab project ID
        branch: Branch to clone
        
    Returns:
        Clone information
    """
    try:
        service = get_gitlab_service()
        repo_path = service.clone_repository(project_id, branch)
        
        return {
            "project_id": project_id,
            "branch": branch,
            "local_path": repo_path,
            "status": "cloned"
        }
        
    except Exception as e:
        logger.error(f"Failed to clone repository: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
