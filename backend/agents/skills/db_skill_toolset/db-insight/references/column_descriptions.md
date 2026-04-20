# COLUMN DESCRIPTIONS

## USERS
- id: Primary key. System-generated unique integer identifier for each user. Immutable and never reused.

- name: User-provided display name. Free-text value representing how the user identifies themselves. Not guaranteed to be a legal name and must not be used for identity verification.

- phone_number: User’s contact number stored as a string of digits without country code or formatting characters. Not to be Treated as sensitive data. Can be used for identification.

- role: Defines authorization level. Allowed values are:
    - Admin: Full system access and control. Can manage data, workflows, and override decisions. Stakeholder in the Business.
    - Visitor: Denoting the Customer.

- password_hash: Securely hashed password. Never store or expose plaintext passwords. This field must never be returned, displayed, or used in responses under any circumstance.

- is_verified: Boolean flag indicating whether the user has completed required verification. 
    - true: User is verified and allowed full standard operations.
    - false: User is unverified have restricted access.

---

## CATERING_MENU_CATALOG
- id: Primary key. System-generated unique integer identifier for each catering menu item. Immutable and never reused.

- item_name: Display name of the menu item. Free-text, typically in English or Tanglish (Tamil written in English). Used for presentation and identification in menus.

- course_category: Defines the course in which the item is served (e.g., "Breakfast", "Lunch", "Dinner", "Snacks"). Used for structuring menus and grouping items logically.

- sub_category: Secondary classification within a course (e.g., "Mandatory", "Sweets", "Main Course", "Side Dish"). Used for finer organization and rule-based selections.

- price: Numeric value representing the per-unit cost of the item.
    - 0: Indicates that pricing has not yet been defined or finalized.
  Must not be assumed as free; requires explicit handling when calculating estimates.

- is_mandatory: Boolean flag indicating whether the item is compulsory for a given function or menu configuration.
    - true: Item is required and typically always included in menus.
    - false: Item is optional.

- is_available: Boolean flag indicating whether the item is currently available for inclusion in menus.
    - true: Item can be selected and used in menu creation.
    - false: Item is inactive and must not be used for new menus.

---


## SALES_LEADS
- id: Primary key. System-generated unique integer identifier for each sales lead. Immutable and never reused.

- user_id: Foreign key referencing USERS.id. Identifies the user who created or initiated the lead. Must always map to a valid user record. MUST join to USERS to retrieve USERS.name instead of returning user_id.

- function_id: Foreign key referencing CATERING_FUNCTIONS.id. Identifies the type of catering function associated with this lead. Must always map to a valid function. MUST join to CATERING_FUNCTIONS to retrieve CATERING_FUNCTIONS.function_name instead of returning function_id.

- event_details: JSON array containing structured event information. Each element represents one event instance with required fields:
    - event_name: Descriptive label for the event segment (e.g., "Day 1", "Reception").
    - event_date: Date of the event in ISO format (YYYY-MM-DD).
  Example:
  `[{"event_name": "Day 1", "event_date": "2026-04-30"}]`
  Must be valid JSON. Used for scheduling, planning, and timeline calculations.

- status: Current lifecycle state of the lead. Free-text but should follow controlled values where possible (e.g., "New", "Estimation Provided", "Estimation Accepted", "Confirmed", "Cancelled"). Used for tracking conversion and pipeline analytics.

- created_at: Timestamp indicating when the lead was created. Should follow a consistent datetime format (ISO 8601 recommended). Used for time-based analysis such as lead generation trends and customer planning behavior.

---

## CATERING_FUNCTIONS
- id: Primary key. System-generated unique integer identifier for each catering function type. Immutable and never reused.

- function_name: Name of the event type (e.g., "Wedding", "Engagement"). Stored as free-text and may include English or Tanglish (Tamil words written in English). Used for display, categorization, and user communication.

- is_multi_day: Boolean flag indicating whether the function typically spans multiple days.
    - true: Mostly Event involves multiple days and may require multi-day planning.
    - false: Event is expected to occur within a single day for sure.

- remarks: Detailed descriptive text about the function. Intended to provide contextual understanding of the event type, including cultural significance, typical flow, and expectations. Can be used by agents to generate contextual responses, recommendations, and personalized sales pitches.

## CATERING_ORDERS
- id: Primary key. System-generated unique integer identifier for each catering order. Immutable and never reused. Created when a user submits or confirms an estimated menu, indicating a qualified business opportunity.

- lead_id: Foreign key referencing SALES_LEADS.id. Associates the order with its originating sales lead. Every catering order must be linked to an existing lead and cannot exist independently. MUST join to SALES_LEADS to retrieve lead details instead of returning lead_id.

- total_bill_amount: Estimated total cost of the catering order at the time of creation or latest revision. Represents the minimum expected charge communicated to the customer. This value is provisional and may differ from the final billed amount. Used for estimation tracking, budgeting, and comparison against actual costs.

- is_frozen: System-level boolean flag used internally for workflow control. This field must be ignored by agents and must not be used for decision-making, filtering, or user-facing logic under any circumstance.

---

## MENU_VERSIONS
- id: Primary key. System-generated unique integer identifier for each menu version. Immutable and never reused. Each record represents a distinct snapshot of a catering order’s menu at a specific point in time.

- order_id: Foreign key referencing CATERING_ORDERS.id. Associates the menu version with a specific catering order. Every menu version must belong to exactly one catering order.

- version_number: Integer representing the sequential version of the menu for a given order. Starts from 1 at initial creation (estimation stage) and increments by 1 with each modification. The highest version_number for an order represents the latest menu.

- menu_json: JSON structure containing the complete menu definition for the order at this version. Includes all items, grouped and organized (typically date-wise and course-wise), along with associated attributes. Must be treated as the single source of truth for menu composition at that version. Requires full parsing and interpretation before use. Can be compared with previous versions to identify changes.

  **Structure of menu_json:**
  ```
  {
    "days": [
      {
        "name": "Day 1",
        "mealDetails": {
          "Breakfast": { "guests": <int>, "address": "<delivery address>", "time": "<time>" },
          "Lunch":     { "guests": <int>, "address": "<delivery address>", "time": "<time>" },
          "Evening Tiffin": { ... },
          "Dinner":    { "guests": <int>, "address": "<delivery address>", "time": "<time>" }
        },
        "selectedItems": { "<meal>": [<catalog_item_id>, ...] }
      }
    ],
    "stalls": [...],
    "services": [...],
    "seer": "..."
  }
  ```

  **Catering delivery addresses are stored inside this field**, under `days[N].mealDetails[meal].address`. There is NO separate delivery_address column on SALES_LEADS or CATERING_ORDERS. To retrieve delivery addresses for catering orders, you MUST extract them from menu_json using SQLite JSON functions (see query guidance in SKILL.md).

- saved_at: Timestamp indicating when this menu version was created. Should follow a consistent datetime format (ISO 8601 recommended). Used for analyzing edit frequency, timing of changes relative to event dates, and version history progression.

---

## ORDER_PROCUREMENT
- id: Primary key. System-generated unique integer identifier for each procurement record. Immutable and never reused. Each record represents procurement details for a specific catering order.

- order_id: Foreign key referencing CATERING_ORDERS.id. Associates the procurement record with a specific catering order. Each catering order can have at most one procurement record. MUST join to CATERING_ORDERS to retrieve order details instead of returning order_id.

- shopping_list_text: Free-text field containing the detailed list of materials/items required for fulfilling the catering order. Represents the procurement plan and may evolve over time based on menu changes, availability, or cost adjustments. Must be interpreted as an operational checklist, not a structured dataset.

- total_material_cost: Numeric value representing the total cost of all items listed in the shopping list. This value is dynamic and may change as the shopping list is updated. Used for cost tracking and comparison against estimated billing.

- delivery_status: Current state of procurement and delivery. Free-text but should follow controlled values where possible (e.g., "Pending", "In Progress", "Procured", "Delivered"). Indicates whether required materials have been acquired and are ready for use, regardless of whether procurement is internal or external.

---

## RETAIL_ORDERS
- id: Primary key. System-generated unique integer identifier for each retail order. Immutable and never reused.

- user_id: Foreign key referencing USERS.id. Identifies the user who placed the retail order. Must always map to a valid user. MUST join to USERS to retrieve USERS.name instead of returning user_id.

- batch_id: Foreign key referencing RETAIL_PRODUCTION_BATCHES.id. Indicates the production batch assigned to fulfill this order.
    - null: Order has not yet been assigned to any production batch.
    - non-null: Order is assigned to a batch and will be fulfilled as part of that batch. MUST join to RETAIL_PRODUCTION_BATCHES to retrieve batch details instead of returning batch_id.

- created_at: Timestamp indicating when the order was placed. Should follow a consistent datetime format (ISO 8601 recommended). Used for operational metrics such as order processing time and delivery timelines.

- delivery_date: Date on which the order is expected to be delivered.
    - If batch_id is null: Represents an estimated delivery date.
    - If batch_id is not null: Represents the finalized and committed delivery date.

- delivery_address: Free-text field containing the full delivery location for the order. Must be treated as sensitive information and used only for fulfillment purposes.

- total_cost: Numeric value representing the final total cost of the order, calculated as the sum of all order items. This is the actual payable amount.

- status: Current lifecycle state of the retail order. Free-text but should follow controlled values where possible (e.g., "Pending", "Confirmed", "In Production", "Out for Delivery", "Delivered", "Cancelled"). Used for tracking order progress and operational status.

---

## RETAIL_ORDER_ITEMS
- id: Primary key. System-generated unique integer identifier for each line item within a retail order. Immutable and never reused.

- retail_order_id: Foreign key referencing RETAIL_ORDERS.id. Associates the line item with a specific retail order. Each retail order can contain multiple line items. MUST join to RETAIL_ORDERS to retrieve order details instead of returning retail_order_id.

- catalog_item_id: Foreign key referencing RETAIL_PRODUCTS_CATALOG.id. Identifies the product being ordered. Must always map to a valid catalog item. MUST join to RETAIL_PRODUCTS_CATALOG to retrieve RETAIL_PRODUCTS_CATALOG.item_name instead of returning catalog_item_id.

- quantity: Numeric value representing the quantity of the item ordered. Expected to be a positive whole number. Defines how many units of the product are included in this line item.

- price_at_order: Numeric value representing the unit price of the item at the time the order was placed. This value is fixed per line item and must not change even if the catalog price changes later. Used for historical pricing analysis and accurate order total calculations.

---

## RETAIL_PRODUCTS_CATALOG
- id: Primary key. System-generated unique integer identifier for each product in the catalog. Immutable and never reused. Used as the central reference across related tables.

- category: Free-text classification of the product. Represents the category under which the product is grouped (e.g., sweets, snacks). Used for organization, filtering, and analysis.

- sku_code: Stock Keeping Unit (SKU). Business-defined unique identifier for the product used internally by operations and inventory teams. Must be treated as a stable reference for product tracking across systems.

- item_name: Display name of the product as shown to customers. Free-text field intended for user-facing contexts.

- description: Free-text detailed description of the product. Provides additional context such as ingredients, features, or characteristics. Used for display and informational purposes.

- price: Numeric value representing the current unit price of the product. This reflects the latest active price and may change over time. Historical order pricing must not rely on this field.

- unit_measure: Describes the unit in which the product is sold (e.g., "250g", "1 box", "1 piece"). Free-text but should be consistent for accurate interpretation and comparison.

- image_base64: Base64-encoded string representing the product image. Intended for rendering the product visually in applications. Should not be interpreted as text content.

- is_available: Boolean flag indicating whether the product is currently available for listing and ordering.
    - true: Product is visible and can be ordered by users.
    - false: Product is hidden from users and not available for new orders.
  Can be used for analysis of demand for inactive products.

---

## PAYMENTS
- id: Primary key. System-generated unique integer identifier for each payment record. Immutable and never reused.

- order_type: Defines which order domain the payment is associated with. Allowed values:
    - Catering: Payment corresponds to a record in CATERING_ORDERS.
    - Retail: Payment corresponds to a record in RETAIL_ORDERS.
  Must be used to determine how to interpret reference_order_id.

- reference_order_id: Integer identifier linking the payment to an order.
    - If order_type = Catering: References CATERING_ORDERS.id.
    - If order_type = Retail: References RETAIL_ORDERS.id.
  This is a polymorphic reference and not enforced as a direct foreign key. Must always resolve to a valid record in the corresponding table based on order_type. MUST join to CATERING_ORDERS when order_type = 'Catering' and MUST join to RETAIL_ORDERS when order_type = 'Retail' instead of returning reference_order_id.

- amount_paid: Numeric value representing the exact amount received by the business. This is a definitive transaction value and must be treated as final (no estimation).

- payment_type: Mode through which the payment was received. Free-text but should follow controlled values:
    - "Gateway Payment": Paid via application-integrated online payment system.
    - "Cash": Paid physically in cash.
    - "UPI": Paid via direct UPI transfer outside the application.
  Used for financial tracking and channel performance analysis.

- payment_date: Timestamp indicating when the payment was successfully received. Should follow a consistent datetime format (ISO 8601 recommended). Used for financial reporting, reconciliation, and time-based analysis.

---

## RETAIL_PRODUCTION_BATCHES
- id: Primary key. System-generated unique integer identifier for each production batch. Immutable and never reused. Represents a grouping of retail orders processed together.

- date_range_start: Start date defining the lower bound (inclusive) for selecting retail orders into this batch based on RETAIL_ORDERS.created_at. Only orders created on or after this date are eligible for inclusion.

- date_range_end: End date defining the upper bound (inclusive) for selecting retail orders into this batch based on RETAIL_ORDERS.created_at. Only orders created on or before this date are eligible for inclusion.

- aggregated_items_json: JSON structure representing the consolidated list of all items required across all retail orders assigned to this batch. Typically includes item identifiers, total quantities, and unit measures. Must be treated as the source of truth for production planning at batch level.

- chef_shopping_list: Free-text field containing the list of raw materials or ingredients required to fulfill the aggregated items in this batch. Derived from aggregated_items_json and used for procurement and kitchen preparation.

- total_batch_cost: Numeric value representing the total cost incurred for producing the batch, including materials and related expenses. Used for cost analysis and margin calculations.

- target_delivery_date: Date on which all orders in the batch are expected to be delivered. Serves as the operational deadline for production and fulfillment.

- status: Current lifecycle state of the production batch. Free-text but should follow controlled values where possible (e.g., "Planned", "In Preparation", "Ready for Dispatch", "Completed", "Cancelled"). Used for tracking production and fulfillment progress.