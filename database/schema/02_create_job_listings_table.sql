-- Create Job Listings Table
CREATE TABLE job_listings (
    job_id INT IDENTITY(1,1) PRIMARY KEY,
    job_title NVARCHAR(255) NOT NULL,
    job_description NVARCHAR(MAX) NULL,
    company_name NVARCHAR(255) NOT NULL,
    rating DECIMAL(2,1) NULL,
    headquarters NVARCHAR(255) NULL,
    size NVARCHAR(100) NULL,
    founded INT NULL,
    type_of_ownership NVARCHAR(100) NULL,
    industry NVARCHAR(150) NULL,
    sector NVARCHAR(150) NULL,
    revenue NVARCHAR(150) NULL,
    min_salary INT NULL,
    max_salary INT NULL,
    city NVARCHAR(100) NULL,
    state NVARCHAR(10) NULL,
    seniority_level NVARCHAR(50) NOT NULL,
    competitors NVARCHAR(MAX) NULL,
    created_at DATETIME2 DEFAULT SYSDATETIME()
);
GO
);