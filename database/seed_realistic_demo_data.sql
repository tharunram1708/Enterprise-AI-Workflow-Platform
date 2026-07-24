USE enterprise_ai_platform;

SET @demo_slug = 'kaveri-retail-group';
SET @demo_password_hash = '$2b$12$7KMK3OFn1LZzSVzT4Z4ab.3VgpLcJPWT7VdbHKyEhZUoZlN7sw20W';
SET @tenant_id = (SELECT id FROM tenants WHERE slug = @demo_slug);

START TRANSACTION;

DELETE FROM automation_jobs WHERE tenant_id = @tenant_id;
DELETE FROM approval_requests WHERE tenant_id = @tenant_id;
DELETE FROM workflow_runs WHERE tenant_id = @tenant_id;
DELETE FROM rules WHERE tenant_id = @tenant_id;
DELETE FROM forms WHERE tenant_id = @tenant_id;
DELETE FROM workflows WHERE tenant_id = @tenant_id;
DELETE FROM auth_sessions WHERE tenant_id = @tenant_id;
DELETE FROM users WHERE tenant_id = @tenant_id;

INSERT INTO tenants (name, slug, status, billing_plan, config, branding, limits)
VALUES (
  'Kaveri Retail Group',
  @demo_slug,
  'active',
  'enterprise',
  JSON_OBJECT(
    'timezone', 'Asia/Kolkata',
    'currency', 'INR',
    'fiscal_year_start', 'April',
    'business_units', JSON_ARRAY('Stores', 'Procurement', 'Finance', 'Supply Chain', 'Facilities'),
    'ai_review_mode', 'assistive'
  ),
  JSON_OBJECT(
    'primary_color', '#0f766e',
    'logo_alt', 'Kaveri Retail Group',
    'support_email', 'platform-support@kaveri.example.com'
  ),
  JSON_OBJECT(
    'monthly_workflow_runs', 75000,
    'active_workflows', 120,
    'approval_levels', 5,
    'retention_days', 365
  )
)
ON DUPLICATE KEY UPDATE
  name = VALUES(name),
  status = VALUES(status),
  billing_plan = VALUES(billing_plan),
  config = VALUES(config),
  branding = VALUES(branding),
  limits = VALUES(limits);

SET @tenant_id = (SELECT id FROM tenants WHERE slug = @demo_slug);

INSERT INTO users (tenant_id, email, password_hash, full_name, role, is_active, mfa_enabled, last_login_at)
VALUES
  (@tenant_id, 'ananya.iyer@kaveri.example.com', @demo_password_hash, 'Ananya Iyer', 'owner', TRUE, TRUE, '2026-07-23 08:45:00'),
  (@tenant_id, 'rohan.mehta@kaveri.example.com', @demo_password_hash, 'Rohan Mehta', 'procurement_manager', TRUE, TRUE, '2026-07-22 15:20:00'),
  (@tenant_id, 'priya.nair@kaveri.example.com', @demo_password_hash, 'Priya Nair', 'finance_approver', TRUE, TRUE, '2026-07-23 05:10:00'),
  (@tenant_id, 'vikram.singh@kaveri.example.com', @demo_password_hash, 'Vikram Singh', 'operations_lead', TRUE, FALSE, '2026-07-21 12:05:00'),
  (@tenant_id, 'meera.krishnan@kaveri.example.com', @demo_password_hash, 'Meera Krishnan', 'store_manager', TRUE, FALSE, '2026-07-20 10:30:00');

SET @owner_id = (SELECT id FROM users WHERE email = 'ananya.iyer@kaveri.example.com');
SET @procurement_id = (SELECT id FROM users WHERE email = 'rohan.mehta@kaveri.example.com');
SET @finance_id = (SELECT id FROM users WHERE email = 'priya.nair@kaveri.example.com');
SET @operations_id = (SELECT id FROM users WHERE email = 'vikram.singh@kaveri.example.com');
SET @store_id = (SELECT id FROM users WHERE email = 'meera.krishnan@kaveri.example.com');

INSERT INTO workflows (tenant_id, `key`, name, description, status, version, definition, is_published, published_at)
VALUES
  (
    @tenant_id,
    'vendor-onboarding',
    'Vendor Onboarding and Compliance Review',
    'Collect vendor documentation, score risk, collect approvals, and create the supplier record.',
    'published',
    1,
    JSON_OBJECT(
      'trigger', JSON_OBJECT('type', 'form_submitted', 'form_key', 'vendor-intake'),
      'nodes', JSON_ARRAY(
        JSON_OBJECT('id', 'validate_gstin', 'type', 'integration', 'label', 'Validate GSTIN'),
        JSON_OBJECT('id', 'risk_scoring', 'type', 'ai_review', 'label', 'Risk Scoring'),
        JSON_OBJECT('id', 'procurement_review', 'type', 'approval', 'label', 'Procurement Review'),
        JSON_OBJECT('id', 'finance_review', 'type', 'approval', 'label', 'Finance Review'),
        JSON_OBJECT('id', 'create_supplier', 'type', 'integration', 'label', 'Create Supplier')
      ),
      'edges', JSON_ARRAY(
        JSON_OBJECT('from', 'validate_gstin', 'to', 'risk_scoring'),
        JSON_OBJECT('from', 'risk_scoring', 'to', 'procurement_review'),
        JSON_OBJECT('from', 'procurement_review', 'to', 'finance_review'),
        JSON_OBJECT('from', 'finance_review', 'to', 'create_supplier')
      ),
      'steps', JSON_ARRAY(
        JSON_OBJECT('id', 'validate_gstin', 'type', 'integration', 'system', 'gstin_registry'),
        JSON_OBJECT('id', 'risk_scoring', 'type', 'ai_review', 'model', 'supplier-risk-v2'),
        JSON_OBJECT('id', 'procurement_review', 'type', 'approval', 'role', 'procurement_manager'),
        JSON_OBJECT('id', 'finance_review', 'type', 'approval', 'role', 'finance_approver'),
        JSON_OBJECT('id', 'create_supplier', 'type', 'integration', 'system', 'erp_supplier_master')
      ),
      'sla_hours', 48
    ),
    TRUE,
    '2026-07-18 06:00:00'
  ),
  (
    @tenant_id,
    'purchase-request-approval',
    'Purchase Request Approval',
    'Route purchase requests by value, department, budget code, and supplier risk.',
    'published',
    1,
    JSON_OBJECT(
      'trigger', JSON_OBJECT('type', 'form_submitted', 'form_key', 'purchase-request'),
      'nodes', JSON_ARRAY(
        JSON_OBJECT('id', 'budget_check', 'type', 'rule', 'label', 'Budget Check'),
        JSON_OBJECT('id', 'manager_approval', 'type', 'approval', 'label', 'Manager Approval'),
        JSON_OBJECT('id', 'finance_approval', 'type', 'approval', 'label', 'Finance Approval'),
        JSON_OBJECT('id', 'po_creation', 'type', 'integration', 'label', 'PO Creation')
      ),
      'edges', JSON_ARRAY(
        JSON_OBJECT('from', 'budget_check', 'to', 'manager_approval'),
        JSON_OBJECT('from', 'manager_approval', 'to', 'finance_approval'),
        JSON_OBJECT('from', 'finance_approval', 'to', 'po_creation')
      ),
      'steps', JSON_ARRAY(
        JSON_OBJECT('id', 'budget_check', 'type', 'rule', 'category', 'spend_control'),
        JSON_OBJECT('id', 'manager_approval', 'type', 'approval', 'role', 'operations_lead'),
        JSON_OBJECT('id', 'finance_approval', 'type', 'approval', 'role', 'finance_approver'),
        JSON_OBJECT('id', 'po_creation', 'type', 'integration', 'system', 'sap_business_one')
      ),
      'sla_hours', 24
    ),
    TRUE,
    '2026-07-18 06:00:00'
  ),
  (
    @tenant_id,
    'inventory-reorder-monitor',
    'Inventory Reorder Monitor',
    'Watch store inventory levels and create replenishment requests before stockouts.',
    'published',
    1,
    JSON_OBJECT(
      'trigger', JSON_OBJECT('type', 'schedule', 'cron', '0 */2 * * *'),
      'nodes', JSON_ARRAY(
        JSON_OBJECT('id', 'pull_inventory', 'type', 'integration', 'label', 'Pull Inventory'),
        JSON_OBJECT('id', 'forecast_demand', 'type', 'ai_forecast', 'label', 'Forecast Demand'),
        JSON_OBJECT('id', 'create_reorder', 'type', 'workflow', 'label', 'Create Reorder')
      ),
      'edges', JSON_ARRAY(
        JSON_OBJECT('from', 'pull_inventory', 'to', 'forecast_demand'),
        JSON_OBJECT('from', 'forecast_demand', 'to', 'create_reorder')
      ),
      'steps', JSON_ARRAY(
        JSON_OBJECT('id', 'pull_inventory', 'type', 'integration', 'system', 'store_pos'),
        JSON_OBJECT('id', 'forecast_demand', 'type', 'ai_forecast', 'horizon_days', 14),
        JSON_OBJECT('id', 'create_reorder', 'type', 'workflow', 'workflow_key', 'purchase-request-approval')
      ),
      'sla_hours', 2
    ),
    TRUE,
    '2026-07-18 06:00:00'
  );

SET @vendor_workflow_id = (SELECT id FROM workflows WHERE tenant_id = @tenant_id AND `key` = 'vendor-onboarding' AND version = 1);
SET @purchase_workflow_id = (SELECT id FROM workflows WHERE tenant_id = @tenant_id AND `key` = 'purchase-request-approval' AND version = 1);
SET @inventory_workflow_id = (SELECT id FROM workflows WHERE tenant_id = @tenant_id AND `key` = 'inventory-reorder-monitor' AND version = 1);

INSERT INTO rules (tenant_id, category, name, status, version, priority, expression)
VALUES
  (@tenant_id, 'spend_control', 'Finance approval required above INR 250,000', 'active', 1, 10,
    JSON_OBJECT('field', 'purchase.total_amount', 'operator', 'gt', 'value', 250000,
                'then', JSON_OBJECT('approval_role', 'finance_approver', 'approver_user_id', @finance_id))),
  (@tenant_id, 'vendor_risk', 'High-risk vendors require compliance review', 'active', 1, 20,
    JSON_OBJECT('field', 'vendor.risk_score', 'operator', 'gte', 'value', 70,
                'then', JSON_OBJECT('add_step', 'compliance_review', 'sla_hours', 16))),
  (@tenant_id, 'inventory', 'Reorder when projected stock falls below seven days', 'active', 1, 30,
    JSON_OBJECT('field', 'inventory.days_of_cover', 'operator', 'lt', 'value', 7,
                'then', JSON_OBJECT('create_purchase_request', TRUE, 'urgency', 'high'))),
  (@tenant_id, 'facilities', 'Escalate critical store maintenance within four hours', 'active', 1, 40,
    JSON_OBJECT('all', JSON_ARRAY(JSON_OBJECT('field', 'ticket.priority', 'operator', 'eq', 'value', 'critical')),
                'then', JSON_OBJECT('approval_role', 'operations_lead', 'sla_hours', 4))),
  (@tenant_id, 'data_quality', 'Reject vendor submissions missing bank verification', 'active', 1, 50,
    JSON_OBJECT('field', 'vendor.bank_verification_status', 'operator', 'ne', 'value', 'verified',
                'then', JSON_OBJECT('status', 'needs_information', 'message', 'Bank verification must be completed.')));

INSERT INTO forms (tenant_id, `key`, name, status, version, sections, fields)
VALUES
  (@tenant_id, 'vendor-intake', 'Vendor Intake Form', 'published', 1,
    JSON_ARRAY(JSON_OBJECT('id', 'company', 'title', 'Company Information'), JSON_OBJECT('id', 'tax', 'title', 'Tax and Compliance'), JSON_OBJECT('id', 'banking', 'title', 'Bank Details')),
    JSON_ARRAY(JSON_OBJECT('key', 'legal_name', 'label', 'Legal name', 'type', 'text', 'required', TRUE),
               JSON_OBJECT('key', 'gstin', 'label', 'GSTIN', 'type', 'text', 'required', TRUE),
               JSON_OBJECT('key', 'annual_turnover', 'label', 'Annual turnover', 'type', 'currency', 'required', TRUE),
               JSON_OBJECT('key', 'bank_account_verified', 'label', 'Bank account verified', 'type', 'boolean', 'required', TRUE),
               JSON_OBJECT('key', 'insurance_expiry', 'label', 'Insurance expiry', 'type', 'date', 'required', TRUE))),
  (@tenant_id, 'purchase-request', 'Purchase Request', 'published', 1,
    JSON_ARRAY(JSON_OBJECT('id', 'request', 'title', 'Request Details'), JSON_OBJECT('id', 'supplier', 'title', 'Supplier'), JSON_OBJECT('id', 'budget', 'title', 'Budget')),
    JSON_ARRAY(JSON_OBJECT('key', 'department', 'label', 'Department', 'type', 'select', 'options', JSON_ARRAY('Stores', 'Facilities', 'IT')),
               JSON_OBJECT('key', 'supplier_code', 'label', 'Supplier code', 'type', 'text', 'required', TRUE),
               JSON_OBJECT('key', 'total_amount', 'label', 'Total amount', 'type', 'currency', 'required', TRUE),
               JSON_OBJECT('key', 'budget_code', 'label', 'Budget code', 'type', 'text', 'required', TRUE),
               JSON_OBJECT('key', 'needed_by', 'label', 'Needed by', 'type', 'date', 'required', TRUE))),
  (@tenant_id, 'store-maintenance-request', 'Store Maintenance Request', 'published', 1,
    JSON_ARRAY(JSON_OBJECT('id', 'store', 'title', 'Store'), JSON_OBJECT('id', 'issue', 'title', 'Issue'), JSON_OBJECT('id', 'impact', 'title', 'Business Impact')),
    JSON_ARRAY(JSON_OBJECT('key', 'store_code', 'label', 'Store code', 'type', 'text', 'required', TRUE),
               JSON_OBJECT('key', 'asset_type', 'label', 'Asset type', 'type', 'select', 'options', JSON_ARRAY('HVAC', 'Refrigeration', 'POS', 'Electrical')),
               JSON_OBJECT('key', 'priority', 'label', 'Priority', 'type', 'select', 'options', JSON_ARRAY('low', 'medium', 'high', 'critical')),
               JSON_OBJECT('key', 'estimated_revenue_impact', 'label', 'Estimated revenue impact', 'type', 'currency')));

INSERT INTO workflow_runs (tenant_id, workflow_id, status, input_payload, output_payload, error_message, started_at, finished_at)
VALUES
  (@tenant_id, @vendor_workflow_id, 'completed', JSON_OBJECT('vendor', 'Nila Packaging Pvt Ltd', 'risk_score', 42), JSON_OBJECT('supplier_code', 'SUP-10482', 'erp_status', 'created'), NULL, '2026-07-21 06:30:00', '2026-07-21 08:10:00'),
  (@tenant_id, @purchase_workflow_id, 'completed', JSON_OBJECT('request_id', 'PR-2026-0719', 'total_amount', 184500), JSON_OBJECT('po_number', 'PO-2026-8841', 'approved_by', 'operations_lead'), NULL, '2026-07-22 03:30:00', '2026-07-22 04:45:00'),
  (@tenant_id, @purchase_workflow_id, 'running', JSON_OBJECT('request_id', 'PR-2026-0731', 'total_amount', 612000), JSON_OBJECT('current_step', 'finance_approval'), NULL, '2026-07-23 07:15:00', NULL),
  (@tenant_id, @inventory_workflow_id, 'completed', JSON_OBJECT('store_code', 'BLR-014', 'sku_count', 1860), JSON_OBJECT('reorder_requests_created', 14, 'projected_stockout_prevented', 8), NULL, '2026-07-23 04:30:00', '2026-07-23 04:40:00'),
  (@tenant_id, @inventory_workflow_id, 'failed', JSON_OBJECT('store_code', 'HYD-022', 'sku_count', 1425), NULL, 'POS inventory API returned HTTP 503 after 3 retries.', '2026-07-23 07:50:00', '2026-07-23 07:58:00');

INSERT INTO approval_requests (tenant_id, workflow_id, requester_id, title, status, current_level, approval_matrix, payload, due_at, decided_at)
VALUES
  (@tenant_id, @purchase_workflow_id, @store_id, 'Approve refrigeration spare parts for BLR-014', 'pending', 2,
    JSON_ARRAY(JSON_OBJECT('level', 1, 'role', 'operations_lead', 'user_id', @operations_id), JSON_OBJECT('level', 2, 'role', 'finance_approver', 'user_id', @finance_id)),
    JSON_OBJECT('request_id', 'PR-2026-0731', 'store_code', 'BLR-014', 'supplier', 'CoolGrid Services', 'total_amount', 612000, 'budget_code', 'FAC-REF-2026'),
    '2026-07-24 12:00:00', NULL),
  (@tenant_id, @vendor_workflow_id, @procurement_id, 'Approve onboarding for GreenCart Organics', 'pending', 1,
    JSON_ARRAY(JSON_OBJECT('level', 1, 'role', 'operations_lead', 'user_id', @operations_id), JSON_OBJECT('level', 2, 'role', 'finance_approver', 'user_id', @finance_id)),
    JSON_OBJECT('vendor', 'GreenCart Organics LLP', 'category', 'Fresh produce', 'risk_score', 68, 'gstin', '29AAGCG2145Q1Z7'),
    '2026-07-25 10:00:00', NULL),
  (@tenant_id, @purchase_workflow_id, @operations_id, 'Approve store launch signage for PUNE-006', 'approved', 2,
    JSON_ARRAY(JSON_OBJECT('level', 1, 'role', 'operations_lead', 'user_id', @operations_id), JSON_OBJECT('level', 2, 'role', 'finance_approver', 'user_id', @finance_id)),
    JSON_OBJECT('request_id', 'PR-2026-0708', 'supplier', 'MetroSign Fabricators', 'total_amount', 218750, 'approved_po', 'PO-2026-8794'),
    '2026-07-21 18:00:00', '2026-07-21 13:45:00'),
  (@tenant_id, @vendor_workflow_id, @procurement_id, 'Reject incomplete onboarding for RapidCold Logistics', 'rejected', 1,
    JSON_ARRAY(JSON_OBJECT('level', 1, 'role', 'operations_lead', 'user_id', @operations_id), JSON_OBJECT('level', 2, 'role', 'finance_approver', 'user_id', @finance_id)),
    JSON_OBJECT('vendor', 'RapidCold Logistics', 'category', 'Cold-chain transport', 'risk_score', 81, 'rejection_reason', 'Insurance certificate expired and bank verification missing.'),
    '2026-07-20 12:00:00', '2026-07-20 09:25:00');

INSERT INTO automation_jobs (tenant_id, workflow_id, name, trigger_type, status, schedule, retry_count, max_retries, payload, last_error, next_run_at)
VALUES
  (@tenant_id, @inventory_workflow_id, 'Two-hour inventory reorder scan', 'schedule', 'enabled', '0 */2 * * *', 0, 3, JSON_OBJECT('stores', JSON_ARRAY('BLR-014', 'CHN-009', 'HYD-022'), 'minimum_days_of_cover', 7), NULL, '2026-07-23 10:00:00'),
  (@tenant_id, @vendor_workflow_id, 'Vendor compliance document expiry check', 'schedule', 'enabled', '30 2 * * *', 0, 3, JSON_OBJECT('lookahead_days', 30, 'notify_roles', JSON_ARRAY('procurement_manager')), NULL, '2026-07-24 02:30:00'),
  (@tenant_id, @purchase_workflow_id, 'Pending approval reminder', 'event', 'enabled', NULL, 0, 3, JSON_OBJECT('event', 'approval.pending_for_12_hours', 'channel', 'email'), NULL, NULL),
  (@tenant_id, @inventory_workflow_id, 'Hyderabad POS retry queue', 'retry', 'paused', NULL, 3, 5, JSON_OBJECT('store_code', 'HYD-022', 'source_system', 'store_pos'), 'POS inventory API returned HTTP 503 after 3 retries.', '2026-07-23 10:30:00');

COMMIT;

SELECT 'tenants' AS table_name, COUNT(*) AS row_count FROM tenants WHERE id = @tenant_id
UNION ALL SELECT 'users', COUNT(*) FROM users WHERE tenant_id = @tenant_id
UNION ALL SELECT 'workflows', COUNT(*) FROM workflows WHERE tenant_id = @tenant_id
UNION ALL SELECT 'workflow_runs', COUNT(*) FROM workflow_runs WHERE tenant_id = @tenant_id
UNION ALL SELECT 'rules', COUNT(*) FROM rules WHERE tenant_id = @tenant_id
UNION ALL SELECT 'forms', COUNT(*) FROM forms WHERE tenant_id = @tenant_id
UNION ALL SELECT 'approval_requests', COUNT(*) FROM approval_requests WHERE tenant_id = @tenant_id
UNION ALL SELECT 'automation_jobs', COUNT(*) FROM automation_jobs WHERE tenant_id = @tenant_id;
