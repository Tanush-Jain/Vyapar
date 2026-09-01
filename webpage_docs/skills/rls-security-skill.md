# Skill: Row-Level Security (RLS) on all data-writing endpoints

Load this for any task touching the waitlist form, contact form, or any
future table this site writes to. This directly satisfies checklist
item #12 and is not optional.

## Principle
Default deny on every table. No table is ever created without RLS
enabled in the same migration that creates it — never "add RLS later."

## Waitlist table
```sql
create table waitlist (
  id uuid primary key default gen_random_uuid(),
  email text not null unique,
  created_at timestamptz not null default now()
);

alter table waitlist enable row level security;

-- Public can INSERT only — never SELECT, UPDATE, or DELETE
create policy "public_insert_waitlist"
  on waitlist for insert
  to anon
  with check (true);

-- No SELECT policy for anon/authenticated at all — reads happen only
-- via the service role key from a trusted server context (e.g. an
-- admin dashboard route, never client-side)
```

## Contact table
```sql
create table contact_submissions (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  email text not null,
  message text not null,
  created_at timestamptz not null default now()
);

alter table contact_submissions enable row level security;

create policy "public_insert_contact"
  on contact_submissions for insert
  to anon
  with check (
    length(name) > 0 and length(name) < 200
    and length(message) > 0 and length(message) < 5000
  );
```

Note the `with check` on contact adds basic input bounds at the
database layer — defense in depth, not a replacement for
application-layer validation.

## Verification task (run this, don't just assume it worked)
```
Write a test that connects using the anon/public key and asserts:
1. INSERT into waitlist with a valid email succeeds.
2. SELECT from waitlist with the anon key returns zero rows or an
   explicit permission error — never the actual data.
3. UPDATE/DELETE with the anon key fails.
Do the same three checks for contact_submissions.
```

## What NOT to do
- Never disable RLS "temporarily for testing" and leave it disabled
- Never expose the service role key to the client/browser bundle
- Never add a broad `using (true)` SELECT policy "to make the admin
  view easier" — admin reads go through a server-side route using the
  service role key, not a public policy
