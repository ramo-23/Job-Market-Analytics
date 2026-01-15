CREATE OR ALTER VIEW vw_recent_jobs AS
SELECT 
    job_id,
    job_title,
    company_name,
    city,
    state,
    seniority_level,
    min_salary,
    max_salary,
    (min_salary + max_salary) / 2.0 AS midpoint_salary,
    industry,
    sector,
    rating,
    created_at
FROM job_listings
WHERE job_title IS NOT NULL
    AND company_name IS NOT NULL;
GO