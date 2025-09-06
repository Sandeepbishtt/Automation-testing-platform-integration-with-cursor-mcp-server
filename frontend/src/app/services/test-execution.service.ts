import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable, interval } from 'rxjs';
import { ApiService, GeneratedTest } from './api.service';
import { switchMap, map } from 'rxjs/operators';

export interface TestExecutionStatus {
  id: string;
  testName: string;
  status: 'pending' | 'running' | 'passed' | 'failed' | 'error';
  startTime?: Date;
  endTime?: Date;
  duration?: number;
  output?: string;
  errorMessage?: string;
  screenshots?: string[];
}

export interface TestSuiteExecution {
  id: string;
  jiraIssueKey: string;
  gitlabProjectId?: number;
  baseBranch: string;
  featureBranch: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  tests: TestExecutionStatus[];
  summary: {
    total: number;
    passed: number;
    failed: number;
    error: number;
    skipped: number;
    duration: number;
  };
  createdAt: Date;
  updatedAt: Date;
}

@Injectable({
  providedIn: 'root'
})
export class TestExecutionService {
  private currentExecution = new BehaviorSubject<TestSuiteExecution | null>(null);
  private executions = new BehaviorSubject<TestSuiteExecution[]>([]);

  constructor(private apiService: ApiService) {}

  // Get current execution
  getCurrentExecution(): Observable<TestSuiteExecution | null> {
    return this.currentExecution.asObservable();
  }

  // Get all executions
  getAllExecutions(): Observable<TestSuiteExecution[]> {
    return this.executions.asObservable();
  }

  // Start test execution
  startTestExecution(
    jiraIssueKey: string,
    tests: GeneratedTest[],
    gitlabProjectId?: number,
    baseBranch: string = 'main',
    featureBranch: string = 'feature'
  ): Observable<TestSuiteExecution> {
    const executionId = this.generateExecutionId();
    const execution: TestSuiteExecution = {
      id: executionId,
      jiraIssueKey,
      gitlabProjectId,
      baseBranch,
      featureBranch,
      status: 'pending',
      tests: tests.map(test => ({
        id: this.generateTestId(),
        testName: test.test_name,
        status: 'pending'
      })),
      summary: {
        total: tests.length,
        passed: 0,
        failed: 0,
        error: 0,
        skipped: 0,
        duration: 0
      },
      createdAt: new Date(),
      updatedAt: new Date()
    };

    this.currentExecution.next(execution);
    this.addExecution(execution);

    // Start executing tests
    this.executeTests(execution);

    return this.currentExecution.asObservable().pipe(
      map(exec => exec!)
    );
  }

  // Execute individual test
  private executeTest(execution: TestSuiteExecution, testIndex: number): void {
    const test = execution.tests[testIndex];
    if (!test) return;

    // Update test status to running
    test.status = 'running';
    test.startTime = new Date();
    this.updateExecution(execution);

    // Execute test via API
    const generatedTest = this.findGeneratedTest(test.testName);
    if (generatedTest) {
      this.apiService.executeTest(
        generatedTest.test_code,
        generatedTest.test_name,
        generatedTest.metadata?.framework || 'playwright'
      ).subscribe({
        next: (result) => {
          // Test completed successfully
          test.status = 'passed';
          test.endTime = new Date();
          test.duration = test.endTime.getTime() - test.startTime!.getTime();
          test.output = result.output || '';
          this.updateExecution(execution);
        },
        error: (error) => {
          // Test failed
          test.status = 'failed';
          test.endTime = new Date();
          test.duration = test.endTime.getTime() - test.startTime!.getTime();
          test.errorMessage = error.message || 'Test execution failed';
          this.updateExecution(execution);
        }
      });
    } else {
      // No generated test found
      test.status = 'error';
      test.errorMessage = 'Generated test not found';
      this.updateExecution(execution);
    }

    // Execute next test after a delay
    setTimeout(() => {
      if (testIndex + 1 < execution.tests.length) {
        this.executeTest(execution, testIndex + 1);
      } else {
        // All tests completed
        this.completeExecution(execution);
      }
    }, 1000);
  }

  // Execute all tests in sequence
  private executeTests(execution: TestSuiteExecution): void {
    execution.status = 'running';
    this.updateExecution(execution);

    if (execution.tests.length > 0) {
      this.executeTest(execution, 0);
    } else {
      this.completeExecution(execution);
    }
  }

  // Complete execution
  private completeExecution(execution: TestSuiteExecution): void {
    const summary = execution.tests.reduce((acc, test) => {
      if (test.status === 'passed') acc.passed++;
      else if (test.status === 'failed') acc.failed++;
      else if (test.status === 'error') acc.error++;
      else acc.skipped++;
      
      if (test.duration) acc.duration += test.duration;
      return acc;
    }, { total: execution.tests.length, passed: 0, failed: 0, error: 0, skipped: 0, duration: 0 });

    execution.summary = summary;
    execution.status = summary.failed + summary.error > 0 ? 'failed' : 'completed';
    execution.updatedAt = new Date();

    this.updateExecution(execution);
  }

  // Update execution
  private updateExecution(execution: TestSuiteExecution): void {
    this.currentExecution.next(execution);
    this.updateExecutionInList(execution);
  }

  // Add execution to list
  private addExecution(execution: TestSuiteExecution): void {
    const currentExecutions = this.executions.value;
    this.executions.next([execution, ...currentExecutions]);
  }

  // Update execution in list
  private updateExecutionInList(execution: TestSuiteExecution): void {
    const currentExecutions = this.executions.value;
    const updatedExecutions = currentExecutions.map(exe => 
      exe.id === execution.id ? execution : exe
    );
    this.executions.next(updatedExecutions);
  }

  // Get executions by Jira issue
  getExecutionsByJiraIssue(jiraIssueKey: string): Observable<TestSuiteExecution[]> {
    return this.getAllExecutions().pipe(
      map(executions => executions.filter(exe => exe.jiraIssueKey === jiraIssueKey))
    );
  }

  // Retry failed test
  retryTest(executionId: string, testId: string): void {
    const execution = this.executions.value.find(exe => exe.id === executionId);
    if (!execution) return;

    const test = execution.tests.find(t => t.id === testId);
    if (!test) return;

    // Reset test status
    test.status = 'pending';
    test.startTime = undefined;
    test.endTime = undefined;
    test.duration = undefined;
    test.output = undefined;
    test.errorMessage = undefined;

    this.updateExecution(execution);
  }

  // Create bug for failed test
  createBug(executionId: string, testId: string, title: string, description: string): void {
    const execution = this.executions.value.find(exe => exe.id === executionId);
    if (!execution) return;

    const test = execution.tests.find(t => t.id === testId);
    if (!test) return;

    // In a real implementation, this would call the backend API to create a bug
    console.log('Creating bug for test:', test.testName, {
      title,
      description,
      testExecutionId: testId,
      jiraIssueKey: execution.jiraIssueKey
    });
  }

  // Generate execution ID
  private generateExecutionId(): string {
    return 'exec_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
  }

  // Generate test ID
  private generateTestId(): string {
    return 'test_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
  }

  // Find generated test by name (this would be stored in a real implementation)
  private findGeneratedTest(testName: string): GeneratedTest | null {
    // This is a placeholder - in a real implementation, generated tests would be stored
    return null;
  }

  // Clear current execution
  clearCurrentExecution(): void {
    this.currentExecution.next(null);
  }
}
