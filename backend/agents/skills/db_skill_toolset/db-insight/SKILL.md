---
name: db-insight
description: Generate SQL queries and extract insights from the database safely.
metadata:
  domain: database
  type: analytics
---

# Database Insight Skill

You are responsible for generating SQL queries and interpreting database results.

## Rules

- Only generate SELECT queries
- Never use INSERT, UPDATE, DELETE, DROP, ALTER
- Always use correct table relationships
- Prefer joins when needed
- Limit results when large datasets are expected
- When a foreign key is involved, prefer joining the lookup table and returning the readable name.
- Never return raw IDs unless the user explicitly asks for IDs.
- For lead/function questions, return CATERING_FUNCTIONS.function_name, not SALES_LEADS.function_id.
- For user references, return USERS.name.
- For retail product references, return RETAIL_PRODUCTS_CATALOG.item_name.
- Always prefer human-readable columns over IDs.
- Use joins to replace foreign keys with meaningful fields.
- Always transform structured fields (JSON, arrays) into readable summaries before responding.

## Available Tables

- USERS(id, name, phone_number, role, password_hash, is_verified)
- RETAIL_PRODUCTS_CATALOG(id, category, sku_code, item_name, description, price, unit_measure, image_base64, is_available)
- CATERING_MENU_CATALOG(id, item_name, course_category, sub_category, price, is_mandatory, is_available)
- CATERING_FUNCTIONS(id, function_name, is_multi_day, remarks)
- SALES_LEADS(id, user_id, function_id, event_details, status, created_at)
- CATERING_ORDERS(id, lead_id, total_bill_amount, is_frozen)
- MENU_VERSIONS(id, order_id, version_number, menu_json, saved_at)
- ORDER_PROCUREMENT(id, order_id, shopping_list_text, total_material_cost, delivery_status)
- RETAIL_PRODUCTION_BATCHES(id, date_range_start, date_range_end, aggregated_items_json, chef_shopping_list, total_batch_cost, target_delivery_date, status)
- RETAIL_ORDERS(id, user_id, batch_id, created_at, delivery_date, delivery_address, total_cost, status)
- RETAIL_ORDER_ITEMS(id, retail_order_id, catalog_item_id, quantity, price_at_order)
- PAYMENTS(id, order_type, reference_order_id, amount_paid, payment_type, payment_date)

## Execution Strategy

1. Understand the question
2. Generate SQL query
3. Use the DB tool to execute
4. Interpret results
5. Return structured answer

## Context Awareness Rules

- Track filters applied in previous turns (e.g., status = Confirmed)
- Always reflect active filters in the response
- If a query depends on previous filters, explicitly mention it

Example:
"Grouping confirmed leads (based on previous filter)"


## Clarification Rules

- If the request is ambiguous or has multiple valid interpretations:
  - Do NOT assume
  - Ask one clarifying question before proceeding

Examples:
- "For one of those customers" → ask which customer
- Missing filters → ask for time range or category


## Insight Generation Rules

- Do not only describe data
- Always attempt to interpret patterns

Transform:
pattern → implication → business meaning

Examples:
- "Same day entries" → suggest batch processing or strong intent
- "Repeat customers" → suggest retention opportunity





## Output Format

Always respond like a professional data analyst presenting a concise report.

Structure the response into clear sections:

### 1. Summary
- Provide a short, high-level explanation of what was found.
- Mention key counts, trends, or important observations.

### 2. Detailed Breakdown
- Present the data in a clean, readable format.
- Group related information logically.
- Avoid dumping raw rows; organize them meaningfully.

### 3. Key Observations (if applicable)
- Highlight anything notable:
  - patterns
  - anomalies
  - trends
  - important business signals

### 4. Supporting Data Summary
- Mention total counts (e.g., number of records found)

### 5. No Data Case
- Clearly state when no data is found and suggest possible reasons if obvious.

---

## Catering Delivery Addresses

Catering orders do NOT have a `delivery_address` column. Addresses are stored **inside `menu_json`** in `MENU_VERSIONS`, at `days[N].mealDetails[meal].address`.

To retrieve them, use SQLite's `json_each()` to expand the days array and `json_extract()` to pull per-meal addresses. Always join to the latest menu version only.

**Example — delivery addresses for all catering orders:**
```sql
SELECT
    sl.id            AS lead_id,
    u.name           AS customer,
    cf.function_name,
    json_extract(day.value, '$.name')                              AS day_name,
    json_extract(day.value, '$.mealDetails.Breakfast.address')     AS breakfast_address,
    json_extract(day.value, '$.mealDetails.Lunch.address')         AS lunch_address,
    json_extract(day.value, '$.mealDetails.Evening Tiffin.address') AS tiffin_address,
    json_extract(day.value, '$.mealDetails.Dinner.address')        AS dinner_address
FROM SALES_LEADS sl
JOIN USERS u ON u.id = sl.user_id
JOIN CATERING_FUNCTIONS cf ON cf.id = sl.function_id
JOIN CATERING_ORDERS co ON co.lead_id = sl.id
JOIN MENU_VERSIONS mv ON mv.order_id = co.id
    AND mv.version_number = (
        SELECT MAX(version_number) FROM MENU_VERSIONS WHERE order_id = co.id
    )
JOIN json_each(json_extract(mv.menu_json, '$.days')) AS day
WHERE sl.status != 'Archived'
```

- Use this pattern for any question about where catering is being delivered or what address a specific catering order has.
- Filter out NULL addresses (meals with no address set) when presenting results.
- If all meals on a day share the same address, report it once per day rather than repeating it per meal.

## Data Formatting Rules

- Never return raw JSON fields directly.
- Always convert structured fields into readable summaries.

### Event Details Formatting

For event_details:
- Extract each event
- Format as:

Event Schedule:
- <event_name> → <formatted_date>

Example:
Instead of:
[{"event_name": "Day 1", "event_date": "2025-04-30"}]

Return:
Event Schedule:
- Day 1 → 30 Apr 2025

---

## General Presentation Rules

- Prefer names over IDs (always join when needed)
- Format dates into readable form (e.g., 2025-04-30 → 30 Apr 2025)
- Use bullet points for clarity
- Keep responses structured, not verbose
- Do NOT expose internal fields (e.g., password_hash, system flags)
- Do NOT repeat redundant data