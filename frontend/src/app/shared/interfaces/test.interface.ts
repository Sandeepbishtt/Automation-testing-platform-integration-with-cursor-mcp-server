export interface TestConfiguration {
  service: string;
  masterBranchName: string;
  featureBranchName: string;
  jiraTicketId: string;
}

export interface Service {
  value: string;
  label: string;
}
