USE business_intelligence;

-- Primary keys
ALTER TABLE employees
ADD PRIMARY KEY (employee_id);

ALTER TABLE clients
ADD PRIMARY KEY (client_id);

ALTER TABLE projects
ADD PRIMARY KEY (project_id);

ALTER TABLE service_tickets
ADD PRIMARY KEY (ticket_id);

-- Composite primary keys
ALTER TABLE workforce_capacity
ADD PRIMARY KEY (employee_id, month);

ALTER TABLE project_performance
ADD PRIMARY KEY (project_id, month);

-- Foreign keys
ALTER TABLE projects
ADD CONSTRAINT fk_project_client
FOREIGN KEY (client_id)
REFERENCES clients(client_id);

ALTER TABLE project_performance
ADD CONSTRAINT fk_performance_project
FOREIGN KEY (project_id)
REFERENCES projects(project_id);

ALTER TABLE project_allocations
ADD CONSTRAINT fk_allocation_project
FOREIGN KEY (project_id)
REFERENCES projects(project_id);

ALTER TABLE project_allocations
ADD CONSTRAINT fk_allocation_employee
FOREIGN KEY (employee_id)
REFERENCES employees(employee_id);

ALTER TABLE workforce_capacity
ADD CONSTRAINT fk_capacity_employee
FOREIGN KEY (employee_id)
REFERENCES employees(employee_id);

ALTER TABLE service_tickets
ADD CONSTRAINT fk_ticket_project
FOREIGN KEY (project_id)
REFERENCES projects(project_id);