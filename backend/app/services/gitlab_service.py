import requests
import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging
from git import Repo
import tempfile
import shutil

logger = logging.getLogger(__name__)

@dataclass
class GitLabRepository:
    """GitLab repository information"""
    id: int
    name: str
    path: str
    web_url: str
    ssh_url: str
    http_url: str
    default_branch: str
    description: Optional[str] = None

@dataclass
class GitLabBranch:
    """GitLab branch information"""
    name: str
    commit_id: str
    commit_message: str
    commit_date: str
    protected: bool = False

class GitLabService:
    """Service for GitLab operations"""
    
    def __init__(self, gitlab_url: str, access_token: str):
        self.gitlab_url = gitlab_url.rstrip('/')
        self.access_token = access_token
        self.api_base = f"{self.gitlab_url}/api/v4"
        self.headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
    
    def get_repositories(self, group_id: Optional[int] = None) -> List[GitLabRepository]:
        """
        Get repositories from GitLab
        
        Args:
            group_id: Optional group ID to filter repositories
            
        Returns:
            List of GitLabRepository objects
        """
        try:
            url = f"{self.api_base}/projects"
            params = {'per_page': 100}
            
            if group_id:
                params['group_id'] = group_id
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            repos = []
            for repo_data in response.json():
                repo = GitLabRepository(
                    id=repo_data['id'],
                    name=repo_data['name'],
                    path=repo_data['path'],
                    web_url=repo_data['web_url'],
                    ssh_url=repo_data['ssh_url_to_repo'],
                    http_url=repo_data['http_url_to_repo'],
                    default_branch=repo_data['default_branch'],
                    description=repo_data.get('description')
                )
                repos.append(repo)
            
            return repos
            
        except Exception as e:
            logger.error(f"Failed to get repositories: {str(e)}")
            raise
    
    def get_branches(self, project_id: int) -> List[GitLabBranch]:
        """
        Get branches for a project
        
        Args:
            project_id: GitLab project ID
            
        Returns:
            List of GitLabBranch objects
        """
        try:
            url = f"{self.api_base}/projects/{project_id}/repository/branches"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            branches = []
            for branch_data in response.json():
                branch = GitLabBranch(
                    name=branch_data['name'],
                    commit_id=branch_data['commit']['id'],
                    commit_message=branch_data['commit']['message'],
                    commit_date=branch_data['commit']['created_at'],
                    protected=branch_data.get('protected', False)
                )
                branches.append(branch)
            
            return branches
            
        except Exception as e:
            logger.error(f"Failed to get branches: {str(e)}")
            raise
    
    def get_commits(self, project_id: int, branch: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get commits for a branch
        
        Args:
            project_id: GitLab project ID
            branch: Branch name
            limit: Number of commits to return
            
        Returns:
            List of commit dictionaries
        """
        try:
            url = f"{self.api_base}/projects/{project_id}/repository/commits"
            params = {
                'ref_name': branch,
                'per_page': limit
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Failed to get commits: {str(e)}")
            raise
    
    def clone_repository(self, project_id: int, branch: str = "main") -> str:
        """
        Clone a GitLab repository to temporary directory
        
        Args:
            project_id: GitLab project ID
            branch: Branch to clone
            
        Returns:
            Local path to cloned repository
        """
        try:
            # Get repository info
            url = f"{self.api_base}/projects/{project_id}"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            repo_data = response.json()
            
            # Create temporary directory
            temp_dir = tempfile.mkdtemp(prefix=f"gitlab_{project_id}_")
            repo_path = os.path.join(temp_dir, repo_data['path'])
            
            # Clone repository
            clone_url = f"{self.gitlab_url}/{repo_data['path_with_namespace']}.git"
            
            # Use personal access token for authentication
            auth_url = clone_url.replace('https://', f'https://oauth2:{self.access_token}@')
            
            logger.info(f"Cloning {clone_url} to {repo_path}")
            repo = Repo.clone_from(auth_url, repo_path, branch=branch)
            
            return repo_path
            
        except Exception as e:
            logger.error(f"Failed to clone repository: {str(e)}")
            raise
    
    def get_diff(self, project_id: int, from_branch: str, to_branch: str) -> str:
        """
        Get diff between two branches
        
        Args:
            project_id: GitLab project ID
            from_branch: Source branch
            to_branch: Target branch
            
        Returns:
            Diff content as string
        """
        try:
            url = f"{self.api_base}/projects/{project_id}/repository/compare"
            params = {
                'from': from_branch,
                'to': to_branch
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            diff_data = response.json()
            return diff_data.get('diff', '')
            
        except Exception as e:
            logger.error(f"Failed to get diff: {str(e)}")
            raise
    
    def create_merge_request(self, project_id: int, source_branch: str, target_branch: str, title: str, description: str = "") -> Dict[str, Any]:
        """
        Create a merge request
        
        Args:
            project_id: GitLab project ID
            source_branch: Source branch
            target_branch: Target branch
            title: Merge request title
            description: Merge request description
            
        Returns:
            Merge request data
        """
        try:
            url = f"{self.api_base}/projects/{project_id}/merge_requests"
            data = {
                'source_branch': source_branch,
                'target_branch': target_branch,
                'title': title,
                'description': description
            }
            
            response = requests.post(url, headers=self.headers, json=data)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Failed to create merge request: {str(e)}")
            raise
    
    def get_project_info(self, project_id: int) -> Dict[str, Any]:
        """
        Get detailed project information
        
        Args:
            project_id: GitLab project ID
            
        Returns:
            Project information
        """
        try:
            url = f"{self.api_base}/projects/{project_id}"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Failed to get project info: {str(e)}")
            raise
