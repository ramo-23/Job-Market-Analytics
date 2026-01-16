import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import {
  OverviewKPI,
  SalaryByLocation,
  SalaryByRole,
  Company,
  CompanySizeDistribution,
  TopCompany,
  IndustrySectorSummary,
  OwnershipTypeSummary,
  JobTitleCount,
  SenioritySummary
} from '../models/analytics.models';
import { JobListing, JobsByLocation, OwnershipData } from '../models/analytics.models';

@Injectable({ providedIn: 'root' })
export class AnalyticsService {
  // Backend base URL (FastAPI) — use explicit host for API calls during development
  private baseUrl = 'http://127.0.0.1:8000';

  constructor(private http: HttpClient) {}

  // Salary summary endpoint provides high-level KPIs (total/avg/median etc.)
  getOverviewKPIs(): Observable<OverviewKPI> {
    return this.http.get<OverviewKPI>(`${this.baseUrl}/salary/salary/summary`);
  }

  getSalaryByState(): Observable<SalaryByLocation[]> {
    return this.http.get<SalaryByLocation[]>(`${this.baseUrl}/salary/salary/by-state`);
  }

  getSalaryByCity(): Observable<SalaryByLocation[]> {
    return this.http.get<SalaryByLocation[]>(`${this.baseUrl}/salary/salary/by-city`);
  }

  // Use the seniority-and-title endpoint to obtain salary by role/title
  getSalaryByRole(): Observable<SalaryByRole[]> {
    return this.http.get<SalaryByRole[]>(`${this.baseUrl}/salary/salary/by-seniority-and-title`);
  }

  // Summary endpoint returning list of role summaries (contains avg_midpoint_salary and job_count)
  getSalarySummary(): Observable<any[]> {
    return this.http.get<any[]>(`${this.baseUrl}/salary/salary/summary`);
  }

  // Recent jobs listing
  getRecentJobs(): Observable<JobListing[]> {
    return this.http.get<JobListing[]>(`${this.baseUrl}/roles/roles/recent`);
  }

  // Jobs by location (states/cities) - generic kpis endpoint
  getJobsByLocation(): Observable<JobsByLocation[]> {
    return this.http.get<JobsByLocation[]>(`${this.baseUrl}/kpis/kpis/jobs-by-location`);
  }

  // Detailed ownership payload (type_of_ownership, job_count, avg_salary, company_count, avg_rating)
  getByOwnershipType(): Observable<OwnershipData[]> {
    return this.http.get<OwnershipData[]>(`${this.baseUrl}/kpis/kpis/by-ownership-type`);
  }

  // Industry / sector breakdown
  getIndustrySector(): Observable<IndustrySectorSummary[]> {
    return this.http.get<IndustrySectorSummary[]>(`${this.baseUrl}/kpis/kpis/by-industry-sector`);
  }

  getTopCompanies(): Observable<TopCompany[]> {
    return this.http.get<TopCompany[]>(`${this.baseUrl}/companies/companies/top`);
  }

  // Company size distribution exposed under KPIs
  getCompanySizeDistribution(): Observable<CompanySizeDistribution[]> {
    return this.http.get<CompanySizeDistribution[]>(`${this.baseUrl}/kpis/kpis/by-company-size`);
  }

  // Detailed company size KPIs with avg_salary, job_count, company_count
  getCompanySizeKPIs(): Observable<import('../models/analytics.models').CompanySizeKPI[]> {
    return this.http.get<import('../models/analytics.models').CompanySizeKPI[]>(`${this.baseUrl}/kpis/kpis/by-company-size`);
  }

  // Ownership type breakdown (e.g., private, public, nonprofit)
  getOwnershipType(): Observable<OwnershipTypeSummary[]> {
    return this.http.get<OwnershipTypeSummary[]>(`${this.baseUrl}/kpis/kpis/by-ownership-type`);
  }

  getJobsByTitle(): Observable<JobTitleCount[]> {
    return this.http.get<JobTitleCount[]>(`${this.baseUrl}/roles/roles/by-title`);
  }

  getSenioritySummary(): Observable<SenioritySummary[]> {
    return this.http.get<SenioritySummary[]>(`${this.baseUrl}/kpis/kpis/by-seniority`);
  }
}
