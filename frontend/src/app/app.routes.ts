import { Routes } from '@angular/router';
import { TestConfigurationComponent } from './components/test-configuration/test-configuration.component';
import { TestResultsComponent } from './components/test-results/test-results.component';

export const routes: Routes = [
  { path: '', component: TestConfigurationComponent },
  { path: ':ticketId/tests', component: TestResultsComponent },
  { path: '**', redirectTo: '' }
];
