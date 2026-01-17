import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { BaseChartDirective } from 'ng2-charts';
import { Observable, Subscription } from 'rxjs';
import { AnalyticsService } from '../../core/services/analytics.service';
import { SalaryByLocation, SalaryByRole } from '../../core/models/analytics.models';
import Chart from 'chart.js/auto';
import { ChartData, ChartOptions } from 'chart.js';

@Component({
  selector: 'app-salary',
  standalone: true,
  imports: [CommonModule, BaseChartDirective],
  templateUrl: './salary.component.html',
  styleUrls: ['./salary.component.css']
})
export class SalaryComponent implements OnInit, OnDestroy {
  byState$!: Observable<SalaryByLocation[]>;
  byCity$!: Observable<SalaryByLocation[]>;
  byRole$!: Observable<any[]>; // can come from salary/by-seniority-and-title or roles/by-title
  bySeniority$!: Observable<any[]>;

  // chart bindings
  stateChartData: ChartData<'bar'> = { labels: [], datasets: [{ label: 'Avg Salary', data: [], backgroundColor: [] }] };
  cityChartData: ChartData<'bar'> = { labels: [], datasets: [{ label: 'Avg Salary', data: [], backgroundColor: [] }] };
  roleChartData: ChartData<'bar'> = { labels: [], datasets: [{ label: 'Avg Salary', data: [], backgroundColor: [] }] };
  // parallel array storing seniority level per role bar for tooltip use
  roleSeniorityLabels: string[] = [];
  roleJobTitles: string[] = [];
  seniorityChartData: ChartData<'bar'> = { labels: [], datasets: [{ label: 'Avg Salary', data: [], backgroundColor: [] }] };
  seniorityChartOptions!: ChartOptions;

  private currencyFmt = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 });

  chartOptions: ChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    layout: { padding: { top: 8, bottom: 8, left: 8, right: 8 } },
    plugins: {
      legend: { position: 'top' },
      tooltip: {
        callbacks: {
          title: (items: any) => items && items[0] ? String(items[0].label ?? '') : '',
          label: (ctx: any) => this.currencyFmt.format(Number(ctx.parsed?.y ?? ctx.parsed))
        }
      }
    },
    scales: {
      x: {
        grid: { display: false },
        ticks: {
          display: false
        }
      },
      y: { beginAtZero: true, ticks: { callback: (val) => this.currencyFmt.format(Number(val)) } }
    },
    elements: { bar: { borderRadius: 4, borderSkipped: false } }
  };

  // Specialized options for the state chart: show a few state labels on the x-axis
  stateChartOptions: ChartOptions = {
    ...this.chartOptions,
    scales: {
      ...((this.chartOptions && this.chartOptions.scales) || {}),
      x: {
        grid: { display: false },
        ticks: {
          display: true,
          autoSkip: true,
          maxTicksLimit: 8,
          callback: (val: any, index: number, ticks: any[]) => {
            const maxLabels = 8;
            const step = Math.max(1, Math.ceil(ticks.length / maxLabels));
            // show the real label (state code) for evenly spaced ticks; leave others blank
            return (index % step === 0) ? String(val ?? '') : '';
          }
        }
      }
    }
  };

  // For role chart tooltips show only the job level (seniority)
  roleChartOptions: ChartOptions = {
    ...this.chartOptions,
    plugins: {
      ...(this.chartOptions?.plugins || {}),
      tooltip: {
        callbacks: {
          title: (items: any) => {
            const idx = items && items[0] ? items[0].dataIndex : undefined;
            if (idx === undefined) return '';
            const job = (this.roleJobTitles && this.roleJobTitles[idx]) ? this.roleJobTitles[idx] : '';
            const seniority = (this.roleSeniorityLabels && this.roleSeniorityLabels[idx]) ? this.roleSeniorityLabels[idx] : '';
            return seniority ? `${job} — ${seniority}` : job;
          },
          label: (ctx: any) => this.currencyFmt.format(Number(ctx.parsed?.y ?? ctx.parsed))
        }
      }
    }
    ,
    // show seniority labels on the x-axis for the role chart
    scales: {
      ...((this.chartOptions && this.chartOptions.scales) || {}),
      x: {
        grid: { display: false },
        ticks: {
          display: true,
          autoSkip: true,
          maxTicksLimit: 8,
          callback: (val: any, index: number, ticks: any[]) => {
            const maxLabels = 8;
            const step = Math.max(1, Math.ceil(ticks.length / maxLabels));
            return (index % step === 0) ? String(val ?? '') : '';
          }
        }
      }
    }
  };
 
  private subs: Subscription[] = [];

  private truncLabel(value: any, max = 12) {
    const s = String(value ?? '');
    return s.length > max ? s.slice(0, max) + '…' : s;
  }

  constructor(private analytics: AnalyticsService) {}

  ngOnInit(): void {
    this.byState$ = this.analytics.getSalaryByState();
    this.byCity$ = this.analytics.getSalaryByCity();
    // prefer the dedicated roles by title endpoint when available (returns job_title, avg_salary)
    this.byRole$ = this.analytics.getJobsByTitle();
    this.bySeniority$ = this.analytics.getSenioritySummary();

    this.subs.push(
      this.byState$.subscribe(list => {
        const rows = (list || []).slice().sort((a, b) => ((b as any).averageSalary ?? (b as any).avg_salary ?? 0) - ((a as any).averageSalary ?? (a as any).avg_salary ?? 0));
        this.stateChartData = {
          labels: rows.map(r => (r as any).location ?? (r as any).state ?? 'Unknown'),
          datasets: [{ label: 'Avg Salary', data: rows.map(r => Math.round(((r as any).averageSalary ?? (r as any).avg_salary ?? 0))), backgroundColor: rows.map(() => 'rgba(79,70,229,0.8)') }]
        };
      })
    );

    this.subs.push(
      this.byCity$.subscribe(list => {
        const rows = (list || []).slice().sort((a, b) => ((b as any).averageSalary ?? (b as any).avg_salary ?? 0) - ((a as any).averageSalary ?? (a as any).avg_salary ?? 0));
        this.cityChartData = {
          labels: rows.map(r => (r as any).location ?? (r as any).city ?? 'Unknown'),
          datasets: [{ label: 'Avg Salary', data: rows.map(r => Math.round(((r as any).averageSalary ?? (r as any).avg_salary ?? 0))), backgroundColor: rows.map(() => 'rgba(16,185,129,0.8)') }]
        };
      })
    );

    this.subs.push(
      this.byRole$.subscribe(list => {
        const rows = (list || []).slice().sort((a, b) => ((b as any).averageSalary ?? (b as any).avg_salary ?? 0) - ((a as any).averageSalary ?? (a as any).avg_salary ?? 0));
        // Build labels from job_title (or fallbacks) and keep seniority in parallel array
        this.roleJobTitles = rows.map(r => (r as any).job_title ?? (r as any).role ?? (r as any).title ?? 'Unknown');
        this.roleSeniorityLabels = rows.map(r => (r as any).seniority_level ?? (r as any).seniority ?? (r as any).level ?? 'Unknown');
        // show seniority on the x-axis (labels), keep job titles for tooltip
        const seniorityLabels = this.roleSeniorityLabels.map(s => this.truncLabel(s || 'Unknown', 16));
        this.roleChartData = {
          labels: seniorityLabels,
          datasets: [{ label: 'Avg Salary', data: rows.map(r => Math.round(((r as any).averageSalary ?? (r as any).avg_salary ?? 0))), backgroundColor: rows.map(() => 'rgba(34,197,94,0.85)') }]
        };
      })
    );

    this.subs.push(
      this.bySeniority$.subscribe(list => {
        const rows = (list || []).slice().sort((a, b) => ((b as any).averageSalary ?? (b as any).avg_salary ?? 0) - ((a as any).averageSalary ?? (a as any).avg_salary ?? 0));
        this.seniorityChartData = {
          labels: rows.map(r => (r as any).seniority ?? (r as any).seniority_level ?? 'Unknown'),
          datasets: [{ label: 'Avg Salary', data: rows.map(r => Math.round(((r as any).averageSalary ?? (r as any).avg_salary ?? 0))), backgroundColor: rows.map(() => 'rgba(249,115,22,0.85)') }]
        };
      })
    );
    // configure seniority chart options now that chartOptions is defined
    this.seniorityChartOptions = {
      ...this.chartOptions,
      plugins: {
        ...(this.chartOptions?.plugins || {}),
        tooltip: {
          callbacks: {
            title: (items: any) => items && items[0] ? String(items[0].label ?? '') : '',
            label: (ctx: any) => this.currencyFmt.format(Number(ctx.parsed?.y ?? ctx.parsed))
          }
        }
      }
    };
  }

  ngOnDestroy(): void {
    this.subs.forEach(s => s.unsubscribe());
  }
}
