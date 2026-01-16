import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { BaseChartDirective } from 'ng2-charts';
import { Observable } from 'rxjs';
import { AnalyticsService } from '../../core/services/analytics.service';
import { JobTitleCount, SenioritySummary } from '../../core/models/analytics.models';

@Component({
  selector: 'app-roles',
  standalone: true,
  imports: [CommonModule, BaseChartDirective],
  templateUrl: './roles.component.html',
  styleUrls: ['./roles.component.css']
})
export class RolesComponent implements OnInit {
  jobsByTitle$!: Observable<JobTitleCount[]>;
  seniority$!: Observable<SenioritySummary[]>;

  constructor(private analytics: AnalyticsService) {}

  ngOnInit(): void {
    this.jobsByTitle$ = this.analytics.getJobsByTitle();
    this.seniority$ = this.analytics.getSenioritySummary();
  }
}
