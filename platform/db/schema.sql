-- Canonical SME Automation schema, PostgreSQL.
-- Tenancy, audit and workflow state are foundation, not later features.

create table if not exists companies (
  id bigint generated always as identity primary key,
  name text not null,
  country text not null default 'CA',
  currency text not null default 'CAD',
  created_at timestamptz not null default now()
);

create table if not exists users (
  id bigint generated always as identity primary key,
  company_id bigint not null references companies(id),
  email text not null,
  display_name text not null,
  role text not null default 'member',
  created_at timestamptz not null default now(),
  unique (company_id, email)
);

-- Flexible objects, Attio-style: candidate, employee, customer company, deal,
-- campaign, invoice, inventory item, work order, document.
create table if not exists records (
  id bigint generated always as identity primary key,
  company_id bigint not null references companies(id),
  object_type text not null,
  name text not null,
  status text not null default 'Open',
  detail text not null default '',
  amount numeric(14,2) not null default 0,
  attributes jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists records_company_object_idx on records(company_id, object_type);
create index if not exists records_attributes_idx on records using gin(attributes);

create table if not exists relationships (
  id bigint generated always as identity primary key,
  company_id bigint not null references companies(id),
  from_record_id bigint not null references records(id),
  to_record_id bigint not null references records(id),
  relationship text not null,
  created_at timestamptz not null default now(),
  unique (from_record_id, to_record_id, relationship)
);

create table if not exists audit_events (
  id bigint generated always as identity primary key,
  company_id bigint not null references companies(id),
  actor text not null default 'system',
  action text not null,
  record_id bigint references records(id),
  before jsonb,
  after jsonb,
  created_at timestamptz not null default now()
);
create index if not exists audit_company_time_idx on audit_events(company_id, created_at desc);

create table if not exists workflow_runs (
  id bigint generated always as identity primary key,
  company_id bigint not null references companies(id),
  workflow text not null,
  trigger_record_id bigint references records(id),
  status text not null default 'running',
  idempotency_key text not null unique,
  error text,
  created_at timestamptz not null default now(),
  finished_at timestamptz
);
