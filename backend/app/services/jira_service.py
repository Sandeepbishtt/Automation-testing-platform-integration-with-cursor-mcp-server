import requests
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class JiraIssue:
    """Jira issue information"""
    key: str
    summary: str
    description: str
    issue_type: str
    priority: str
    status: str
    assignee: Optional[str]
    reporter: str
    created_date: str
    updated_date: str
    labels: List[str]
    components: List[str]
    custom_fields: Dict[str, Any]

@dataclass
class AcceptanceCriteria:
    """Acceptance criteria from Jira issue"""
    criteria: List[str]
    user_stories: List[str]
    business_rules: List[str]
    edge_cases: List[str]

class JiraService:
    """Service for Jira operations and RAG context extraction"""
    
    def __init__(self, jira_url: str, username: str, api_token: str):
        self.jira_url = jira_url.rstrip('/')
        self.username = username
        self.api_token = api_token
        self.auth = (username, api_token)
        self.headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    def get_issue(self, issue_key: str) -> JiraIssue:
        """
        Get Jira issue details
        
        Args:
            issue_key: Jira issue key (e.g., 'PROJ-123')
            
        Returns:
            JiraIssue object
        """
        try:
            url = f"{self.jira_url}/rest/api/2/issue/{issue_key}"
            response = requests.get(url, auth=self.auth, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            fields = data['fields']
            
            # Extract custom fields (common ones)
            custom_fields = {}
            for key, value in fields.items():
                if key.startswith('customfield_'):
                    custom_fields[key] = value
            
            issue = JiraIssue(
                key=data['key'],
                summary=fields.get('summary', ''),
                description=fields.get('description', ''),
                issue_type=fields['issuetype']['name'],
                priority=fields['priority']['name'],
                status=fields['status']['name'],
                assignee=fields.get('assignee', {}).get('displayName') if fields.get('assignee') else None,
                reporter=fields['reporter']['displayName'],
                created_date=fields['created'],
                updated_date=fields['updated'],
                labels=fields.get('labels', []),
                components=[comp['name'] for comp in fields.get('components', [])],
                custom_fields=custom_fields
            )
            
            return issue
            
        except Exception as e:
            logger.error(f"Failed to get Jira issue {issue_key}: {str(e)}")
            raise
    
    def extract_acceptance_criteria(self, issue: JiraIssue) -> AcceptanceCriteria:
        """
        Extract acceptance criteria from Jira issue description
        
        Args:
            issue: JiraIssue object
            
        Returns:
            AcceptanceCriteria object
        """
        try:
            description = issue.description or ""
            
            # Common patterns for acceptance criteria
            criteria = []
            user_stories = []
            business_rules = []
            edge_cases = []
            
            lines = description.split('\n')
            current_section = None
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Detect sections
                if 'acceptance criteria' in line.lower() or 'ac:' in line.lower():
                    current_section = 'criteria'
                    continue
                elif 'user story' in line.lower() or 'as a' in line.lower():
                    current_section = 'user_story'
                    user_stories.append(line)
                    continue
                elif 'business rule' in line.lower() or 'rule:' in line.lower():
                    current_section = 'business_rule'
                    business_rules.append(line)
                    continue
                elif 'edge case' in line.lower() or 'exception' in line.lower():
                    current_section = 'edge_case'
                    edge_cases.append(line)
                    continue
                
                # Add to current section
                if current_section == 'criteria' and line.startswith(('-', '*', '•')):
                    criteria.append(line.lstrip('-*• '))
                elif current_section == 'user_story' and line.startswith(('-', '*', '•')):
                    user_stories.append(line.lstrip('-*• '))
                elif current_section == 'business_rule' and line.startswith(('-', '*', '•')):
                    business_rules.append(line.lstrip('-*• '))
                elif current_section == 'edge_case' and line.startswith(('-', '*', '•')):
                    edge_cases.append(line.lstrip('-*• '))
            
            return AcceptanceCriteria(
                criteria=criteria,
                user_stories=user_stories,
                business_rules=business_rules,
                edge_cases=edge_cases
            )
            
        except Exception as e:
            logger.error(f"Failed to extract acceptance criteria: {str(e)}")
            return AcceptanceCriteria([], [], [], [])
    
    def get_related_issues(self, issue_key: str) -> List[JiraIssue]:
        """
        Get related issues (linked issues)
        
        Args:
            issue_key: Jira issue key
            
        Returns:
            List of related JiraIssue objects
        """
        try:
            url = f"{self.jira_url}/rest/api/2/issue/{issue_key}?expand=issuelinks"
            response = requests.get(url, auth=self.auth, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            related_issues = []
            
            if 'issuelinks' in data:
                for link in data['issuelinks']:
                    if 'outwardIssue' in link:
                        related_key = link['outwardIssue']['key']
                        try:
                            related_issue = self.get_issue(related_key)
                            related_issues.append(related_issue)
                        except:
                            continue
            
            return related_issues
            
        except Exception as e:
            logger.error(f"Failed to get related issues: {str(e)}")
            return []
    
    def create_rag_context(self, issue: JiraIssue, acceptance_criteria: AcceptanceCriteria) -> str:
        """
        Create RAG context for test generation
        
        Args:
            issue: JiraIssue object
            acceptance_criteria: AcceptanceCriteria object
            
        Returns:
            Formatted RAG context string
        """
        try:
            context_parts = []
            
            # Issue summary
            context_parts.append(f"ISSUE SUMMARY: {issue.summary}")
            context_parts.append(f"ISSUE TYPE: {issue.issue_type}")
            context_parts.append(f"PRIORITY: {issue.priority}")
            context_parts.append(f"STATUS: {issue.status}")
            
            # Description
            if issue.description:
                context_parts.append(f"DESCRIPTION: {issue.description}")
            
            # Labels and components
            if issue.labels:
                context_parts.append(f"LABELS: {', '.join(issue.labels)}")
            if issue.components:
                context_parts.append(f"COMPONENTS: {', '.join(issue.components)}")
            
            # Acceptance criteria
            if acceptance_criteria.criteria:
                context_parts.append("ACCEPTANCE CRITERIA:")
                for criterion in acceptance_criteria.criteria:
                    context_parts.append(f"  - {criterion}")
            
            # User stories
            if acceptance_criteria.user_stories:
                context_parts.append("USER STORIES:")
                for story in acceptance_criteria.user_stories:
                    context_parts.append(f"  - {story}")
            
            # Business rules
            if acceptance_criteria.business_rules:
                context_parts.append("BUSINESS RULES:")
                for rule in acceptance_criteria.business_rules:
                    context_parts.append(f"  - {rule}")
            
            # Edge cases
            if acceptance_criteria.edge_cases:
                context_parts.append("EDGE CASES:")
                for edge_case in acceptance_criteria.edge_cases:
                    context_parts.append(f"  - {edge_case}")
            
            return '\n'.join(context_parts)
            
        except Exception as e:
            logger.error(f"Failed to create RAG context: {str(e)}")
            return f"ISSUE SUMMARY: {issue.summary}\nDESCRIPTION: {issue.description}"
    
    def search_issues(self, jql: str, max_results: int = 50) -> List[JiraIssue]:
        """
        Search Jira issues using JQL
        
        Args:
            jql: Jira Query Language string
            max_results: Maximum number of results
            
        Returns:
            List of JiraIssue objects
        """
        try:
            url = f"{self.jira_url}/rest/api/2/search"
            data = {
                'jql': jql,
                'maxResults': max_results,
                'fields': ['summary', 'description', 'issuetype', 'priority', 'status', 'assignee', 'reporter', 'created', 'updated', 'labels', 'components']
            }
            
            response = requests.post(url, auth=self.auth, headers=self.headers, json=data)
            response.raise_for_status()
            
            search_results = response.json()
            issues = []
            
            for issue_data in search_results['issues']:
                try:
                    issue = self.get_issue(issue_data['key'])
                    issues.append(issue)
                except:
                    continue
            
            return issues
            
        except Exception as e:
            logger.error(f"Failed to search issues: {str(e)}")
            return []
    
    def get_issue_history(self, issue_key: str) -> List[Dict[str, Any]]:
        """
        Get issue change history
        
        Args:
            issue_key: Jira issue key
            
        Returns:
            List of change history entries
        """
        try:
            url = f"{self.jira_url}/rest/api/2/issue/{issue_key}?expand=changelog"
            response = requests.get(url, auth=self.auth, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            history = []
            
            if 'changelog' in data:
                for entry in data['changelog']['histories']:
                    history.append({
                        'author': entry['author']['displayName'],
                        'created': entry['created'],
                        'items': [item['field'] + ': ' + item['fromString'] + ' -> ' + item['toString'] 
                                 for item in entry['items']]
                    })
            
            return history
            
        except Exception as e:
            logger.error(f"Failed to get issue history: {str(e)}")
            return []
