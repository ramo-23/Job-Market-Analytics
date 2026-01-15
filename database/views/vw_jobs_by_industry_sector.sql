CREATE OR ALTER VIEW vw_jobs_by_industry_sector AS
SELECT 
	industry,
	sector,
	COUNT(*) AS job_count,
	COUNT(DISTINCT company_Name) AS company_count,
	AVG((min_salary + max_salary) / 2.0) AS avg_salary,
	AVG(rating) AS avg_company_rating
FROM job_listings
WHERE industry IS NOT NULL
	AND sector IS NOT NULL
GROUP BY industry, sector
GO