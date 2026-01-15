CREATE OR ALTER VIEW vw_jobs_by_title AS
SELECT 
    job_title,
    COUNT(*) AS job_count,
    AVG((min_salary + max_salary) / 2.0) AS avg_salary,
    MIN(min_salary) AS min_salary,
    MAX(max_salary) AS max_salary,
    COUNT(DISTINCT company_name) AS company_count,
    COUNT(DISTINCT city) AS cities_available,
    COUNT(DISTINCT state) AS states_available
FROM job_listings
WHERE job_title IS NOT NULL
GROUP BY job_title;
GO