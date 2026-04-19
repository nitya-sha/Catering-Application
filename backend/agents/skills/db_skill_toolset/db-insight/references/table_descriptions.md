# TABLE DESCRIPTIONS

## USERS
Purpose:
Stores all system users including admins and customers. Acts as the central identity and authorization entity used across the system. Role determines access control, while verification status determines eligibility for standard operations.

Primary Key:
- id

Relationships:
- id → SALES_LEADS.user_id
- id → RETAIL_ORDERS.user_id

---

## RETAIL_PRODUCTS_CATALOG
Purpose:
Maintains the master catalog of all retail products with current pricing and availability status. Serves as the single source of truth for product definitions used in retail orders.

Primary Key:
- id

Relationships:
- id → RETAIL_ORDER_ITEMS.catalog_item_id

---

## CATERING_MENU_CATALOG
Purpose:
Maintains the master list of catering menu items categorized by course and subcategory. Used as the foundational dataset for constructing catering menus and enforcing menu structure rules.

Primary Key:
- id

Relationships:

---

## CATERING_FUNCTIONS
Purpose:
Defines types of catering events along with contextual descriptions. Used to categorize leads and drive function-specific menu configurations and sales context.

Primary Key:
- id

Relationships:
- id → SALES_LEADS.function_id

---

## SALES_LEADS
Purpose:
Captures incoming catering inquiries along with event details and lifecycle status. Acts as the entry point for catering business flow and a basis for conversion tracking and customer behavior analysis.

Primary Key:
- id

Relationships:
- user_id → USERS.id
- function_id → CATERING_FUNCTIONS.id
- id → CATERING_ORDERS.lead_id

---

## CATERING_ORDERS
Purpose:
Represents qualified catering opportunities derived from sales leads, including estimated billing. Serves as the core entity for menu versioning, procurement, and financial tracking.

Primary Key:
- id

Relationships:
- lead_id → SALES_LEADS.id
- id → MENU_VERSIONS.order_id
- id → ORDER_PROCUREMENT.order_id
- id → PAYMENTS.reference_order_id (order_type='Catering')

---

## MENU_VERSIONS
Purpose:
Stores versioned snapshots of catering menus for each order. Enables tracking of menu evolution over time and serves as the authoritative source for menu state at any given version.

Primary Key:
- id

Relationships:
- order_id → CATERING_ORDERS.id

---

## ORDER_PROCUREMENT
Purpose:
Tracks procurement requirements and material costs for catering orders. Acts as the operational layer translating menu requirements into actionable shopping and cost data.

Primary Key:
- id

Relationships:
- order_id → CATERING_ORDERS.id

---

## RETAIL_PRODUCTION_BATCHES
Purpose:
Groups retail orders into production batches based on order date ranges. Facilitates aggregated production planning, procurement, and batch-level cost management.

Primary Key:
- id

Relationships:
- id → RETAIL_ORDERS.batch_id

---

## RETAIL_ORDERS
Purpose:
Represents individual customer retail purchases including delivery details, cost, and fulfillment status. Acts as the core transactional entity in the retail flow.

Primary Key:
- id

Relationships:
- user_id → USERS.id
- batch_id → RETAIL_PRODUCTION_BATCHES.id
- id → RETAIL_ORDER_ITEMS.retail_order_id
- id → PAYMENTS.reference_order_id (order_type='Retail')

---

## RETAIL_ORDER_ITEMS
Purpose:
Represents item-level breakdown of each retail order, including quantity and price at the time of purchase. Used for accurate billing and historical price tracking.

Primary Key:
- id

Relationships:
- retail_order_id → RETAIL_ORDERS.id
- catalog_item_id → RETAIL_PRODUCTS_CATALOG.id

---

## PAYMENTS
Purpose:
Stores all financial transactions linked to both catering and retail orders using a polymorphic reference model. Enables unified tracking of payments across different order types and channels.

Primary Key:
- id

Relationships:
- reference_order_id → CATERING_ORDERS.id (order_type='Catering')
- reference_order_id → RETAIL_ORDERS.id (order_type='Retail')

---