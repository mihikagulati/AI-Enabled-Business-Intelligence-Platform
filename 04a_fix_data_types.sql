USE business_intelligence;

ALTER TABLE employees
MODIFY employee_id VARCHAR(50) NOT NULL;

ALTER TABLE clients
MODIFY client_id VARCHAR(50) NOT NULL;

ALTER TABLE projects
MODIFY project_id VARCHAR(50) NOT NULL,
MODIFY client_id VARCHAR(50) NOT NULL;

ALTER TABLE service_tickets
MODIFY ticket_id VARCHAR(50) NOT NULL,
MODIFY project_id VARCHAR(50) NOT NULL;

ALTER TABLE workforce_capacity
MODIFY employee_id VARCHAR(50) NOT NULL,
MODIFY month DATE NOT NULL;

ALTER TABLE project_performance
MODIFY project_id VARCHAR(50) NOT NULL,
MODIFY month DATE NOT NULL;

ALTER TABLE project_allocations
MODIFY project_id VARCHAR(50) NOT NULL,
MODIFY employee_id VARCHAR(50) NOT NULL;