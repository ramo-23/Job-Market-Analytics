CREATE OR ALTER VIEW vw_jobs_by_city_state AS
SELECT 
    city,
    state,
    COUNT(*) AS job_count
FROM job_listings
WHERE job_title IS NOT NULL
    AND city IS NOT NULL
    AND state IS NOT NULL
GROUP BY city, state;
GO