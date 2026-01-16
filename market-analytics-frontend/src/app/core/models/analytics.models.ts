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

export interface JobListing {
  job_id: number;
  job_title: string;
  company_name: string;
  city?: string;
  state?: string;
  seniority_level?: string;
  min_salary?: number;
  max_salary?: number;
  midpoint_salary?: number;
  industry?: string;
  sector?: string;
  rating?: number;
  created_at?: string; // ISO date
}

export interface JobsByLocation {
  city: string;
  state: string;
  job_count: number;
}

export interface IndustrySectorSummary {
  industry: string;
  sector?: string;
  count: number;
}

export interface OwnershipTypeSummary {
  ownershipType: string;
  averageSalary?: number;
  count: number;
}

export interface CompanySizeKPI {
  size: string;
  job_count: number;
  avg_salary: number;
  company_count: number;
}

// Detailed ownership data returned by /kpis/kpis/by-ownership-type
export interface OwnershipData {
  type_of_ownership: string;
  job_count: number;
  avg_salary: number;
  company_count: number;
  avg_rating?: number;
}

// Top companies payload from /companies/companies/top
export interface TopCompany {
  company_name: string;
  job_count: number;
  avg_rating?: number | null;
  min_salary_offered?: number | null;
  max_salary_offered?: number | null;
  cities_hiring_in?: number;
  states_hiring_in?: number;
}
