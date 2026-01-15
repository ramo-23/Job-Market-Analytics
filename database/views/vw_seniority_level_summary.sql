CREATE OR ALTER VIEW vw_seniority_level_summary AS
SELECT 
	seniority_level,
	COUNT(*) AS job_count,
	AVG((min_salary + max_salary) / 2.0) AS avg_salary,
	MIN(min_salary) AS min_salary_range,
	MAX(max_salary) AS max_salary_range,
	COUNT(DISTINCT company_name) AS company_count,
	COUNT(DISTINCT city) AS cities_available
FROM job_listings
WHERE seniority_level IS NOT NULL
	AND min_salary IS NOT NULL
	AND max_salary IS NOT NULL
GROUP BY seniority_level
GO