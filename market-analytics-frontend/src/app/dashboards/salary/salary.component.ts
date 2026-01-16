import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { BaseChartDirective } from 'ng2-charts';
import { Observable } from 'rxjs';
import { AnalyticsService } from '../../core/services/analytics.service';
import { SalaryByLocation, SalaryByRole } from '../../core/models/analytics.models';

@Component({
  selector: 'app-salary',
  standalone: true,
  imports: [CommonModule, BaseChartDirective],
  templateUrl: './salary.component.html',
  styleUrls: ['./salary.component.css']
})
export class SalaryComponent implements OnInit {
  byState$!: Observable<SalaryByLocation[]>;
  byCity$!: Observable<SalaryByLocation[]>;
  byRole$!: Observable<SalaryByRole[]>;

  constructor(private analytics: AnalyticsService) {}

  ngOnInit(): void {
    this.byState$ = this.analytics.getSalaryByState();
    this.byCity$ = this.analytics.getSalaryByCity();
    this.byRole$ = this.analytics.getSalaryByRole();
  }
}
