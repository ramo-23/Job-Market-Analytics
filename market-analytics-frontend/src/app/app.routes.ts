import { Routes } from '@angular/router';
import { OverviewComponent } from './dashboards/overview/overview.component';
import { SalaryComponent } from './dashboards/salary/salary.component';
import { CompaniesComponent } from './dashboards/companies/companies.component';
import { RolesComponent } from './dashboards/roles/roles.component';

export const routes: Routes = [
	{ path: '', component: OverviewComponent },
	{ path: 'salary', component: SalaryComponent },
	{ path: 'companies', component: CompaniesComponent },
	{ path: 'roles', component: RolesComponent },
	{ path: '**', redirectTo: '' }
];
