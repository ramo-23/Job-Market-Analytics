import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import {
  OverviewKPI,
  SalaryByLocation,
  SalaryByRole,
  Company,
  CompanySizeDistribution,
  JobTitleCount,
  SenioritySummary
} from '../models/analytics.models';

@Injectable({ providedIn: 'root' })
export class AnalyticsService {
  // Backend exposes routes at the root (FastAPI docs: http://127.0.0.1:8000/docs)
  // Use root-relative paths so a dev proxy can forward requests.
  private baseUrl = '';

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

  getTopCompanies(): Observable<Company[]> {
    return this.http.get<Company[]>(`${this.baseUrl}/companies/companies/top`);
  }

  // Company size distribution exposed under KPIs
  getCompanySizeDistribution(): Observable<CompanySizeDistribution[]> {
    return this.http.get<CompanySizeDistribution[]>(`${this.baseUrl}/kpis/kpis/by-company-size`);
  }

  getJobsByTitle(): Observable<JobTitleCount[]> {
    return this.http.get<JobTitleCount[]>(`${this.baseUrl}/roles/roles/by-title`);
  }

  getSenioritySummary(): Observable<SenioritySummary[]> {
    return this.http.get<SenioritySummary[]>(`${this.baseUrl}/kpis/kpis/by-seniority`);
  }
}
