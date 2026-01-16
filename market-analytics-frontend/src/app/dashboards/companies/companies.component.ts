import { Component, OnInit, OnDestroy, ElementRef, HostListener } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Observable, BehaviorSubject, combineLatest, Subscription } from 'rxjs';
import { map } from 'rxjs/operators';
import { AnalyticsService } from '../../core/services/analytics.service';
import { CompanySizeDistribution, TopCompany, OwnershipData, CompanySizeKPI } from '../../core/models/analytics.models';
import { BaseChartDirective } from 'ng2-charts';
import Chart from 'chart.js/auto';
import { ChartData, ChartOptions } from 'chart.js';

@Component({
  selector: 'app-companies',
  standalone: true,
  imports: [CommonModule, BaseChartDirective],
  templateUrl: './companies.component.html',
  styleUrls: ['./companies.component.css']
})
export class CompaniesComponent implements OnInit, OnDestroy {
  topCompanies$!: Observable<TopCompany[]>;
  sizeDistribution$!: Observable<CompanySizeDistribution[]>;

  // Pagination state
  page$ = new BehaviorSubject<number>(1);
  pageSize$ = new BehaviorSubject<number>(10);
  pageSizes = [5, 10, 20, 50];

  pagedCompanies$!: Observable<TopCompany[]>;
  total$!: Observable<number>;
  totalPages$!: Observable<number>;
  displayRange$!: Observable<{ total: number; page: number; size: number }>;
  // Ownership type average salary chart data
  ownershipChart$!: Observable<{ rows: OwnershipData[]; maxAvg: number }>;
  // Company size average salary chart data
  companySizeChart$!: Observable<{ rows: CompanySizeKPI[]; maxAvg: number }>;
  // chart bindings for ng2-charts
  ownershipChartData: ChartData<'bar'> = { labels: [], datasets: [{ label: 'Avg Salary', data: [], backgroundColor: 'rgba(79,70,229,0.8)' }] };
  private currencyFmt = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 });

  ownershipChartOptions: ChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    layout: { padding: { top: 12, bottom: 8, left: 8, right: 8 } },
    plugins: { legend: { position: 'top' } },
    scales: {
      x: {
        grid: { display: false },
        ticks: { maxRotation: 45, minRotation: 30, autoSkip: false }
      },
      y: {
        beginAtZero: true,
        ticks: {
          callback: (val) => this.currencyFmt.format(Number(val))
        }
      }
    },
    elements: { bar: { borderRadius: 4, borderSkipped: false } }
  };
  private ownershipSub?: Subscription;
  private companySizeSub?: Subscription;
  companySizeChartData: ChartData<'bar'> = { labels: [], datasets: [{ label: 'Avg Salary', data: [], backgroundColor: 'rgba(16,185,129,0.8)' }] };
  companySizeChartOptions: ChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    layout: { padding: { top: 12, bottom: 8, left: 8, right: 8 } },
    plugins: { legend: { position: 'top' } },
    scales: {
      x: {
        grid: { display: false },
        ticks: { maxRotation: 45, minRotation: 30, autoSkip: false }
      },
      y: {
        beginAtZero: true,
        ticks: { callback: (val) => this.currencyFmt.format(Number(val)) }
      }
    },
    elements: { bar: { borderRadius: 4, borderSkipped: false } }
  };

  // dropdown state for custom rows selector
  rowsOpen = false;
  rowsMenuStyle: { [k: string]: string | number } = {};
  private rowsButtonEl?: HTMLElement | null;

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
      // place below, limit height to availableBelow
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
      // place above the button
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
    // Sort top companies by avg_rating descending (highest-rated first).
    const sorted$ = this.analytics.getTopCompanies().pipe(
      map((list: TopCompany[]) =>
        list.slice().sort((a, b) => (b.avg_rating || 0) - (a.avg_rating || 0))
      )
    );

    this.topCompanies$ = sorted$;
    this.sizeDistribution$ = this.analytics.getCompanySizeDistribution();

    this.total$ = sorted$.pipe(map(list => list.length));

    this.totalPages$ = combineLatest([this.total$, this.pageSize$]).pipe(
      map(([total, size]) => Math.max(1, Math.ceil(total / size)))
    );

    this.pagedCompanies$ = combineLatest([sorted$, this.page$, this.pageSize$]).pipe(
      map(([list, page, size]) => {
        const start = (page - 1) * size;
        return list.slice(start, start + size);
      })
    );

    this.displayRange$ = combineLatest([this.total$, this.page$, this.pageSize$]).pipe(
      map(([total, page, size]) => ({ total, page, size }))
    );

    this.ownershipChart$ = this.analytics.getByOwnershipType().pipe(
      map(list => {
        const rows = (list || []).slice().sort((a, b) => (b.avg_salary || 0) - (a.avg_salary || 0));
        const maxAvg = rows.length ? Math.max(...rows.map(r => r.avg_salary || 0)) : 0;
        return { rows, maxAvg };
      })
    );

    this.companySizeChart$ = this.analytics.getCompanySizeKPIs().pipe(
      map(list => {
        const rows = (list || []).slice().sort((a, b) => (b.avg_salary || 0) - (a.avg_salary || 0));
        const maxAvg = rows.length ? Math.max(...rows.map(r => r.avg_salary || 0)) : 0;
        return { rows, maxAvg };
      })
    );

    // populate chart data
    this.ownershipSub = this.ownershipChart$.subscribe(oc => {
      this.ownershipChartData = {
        labels: oc.rows.map(r => r.type_of_ownership),
        datasets: [
          {
            label: 'Avg Salary',
            data: oc.rows.map(r => Math.round(r.avg_salary)),
            backgroundColor: oc.rows.map(() => 'rgba(79,70,229,0.8)')
          }
        ]
      };
    });

    this.companySizeSub = this.companySizeChart$.subscribe(sc => {
      this.companySizeChartData = {
        labels: sc.rows.map(r => r.size),
        datasets: [
          {
            label: 'Avg Salary',
            data: sc.rows.map(r => Math.round(r.avg_salary)),
            backgroundColor: sc.rows.map(() => 'rgba(16,185,129,0.8)')
          }
        ]
      };
    });
  }

  ngOnDestroy(): void {
    this.ownershipSub?.unsubscribe();
    this.companySizeSub?.unsubscribe();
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

  // helper used by the custom dropdown in the template
  choosePageSize(size: number) {
    this.setPageSize(size);
    this.rowsOpen = false;
  }
}
