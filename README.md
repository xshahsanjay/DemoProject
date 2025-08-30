# Reference Django Demo

This project is a compact but production minded Django application. It demonstrates complex database behavior with clear success and error outputs. It presents an advanced Django Admin experience with real workflows. It evidences independent coding, testing discipline, and clear documentation. It also includes a simple load test to show that performance and reliability are considered.




## Quick start

1. Create and activate a virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

2. Install dependencies.

```bash
pip install -r requirements-dev.txt
```

3. Create an environment file.

```bash
cp .env.example .env
```

4. Ensure these keys are present in the environment file.

```
SECRET_KEY=unsafe
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
TIME_ZONE=UTC
```

5. Run migrations and collect static files.

```bash
export DJANGO_SETTINGS_MODULE=config.settings.local
python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic --noinput
```

6. Create an admin user.

```bash
python manage.py createsuperuser
```

7. Seed a full demo so the admin has meaningful data.

```bash
python manage.py seed_full_demo
```

8. Start the development server.

```bash
python manage.py runserver 0.0.0.0:8000
```

9. Sign in to the admin at http colon slash slash localhost colon eight thousand slash admin.


## Architecture at a glance

The application uses Django with SQLite for a zero friction local run. Settings are split for local and production so the structure mirrors a real deployment. Static assets are served through WhiteNoise. The admin UI uses Jazzmin in a light theme for a clean and familiar interface. All money movement goes through a single finance service that performs atomic updates inside a database transaction and records a structured outcome.

## Admin experience and customization

The admin uses the Jazzmin theme in a light palette. The base header and index page are customized for clarity. Order pages include inline items, computed line totals, computed subtotal and total columns, colored status badges, and autocomplete fields. The Order list includes two actions. Mark as paid posts a debit to the linked wallet and sets status to paid. Issue refund posts a credit and sets status to refunded. The Wallet list includes a confirmation style action titled Adjust balance that accepts an amount and a reference, then posts through the same service. A small script keeps order form inputs consistent.

If your browser ever shows a dark palette, clear cached Jazzmin theme choices and ensure the following is set in the settings file.

```python
JAZZMIN_UI_TWEAKS = {
    "theme": "lumen",
    "dark_mode_theme": None,
}
```

## Domain model and purpose

### Core

Customer
Represents the business owner for wallets and orders. It is separate from Django auth so the demo stays simple.

DecisionRecord
Stores short write ups with context, decision, and outcome. This is visible proof of clear communication and documentation habits.

AuditLog
Records who did what and on which object. This provides a simple trail for important actions.

### Finance

Wallet
Holds a monetary balance for a customer. The balance is updated only through the posting service for safety.

LedgerEntry
Stores every credit or debit and the balance after the operation for straightforward reconciliation.

PaymentAttempt
Captures the outcome of each posting call exactly like a stored procedure would. It stores ok, code, message, and balance after the attempt, along with a link to the ledger entry when present.

Service post\_transaction
A single entry point for money movement. It runs inside a database transaction, locks the wallet row, validates that the new balance is not negative, creates a ledger entry, updates the balance, writes a PaymentAttempt, and logs the action.

SQLite trigger
A migration installs a trigger named wallet non negative that rejects any update that would make a wallet balance negative. This provides a second line of defense at the database level.

### Orders

Product
Represents a catalog item with a list price and a category.

Order
Groups line items for a customer and links to a wallet for settlement. Includes discount and status fields. Provides subtotal and total methods.

OrderItem
Stores the product, quantity, and the price used at the time of order to preserve history.

Admin actions
Mark as paid posts a debit for each selected order and sets status to paid.
Issue refund posts a credit for each selected paid order and sets status to refunded.

### Quality

TestRun
Stores summary results from unit or integration tests so health is visible in the admin.

LoadTestResult
Stores average throughput and ninety fifth percentile latency from a simple load exercise so performance signals are visible.

## Data seeding and demo flow

Seed the full demo.

```bash
python manage.py seed_full_demo
```

This creates a customer and wallet, credits seed funds, creates two products, creates an order with two items, posts a payment through the service, and adds decision and quality records. You can take screenshots directly from the admin.

## Management commands

Run a simple load exercise and store the result in the admin.

```bash
python manage.py run_load_test --ops 200
```

Adjust the number of operations to create a larger or smaller run. After it finishes, open Load Test Results in the admin to see the summary.

## Tests

The repository includes small pytest suites that verify money movement and order totals. Run them from the project root.

```bash
pytest -q
```

The finance test proves that a credit and a debit update the wallet and create the expected number of ledger entries. It also proves that debits that would take the balance below zero are rejected. The orders test proves that subtotal and total calculations are correct and that discount logic is applied with a floor at zero.

## Settings and environment

The base settings file reads environment variables from the project root. For local development you can use the following values.

```
SECRET_KEY=unsafe
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
TIME_ZONE=UTC
```

Static files are collected to the staticfiles directory and served by WhiteNoise in development and in production. The admin theme is provided by Jazzmin and is locked to a light palette by default.

## Database notes

The demo uses SQLite for simplicity. The posting service is written so it can call a PostgreSQL stored procedure in environments where that is required. A sample PostgreSQL function is included under dbscripts to demonstrate output parameters and transaction control.

## Troubleshooting

If the admin ever shows a disallowed host error, add your host to the environment value for allowed hosts and restart the server.
If actions do not appear to change balances, ensure you have funded a wallet first, then retry Mark as paid to post a debit.
If forms show any validation errors on the order page, confirm that the selected wallet belongs to the selected customer.

## What reviewers should see

A branded light themed admin home.
A wallet with both a credit and a debit and a balance that matches those entries.
An order with two items, a clear total, and a status that changes from pending to paid to refunded as actions run.
Decision records that read like concise notes.
Quality results that show measured throughput and latency from a simple load run.

With this structure, reviewers can open the repository, run one seed command, sign in, and see a complete proof of the requested capabilities within minutes.


## Folder structure and descriptions

**Repository root**
Contains the management script, dependency files, container files, and the primary folders.

**Manage dot py**
Runs Django commands and loads the selected settings profile.

**Config**
Holds settings, URLs, WSGI, and ASGI. Local and production settings are split for clarity.

**Apps**
Contains focused domain apps. Each app includes models, admin registration, migrations, and optional forms and management commands.

**Apps core**
Defines Customer, DecisionRecord, and AuditLog. These models anchor ownership, documentation, and traceability.

**Apps finance**
Manages money movement through Wallet, LedgerEntry, and PaymentAttempt with a single posting service. Includes a migration that installs a non negative balance trigger in SQLite.

**Apps orders**
Models products, orders, and line items, and wires the admin with inlines, totals, badges, and actions that post real debits and credits.

**Apps quality**
Stores evidence of testing and simple load exercises through TestRun and LoadTestResult.

**Apps console**
Contains admin branding, a simple dashboard, a small script for form consistency, and a tiny compatibility tag for the theme.

**Templates**
Overrides or extends admin templates. Includes the base site header, the admin index, and the confirmation page for the Adjust balance action.

**Static**
Holds the admin stylesheet and a small script used by the order form. Assets are collected to the staticfiles folder.

**Tests**
Contains small pytest suites that verify critical behavior.

**Dbscripts**
Includes a PostgreSQL example of the posting function with output values. The demo runs on SQLite for speed, while preserving credibility for teams that require server side functions.

**Scripts**
Reserved for helper shell scripts to support a repeatable workflow.


