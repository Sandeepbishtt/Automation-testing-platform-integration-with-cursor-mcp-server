# Frontend Integration Guide

## Overview

The Angular frontend is now fully integrated with the AI Testing Platform backend APIs. This guide covers the complete workflow from repository selection to test execution and results management.

## 🚀 Quick Start

### 1. Start Backend Services
```bash
# Start Docker services
cd infra
docker compose up -d

# Start backend server
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Start Frontend
```bash
cd frontend
ng serve --open
```

### 3. Configure Integrations
1. **GitLab Configuration**: Enter your GitLab URL and access token
2. **Jira Configuration**: Enter your Jira URL, username, and API token
3. **Repository Selection**: Choose the repository to analyze
4. **Branch Configuration**: Set master (production) and feature branches
5. **Jira Ticket**: Enter the Jira issue key for RAG context

## 📋 Complete Workflow

### Step 1: GitLab Integration
- **Configure GitLab**: Set up connection with your GitLab instance
- **Repository Selection**: Browse and select repositories from your GitLab
- **Branch Analysis**: Compare master vs feature branches
- **Diff Analysis**: Extract code changes between branches

### Step 2: Jira Integration
- **Configure Jira**: Set up connection with your Jira instance
- **Issue Fetching**: Retrieve Jira ticket details
- **RAG Context**: Extract acceptance criteria and user stories
- **Context Creation**: Generate AI context for test generation

### Step 3: Test Generation
- **AI Analysis**: Analyze code changes with AST parsing
- **Test Generation**: Generate tests using LLM with RAG context
- **Multi-Framework**: Support for Playwright, pytest, jest
- **Test Types**: Unit, integration, UI, e2e tests

### Step 4: Test Execution
- **Test Execution**: Run generated tests with Playwright
- **Real-time Monitoring**: Track test execution status
- **Result Collection**: Capture screenshots and error details
- **Bug Creation**: Create bugs for failed tests

## 🏗️ Architecture

### Frontend Components

#### 1. Test Configuration Component (`test-configuration.component.ts`)
- **GitLab Configuration**: URL and access token setup
- **Repository Selection**: Dropdown with available repositories
- **Branch Configuration**: Master and feature branch inputs
- **Jira Integration**: Ticket ID input with preview
- **Test Generation**: Start the complete workflow

#### 2. Test Results Component (`test-results.component.ts`)
- **Test Execution**: Real-time status monitoring
- **Results Dashboard**: Passed, failed, running tests
- **Bug Management**: Create and assign bugs
- **Test Details**: View test output and screenshots

### Backend Services

#### 1. GitLab Service (`gitlab_service.py`)
```python
# Key methods:
- get_repositories() -> List[GitLabRepository]
- get_branches(project_id) -> List[GitLabBranch]
- analyze_changes(project_id, base_branch, feature_branch) -> Dict
- clone_repository(project_id, branch) -> str
```

#### 2. Jira Service (`jira_service.py`)
```python
# Key methods:
- get_issue(issue_key) -> JiraIssue
- extract_acceptance_criteria(issue) -> AcceptanceCriteria
- create_rag_context(issue, ac) -> str
- search_issues(jql) -> List[JiraIssue]
```

#### 3. Test Generator (`test_generator.py`)
```python
# Key methods:
- generate_tests(request) -> List[GeneratedTest]
- _generate_ui_test(element, request) -> GeneratedTest
- _generate_unit_test(element, request) -> GeneratedTest
- _generate_integration_test(element, request) -> GeneratedTest
```

## 🔌 API Integration

### GitLab API Endpoints

#### Configure GitLab
```typescript
POST /api/gitlab/configure
{
  "gitlab_url": "https://gitlab.com",
  "access_token": "your_token"
}
```

#### Get Repositories
```typescript
GET /api/gitlab/repositories
Response: {
  "repositories": [
    {
      "id": 123,
      "name": "my-project",
      "path": "group/my-project",
      "web_url": "https://gitlab.com/group/my-project",
      "default_branch": "main"
    }
  ]
}
```

#### Analyze Changes
```typescript
POST /api/gitlab/analyze-changes
{
  "project_id": 123,
  "base_branch": "main",
  "feature_branch": "feature/new-feature"
}
```

### Jira API Endpoints

#### Configure Jira
```typescript
POST /api/jira/configure
{
  "jira_url": "https://company.atlassian.net",
  "username": "user@company.com",
  "api_token": "your_token"
}
```

#### Get Issue with RAG Context
```typescript
POST /api/jira/issues/PROJ-123
Response: {
  "issue": {
    "key": "PROJ-123",
    "summary": "Add user authentication",
    "description": "...",
    "issue_type": "Story",
    "priority": "High"
  },
  "acceptance_criteria": {
    "criteria": ["User can login with valid credentials"],
    "user_stories": ["As a user, I want to login..."],
    "business_rules": ["Passwords must be 8+ characters"],
    "edge_cases": ["Invalid credentials should show error"]
  },
  "rag_context": "ISSUE SUMMARY: Add user authentication..."
}
```

### Test Generation API

#### Generate Tests
```typescript
POST /api/generate/tests
{
  "code_changes": [...],
  "testable_elements": [...],
  "test_type": "ui",
  "framework": "playwright",
  "language": "typescript",
  "use_gpu": false,
  "rag_context": "ISSUE SUMMARY: Add user authentication...",
  "jira_issue_key": "PROJ-123"
}
```

#### Execute Test
```typescript
POST /api/generate/execute
{
  "test_code": "import { test, expect } from '@playwright/test';...",
  "test_name": "test_login_ui",
  "framework": "playwright"
}
```

## 🎨 UI Components

### Configuration Forms

#### GitLab Configuration
```html
<div class="form-group" *ngIf="!gitlabConfigured">
  <mat-form-field appearance="outline">
    <input matInput placeholder="GitLab URL" [(ngModel)]="gitlabUrl">
  </mat-form-field>
  <mat-form-field appearance="outline">
    <input matInput placeholder="Access Token" [(ngModel)]="gitlabToken" type="password">
  </mat-form-field>
  <button mat-raised-button (click)="configureGitLab()">Configure GitLab</button>
</div>
```

#### Repository Selection
```html
<div class="form-group" *ngIf="gitlabConfigured">
  <mat-select [(ngModel)]="selectedService" (selectionChange)="onRepositoryChange()">
    <mat-option *ngFor="let repo of repositories" [value]="repo.id.toString()">
      {{ repo.name }} ({{ repo.path }})
    </mat-option>
  </mat-select>
</div>
```

#### Jira Issue Preview
```html
<div class="issue-preview" *ngIf="jiraIssue">
  <mat-card class="issue-card">
    <mat-card-title>{{ jiraIssue.key }}: {{ jiraIssue.summary }}</mat-card-title>
    <mat-card-subtitle>
      {{ jiraIssue.issue_type }} • {{ jiraIssue.priority }} • {{ jiraIssue.status }}
    </mat-card-subtitle>
    <mat-card-content>
      <p>{{ jiraIssue.description }}</p>
    </mat-card-content>
  </mat-card>
</div>
```

### Test Results Dashboard

#### Test Statistics
```html
<div class="stats-container">
  <mat-card class="stat-card">
    <mat-card-title>{{ testStats.total }}</mat-card-title>
    <mat-card-subtitle>Total Tests</mat-card-subtitle>
  </mat-card>
  <mat-card class="stat-card passed">
    <mat-card-title>{{ testStats.passed }}</mat-card-title>
    <mat-card-subtitle>Passed</mat-card-subtitle>
  </mat-card>
  <mat-card class="stat-card failed">
    <mat-card-title>{{ testStats.failed }}</mat-card-title>
    <mat-card-subtitle>Failed</mat-card-subtitle>
  </mat-card>
</div>
```

#### Test List
```html
<div class="test-list">
  <mat-card *ngFor="let test of getPaginatedTestCases()" class="test-card">
    <mat-card-header>
      <mat-icon [style.color]="getStatusColor(test.status)">
        {{ test.icon }}
      </mat-icon>
      <mat-card-title>{{ test.name }}</mat-card-title>
      <mat-card-subtitle>{{ test.description }}</mat-card-subtitle>
    </mat-card-header>
    <mat-card-content>
      <p>Duration: {{ test.duration }}</p>
      <button mat-button (click)="retryTest(test.id)" *ngIf="test.status === 'failed'">
        Retry
      </button>
      <button mat-button (click)="createBug(test.id)" *ngIf="test.status === 'failed'">
        Create Bug
      </button>
    </mat-card-content>
  </mat-card>
</div>
```

## 🔧 Configuration

### Environment Variables

#### Frontend (`environment.ts`)
```typescript
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8000',
  gitlabUrl: 'https://gitlab.com',
  jiraUrl: 'https://company.atlassian.net'
};
```

#### Backend (`.env`)
```bash
# GitLab Configuration
GITLAB_URL=https://gitlab.com
GITLAB_ACCESS_TOKEN=your_token

# Jira Configuration
JIRA_URL=https://company.atlassian.net
JIRA_USERNAME=user@company.com
JIRA_API_TOKEN=your_token

# Database Configuration
DATABASE_URL=postgresql://aiqa:aiqa_pass@localhost:5432/aiqa
QDRANT_URL=http://localhost:6333
REDIS_URL=redis://localhost:6379
```

### Required Permissions

#### GitLab Access Token
- **Scope**: `read_api`, `read_repository`
- **Permissions**: Read access to repositories and branches

#### Jira API Token
- **Scope**: Read access to issues and projects
- **Permissions**: View issues, read project information

## 🚀 Deployment

### Development
```bash
# Backend
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Frontend
cd frontend
ng serve --open
```

### Production
```bash
# Build frontend
cd frontend
ng build --configuration production

# Deploy backend
cd backend
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

## 🐛 Troubleshooting

### Common Issues

#### 1. Backend Connection Failed
```bash
# Check if backend is running
curl http://localhost:8000/health

# Check Docker services
docker compose ps
```

#### 2. GitLab Authentication Failed
- Verify access token has correct permissions
- Check GitLab URL format
- Ensure token is not expired

#### 3. Jira Authentication Failed
- Verify username and API token
- Check Jira URL format
- Ensure user has access to the project

#### 4. Test Generation Failed
- Check if LLM model is loaded
- Verify code changes are accessible
- Check RAG context generation

### Debug Mode

#### Frontend Debug
```typescript
// Enable debug logging
console.log('API Response:', response);
console.log('Test Results:', testResults);
```

#### Backend Debug
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📊 Monitoring

### Health Checks
- **Backend**: `GET /health`
- **GitLab**: Repository access test
- **Jira**: Issue fetch test
- **LLM**: Model loading test

### Metrics
- Test generation success rate
- Test execution time
- Bug creation rate
- API response times

## 🔄 Updates and Maintenance

### Regular Updates
1. **Dependencies**: Update Angular and Python packages
2. **Models**: Update LLM models for better test generation
3. **Security**: Update access tokens and credentials
4. **Features**: Add new test frameworks and integrations

### Backup and Recovery
1. **Database**: Backup PostgreSQL and Qdrant data
2. **Configuration**: Backup environment files
3. **Logs**: Archive test execution logs
4. **Artifacts**: Backup test screenshots and videos

---

## ✅ Integration Complete!

Your AI Testing Platform is now fully integrated with:
- ✅ **GitLab Integration**: Repository selection and branch analysis
- ✅ **Jira Integration**: Issue fetching and RAG context creation
- ✅ **Test Generation**: AI-powered test creation with context
- ✅ **Test Execution**: Real-time test execution and monitoring
- ✅ **Results Management**: Test results dashboard and bug creation
- ✅ **Complete Workflow**: End-to-end testing automation

The platform is ready for production use! 🚀
