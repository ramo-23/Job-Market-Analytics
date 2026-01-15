CREATE OR ALTER VIEW vw_top_companies AS
SELECT 
	company_name,
	COUNT(*) AS job_count,
	AVG(rating) AS avg_rating,
	MIN(min_salary) AS min_salary_offered,
	MAX(max_salary) AS max_salary_offered,
	COUNT(DISTINCT city) AS cities_hiring_in,
	COUNT(DISTINCT state) AS states_hiring_in
FROM job_listings
WHERE company_name IS NOT NULL
GROUP BY company_name;
GO