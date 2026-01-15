CREATE OR ALTER VIEW vw_company_details AS
SELECT 
    company_name,
    headquarters,
    size,
    founded,
    type_of_ownership,
    industry,
    sector,
    revenue,
    AVG(rating) AS avg_rating,
    COUNT(*) AS total_jobs,
    AVG((min_salary + max_salary) / 2.0) AS avg_salary_offered
FROM job_listings
WHERE company_name IS NOT NULL
GROUP BY company_name, headquarters, size, founded, type_of_ownership, industry, sector, revenue;
GO