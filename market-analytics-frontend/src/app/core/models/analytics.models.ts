export interface OverviewKPI {
  totalJobs: number;
  averageSalary: number;
  medianSalary: number;
  jobsLast30Days: number;
  topHiringCompany?: string;
}

export interface SalaryByLocation {
  location: string; // state or city
  averageSalary: number;
  medianSalary?: number;
  count: number;
}

export interface SalaryByRole {
  role: string;
  averageSalary: number;
  medianSalary?: number;
  count: number;
}

export interface Company {
  id: string | number;
  name: string;
  city?: string;
  state?: string;
  averageSalary?: number;
  openPositions?: number;
}

export interface CompanySizeDistribution {
  sizeRange: string; // e.g. "1-50", "51-200"
  companyCount: number;
}

export interface JobTitleCount {
  title: string;
  count: number;
}

export interface SenioritySummary {
  seniority: string; // e.g. "Junior", "Mid", "Senior"
  averageSalary: number;
  count: number;
}
