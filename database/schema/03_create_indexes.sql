-- Indexing
CREATE INDEX idx_job_title ON job_listings(job_title);
GO

CREATE INDEX idx_city ON job_listings(city);
GO

CREATE INDEX idx_state ON job_listings(state);
GO

CREATE INDEX idx_company_name ON job_listings(company_name);
GO

CREATE INDEX idx_seniority_level ON job_listings(seniority_level);
GO

CREATE INDEX idx_min_salary ON job_listings(min_salary);
GO-- 03_create_indexes.sql
CREATE INDEX idx_job_title ON job_listings(job_title);
GO

CREATE INDEX idx_city ON job_listings(city);
GO

CREATE INDEX idx_state ON job_listings(state);
GO

CREATE INDEX idx_company_name ON job_listings(company_name);
GO

CREATE INDEX idx_seniority_level ON job_listings(seniority_level);
GO

CREATE INDEX idx_min_salary ON job_listings(min_salary);
GO