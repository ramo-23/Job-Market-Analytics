CREATE OR ALTER VIEW vw_jobs_by_company_size AS
SELECT 
    size,
    COUNT(*) AS job_count,
    AVG((min_salary + max_salary) / 2.0) AS avg_salary,
    COUNT(DISTINCT company_name) AS company_count,
    AVG(rating) AS avg_rating
FROM job_listings
WHERE size IS NOT NULL
GROUP BY size;
GO