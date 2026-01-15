CREATE OR ALTER VIEW vw_jobs_by_ownership_type AS
SELECT 
    type_of_ownership,
    COUNT(*) AS job_count,
    AVG((min_salary + max_salary) / 2.0) AS avg_salary,
    COUNT(DISTINCT company_name) AS company_count,
    AVG(rating) AS avg_rating
FROM job_listings
WHERE type_of_ownership IS NOT NULL
GROUP BY type_of_ownership;
GO