import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatChipsModule } from '@angular/material/chips';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatSnackBar } from '@angular/material/snack-bar';
import { MatDialog } from '@angular/material/dialog';
import { ApiService, GeneratedTest } from '../../services/api.service';

interface TestStats {
  total: number;
  running: number;
  passed: number;
  failed: number;
}

interface TestCase {
  id: string;
  name: string;
  description: string;
  status: 'running' | 'passed' | 'failed';
  duration: string;
  icon: string;
}

@Component({
  selector: 'app-test-results',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatChipsModule,
    MatPaginatorModule
  ],
  templateUrl: './test-results.component.html',
  styleUrl: './test-results.component.scss'
})
export class TestResultsComponent implements OnInit {
  ticketId: string = '';
  selectedFilter: string = 'all';
  
  testStats: TestStats = {
    total: 24,
    running: 3,
    passed: 16,
    failed: 5
  };

  allTestCases: TestCase[] = [
    {
      id: '1',
      name: 'User Authentication Test',
      description: 'Testing login functionality with valid credentials',
      status: 'running',
      duration: '2m 15s',
      icon: 'sync'
    },
    {
      id: '2',
      name: 'Database Connection Test',
      description: 'Verifying database connectivity and response time',
      status: 'passed',
      duration: '1m 32s',
      icon: 'check_circle'
    },
    {
      id: '3',
      name: 'API Response Test',
      description: 'Testing API endpoint response validation',
      status: 'failed',
      duration: '3m 45s',
      icon: 'error'
    },
    {
      id: '4',
      name: 'Form Validation Test',
      description: 'Testing form input validation and error handling',
      status: 'running',
      duration: '0m 45s',
      icon: 'sync'
    },
    {
      id: '5',
      name: 'Security Headers Test',
      description: 'Checking security headers implementation',
      status: 'passed',
      duration: '0m 58s',
      icon: 'check_circle'
    },
    {
      id: '6',
      name: 'Performance Test',
      description: 'Testing application performance under load',
      status: 'running',
      duration: '1m 20s',
      icon: 'sync'
    },
    {
      id: '7',
      name: 'Mobile Responsiveness Test',
      description: 'Testing responsive design on mobile devices',
      status: 'passed',
      duration: '2m 10s',
      icon: 'check_circle'
    },
    {
      id: '8',
      name: 'Cross Browser Test',
      description: 'Testing compatibility across different browsers',
      status: 'failed',
      duration: '4m 30s',
      icon: 'error'
    }
  ];

  filteredTestCases: TestCase[] = [];
  
  // Pagination
  pageSize = 5;
  pageSizeOptions = [5, 10, 20];
  currentPage = 0;
  totalItems = 0;

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private apiService: ApiService,
    private snackBar: MatSnackBar,
    private dialog: MatDialog
  ) {}

  ngOnInit(): void {
    this.ticketId = this.route.snapshot.paramMap.get('ticketId') || '';
    
    // Get test results from router state
    const navigation = this.router.getCurrentNavigation();
    if (navigation?.extras.state) {
      const state = navigation.extras.state as any;
      if (state.testResults) {
        this.loadTestResults(state.testResults);
      }
    } else {
      // Load from API if not in state
      this.loadTestResultsFromApi();
    }
    
    this.filterTestCases();
  }

  loadTestResults(testResults: any): void {
    // Convert API response to component format
    this.allTestCases = testResults.generated_tests.map((test: GeneratedTest, index: number) => ({
      id: (index + 1).toString(),
      name: test.test_name,
      description: test.description,
      status: 'pending' as 'running' | 'passed' | 'failed',
      duration: '0m 0s',
      icon: 'pending',
      testData: test
    }));

    this.updateTestStats();
    this.filterTestCases();
  }

  loadTestResultsFromApi(): void {
    // This would load test results from API if not passed via router state
    console.log('Loading test results from API for ticket:', this.ticketId);
  }

  updateTestStats(): void {
    this.testStats = {
      total: this.allTestCases.length,
      running: this.allTestCases.filter(t => t.status === 'running').length,
      passed: this.allTestCases.filter(t => t.status === 'passed').length,
      failed: this.allTestCases.filter(t => t.status === 'failed').length
    };
  }

  filterTestCases(): void {
    if (this.selectedFilter === 'all') {
      this.filteredTestCases = [...this.allTestCases];
    } else {
      this.filteredTestCases = this.allTestCases.filter(test => test.status === this.selectedFilter);
    }
    this.totalItems = this.filteredTestCases.length;
    this.currentPage = 0;
  }

  onFilterChange(filter: string): void {
    this.selectedFilter = filter;
    this.filterTestCases();
  }

  onPageChange(event: PageEvent): void {
    this.currentPage = event.pageIndex;
    this.pageSize = event.pageSize;
  }

  getStatusColor(status: string): string {
    switch (status) {
      case 'running': return '#F59E0B';
      case 'passed': return '#10B981';
      case 'failed': return '#EF4444';
      default: return '#6B7280';
    }
  }

  getStatusBgColor(status: string): string {
    switch (status) {
      case 'running': return '#FFEDD5';
      case 'passed': return '#DCFCE7';
      case 'failed': return '#FEE2E2';
      default: return '#F3F4F6';
    }
  }

  getPaginatedTestCases(): TestCase[] {
    const startIndex = this.currentPage * this.pageSize;
    const endIndex = startIndex + this.pageSize;
    return this.filteredTestCases.slice(startIndex, endIndex);
  }
}
