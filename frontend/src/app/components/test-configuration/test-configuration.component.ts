import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBar } from '@angular/material/snack-bar';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { ApiService, Repository, JiraIssue } from '../../services/api.service';
import { catchError, finalize } from 'rxjs/operators';
import { of } from 'rxjs';

@Component({
  selector: 'app-test-configuration',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    FormsModule,
    ReactiveFormsModule
  ],
  templateUrl: './test-configuration.component.html',
  styleUrl: './test-configuration.component.scss'
})
export class TestConfigurationComponent implements OnInit {
  selectedService: string = '';
  masterBranchName: string = 'main';
  featureBranchName: string = '';
  jiraTicketId: string = '';

  repositories: Repository[] = [];
  branches: any[] = [];
  jiraIssue: JiraIssue | null = null;
  ragContext: string = '';
  
  isLoading: boolean = false;
  isAnalyzing: boolean = false;
  isGenerating: boolean = false;

  // Configuration
  gitlabConfigured: boolean = false;
  jiraConfigured: boolean = false;

  // Configuration fields
  gitlabUrl: string = '';
  gitlabToken: string = '';
  jiraUrl: string = '';
  jiraUsername: string = '';
  jiraToken: string = '';

  constructor(
    private router: Router,
    private apiService: ApiService,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit(): void {
    this.checkBackendHealth();
  }

  configureGitLab(): void {
    if (!this.gitlabUrl || !this.gitlabToken) {
      this.snackBar.open('Please provide GitLab URL and access token.', 'Close', { duration: 3000 });
      return;
    }

    this.isLoading = true;
    this.apiService.configureGitLab({
      gitlab_url: this.gitlabUrl,
      access_token: this.gitlabToken
    }).pipe(
      finalize(() => this.isLoading = false),
      catchError(error => {
        console.error('Failed to configure GitLab:', error);
        this.snackBar.open('Failed to configure GitLab. Please check your credentials.', 'Close', {
          duration: 5000
        });
        return of(null);
      })
    ).subscribe(response => {
      if (response) {
        this.gitlabConfigured = true;
        this.snackBar.open('GitLab configured successfully!', 'Close', { duration: 3000 });
        this.loadRepositories();
      }
    });
  }

  configureJira(): void {
    if (!this.jiraUrl || !this.jiraUsername || !this.jiraToken) {
      this.snackBar.open('Please provide Jira URL, username, and API token.', 'Close', { duration: 3000 });
      return;
    }

    this.isLoading = true;
    this.apiService.configureJira({
      jira_url: this.jiraUrl,
      username: this.jiraUsername,
      api_token: this.jiraToken
    }).pipe(
      finalize(() => this.isLoading = false),
      catchError(error => {
        console.error('Failed to configure Jira:', error);
        this.snackBar.open('Failed to configure Jira. Please check your credentials.', 'Close', {
          duration: 5000
        });
        return of(null);
      })
    ).subscribe(response => {
      if (response) {
        this.jiraConfigured = true;
        this.snackBar.open('Jira configured successfully!', 'Close', { duration: 3000 });
      }
    });
  }

  checkBackendHealth(): void {
    this.apiService.healthCheck().subscribe({
      next: (response) => {
        console.log('Backend is healthy:', response);
        this.loadRepositories();
      },
      error: (error) => {
        console.error('Backend health check failed:', error);
        this.snackBar.open('Backend is not available. Please start the backend server.', 'Close', {
          duration: 5000
        });
      }
    });
  }

  loadRepositories(): void {
    this.isLoading = true;
    this.apiService.getRepositories().pipe(
      finalize(() => this.isLoading = false),
      catchError(error => {
        console.error('Failed to load repositories:', error);
        this.snackBar.open('Failed to load repositories. Please configure GitLab first.', 'Close', {
          duration: 5000
        });
        return of({ repositories: [] });
      })
    ).subscribe(response => {
      this.repositories = response.repositories || [];
      this.gitlabConfigured = true;
    });
  }

  onRepositoryChange(): void {
    if (this.selectedService) {
      const projectId = parseInt(this.selectedService);
      this.loadBranches(projectId);
    }
  }

  loadBranches(projectId: number): void {
    this.isLoading = true;
    this.apiService.getBranches(projectId).pipe(
      finalize(() => this.isLoading = false),
      catchError(error => {
        console.error('Failed to load branches:', error);
        this.snackBar.open('Failed to load branches.', 'Close', { duration: 3000 });
        return of({ branches: [] });
      })
    ).subscribe(response => {
      this.branches = response.branches || [];
    });
  }

  onJiraTicketChange(): void {
    if (this.jiraTicketId) {
      this.loadJiraIssue();
    }
  }

  loadJiraIssue(): void {
    if (!this.jiraTicketId) return;

    this.isLoading = true;
    this.apiService.getJiraIssue(this.jiraTicketId).pipe(
      finalize(() => this.isLoading = false),
      catchError(error => {
        console.error('Failed to load Jira issue:', error);
        this.snackBar.open('Failed to load Jira issue. Please check the ticket ID.', 'Close', {
          duration: 5000
        });
        return of(null);
      })
    ).subscribe(response => {
      this.jiraIssue = response.issue;
      this.ragContext = response.rag_context;
      this.jiraConfigured = true;
    });
  }

  onStartTest(): void {
    if (!this.selectedService || !this.featureBranchName || !this.jiraTicketId) {
      this.snackBar.open('Please fill in all required fields.', 'Close', { duration: 3000 });
      return;
    }

    this.isAnalyzing = true;
    const projectId = parseInt(this.selectedService);

    // Step 1: Analyze changes
    this.apiService.analyzeChanges(projectId, this.masterBranchName, this.featureBranchName).pipe(
      catchError(error => {
        console.error('Failed to analyze changes:', error);
        this.snackBar.open('Failed to analyze changes between branches.', 'Close', { duration: 5000 });
        return of(null);
      })
    ).subscribe(analysisResult => {
      if (analysisResult) {
        this.generateTests(analysisResult);
      } else {
        this.isAnalyzing = false;
      }
    });
  }

  generateTests(analysisResult: any): void {
    this.isGenerating = true;

    const request = {
      code_changes: analysisResult.diff_summary ? [analysisResult.diff_summary] : [],
      testable_elements: [], // Will be populated from AST analysis
      test_type: 'ui',
      framework: 'playwright',
      language: 'typescript',
      use_gpu: false,
      rag_context: this.ragContext,
      jira_issue_key: this.jiraTicketId
    };

    this.apiService.generateTests(request).pipe(
      finalize(() => {
        this.isAnalyzing = false;
        this.isGenerating = false;
      }),
      catchError(error => {
        console.error('Failed to generate tests:', error);
        this.snackBar.open('Failed to generate tests.', 'Close', { duration: 5000 });
        return of(null);
      })
    ).subscribe(response => {
      if (response) {
        this.snackBar.open(`Generated ${response.generated_tests.length} tests successfully!`, 'Close', {
          duration: 3000
        });
        
        // Navigate to test results page
        this.router.navigate([`/${this.jiraTicketId}/tests`], {
          state: { 
            testResults: response,
            analysisResult: analysisResult
          }
        });
      }
    });
  }
}
