CREATE DATABASE IF NOT EXISTS enterprise_ai_platform
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'enterprise_ai_app'@'localhost'
  IDENTIFIED BY 'change-this-mysql-password';

GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP
  ON enterprise_ai_platform.*
  TO 'enterprise_ai_app'@'localhost';

FLUSH PRIVILEGES;

USE enterprise_ai_platform;

CREATE TABLE IF NOT EXISTS tenants (
  id INT NOT NULL AUTO_INCREMENT,
  name VARCHAR(160) NOT NULL,
  slug VARCHAR(80) NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'active',
  billing_plan VARCHAR(80) NOT NULL DEFAULT 'starter',
  config JSON NULL,
  branding JSON NULL,
  limits JSON NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_tenants_slug (slug),
  KEY ix_tenants_status (status),
  KEY ix_tenants_billing_plan (billing_plan)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS users (
  id INT NOT NULL AUTO_INCREMENT,
  tenant_id INT NOT NULL,
  email VARCHAR(255) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(160) NOT NULL,
  role VARCHAR(40) NOT NULL DEFAULT 'member',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  mfa_enabled BOOLEAN NOT NULL DEFAULT FALSE,
  last_login_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_email (email),
  UNIQUE KEY uq_users_tenant_email (tenant_id, email),
  KEY ix_users_email (email),
  CONSTRAINT fk_users_tenant
    FOREIGN KEY (tenant_id) REFERENCES tenants (id)
    ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS auth_sessions (
  id INT NOT NULL AUTO_INCREMENT,
  tenant_id INT NOT NULL,
  user_id INT NOT NULL,
  jti VARCHAR(64) NOT NULL,
  refresh_token_hash VARCHAR(255) NOT NULL,
  user_agent VARCHAR(255) NULL,
  ip_address VARCHAR(64) NULL,
  expires_at DATETIME NOT NULL,
  revoked_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_auth_sessions_jti (jti),
  KEY ix_auth_sessions_user_id (user_id),
  KEY ix_auth_sessions_user_created_at (user_id, created_at),
  KEY ix_auth_sessions_user_revoked_at (user_id, revoked_at),
  CONSTRAINT fk_auth_sessions_tenant
    FOREIGN KEY (tenant_id) REFERENCES tenants (id)
    ON DELETE RESTRICT,
  CONSTRAINT fk_auth_sessions_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS workflows (
  id INT NOT NULL AUTO_INCREMENT,
  tenant_id INT NOT NULL,
  `key` VARCHAR(100) NOT NULL,
  name VARCHAR(160) NOT NULL,
  description TEXT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'draft',
  version INT NOT NULL DEFAULT 1,
  definition JSON NOT NULL,
  is_published BOOLEAN NOT NULL DEFAULT FALSE,
  published_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_workflows_tenant_key_version (tenant_id, `key`, version),
  KEY ix_workflows_tenant_status (tenant_id, status),
  KEY ix_workflows_tenant_published (tenant_id, is_published),
  CONSTRAINT fk_workflows_tenant
    FOREIGN KEY (tenant_id) REFERENCES tenants (id)
    ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS workflow_runs (
  id INT NOT NULL AUTO_INCREMENT,
  tenant_id INT NOT NULL,
  workflow_id INT NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'queued',
  input_payload JSON NULL,
  output_payload JSON NULL,
  error_message TEXT NULL,
  started_at DATETIME NULL,
  finished_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_workflow_runs_workflow_id (workflow_id),
  KEY ix_workflow_runs_tenant_workflow_created (tenant_id, workflow_id, created_at),
  KEY ix_workflow_runs_tenant_status (tenant_id, status),
  CONSTRAINT fk_workflow_runs_tenant
    FOREIGN KEY (tenant_id) REFERENCES tenants (id)
    ON DELETE RESTRICT,
  CONSTRAINT fk_workflow_runs_workflow
    FOREIGN KEY (workflow_id) REFERENCES workflows (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS rules (
  id INT NOT NULL AUTO_INCREMENT,
  tenant_id INT NOT NULL,
  category VARCHAR(80) NOT NULL,
  name VARCHAR(160) NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'draft',
  version INT NOT NULL DEFAULT 1,
  priority INT NOT NULL DEFAULT 100,
  expression JSON NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_rules_tenant_priority (tenant_id, priority),
  KEY ix_rules_tenant_category_status (tenant_id, category, status),
  CONSTRAINT fk_rules_tenant
    FOREIGN KEY (tenant_id) REFERENCES tenants (id)
    ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS forms (
  id INT NOT NULL AUTO_INCREMENT,
  tenant_id INT NOT NULL,
  `key` VARCHAR(100) NOT NULL,
  name VARCHAR(160) NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'draft',
  version INT NOT NULL DEFAULT 1,
  sections JSON NOT NULL,
  fields JSON NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_forms_tenant_key_version (tenant_id, `key`, version),
  KEY ix_forms_tenant_status (tenant_id, status),
  CONSTRAINT fk_forms_tenant
    FOREIGN KEY (tenant_id) REFERENCES tenants (id)
    ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS approval_requests (
  id INT NOT NULL AUTO_INCREMENT,
  tenant_id INT NOT NULL,
  workflow_id INT NULL,
  requester_id INT NOT NULL,
  title VARCHAR(180) NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'pending',
  current_level INT NOT NULL DEFAULT 1,
  approval_matrix JSON NOT NULL,
  payload JSON NULL,
  due_at DATETIME NULL,
  decided_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_approval_requests_workflow_id (workflow_id),
  KEY ix_approval_requests_requester_id (requester_id),
  KEY ix_approval_requests_tenant_status_due (tenant_id, status, due_at),
  KEY ix_approval_requests_tenant_updated (tenant_id, updated_at),
  CONSTRAINT fk_approval_requests_tenant
    FOREIGN KEY (tenant_id) REFERENCES tenants (id)
    ON DELETE RESTRICT,
  CONSTRAINT fk_approval_requests_workflow
    FOREIGN KEY (workflow_id) REFERENCES workflows (id)
    ON DELETE SET NULL,
  CONSTRAINT fk_approval_requests_requester
    FOREIGN KEY (requester_id) REFERENCES users (id)
    ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS automation_jobs (
  id INT NOT NULL AUTO_INCREMENT,
  tenant_id INT NOT NULL,
  workflow_id INT NULL,
  name VARCHAR(160) NOT NULL,
  trigger_type VARCHAR(40) NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'enabled',
  schedule VARCHAR(120) NULL,
  retry_count INT NOT NULL DEFAULT 0,
  max_retries INT NOT NULL DEFAULT 3,
  payload JSON NULL,
  last_error TEXT NULL,
  next_run_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_automation_jobs_workflow_id (workflow_id),
  KEY ix_automation_jobs_tenant_status (tenant_id, status),
  KEY ix_automation_jobs_tenant_next_run (tenant_id, next_run_at),
  KEY ix_automation_jobs_tenant_trigger (tenant_id, trigger_type),
  CONSTRAINT fk_automation_jobs_tenant
    FOREIGN KEY (tenant_id) REFERENCES tenants (id)
    ON DELETE RESTRICT,
  CONSTRAINT fk_automation_jobs_workflow
    FOREIGN KEY (workflow_id) REFERENCES workflows (id)
    ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS roles (
  id INT NOT NULL AUTO_INCREMENT,
  role_name VARCHAR(40) NOT NULL,
  description VARCHAR(255) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_roles_role_name (role_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO roles (role_name, description)
VALUES
  ('owner', 'Tenant owner'),
  ('admin', 'Tenant administrator'),
  ('user', 'Standard platform user'),
  ('member', 'Tenant member');

CREATE TABLE IF NOT EXISTS user_devices (
  id INT NOT NULL AUTO_INCREMENT,
  user_id INT NOT NULL,
  device_name VARCHAR(160) NULL,
  user_agent VARCHAR(255) NULL,
  ip_address VARCHAR(64) NULL,
  last_seen_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_user_devices_user_last_seen (user_id, last_seen_at),
  CONSTRAINT fk_user_devices_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS login_history (
  id INT NOT NULL AUTO_INCREMENT,
  user_id INT NOT NULL,
  ip_address VARCHAR(64) NULL,
  user_agent VARCHAR(255) NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'success',
  logged_in_at DATETIME NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_login_history_user_logged_in (user_id, logged_in_at),
  CONSTRAINT fk_login_history_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS tenant_backups (
  id INT NOT NULL AUTO_INCREMENT,
  tenant_id INT NOT NULL,
  backup_type VARCHAR(40) NOT NULL DEFAULT 'metadata',
  status VARCHAR(32) NOT NULL DEFAULT 'queued',
  storage_uri VARCHAR(500) NULL,
  completed_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_tenant_backups_tenant_status (tenant_id, status),
  CONSTRAINT fk_tenant_backups_tenant
    FOREIGN KEY (tenant_id) REFERENCES tenants (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS platform_services (
  id INT NOT NULL AUTO_INCREMENT,
  name VARCHAR(80) NOT NULL,
  module VARCHAR(160) NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'enabled',
  capabilities JSON NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_platform_services_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO platform_services (name, module, status, capabilities)
VALUES
  ('identity', 'app.api.v1.routes.auth', 'enabled', JSON_ARRAY()),
  ('tenants', 'app.api.v1.routes.tenants', 'enabled', JSON_ARRAY()),
  ('workflows', 'app.api.v1.routes.workflows', 'enabled', JSON_ARRAY()),
  ('rules', 'app.api.v1.routes.rules', 'enabled', JSON_ARRAY()),
  ('forms', 'app.api.v1.routes.forms', 'enabled', JSON_ARRAY()),
  ('approvals', 'app.api.v1.routes.approvals', 'enabled', JSON_ARRAY()),
  ('automations', 'app.api.v1.routes.automations', 'enabled', JSON_ARRAY());

CREATE TABLE IF NOT EXISTS workflow_templates (
  id INT NOT NULL AUTO_INCREMENT,
  `key` VARCHAR(100) NOT NULL,
  name VARCHAR(160) NOT NULL,
  definition JSON NOT NULL,
  is_active INT NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_workflow_templates_key (`key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS workflow_history (
  id INT NOT NULL AUTO_INCREMENT,
  workflow_id INT NOT NULL,
  action VARCHAR(40) NOT NULL,
  version INT NOT NULL,
  snapshot JSON NULL,
  changed_by INT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_workflow_history_workflow_version (workflow_id, version),
  CONSTRAINT fk_workflow_history_workflow
    FOREIGN KEY (workflow_id) REFERENCES workflows (id)
    ON DELETE CASCADE,
  CONSTRAINT fk_workflow_history_changed_by
    FOREIGN KEY (changed_by) REFERENCES users (id)
    ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS rule_audits (
  id INT NOT NULL AUTO_INCREMENT,
  rule_id INT NOT NULL,
  matched INT NOT NULL DEFAULT 0,
  facts JSON NULL,
  result JSON NULL,
  executed_at DATETIME NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_rule_audits_rule_executed (rule_id, executed_at),
  CONSTRAINT fk_rule_audits_rule
    FOREIGN KEY (rule_id) REFERENCES rules (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS form_submissions (
  id INT NOT NULL AUTO_INCREMENT,
  form_id INT NOT NULL,
  submitted_by INT NULL,
  data JSON NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'submitted',
  submitted_at DATETIME NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_form_submissions_form_submitted (form_id, submitted_at),
  CONSTRAINT fk_form_submissions_form
    FOREIGN KEY (form_id) REFERENCES forms (id)
    ON DELETE CASCADE,
  CONSTRAINT fk_form_submissions_submitted_by
    FOREIGN KEY (submitted_by) REFERENCES users (id)
    ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS form_attachments (
  id INT NOT NULL AUTO_INCREMENT,
  submission_id INT NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  content_type VARCHAR(120) NULL,
  storage_uri VARCHAR(500) NOT NULL,
  size_bytes INT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  CONSTRAINT fk_form_attachments_submission
    FOREIGN KEY (submission_id) REFERENCES form_submissions (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS approval_history (
  id INT NOT NULL AUTO_INCREMENT,
  approval_id INT NOT NULL,
  action VARCHAR(40) NOT NULL,
  actor_id INT NULL,
  from_status VARCHAR(32) NULL,
  to_status VARCHAR(32) NOT NULL,
  notes TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_approval_history_approval_created (approval_id, created_at),
  CONSTRAINT fk_approval_history_approval
    FOREIGN KEY (approval_id) REFERENCES approval_requests (id)
    ON DELETE CASCADE,
  CONSTRAINT fk_approval_history_actor
    FOREIGN KEY (actor_id) REFERENCES users (id)
    ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS automation_job_logs (
  id INT NOT NULL AUTO_INCREMENT,
  job_id INT NOT NULL,
  status VARCHAR(32) NOT NULL,
  message TEXT NULL,
  payload JSON NULL,
  started_at DATETIME NULL,
  finished_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_automation_job_logs_job_created (job_id, created_at),
  CONSTRAINT fk_automation_job_logs_job
    FOREIGN KEY (job_id) REFERENCES automation_jobs (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS dead_letter_jobs (
  id INT NOT NULL AUTO_INCREMENT,
  job_id INT NOT NULL,
  reason TEXT NOT NULL,
  payload JSON NULL,
  failed_at DATETIME NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_dead_letter_jobs_job_id (job_id),
  CONSTRAINT fk_dead_letter_jobs_job
    FOREIGN KEY (job_id) REFERENCES automation_jobs (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- To load realistic demo records after the schema exists, run:
-- mysql -u root -p < database/seed_realistic_demo_data.sql
