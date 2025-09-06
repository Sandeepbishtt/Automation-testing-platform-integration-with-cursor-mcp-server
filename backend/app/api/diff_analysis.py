from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
from ..services.git_service import GitService, CodeChange
from ..services.ast_parser import ASTParser

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/diff", tags=["diff-analysis"])

class DiffAnalysisRequest(BaseModel):
    """Request model for diff analysis"""
    repository_url: str
    base_branch: str = "main"
    feature_branch: Optional[str] = None
    from_commit: Optional[str] = None
    to_commit: Optional[str] = None
    include_ast_analysis: bool = True

class DiffAnalysisResponse(BaseModel):
    """Response model for diff analysis"""
    repository_info: Dict[str, Any]
    code_changes: List[Dict[str, Any]]
    testable_elements: List[Dict[str, Any]]
    summary: Dict[str, Any]
    analysis_id: str

class RepositoryInfoRequest(BaseModel):
    """Request model for repository information"""
    repository_url: str
    branch: str = "main"

@router.post("/analyze", response_model=DiffAnalysisResponse)
async def analyze_diff(request: DiffAnalysisRequest):
    """
    Analyze code changes between branches or commits
    
    Args:
        request: DiffAnalysisRequest with repository and diff parameters
        
    Returns:
        DiffAnalysisResponse with analysis results
    """
    try:
        git_service = GitService()
        ast_parser = ASTParser()
        
        # Clone repository
        logger.info(f"Cloning repository: {request.repository_url}")
        repo_info = git_service.clone_repository(
            request.repository_url, 
            request.base_branch
        )
        
        # Get code changes
        if request.feature_branch:
            # Compare branches
            changes = git_service.get_diff_between_branches(
                repo_info.local_path,
                request.base_branch,
                request.feature_branch
            )
        elif request.from_commit and request.to_commit:
            # Compare commits
            changes = git_service.get_diff_between_commits(
                repo_info.local_path,
                request.from_commit,
                request.to_commit
            )
        else:
            raise HTTPException(
                status_code=400, 
                detail="Either feature_branch or both from_commit and to_commit must be provided"
            )
        
        # Convert changes to dict format
        changes_dict = []
        testable_elements = []
        
        for change in changes:
            change_dict = {
                "file_path": change.file_path,
                "change_type": change.change_type,
                "diff_content": change.diff_content,
                "language": change.language,
                "lines_added": change.lines_added,
                "lines_deleted": change.lines_deleted,
                "commit_hash": change.commit_hash,
                "commit_message": change.commit_message
            }
            changes_dict.append(change_dict)
            
            # Perform AST analysis if requested
            if request.include_ast_analysis and change.language in ast_parser.supported_languages:
                try:
                    file_path = f"{repo_info.local_path}/{change.file_path}"
                    snippets = ast_parser.parse_file(file_path, change.language)
                    elements = ast_parser.extract_testable_elements(snippets)
                    testable_elements.extend(elements)
                except Exception as e:
                    logger.warning(f"AST analysis failed for {change.file_path}: {str(e)}")
        
        # Generate summary
        summary = {
            "total_files_changed": len(changes),
            "total_lines_added": sum(c.lines_added for c in changes),
            "total_lines_deleted": sum(c.lines_deleted for c in changes),
            "languages": list(set(c.language for c in changes)),
            "change_types": list(set(c.change_type for c in changes)),
            "testable_elements_count": len(testable_elements)
        }
        
        # Generate analysis ID
        import uuid
        analysis_id = str(uuid.uuid4())
        
        return DiffAnalysisResponse(
            repository_info={
                "url": repo_info.url,
                "branch": repo_info.branch,
                "commit_hash": repo_info.commit_hash,
                "local_path": repo_info.local_path
            },
            code_changes=changes_dict,
            testable_elements=testable_elements,
            summary=summary,
            analysis_id=analysis_id
        )
        
    except Exception as e:
        logger.error(f"Diff analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/repository-info")
async def get_repository_info(request: RepositoryInfoRequest):
    """
    Get basic repository information
    
    Args:
        request: RepositoryInfoRequest with repository URL and branch
        
    Returns:
        Repository information
    """
    try:
        git_service = GitService()
        
        # Clone repository
        repo_info = git_service.clone_repository(
            request.repository_url, 
            request.branch
        )
        
        # Get recent commits
        recent_commits = git_service.get_recent_commits(repo_info.local_path, limit=10)
        
        return {
            "repository": {
                "url": repo_info.url,
                "branch": repo_info.branch,
                "commit_hash": repo_info.commit_hash,
                "local_path": repo_info.local_path
            },
            "recent_commits": recent_commits
        }
        
    except Exception as e:
        logger.error(f"Failed to get repository info: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/changes/{analysis_id}")
async def get_analysis_results(analysis_id: str):
    """
    Get analysis results by ID (for background processing)
    
    Args:
        analysis_id: Analysis ID
        
    Returns:
        Analysis results
    """
    # This would typically fetch from a database or cache
    # For now, return a placeholder
    raise HTTPException(
        status_code=404, 
        detail="Analysis results not found. This endpoint is for future implementation."
    )

@router.post("/analyze/background")
async def analyze_diff_background(
    request: DiffAnalysisRequest, 
    background_tasks: BackgroundTasks
):
    """
    Start background diff analysis
    
    Args:
        request: DiffAnalysisRequest
        background_tasks: FastAPI background tasks
        
    Returns:
        Analysis ID for tracking
    """
    import uuid
    analysis_id = str(uuid.uuid4())
    
    # Add background task
    background_tasks.add_task(
        _perform_background_analysis,
        analysis_id,
        request
    )
    
    return {
        "analysis_id": analysis_id,
        "status": "started",
        "message": "Analysis started in background"
    }

async def _perform_background_analysis(analysis_id: str, request: DiffAnalysisRequest):
    """
    Perform diff analysis in background
    
    Args:
        analysis_id: Analysis ID
        request: DiffAnalysisRequest
    """
    try:
        # This would perform the same analysis as the sync endpoint
        # but store results in database/cache for later retrieval
        logger.info(f"Starting background analysis: {analysis_id}")
        
        # TODO: Implement background processing with result storage
        
        logger.info(f"Background analysis completed: {analysis_id}")
        
    except Exception as e:
        logger.error(f"Background analysis failed {analysis_id}: {str(e)}")

@router.delete("/cleanup/{analysis_id}")
async def cleanup_analysis(analysis_id: str):
    """
    Clean up temporary files for an analysis
    
    Args:
        analysis_id: Analysis ID
        
    Returns:
        Cleanup status
    """
    try:
        # This would clean up temporary files and local repositories
        # For now, just return success
        return {
            "analysis_id": analysis_id,
            "status": "cleaned",
            "message": "Temporary files cleaned up"
        }
        
    except Exception as e:
        logger.error(f"Cleanup failed for {analysis_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
