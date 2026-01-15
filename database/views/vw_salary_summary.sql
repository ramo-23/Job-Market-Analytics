CREATE OR ALTER VIEW vw_salary_summary AS
SELECT 
    job_title,
    seniority_level,
    city,
    state,
    COUNT(*) AS job_count,
    MIN(min_salary) AS lowest_min_salary,
    MAX(max_salary) AS highest_max_salary,
    AVG(min_salary) AS avg_min_salary,
    AVG(max_salary) AS avg_max_salary,
    AVG((min_salary + max_salary) / 2.0) AS avg_midpoint_salary
FROM job_listings
WHERE job_title IS NOT NULL
    AND min_salary IS NOT NULL
    AND max_salary IS NOT NULL
GROUP BY job_title, seniority_level, city, state;
GO