CREATE OR ALTER VIEW vw_salary_by_state AS
SELECT 
	state,
	COUNT(*) AS job_count,
	AVG((min_salary + max_salary)/2.0) AS avg_salary,
	MIN(min_salary) AS min_salary,
	MAX(max_salary) AS max_salary,
	COUNT(DISTINCT company_name) AS company_count
FROM job_listings
WHERE state IS NOT NULL
	AND min_salary IS NOT NULL
	AND max_salary IS NOT NULL
GROUP BY state;
GO