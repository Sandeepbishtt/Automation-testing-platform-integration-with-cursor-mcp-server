import git
import os
import tempfile
import shutil
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class CodeChange:
    """Represents a code change with metadata"""
    file_path: str
    change_type: str  # 'added', 'modified', 'deleted'
    diff_content: str
    language: str
    lines_added: int
    lines_deleted: int
    commit_hash: str
    commit_message: str

@dataclass
class RepositoryInfo:
    """Repository information"""
    url: str
    branch: str
    commit_hash: str
    local_path: str

class GitService:
    """Service for Git operations and diff analysis"""
    
    def __init__(self, temp_dir: str = "/tmp/ai-testing-repos"):
        self.temp_dir = temp_dir
        os.makedirs(temp_dir, exist_ok=True)
    
    def clone_repository(self, repo_url: str, branch: str = "main") -> RepositoryInfo:
        """
        Clone a repository to a temporary directory
        
        Args:
            repo_url: Git repository URL
            branch: Branch to clone
            
        Returns:
            RepositoryInfo with repository details
        """
        try:
            # Create unique directory for this repo
            repo_name = repo_url.split('/')[-1].replace('.git', '')
            repo_path = os.path.join(self.temp_dir, f"{repo_name}_{branch}")
            
            # Remove existing directory if it exists
            if os.path.exists(repo_path):
                shutil.rmtree(repo_path)
            
            logger.info(f"Cloning {repo_url} to {repo_path}")
            repo = git.Repo.clone_from(repo_url, repo_path, branch=branch)
            
            return RepositoryInfo(
                url=repo_url,
                branch=branch,
                commit_hash=repo.head.commit.hexsha,
                local_path=repo_path
            )
            
        except Exception as e:
            logger.error(f"Failed to clone repository {repo_url}: {str(e)}")
            raise
    
    def get_diff_between_commits(self, repo_path: str, 
                                from_commit: str, 
                                to_commit: str) -> List[CodeChange]:
        """
        Get diff between two commits
        
        Args:
            repo_path: Local repository path
            from_commit: Starting commit hash
            to_commit: Ending commit hash
            
        Returns:
            List of CodeChange objects
        """
        try:
            repo = git.Repo(repo_path)
            
            # Get the commits
            from_commit_obj = repo.commit(from_commit)
            to_commit_obj = repo.commit(to_commit)
            
            # Get diff
            diff = from_commit_obj.diff(to_commit_obj)
            
            changes = []
            for diff_item in diff:
                if diff_item.a_path and diff_item.b_path:
                    # Modified file
                    change_type = 'modified'
                    file_path = diff_item.b_path
                elif diff_item.a_path and not diff_item.b_path:
                    # Deleted file
                    change_type = 'deleted'
                    file_path = diff_item.a_path
                else:
                    # Added file
                    change_type = 'added'
                    file_path = diff_item.b_path
                
                # Determine language from file extension
                language = self._get_language_from_path(file_path)
                
                # Get diff content
                diff_content = diff_item.diff.decode('utf-8') if diff_item.diff else ""
                
                # Count lines
                lines_added = len([line for line in diff_content.split('\n') 
                                 if line.startswith('+') and not line.startswith('+++')])
                lines_deleted = len([line for line in diff_content.split('\n') 
                                   if line.startswith('-') and not line.startswith('---')])
                
                changes.append(CodeChange(
                    file_path=file_path,
                    change_type=change_type,
                    diff_content=diff_content,
                    language=language,
                    lines_added=lines_added,
                    lines_deleted=lines_deleted,
                    commit_hash=to_commit_obj.hexsha,
                    commit_message=to_commit_obj.message
                ))
            
            return changes
            
        except Exception as e:
            logger.error(f"Failed to get diff between commits: {str(e)}")
            raise
    
    def get_diff_between_branches(self, repo_path: str, 
                                base_branch: str, 
                                feature_branch: str) -> List[CodeChange]:
        """
        Get diff between two branches
        
        Args:
            repo_path: Local repository path
            base_branch: Base branch (e.g., main)
            feature_branch: Feature branch
            
        Returns:
            List of CodeChange objects
        """
        try:
            repo = git.Repo(repo_path)
            
            # Fetch latest changes
            repo.remotes.origin.fetch()
            
            # Get diff between branches
            diff = repo.heads[base_branch].commit.diff(repo.heads[feature_branch].commit)
            
            changes = []
            for diff_item in diff:
                if diff_item.a_path and diff_item.b_path:
                    change_type = 'modified'
                    file_path = diff_item.b_path
                elif diff_item.a_path and not diff_item.b_path:
                    change_type = 'deleted'
                    file_path = diff_item.a_path
                else:
                    change_type = 'added'
                    file_path = diff_item.b_path
                
                language = self._get_language_from_path(file_path)
                diff_content = diff_item.diff.decode('utf-8') if diff_item.diff else ""
                
                lines_added = len([line for line in diff_content.split('\n') 
                                 if line.startswith('+') and not line.startswith('+++')])
                lines_deleted = len([line for line in diff_content.split('\n') 
                                   if line.startswith('-') and not line.startswith('---')])
                
                changes.append(CodeChange(
                    file_path=file_path,
                    change_type=change_type,
                    diff_content=diff_content,
                    language=language,
                    lines_added=lines_added,
                    lines_deleted=lines_deleted,
                    commit_hash=repo.heads[feature_branch].commit.hexsha,
                    commit_message=repo.heads[feature_branch].commit.message
                ))
            
            return changes
            
        except Exception as e:
            logger.error(f"Failed to get diff between branches: {str(e)}")
            raise
    
    def get_file_content(self, repo_path: str, file_path: str, 
                        commit_hash: Optional[str] = None) -> str:
        """
        Get file content at a specific commit
        
        Args:
            repo_path: Local repository path
            file_path: File path relative to repository root
            commit_hash: Commit hash (None for current HEAD)
            
        Returns:
            File content as string
        """
        try:
            repo = git.Repo(repo_path)
            
            if commit_hash:
                commit = repo.commit(commit_hash)
                return commit.tree[file_path].data_stream.read().decode('utf-8')
            else:
                file_path_abs = os.path.join(repo_path, file_path)
                with open(file_path_abs, 'r', encoding='utf-8') as f:
                    return f.read()
                    
        except Exception as e:
            logger.error(f"Failed to get file content for {file_path}: {str(e)}")
            raise
    
    def cleanup_repository(self, repo_path: str):
        """Clean up temporary repository"""
        try:
            if os.path.exists(repo_path):
                shutil.rmtree(repo_path)
                logger.info(f"Cleaned up repository: {repo_path}")
        except Exception as e:
            logger.error(f"Failed to cleanup repository {repo_path}: {str(e)}")
    
    def _get_language_from_path(self, file_path: str) -> str:
        """Determine programming language from file extension"""
        ext = Path(file_path).suffix.lower()
        
        language_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.jsx': 'javascript',
            '.tsx': 'typescript',
            '.html': 'html',
            '.css': 'css',
            '.scss': 'scss',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c',
            '.go': 'go',
            '.rs': 'rust',
            '.php': 'php',
            '.rb': 'ruby',
            '.swift': 'swift',
            '.kt': 'kotlin',
            '.scala': 'scala'
        }
        
        return language_map.get(ext, 'unknown')
    
    def get_recent_commits(self, repo_path: str, limit: int = 10) -> List[Dict]:
        """Get recent commits from repository"""
        try:
            repo = git.Repo(repo_path)
            commits = []
            
            for commit in repo.iter_commits('HEAD', max_count=limit):
                commits.append({
                    'hash': commit.hexsha,
                    'message': commit.message.strip(),
                    'author': commit.author.name,
                    'date': commit.committed_datetime.isoformat()
                })
            
            return commits
            
        except Exception as e:
            logger.error(f"Failed to get recent commits: {str(e)}")
            raise
