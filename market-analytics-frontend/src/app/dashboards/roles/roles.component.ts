import { Component, OnInit, OnDestroy, ElementRef, HostListener } from '@angular/core';
import { CommonModule } from '@angular/common';
import { BaseChartDirective } from 'ng2-charts';
import { Observable, Subscription, BehaviorSubject, combineLatest } from 'rxjs';
import { map } from 'rxjs/operators';
import { AnalyticsService } from '../../core/services/analytics.service';
import { JobTitleCount, SenioritySummary } from '../../core/models/analytics.models';
import { ChartData, ChartOptions } from 'chart.js';

@Component({
  selector: 'app-roles',
  standalone: true,
  imports: [CommonModule, BaseChartDirective],
  templateUrl: './roles.component.html',
  styleUrls: ['./roles.component.css']
})
export class RolesComponent implements OnInit, OnDestroy {
  jobsByTitle$!: Observable<JobTitleCount[]>;
  seniority$!: Observable<SenioritySummary[]>;
  // chart bindings for the layout
  roleChartData: ChartData<'bar'> = { labels: [], datasets: [{ label: 'Avg Salary', data: [], backgroundColor: [] }] };
  seniorityChartData: ChartData<'bar'> = { labels: [], datasets: [{ label: 'Count', data: [], backgroundColor: [] }] };
  chartOptions: ChartOptions = { responsive: true, maintainAspectRatio: false };
  // options specifically for horizontal role-demand chart
  roleChartOptions: ChartOptions = {
    indexAxis: 'y',
    responsive: true,
    maintainAspectRatio: false,
    plugins: { legend: { display: false } },
    scales: {
      x: { beginAtZero: true, ticks: { precision: 0, callback: (v) => String(v) } },
      y: { ticks: { autoSkip: false } }
    }
  };

  // Pagination state (same pattern as Companies page)
  page$ = new BehaviorSubject<number>(1);
  pageSize$ = new BehaviorSubject<number>(10);
  pageSizes = [5, 10, 20, 50];

  pagedRoles$!: Observable<JobTitleCount[]>;
  total$!: Observable<number>;
  totalPages$!: Observable<number>;
  displayRange$!: Observable<{ total: number; page: number; size: number }>;

  // dropdown state for custom rows selector (mirrors Companies component)
  rowsOpen = false;
  rowsMenuStyle: { [k: string]: string | number } = {};
  private rowsButtonEl?: HTMLElement | null;

  private subs: Subscription[] = [];

  constructor(private analytics: AnalyticsService, private el: ElementRef) {}

  @HostListener('document:click', ['$event'])
  handleDocumentClick(ev: Event) {
    if (!this.el.nativeElement.contains(ev.target)) {
      this.rowsOpen = false;
    }
  }

  openRowsButton(ev: Event) {
    const btn = ev.currentTarget as HTMLElement;
    if (!btn) {
      this.rowsOpen = !this.rowsOpen;
      return;
    }
    const r = btn.getBoundingClientRect();
    const availableBelow = window.innerHeight - r.bottom - 8;
    const availableAbove = r.top - 8;
    const preferBelow = availableBelow >= Math.min(160, Math.max(80, availableBelow));
    const maxMenuHeight = 320;

    if (availableBelow >= 160 || availableBelow >= availableAbove) {
      this.rowsMenuStyle = {
        position: 'fixed',
        left: `${Math.max(8, Math.round(r.left))}px`,
        top: `${Math.round(r.bottom + 6)}px`,
        width: `${Math.round(r.width)}px`,
        zIndex: 9999,
        maxHeight: `${Math.min(availableBelow, maxMenuHeight)}px`,
        overflow: 'auto'
      };
    } else {
      this.rowsMenuStyle = {
        position: 'fixed',
        left: `${Math.max(8, Math.round(r.left))}px`,
        bottom: `${Math.round(window.innerHeight - r.top + 6)}px`,
        width: `${Math.round(r.width)}px`,
        zIndex: 9999,
        maxHeight: `${Math.min(availableAbove, maxMenuHeight)}px`,
        overflow: 'auto'
      };
    }
    this.rowsOpen = !this.rowsOpen;
    this.rowsButtonEl = btn;
  }

  @HostListener('window:scroll')
  @HostListener('window:resize')
  updateRowsPosition() {
    if (!this.rowsOpen || !this.rowsButtonEl) return;
    const r = this.rowsButtonEl.getBoundingClientRect();
    const availableBelow = window.innerHeight - r.bottom - 8;
    const availableAbove = r.top - 8;
    const maxMenuHeight = 320;

    if (availableBelow >= 160 || availableBelow >= availableAbove) {
      this.rowsMenuStyle = {
        position: 'fixed',
        left: `${Math.max(8, Math.round(r.left))}px`,
        top: `${Math.round(r.bottom + 6)}px`,
        width: `${Math.round(r.width)}px`,
        zIndex: 9999,
        maxHeight: `${Math.min(availableBelow, maxMenuHeight)}px`,
        overflow: 'auto'
      };
    } else {
      this.rowsMenuStyle = {
        position: 'fixed',
        left: `${Math.max(8, Math.round(r.left))}px`,
        bottom: `${Math.round(window.innerHeight - r.top + 6)}px`,
        width: `${Math.round(r.width)}px`,
        zIndex: 9999,
        maxHeight: `${Math.min(availableAbove, maxMenuHeight)}px`,
        overflow: 'auto'
      };
    }
  }

  ngOnInit(): void {
    const titles$ = this.analytics.getJobsByTitle().pipe(
      map(list => {
        const normalized = (list || []).map((it: any) => ({
          title: it.title ?? it.job_title ?? 'Unknown',
          count: Number(it.count ?? it.job_count ?? 0),
          avgSalary: it.avg_salary ?? it.averageSalary
        }));
        return normalized.slice().sort((a, b) => (b.count ?? 0) - (a.count ?? 0));
      })
    );

    this.jobsByTitle$ = titles$ as Observable<any[]>;
    this.seniority$ = this.analytics.getSenioritySummary();

    // pagination derived streams
    this.total$ = titles$.pipe(map(list => list.length));

    this.totalPages$ = combineLatest([this.total$, this.pageSize$]).pipe(
      map(([total, size]) => Math.max(1, Math.ceil(total / size)))
    );

    this.pagedRoles$ = combineLatest([titles$, this.page$, this.pageSize$]).pipe(
      map(([list, page, size]) => {
        const start = (page - 1) * size;
        return list.slice(start, start + size);
      })
    );

    this.displayRange$ = combineLatest([this.total$, this.page$, this.pageSize$]).pipe(
      map(([total, page, size]) => ({ total, page, size }))
    );

    // populate charts from streams
    this.subs.push(
      titles$.subscribe(rows => {
        const TOP_N = 15;
        const topRows = (rows || []).slice(0, TOP_N);
        this.roleChartData = {
          labels: topRows.map((r: any) => r.title ?? 'Unknown'),
          datasets: [{ label: 'Openings', data: topRows.map((r: any) => r.count ?? 0), backgroundColor: topRows.map(() => 'rgba(34,197,94,0.85)') }]
        };
      })
    );

    this.subs.push(
      this.seniority$.subscribe(list => {
        const rows = (list || []).slice().sort((a, b) => ((b as any).job_count ?? (b as any).count ?? 0) - ((a as any).job_count ?? (a as any).count ?? 0));
        this.seniorityChartData = {
          labels: rows.map(r => (r as any).seniority_level ?? (r as any).seniority ?? 'Unknown'),
          datasets: [{ label: 'Job Count', data: rows.map(r => ((r as any).job_count ?? (r as any).count ?? 0)), backgroundColor: rows.map(() => 'rgba(249,115,22,0.85)') }]
        };
      })
    );
  }

  setPage(page: number) {
    this.page$.next(page);
  }

  nextPage() {
    const current = this.page$.value;
    this.page$.next(current + 1);
  }

  prevPage() {
    const current = this.page$.value;
    if (current > 1) this.page$.next(current - 1);
  }

  setPageSize(size?: number | string) {
    const n = Number(size) || 1;
    this.pageSize$.next(n);
    this.page$.next(1);
  }

  choosePageSize(size: number) {
    this.setPageSize(size);
    this.rowsOpen = false;
  }

  ngOnDestroy(): void {
    this.subs.forEach(s => s.unsubscribe());
  }
}
