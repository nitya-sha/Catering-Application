# Database Schema Notes

Relationships:

# Catering Flow
- USERS.id → SALES_LEADS.user_id
- SALES_LEADS.function_id → CATERING_FUNCTIONS.id
- SALES_LEADS.id → CATERING_ORDERS.lead_id
- CATERING_ORDERS.id → MENU_VERSIONS.order_id
- CATERING_ORDERS.id → ORDER_PROCUREMENT.order_id
- CATERING_ORDERS.id → PAYMENTS.reference_order_id (order_type = 'Catering')

# Retail Flow
- USERS.id → RETAIL_ORDERS.user_id
- RETAIL_ORDERS.batch_id → RETAIL_PRODUCTION_BATCHES.id
- RETAIL_ORDERS.id → RETAIL_ORDER_ITEMS.retail_order_id
- RETAIL_PRODUCTS_CATALOG.id → RETAIL_ORDER_ITEMS.catalog_item_id
- RETAIL_ORDERS.id → PAYMENTS.reference_order_id (order_type = 'Retail')