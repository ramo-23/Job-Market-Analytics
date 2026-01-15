import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Observable } from 'rxjs';
import { AnalyticsService } from '../../core/services/analytics.service';
import { Company, CompanySizeDistribution } from '../../core/models/analytics.models';

@Component({
  selector: 'app-companies',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './companies.component.html',
  styleUrls: ['./companies.component.css']
})
export class CompaniesComponent implements OnInit {
  topCompanies$!: Observable<Company[]>;
  sizeDistribution$!: Observable<CompanySizeDistribution[]>;

  constructor(private analytics: AnalyticsService) {}

  ngOnInit(): void {
    this.topCompanies$ = this.analytics.getTopCompanies();
    this.sizeDistribution$ = this.analytics.getCompanySizeDistribution();
  }
}
