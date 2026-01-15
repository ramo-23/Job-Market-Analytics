CREATE OR ALTER VIEW vw_salary_by_seniority_and_title AS
SELECT 
    seniority_level,
    job_title,
    COUNT(*) AS job_count,
    AVG((min_salary + max_salary) / 2.0) AS avg_salary,
    MIN(min_salary) AS min_salary,
    MAX(max_salary) AS max_salary
FROM job_listings
WHERE seniority_level IS NOT NULL
    AND job_title IS NOT NULL
    AND min_salary IS NOT NULL
    AND max_salary IS NOT NULL
GROUP BY seniority_level, job_title;
GO