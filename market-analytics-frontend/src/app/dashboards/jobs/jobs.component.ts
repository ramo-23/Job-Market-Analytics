import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Observable } from 'rxjs';
import { AnalyticsService } from '../../core/services/analytics.service';
import { JobListing } from '../../core/models/analytics.models';
import { RouterModule } from '@angular/router';

@Component({
  selector: 'app-jobs',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './jobs.component.html',
  styleUrls: ['./jobs.component.css']
})
export class JobsComponent implements OnInit {
  jobs$!: Observable<JobListing[]>;

  constructor(private analytics: AnalyticsService) {}

  ngOnInit(): void {
    this.jobs$ = this.analytics.getRecentJobs();
  }
}
