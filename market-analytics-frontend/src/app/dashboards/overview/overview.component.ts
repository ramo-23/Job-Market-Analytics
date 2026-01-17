import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { BaseChartDirective } from 'ng2-charts';
import { RouterModule } from '@angular/router';
import { Observable } from 'rxjs';
import { map, tap } from 'rxjs/operators';
import { AnalyticsService } from '../../core/services/analytics.service';
import { OverviewKPI, JobListing, JobsByLocation, SenioritySummary, IndustrySectorSummary, OwnershipTypeSummary, CompanySizeDistribution, TopCompany } from '../../core/models/analytics.models';

@Component({
  selector: 'app-overview',
  standalone: true,
  imports: [CommonModule, BaseChartDirective, RouterModule],
  templateUrl: './overview.component.html',
  styleUrls: ['./overview.component.css']
})
export class OverviewComponent implements OnInit {
  kpis$!: Observable<OverviewKPI>;
  recentJobs$!: Observable<JobListing[]>;
  topLocations$!: Observable<JobsByLocation[]>;
  totalJobs: number = 0;
  topCity?: JobsByLocation | null;
  seniority$!: Observable<SenioritySummary[]>;
  industry$!: Observable<IndustrySectorSummary[]>;
  ownership$!: Observable<OwnershipTypeSummary[]>;
  companySizes$!: Observable<CompanySizeDistribution[]>;
  // Top companies
  topByJobs?: TopCompany | null;
  topBySalary?: TopCompany | null;
  topBySalaryValue?: number | null;
  topOverall?: TopCompany | null;
  topOverallScore?: number | null;
  // computed from salary-by-role / summary payload: weighted average of avg midpoint salaries
  computedAvgMidpointSalary: number | null = null;

  constructor(private analytics: AnalyticsService) {}

  ngOnInit(): void {
    this.kpis$ = this.analytics.getOverviewKPIs();
    this.recentJobs$ = this.analytics.getRecentJobs();
    this.topLocations$ = this.analytics.getJobsByLocation().pipe(
      map((arr) => (Array.isArray(arr) ? arr.slice().sort((a, b) => (b.job_count || 0) - (a.job_count || 0)) : [])),
      tap((arr) => {
        this.totalJobs = Array.isArray(arr) && arr.length ? arr.reduce((sum, d) => sum + (d.job_count || 0), 0) : 0;
        this.topCity = Array.isArray(arr) && arr.length ? arr.reduce((max, d) => (d.job_count > (max.job_count || 0) ? d : max), arr[0]) : null;
      })
    );
    this.seniority$ = this.analytics.getSenioritySummary();
    this.industry$ = this.analytics.getIndustrySector();
    this.ownership$ = this.analytics.getOwnershipType();
    this.companySizes$ = this.analytics.getCompanySizeDistribution();

    // Determine top companies by job count and by average salary
    this.analytics.getTopCompanies().subscribe((list) => {
      if (Array.isArray(list) && list.length) {
        // Top by job count
        this.topByJobs = list.reduce((max, d) => (d.job_count > (max.job_count || 0) ? d : max), list[0]);

        // Helper to compute average salary from available fields
        const computeAvg = (c: TopCompany) => {
          // prefer explicit avg_salary if present
          const anyC: any = c as any;
          if (anyC.avg_salary != null) return Number(anyC.avg_salary);
          if (c.min_salary_offered != null && c.max_salary_offered != null) return (c.min_salary_offered + c.max_salary_offered) / 2;
          if (c.max_salary_offered != null) return c.max_salary_offered;
          if (c.min_salary_offered != null) return c.min_salary_offered;
          return null;
        };

        let best: TopCompany | null = null;
        let bestVal: number | null = null;
        for (const c of list) {
          const v = computeAvg(c);
          if (v != null && (bestVal == null || v > bestVal)) {
            best = c;
            bestVal = v;
          }
        }
        this.topBySalary = best;
        this.topBySalaryValue = bestVal;

        // Compute normalized scores and pick overall top company using weighted sum
        const jobMax = Math.max(...list.map((c) => c.job_count || 0));
        const salaryVals = list.map((c) => computeAvg(c)).filter((v) => v != null) as number[];
        const salaryMin = salaryVals.length ? Math.min(...salaryVals) : 0;
        const salaryMax = salaryVals.length ? Math.max(...salaryVals) : 0;

        const weightJobs = 0.6;
        const weightSalary = 0.4;

        let overallBest: TopCompany | null = null;
        let overallBestScore: number | null = null;

        for (const c of list) {
          const jobNorm = jobMax > 0 ? (c.job_count || 0) / jobMax : 0;
          const avg = computeAvg(c);
          let salaryNorm = 0;
          if (avg != null && salaryMax > salaryMin) {
            salaryNorm = (avg - salaryMin) / (salaryMax - salaryMin);
          } else if (avg != null && salaryMax === salaryMin) {
            salaryNorm = 1; // all equal -> treat as full score
          }

          const score = jobNorm * weightJobs + salaryNorm * weightSalary;
          if (overallBestScore == null || score > overallBestScore) {
            overallBest = c;
            overallBestScore = score;
          }
        }

        this.topOverall = overallBest;
        this.topOverallScore = overallBestScore;
      } else {
        this.topByJobs = null;
        this.topBySalary = null;
        this.topBySalaryValue = null;
      }
    });

    // Compute average midpoint salary as: sum(avg_midpoint_salary) / sum(job_count)
    this.analytics.getSalarySummary().subscribe((list: any[]) => {
      if (Array.isArray(list) && list.length) {
        let totalJobs = 0;
        let sumOfAvgMidpoints = 0;
        for (const item of list) {
          const count = Number(item.job_count ?? item.count ?? 0) || 0;
          totalJobs += count;

          // Prefer explicit avg_midpoint_salary field
          const avgMidRaw = item.avg_midpoint_salary ?? item.avg_midpoint ?? null;
          const avgMid = avgMidRaw != null ? Number(avgMidRaw) : null;
          if (isFinite(avgMid as number)) {
            sumOfAvgMidpoints += avgMid as number;
          }
        }

        this.computedAvgMidpointSalary = totalJobs > 0 ? sumOfAvgMidpoints / totalJobs : null;
      } else {
        this.computedAvgMidpointSalary = null;
      }
    });
  }
}
