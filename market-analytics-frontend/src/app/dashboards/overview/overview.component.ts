import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Observable } from 'rxjs';
import { AnalyticsService } from '../../core/services/analytics.service';
import { OverviewKPI } from '../../core/models/analytics.models';

@Component({
  selector: 'app-overview',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './overview.component.html',
  styleUrls: ['./overview.component.css']
})
export class OverviewComponent implements OnInit {
  kpis$!: Observable<OverviewKPI>;

  constructor(private analytics: AnalyticsService) {}

  ngOnInit(): void {
    this.kpis$ = this.analytics.getOverviewKPIs();
  }
}
