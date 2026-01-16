import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { BaseChartDirective } from 'ng2-charts';
import { ChartConfiguration, ChartType } from 'chart.js';
import { AnalyticsService } from '../../core/services/analytics.service';
import { OwnershipData } from '../../core/models/analytics.models';

@Component({
  selector: 'app-ownership',
  standalone: true,
  imports: [CommonModule, BaseChartDirective],
  templateUrl: './ownership.component.html',
  styleUrls: ['./ownership.component.css']
})
export class OwnershipComponent implements OnInit {
  data: OwnershipData[] = [];

  // KPI cards
  totalJobs = 0;
  topOwnership: OwnershipData | null = null;
  highestSalaryOwnership: OwnershipData | null = null;
  avgCompanyRating = 0;

  // Chart configs
  public jobCountChart: ChartConfiguration<'bar'>['data'] = { datasets: [], labels: [] };
  public avgSalaryChart: ChartConfiguration<'bar'>['data'] = { datasets: [], labels: [] };
  public jobCountType: ChartType = 'bar';
  public avgSalaryType: ChartType = 'bar';

  constructor(private analytics: AnalyticsService) {}

  ngOnInit(): void {
    this.analytics.getByOwnershipType().subscribe((d) => {
      this.data = d || [];
      if (!this.data.length) return;

      this.totalJobs = this.data.reduce((s, x) => s + (x.job_count || 0), 0);
      this.topOwnership = this.data.reduce((m, x) => (x.job_count > (m.job_count || 0) ? x : m), this.data[0]);
      this.highestSalaryOwnership = this.data.reduce((m, x) => (x.avg_salary > (m.avg_salary || 0) ? x : m), this.data[0]);
      const rated = this.data.filter((x) => typeof x.avg_rating === 'number');
      this.avgCompanyRating = rated.length ? rated.reduce((s, x) => s + (x.avg_rating || 0), 0) / rated.length : 0;

      const labels = this.data.map((x) => x.type_of_ownership);
      const jobCounts = this.data.map((x) => x.job_count);
      const avgSalaries = this.data.map((x) => x.avg_salary);

      this.jobCountChart = {
        labels,
        datasets: [{ data: jobCounts, label: 'Jobs', backgroundColor: 'rgba(59,130,246,0.8)' }]
      };

      this.avgSalaryChart = {
        labels,
        datasets: [{ data: avgSalaries, label: 'Avg Salary', backgroundColor: 'rgba(99,102,241,0.8)' }]
      };
    });
  }
}
