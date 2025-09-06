import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export interface GitLabConfig {
  gitlab_url: string;
  access_token: string;
  group_id?: number;
}

export interface JiraConfig {
  jira_url: string;
  username: string;
  api_token: string;
}

export interface Repository {
  id: number;
  name: string;
  path: string;
  web_url: string;
  default_branch: string;
  description?: string;
}

export interface Branch {
  name: string;
  commit_id: string;
  commit_message: string;
  commit_date: string;
  protected: boolean;
}

export interface JiraIssue {
  key: string;
  summary: string;
  description: string;
  issue_type: string;
  priority: string;
  status: string;
  assignee?: string;
  reporter: string;
  created_date: string;
  updated_date: string;
  labels: string[];
  components: string[];
}

export interface AcceptanceCriteria {
  criteria: string[];
  user_stories: string[];
  business_rules: string[];
  edge_cases: string[];
}

export interface TestGenerationRequest {
  code_changes: any[];
  testable_elements: any[];
  test_type: string;
  framework: string;
  language: string;
  model_name?: string;
  use_gpu: boolean;
  rag_context?: string;
  jira_issue_key?: string;
}

export interface GeneratedTest {
  test_name: string;
  test_code: string;
  test_type: string;
  description: string;
  priority: string;
  estimated_duration: number;
  dependencies: string[];
  metadata: any;
}

export interface TestGenerationResponse {
  generated_tests: GeneratedTest[];
  test_suite: string;
  summary: any;
  generation_id: string;
}

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private baseUrl = environment.apiUrl || 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  // GitLab Integration
  configureGitLab(config: GitLabConfig): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/gitlab/configure`, config);
  }

  getRepositories(groupId?: number): Observable<any> {
    const params = groupId ? { group_id: groupId.toString() } : undefined;
    return this.http.get(`${this.baseUrl}/api/gitlab/repositories`, { params });
  }

  getBranches(projectId: number): Observable<any> {
    return this.http.get(`${this.baseUrl}/api/gitlab/repositories/${projectId}/branches`);
  }

  getCommits(projectId: number, branch: string, limit: number = 10): Observable<any> {
    return this.http.get(`${this.baseUrl}/api/gitlab/repositories/${projectId}/commits`, {
      params: { branch, limit: limit.toString() }
    });
  }

  analyzeChanges(projectId: number, baseBranch: string, featureBranch: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/gitlab/analyze-changes`, {
      project_id: projectId,
      base_branch: baseBranch,
      feature_branch: featureBranch
    });
  }

  cloneRepository(projectId: number, branch: string = 'main'): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/gitlab/repositories/${projectId}/clone`, {
      branch
    });
  }

  // Jira Integration
  configureJira(config: JiraConfig): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/jira/configure`, config);
  }

  getJiraIssue(issueKey: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/jira/issues/${issueKey}`, {});
  }

  searchJiraIssues(jql: string, maxResults: number = 50): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/jira/search`, {
      jql,
      max_results: maxResults
    });
  }

  createRagContext(issueKey: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/jira/issues/${issueKey}/rag-context`, {});
  }

  getJiraProjects(): Observable<any> {
    return this.http.get(`${this.baseUrl}/api/jira/projects`);
  }

  // Test Generation
  generateTests(request: TestGenerationRequest): Observable<TestGenerationResponse> {
    return this.http.post<TestGenerationResponse>(`${this.baseUrl}/api/generate/tests`, request);
  }

  executeTest(testCode: string, testName: string, framework: string = 'playwright'): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/generate/execute`, {
      test_code: testCode,
      test_name: testName,
      framework
    });
  }

  executeTestSuite(tests: any[]): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/generate/execute/suite`, tests);
  }

  validateTestCode(testCode: string, framework: string = 'playwright'): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/generate/tests/validate`, {
      test_code: testCode,
      framework
    });
  }

  optimizeTestCode(testCode: string, framework: string = 'playwright'): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/generate/tests/optimize`, {
      test_code: testCode,
      framework
    });
  }

  // Diff Analysis
  analyzeDiff(repositoryUrl: string, baseBranch: string, featureBranch?: string, 
             fromCommit?: string, toCommit?: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/diff/analyze`, {
      repository_url: repositoryUrl,
      base_branch: baseBranch,
      feature_branch: featureBranch,
      from_commit: fromCommit,
      to_commit: toCommit,
      include_ast_analysis: true
    });
  }

  getRepositoryInfo(repositoryUrl: string, branch: string = 'main'): Observable<any> {
    return this.http.post(`${this.baseUrl}/api/diff/repository-info`, {
      repository_url: repositoryUrl,
      branch
    });
  }

  // Health Check
  healthCheck(): Observable<any> {
    return this.http.get(`${this.baseUrl}/health`);
  }
}
