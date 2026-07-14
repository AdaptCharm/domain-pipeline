# Provenance
- Source Prompt: blueprint-prompt.md
- Functional Requirements: order-entry-functional-requirements.md
- Schema Metadata: order-entry-schema-metadata.md
- UX Patterns: Built-in

# Application Definition
- Name: Order Entry
- Description: Order Entry application for OREN_CUSTOMERS, OREN_STORES, OREN_PRODUCTS, OREN_ORDERS, OREN_ORDER_ITEMS maintenance, hierarchy browsing, reporting, and KPI analytics.
- Comments: Uses OREN_CUSTOMERS, OREN_STORES, OREN_PRODUCTS, OREN_ORDERS, OREN_ORDER_ITEMS only for maintenance, hierarchy browsing, reporting, and KPI analytics.
- Primary Application Language: en
- Home Page: Page 1
- List of Values:
  - LOV
    - Name: LOV_ORDER_CHANNEL
    - Type: Static
    - Entries:
      - Entry:
        - Display: Online
        - Return: ONLINE
      - Entry:
        - Display: In Person
        - Return: IN_PERSON
  - LOV
    - Name: LOV_ORDER_STATUS
    - Type: Static
    - Entries:
      - Entry:
        - Display: Open
        - Return: OPEN
      - Entry:
        - Display: Paid
        - Return: PAID
      - Entry:
        - Display: Complete
        - Return: COMPLETE
      - Entry:
        - Display: Cancelled
        - Return: CANCELLED
  - LOV
    - Name: LOV_PRODUCT
    - Type: Table
    - Table Name: OREN_PRODUCTS
    - Display: PRODUCT_NAME
    - Return: PRODUCT_ID
  - LOV
    - Name: LOV_CUSTOMER
    - Type: Table
    - Table Name: OREN_CUSTOMERS
    - Display: FULL_NAME
    - Return: CUSTOMER_ID
  - LOV
    - Name: LOV_STORE
    - Type: Table
    - Table Name: OREN_STORES
    - Display: STORE_NAME
    - Return: STORE_ID
- Page Groups
  - Page Group
    - Name: Dashboards
    - Description: Analytics and summaries
  - Page Group
    - Name: Orders
    - Description: Order management
  - Page Group
    - Name: Stores
    - Description: Store management
  - Page Group
    - Name: Hubs
    - Description: Navigation hubs
- Menu
  - Menu Name: Navigation Menu
  - Entries:
    - Entry
      - Label: Home Dashboard
      - Icon: fa-dashboard
      - Action: Navigate
      - Target: Page 1
    - Entry
      - Label: Customer Order Details
      - Icon: fa-table
      - Action: Navigate
      - Target: Page 2
    - Entry
      - Label: Orders Workbench
      - Icon: fa-wrench
      - Action: Navigate
      - Target: Page 3
    - Entry
      - Label: Orders Calendar
      - Icon: fa-calendar
      - Action: Navigate
      - Target: Page 4
    - Entry
      - Label: Store Command Map
      - Icon: fa-map-marker
      - Action: Navigate
      - Target: Page 5
    - Entry
      - Label: Management Hub
      - Icon: fa-sitemap
      - Action: Navigate
      - Target: Page 6
- Breadcrumb
  - Name: Breadcrumb
  - Entries:
    - Entry
      - Name: Home Dashboard
      - Page: Page 1
    - Entry
      - Name: Customer Order Details
      - Page: Page 2
    - Entry
      - Name: Orders Workbench
      - Page: Page 3
    - Entry
      - Name: Orders Calendar
      - Page: Page 4
    - Entry
      - Name: Store Command Map
      - Page: Page 5
    - Entry
      - Name: Management Hub
      - Page: Page 6
    - Entry
      - Name: Products Management
      - Page: Page 7
      - Parent Entry: Management Hub
    - Entry
      - Name: Customers Directory
      - Page: Page 8
      - Parent Entry: Management Hub
    - Entry
      - Name: Customer Order Details (Faceted)
      - Page: Page 9
      - Parent Entry: Management Hub
    - Entry
      - Name: Stores Map
      - Page: Page 10
      - Parent Entry: Management Hub
    - Entry
      - Name: Product Gallery
      - Page: Page 11
      - Parent Entry: Management Hub
    - Entry
      - Name: Customer 360
      - Page: Page 12
      - Parent Entry: Customers Directory
- Lists
  - List
    - Name: Management Links
    - Entries:
      - Entry
        - Label: Products Management
        - Icon: fa-box
        - Action: Navigate
        - Target: Page 7
        - Description: Manage products
      - Entry
        - Label: Product Gallery
        - Icon: fa-image
        - Action: Navigate
        - Target: Page 11
        - Description: View products gallery
      - Entry
        - Label: Customer Order Details (Faceted)
        - Icon: fa-filter
        - Action: Navigate
        - Target: Page 9
        - Description: Explore customer order details
      - Entry
        - Label: Customers Directory
        - Icon: fa-users
        - Action: Navigate
        - Target: Page 8
        - Description: View customers directory
      - Entry
        - Label: Stores Map
        - Icon: fa-map
        - Action: Navigate
        - Target: Page 10
        - Description: View stores on a map

## Pages
### Page 1: Home Dashboard
- Description: Analytics workspace for orders
- Comments: Home dashboard page
- Pattern: analytics-workspace
- Page Mode: standard
- Menu: true
- Page Group: Dashboards
#### Regions
##### Region: Revenue Last 30 Days KPI
- Comments: Revenue KPI
- Position: body
- Colstart: 1
- Colspan: 4
- Component:
  - Component Type: Metric Card
  - Metric Subtitle: Revenue Last 30 Days
  - Metric Icon: fa-usd
  - Metric Icon Style: subtle
- Data Source:
  - Type: SQL
  - SQL:
```sql
select sum(oi.quantity * oi.unit_price) as metric
from oren_orders o
join oren_order_items oi on oi.order_id = o.order_id
where o.order_datetime >= systimestamp - interval '30' day
```
  - Summary: Revenue calculation
- Columns:
  - Column Name: METRIC
    - Label: Revenue
    - Datatype: number
    - Render As: metric
    - Visible: true
    - Format Mask: 999G999G999G999G990D00

##### Region: Avg Order Value Last 30 Days KPI
- Comments: AOV KPI
- Position: body
- Colstart: 5
- Colspan: 4
- Component:
  - Component Type: Metric Card
  - Metric Subtitle: Avg Order Value Last 30 Days
  - Metric Icon: fa-calculator
  - Metric Icon Style: subtle
- Data Source:
  - Type: SQL
  - SQL:
```sql
select sum(oi.quantity * oi.unit_price) / nullif(count(distinct o.order_id), 0) as metric
from oren_orders o
join oren_order_items oi on oi.order_id = o.order_id
where o.order_datetime >= systimestamp - interval '30' day
```
  - Summary: AOV calculation
- Columns:
  - Column Name: METRIC
    - Label: AOV
    - Datatype: number
    - Render As: metric
    - Visible: true
    - Format Mask: 999G999G999G999G990D00

##### Region: Open Orders KPI
- Comments: Open orders KPI
- Position: body
- Colstart: 9
- Colspan: 4
- Component:
  - Component Type: Metric Card
  - Metric Subtitle: Open Orders
  - Metric Icon: fa-folder-open-o
  - Metric Icon Style: subtle
- Data Source:
  - Type: SQL
  - SQL:
```sql
select count(*) as metric
from oren_orders
where order_status = 'OPEN'
```
  - Summary: Open orders
- Columns:
  - Column Name: METRIC
    - Label: Open Orders
    - Datatype: number
    - Render As: metric
    - Visible: true
    - Format Mask: 999G999G999G999G990

##### Region: Online Orders Last 30 Days KPI
- Comments: Online Orders KPI
- Position: body
- Colstart: 1
- Colspan: 6
- Component:
  - Component Type: Metric Card
  - Metric Subtitle: Online Orders Last 30 Days
  - Metric Icon: fa-globe
  - Metric Icon Style: subtle
- Data Source:
  - Type: SQL
  - SQL:
```sql
select count(*) as metric
from oren_orders
where order_channel = 'ONLINE'
and order_datetime >= systimestamp - interval '30' day
```
  - Summary: Online orders
- Columns:
  - Column Name: METRIC
    - Label: Online Orders
    - Datatype: number
    - Render As: metric
    - Visible: true
    - Format Mask: 999G999G999G999G990

##### Region: Active Customers Last 30 Days KPI
- Comments: Active Customers KPI
- Position: body
- Colstart: 7
- Colspan: 6
- Component:
  - Component Type: Metric Card
  - Metric Subtitle: Active Customers Last 30 Days
  - Metric Icon: fa-users
  - Metric Icon Style: subtle
- Data Source:
  - Type: SQL
  - SQL:
```sql
select count(distinct customer_id) as metric
from oren_orders
where customer_id is not null
and order_datetime >= systimestamp - interval '30' day
```
  - Summary: Active customers
- Columns:
  - Column Name: METRIC
    - Label: Active Customers
    - Datatype: number
    - Render As: metric
    - Visible: true
    - Format Mask: 999G999G999G999G990

##### Region: Orders by Status Chart
- Comments: Status donut chart
- Position: body
- Colstart: 1
- Colspan: 6
- Component:
  - Component Type: Chart
  - Qualifier: Donut
- Data Source:
  - Type: SQL
  - SQL:
```sql
select order_status as label, count(*) as value
from oren_orders
where order_status in ('OPEN', 'PAID', 'COMPLETE', 'CANCELLED')
group by order_status
order by value desc
```
  - Summary: Orders status
- Columns:
  - Column Name: LABEL
    - Label: Status
    - Datatype: varchar2
    - Render As: label
    - Visible: true
  - Column Name: VALUE
    - Label: Value
    - Datatype: number
    - Render As: value
    - Visible: true

##### Region: Sales Share by Store Chart
- Comments: Store share chart
- Position: body
- Colstart: 7
- Colspan: 6
- Component:
  - Component Type: Chart
  - Qualifier: Pie
- Data Source:
  - Type: SQL
  - SQL:
```sql
select s.store_name as label, sum(oi.quantity * oi.unit_price) as value
from oren_orders o
join oren_order_items oi on o.order_id = o.order_id
join oren_stores s on s.store_id = o.store_id
group by s.store_name
order by value desc
```
  - Summary: Sales share
- Columns:
  - Column Name: LABEL
    - Label: Store
    - Datatype: varchar2
    - Render As: label
    - Visible: true
  - Column Name: VALUE
    - Label: Value
    - Datatype: number
    - Render As: value
    - Visible: true

##### Region: Orders by Month Chart
- Comments: Orders area chart
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Chart
  - Qualifier: Area
- Data Source:
  - Type: SQL
  - SQL:
```sql
select to_char(order_datetime, 'YYYY-MM') as label, count(*) as value
from oren_orders
where order_datetime >= systimestamp - interval '12' month
group by to_char(order_datetime, 'YYYY-MM')
order by label
```
  - Summary: Monthly orders
- Columns:
  - Column Name: LABEL
    - Label: Month
    - Datatype: varchar2
    - Render As: label
    - Visible: true
  - Column Name: VALUE
    - Label: Value
    - Datatype: number
    - Render As: value
    - Visible: true

##### Region: Top 10 Products by Revenue Chart
- Comments: Products bar chart
- Position: body
- Colstart: 1
- Colspan: 6
- Component:
  - Component Type: Chart
  - Qualifier: Bar
- Data Source:
  - Type: SQL
  - SQL:
```sql
select p.product_name as label, sum(oi.quantity * oi.unit_price) as value
from oren_order_items oi
join oren_products p on p.product_id = oi.product_id
group by p.product_name
order by value desc
fetch first 10 rows only
```
  - Summary: Products revenue
- Columns:
  - Column Name: LABEL
    - Label: Product
    - Datatype: varchar2
    - Render As: label
    - Visible: true
  - Column Name: VALUE
    - Label: Value
    - Datatype: number
    - Render As: value
    - Visible: true

##### Region: Sales Trend Last 90 Days Chart
- Comments: Sales trend chart
- Position: body
- Colstart: 7
- Colspan: 6
- Component:
  - Component Type: Chart
  - Qualifier: Line
- Data Source:
  - Type: SQL
  - SQL:
```sql
select trunc(o.order_datetime) as label, sum(oi.quantity * oi.unit_price) as value
from oren_orders o
join oren_order_items oi on o.order_id = o.order_id
where o.order_datetime >= systimestamp - interval '90' day
group by trunc(o.order_datetime)
order by label
```
  - Summary: Sales trend
- Columns:
  - Column Name: LABEL
    - Label: Date
    - Datatype: date
    - Render As: label
    - Visible: true
  - Column Name: VALUE
    - Label: Value
    - Datatype: number
    - Render As: value
    - Visible: true

##### Region: Contextual Summary Contextual Info
- Comments: Summary explaining top 5 products
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Classic Report
  - Qualifier: Contextual Info
- Data Source:
  - Type: SQL
  - Primary Keys: SUMMARY_TEXT
  - SQL:
```sql
select 'This region shows the top 5 products by revenue over the previous 12 months.' as summary_text
from dual
```
  - Summary: Context summary
- Columns:
  - Column Name: SUMMARY_TEXT
    - Label: Summary
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true

##### Region: Top 5 Revenue Products Cards
- Comments: Top 5 products
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Cards
- Data Source:
  - Type: SQL
  - Primary Keys: PRODUCT_ID
  - SQL:
```sql
select p.product_id,
       p.product_name,
       p.unit_price,
       p.product_image,
       p.image_mime_type,
       p.image_filename,
       p.image_last_updated,
       p.image_charset,
       z.total_revenue,
       z.total_volume
from oren_products p
join (
    select oi.product_id,
           sum(oi.quantity * oi.unit_price) as total_revenue,
           sum(oi.quantity) as total_volume
    from oren_order_items oi
    join oren_orders o on o.order_id = oi.order_id
    where o.order_datetime >= systimestamp - interval '12' month
    group by oi.product_id
    order by sum(oi.quantity * oi.unit_price) desc
    fetch first 5 rows only
) z on z.product_id = p.product_id
```
  - Summary: Top products
- Columns:
  - Column Name: PRODUCT_ID
    - Label: Product Id
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: PRODUCT_NAME
    - Label: Product
    - Datatype: varchar2
    - Render As: title
    - Visible: true
  - Column Name: UNIT_PRICE
    - Label: Price
    - Datatype: number
    - Render As: secondaryBody
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
  - Column Name: PRODUCT_IMAGE
    - Label: Image
    - Datatype: blob
    - Render As: displayImage
    - Visible: true
    - Storage:
      - Mime Type Column: IMAGE_MIME_TYPE
      - Filename Column: IMAGE_FILENAME
      - Blob Last Updated Column: IMAGE_LAST_UPDATED
      - Char Set Column: IMAGE_CHARSET
  - Column Name: IMAGE_MIME_TYPE
    - Label: Mime
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: IMAGE_FILENAME
    - Label: Filename
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: IMAGE_LAST_UPDATED
    - Label: Last Updated
    - Datatype: timestamp
    - Render As: hidden
    - Visible: false
  - Column Name: IMAGE_CHARSET
    - Label: Charset
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: TOTAL_REVENUE
    - Label: Revenue
    - Datatype: number
    - Render As: body
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
  - Column Name: TOTAL_VOLUME
    - Label: Volume
    - Datatype: number
    - Render As: secondaryBody
    - Visible: true

### Page 2: Customer Order Details
- Description: AI enabled ad-hoc order details exploration
- Comments: Shows order lines combined with products, stores, customers.
- Pattern: metric-grid
- Page Mode: standard
- Menu: true
- Page Group: Orders
#### Regions
##### Region: Customer Order Details Report
- Comments: Joined interactive report
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Interactive Report
- Report Context: Shows order lines combined with products, stores, and customers for analysis.
- Data Source:
  - Type: SQL
  - Primary Keys: ORDER_ITEM_ID
  - SQL:
```sql
select o.order_id,
       oi.order_item_id,
       o.order_datetime,
       o.order_channel,
       o.order_status,
       oi.product_id,
       p.product_name,
       o.store_id,
       s.store_name,
       o.customer_id,
       c.full_name as customer_name,
       oi.quantity,
       oi.unit_price,
       (oi.quantity * oi.unit_price) as line_total
from oren_orders o
join oren_order_items oi on o.order_id = o.order_id
join oren_products p on p.product_id = oi.product_id
join oren_stores s on s.store_id = o.store_id
left join oren_customers c on c.customer_id = o.customer_id
```
  - Summary: Customer order details
- Columns:
  - Column Name: ORDER_ID
    - Label: Order ID
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_ITEM_ID
    - Label: Order Line ID
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_DATETIME
    - Label: Orders Date
    - Datatype: timestamp
    - Render As: plainText
    - Visible: true
    - Format Mask: YYYY-MM-DD
  - Column Name: ORDER_CHANNEL
    - Label: Order Channel
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_STATUS
    - Label: Order Status
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: PRODUCT_ID
    - Label: Product ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: PRODUCT_NAME
    - Label: Product
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: STORE_ID
    - Label: Store ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: STORE_NAME
    - Label: Store
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: CUSTOMER_ID
    - Label: Customer ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: CUSTOMER_NAME
    - Label: Customer
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: QUANTITY
    - Label: Quantity
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: UNIT_PRICE
    - Label: Unit Price
    - Datatype: number
    - Render As: plainText
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
  - Column Name: LINE_TOTAL
    - Label: Line Total
    - Datatype: number
    - Render As: plainText
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
- Links:
  - Link:
    - Link To: Page 13
    - Link Passing: ORDER_ID
    - Link Target Items: P13_ORDER_ID
    - Label: Edit Order
    - Link Icon: fa-edit

### Page 3: Orders Workbench
- Description: Parent-child order items
- Comments: Orders and lines
- Pattern: parent-child
- Page Mode: standard
- Menu: true
- Page Group: Orders
#### Regions
##### Region: Orders Context
- Comments: Parent order selector
- Position: body
- Colstart: 1
- Colspan: 4
- Component:
  - Component Type: Content Row
  - Parent Child Role: Parent
- Data Source:
  - Type: SQL
  - Primary Keys: ORDER_ID
  - SQL:
```sql
select o.order_id,
       o.order_datetime,
       o.order_channel,
       o.order_status,
       s.store_name,
       c.full_name as customer_name,
       z.order_total,
       'Order #' || o.order_id as order_label,
       to_char(o.order_datetime, 'YYYY-MM-DD') as order_date_display,
       o.order_status || ' - ' || o.order_channel as status_channel_label,
       to_char(z.order_total, 'FM999G999G990D00') as order_total_display
from oren_orders o
join oren_stores s on s.store_id = o.store_id
left join oren_customers c on c.customer_id = o.customer_id
left join (
    select order_id, sum(quantity * unit_price) as order_total
    from oren_order_items
    group by order_id
) z on z.order_id = o.order_id
order by o.order_datetime desc, o.order_id desc
```
  - Summary: Orders Context
- Hidden Page Items: P3_ORDER_ID
- Columns:
  - Column Name: ORDER_ID
    - Label: Order ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: ORDER_DATETIME
    - Label: Orders Date
    - Datatype: timestamp
    - Render As: hidden
    - Visible: false
  - Column Name: ORDER_CHANNEL
    - Label: Channel
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: ORDER_STATUS
    - Label: Status
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: STORE_NAME
    - Label: Store
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: CUSTOMER_NAME
    - Label: Customer
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: ORDER_TOTAL
    - Label: Total
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: ORDER_LABEL
    - Label: Order
    - Datatype: varchar2
    - Render As: title2
    - Visible: true
  - Column Name: ORDER_DATE_DISPLAY
    - Label: Date
    - Datatype: varchar2
    - Render As: description
    - Visible: true
  - Column Name: STATUS_CHANNEL_LABEL
    - Label: Status Channel
    - Datatype: varchar2
    - Render As: overline
    - Visible: true
  - Column Name: ORDER_TOTAL_DISPLAY
    - Label: Total Display
    - Datatype: varchar2
    - Render As: miscellaneous
    - Visible: true
- Links:
  - Link:
    - Link To: Page 3
    - Link Type: fullRowLink
    - Link Passing: ORDER_ID
    - Link Target Items: P3_ORDER_ID
  - Link:
    - Link To: Page 13
    - Link Type: primaryActions
    - Link Passing: ORDER_ID
    - Link Target Items: P13_ORDER_ID
    - Label: Edit Order
  - Link:
    - Link To: Page 14
    - Link Type: primaryActions
    - Link Passing: ORDER_ID
    - Link Target Items: P14_ORDER_ID
    - Label: Add Order Item
- Actions:
  - Action
    - Label: Create Order
    - Link To: Page 13
    - slot: CREATE
    - Action Type: navigate

##### Region: Order Items in Orders
- Comments: Child items
- Position: body
- Colstart: 5
- Colspan: 8
- Component:
  - Component Type: Classic Report
  - Qualifier: Standard
  - Parent Child Role: Child
- Data Source:
  - Type: SQL
  - Primary Keys: ORDER_ITEM_ID
  - SQL:
```sql
select oi.order_item_id,
       p.product_name,
       oi.unit_price,
       oi.quantity,
       (oi.quantity * oi.unit_price) as line_total
from oren_order_items oi
join oren_products p on p.product_id = oi.product_id
where oi.order_id = to_number(:P3_ORDER_ID)
```
  - Summary: Items
- Columns:
  - Column Name: ORDER_ITEM_ID
    - Label: Order Line ID
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: PRODUCT_NAME
    - Label: Product
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: UNIT_PRICE
    - Label: Unit Price
    - Datatype: number
    - Render As: plainText
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
  - Column Name: QUANTITY
    - Label: Quantity
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: LINE_TOTAL
    - Label: Total
    - Datatype: number
    - Render As: plainText
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
- Links:
  - Link:
    - Link To: Page 14
    - Link Passing: ORDER_ITEM_ID
    - Link Target Items: P14_ORDER_ITEM_ID
    - Label: Edit Item
    - Link Icon: fa-edit

### Page 4: Orders Calendar
- Description: Orders Calendar
- Comments: Calendar page
- Pattern: metric-grid
- Page Mode: standard
- Menu: true
- Page Group: Orders
#### Regions
##### Region: Orders Calendar
- Comments: Calendar region
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Calendar
- Data Source:
  - Type: SQL
  - Primary Keys: ORDER_ID
  - SQL:
```sql
select o.order_id,
       o.order_datetime,
       o.order_status,
       o.store_id,
       s.store_name,
       o.customer_id,
       c.full_name as customer_name,
       z.product_names,
       z.order_value,
       'Order ' || o.order_id || ' - ' || s.store_name || ' - ' || o.order_status as display_value
from oren_orders o
join oren_stores s on s.store_id = o.store_id
left join oren_customers c on c.customer_id = o.customer_id
left join (
    select oi.order_id,
           listagg(p.product_name, ', ') within group (order by p.product_name) as product_names,
           sum(oi.quantity * oi.unit_price) as order_value
    from oren_order_items oi
    join oren_products p on p.product_id = oi.product_id
    group by oi.order_id
) z on z.order_id = o.order_id
```
  - Summary: Orders Calendar
- Columns:
  - Column Name: ORDER_ID
    - Label: Order
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: ORDER_DATETIME
    - Label: Date
    - Datatype: timestamp
    - Render As: startDateCol
    - Visible: true
  - Column Name: ORDER_STATUS
    - Label: Status
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: STORE_ID
    - Label: Store
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: STORE_NAME
    - Label: Store Name
    - Datatype: varchar2
    - Render As: supplementalInfo
    - Visible: true
  - Column Name: CUSTOMER_ID
    - Label: Customer
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: CUSTOMER_NAME
    - Label: Customer Name
    - Datatype: varchar2
    - Render As: supplementalInfo
    - Visible: true
  - Column Name: PRODUCT_NAMES
    - Label: Products
    - Datatype: varchar2
    - Render As: supplementalInfo
    - Visible: true
  - Column Name: ORDER_VALUE
    - Label: Value
    - Datatype: number
    - Render As: supplementalInfo
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
  - Column Name: DISPLAY_VALUE
    - Label: Display
    - Datatype: varchar2
    - Render As: displayCol
    - Visible: true
- Links:
  - Link:
    - Link To: Page 13
    - Link Type: Edit
    - Link Passing: ORDER_ID
    - Link Target Items: P13_ORDER_ID
  - Link:
    - Link To: Page 13
    - Link Type: Create

### Page 5: Store Command Map
- Description: Store Command Map
- Comments: Map of stores with parent status
- Pattern: parent-child
- Page Mode: standard
- Menu: true
- Page Group: Stores
#### Regions
##### Region: Market Statuses Context
- Comments: Status selector
- Position: body
- Colstart: 1
- Colspan: 4
- Component:
  - Component Type: Content Row
  - Parent Child Role: Parent
- Data Source:
  - Type: SQL
  - Primary Keys: ORDER_STATUS
  - SQL:
```sql
select o.order_status,
       count(distinct o.order_id) as order_count,
       sum(oi.quantity * oi.unit_price) as total_sales,
       count(distinct o.store_id) as store_count
from oren_orders o
join oren_order_items oi on oi.order_id = o.order_id
group by o.order_status
```
  - Summary: Status summary
- Hidden Page Items: P5_ORDER_STATUS
- Columns:
  - Column Name: ORDER_STATUS
    - Label: Status
    - Datatype: varchar2
    - Render As: title2
    - Visible: true
  - Column Name: STORE_COUNT
    - Label: Stores
    - Datatype: number
    - Render As: overline
    - Visible: true
  - Column Name: ORDER_COUNT
    - Label: Orders
    - Datatype: number
    - Render As: description
    - Visible: true
  - Column Name: TOTAL_SALES
    - Label: Sales
    - Datatype: number
    - Render As: miscellaneous
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
- Links:
  - Link:
    - Link To: Page 5
    - Link Type: fullRowLink
    - Link Passing: ORDER_STATUS
    - Link Target Items: P5_ORDER_STATUS

##### Region: Stores by Selected Status Map
- Comments: Map
- Position: body
- Colstart: 5
- Colspan: 8
- Component:
  - Component Type: Map
  - Qualifier: longitudeLatitude
  - Parent Child Role: Child
- Data Source:
  - Type: SQL
  - Primary Keys: STORE_ID
  - SQL:
```sql
with status_summary as (
    select o.store_id, o.order_status, count(distinct o.order_id) as order_count, sum(oi.quantity * oi.unit_price) as total_sales
    from oren_orders o
    join oren_order_items oi on oi.order_id = o.order_id
    where (:P5_ORDER_STATUS is null or o.order_status = :P5_ORDER_STATUS)
    group by o.store_id, o.order_status
)
select s.store_id,
       s.store_name,
       s.latitude,
       s.longitude,
       coalesce(s.physical_address, s.web_address) as store_address,
       ss.order_status,
       ss.order_count,
       ss.total_sales,
       s.store_name || ' - ' || coalesce(s.physical_address, s.web_address) || ' - ' || ss.order_status || ' - Orders: ' || ss.order_count || ' - Sales: ' || ss.total_sales as map_tooltip
from oren_stores s
join status_summary ss on ss.store_id = s.store_id
where s.latitude is not null and s.longitude is not null
```
  - Summary: Stores
- Columns:
  - Column Name: STORE_ID
    - Label: Store
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: STORE_NAME
    - Label: Name
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: LATITUDE
    - Label: Lat
    - Datatype: number
    - Render As: latitudeCol
    - Visible: true
  - Column Name: LONGITUDE
    - Label: Lon
    - Datatype: number
    - Render As: longitudeCol
    - Visible: true
  - Column Name: STORE_ADDRESS
    - Label: Address
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: ORDER_STATUS
    - Label: Status
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: ORDER_COUNT
    - Label: Orders
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: TOTAL_SALES
    - Label: Sales
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: MAP_TOOLTIP
    - Label: Info
    - Datatype: varchar2
    - Render As: tooltip
    - Visible: true
- Links:
  - Link:
    - Link To: Page 16
    - Link Type: Edit
    - Link Passing: STORE_ID
    - Link Target Items: P16_STORE_ID

##### Region: Store Status Detail Report
- Comments: Stores detail child
- Position: body
- Colstart: 5
- Colspan: 8
- Component:
  - Component Type: Classic Report
  - Qualifier: Standard
  - Parent Child Role: Child
- Data Source:
  - Type: SQL
  - Primary Keys: STORE_ID
  - SQL:
```sql
with status_summary as (
    select o.store_id, o.order_status, count(distinct o.order_id) as order_count, sum(oi.quantity * oi.unit_price) as total_sales
    from oren_orders o
    join oren_order_items oi on oi.order_id = o.order_id
    where (:P5_ORDER_STATUS is null or o.order_status = :P5_ORDER_STATUS)
    group by o.store_id, o.order_status
)
select s.store_id,
       s.store_name,
       coalesce(s.physical_address, s.web_address) as store_address,
       ss.order_status,
       ss.order_count,
       ss.total_sales,
       s.latitude,
       s.longitude
from oren_stores s
join status_summary ss on ss.store_id = s.store_id
where s.latitude is not null and s.longitude is not null
```
  - Summary: Stores list
- Columns:
  - Column Name: STORE_ID
    - Label: Store
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: STORE_NAME
    - Label: Name
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: STORE_ADDRESS
    - Label: Address
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_STATUS
    - Label: Status
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_COUNT
    - Label: Orders
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: TOTAL_SALES
    - Label: Sales
    - Datatype: number
    - Render As: plainText
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
  - Column Name: LATITUDE
    - Label: Lat
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: LONGITUDE
    - Label: Lon
    - Datatype: number
    - Render As: plainText
    - Visible: true

### Page 6: Management Hub
- Description: Hub for management
- Comments: Links
- Pattern: metric-grid
- Page Mode: standard
- Menu: true
- Page Group: Hubs
#### Regions
##### Region: Management Links
- Comments: Launcher
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: List
  - Qualifier: Media List
- Data Source:
  - Summary: links list

### Page 7: Products Management
- Description: Products management
- Comments: Products list
- Pattern: smart-filter
- Page Mode: standard
- Menu: false
- Page Group: Dashboards
#### Regions
##### Region: Products Smart Filters
- Comments: Smart filters
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Smart Filters
- Filtered Region: Products Report
- Filters:
  - Filter
    - Name: P7_F_PRODUCT_NAME
    - Label: Product Name
    - Render As: checkboxGroup
    - Database Column: PRODUCT_NAME
    - Datatype: varchar2
  - Filter
    - Name: P7_F_UNIT_PRICE
    - Label: Unit Price
    - Render As: checkboxGroup
    - Database Column: UNIT_PRICE
    - Datatype: number

##### Region: Products Report
- Comments: Products target
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Classic Report
  - Qualifier: Standard
- Data Source:
  - Type: Table
  - Name: OREN_PRODUCTS
  - Primary Keys: PRODUCT_ID
  - Summary: Products
- Columns:
  - Column Name: PRODUCT_ID
    - Label: Product ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: PRODUCT_NAME
    - Label: Name
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: UNIT_PRICE
    - Label: Price
    - Datatype: number
    - Render As: plainText
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
  - Column Name: IMAGE_LAST_UPDATED
    - Label: Last Updated
    - Datatype: timestamp
    - Render As: plainText
    - Visible: true
- Links:
  - Link:
    - Link To: Page 15
    - Link Passing: PRODUCT_ID
    - Link Target Items: P15_PRODUCT_ID
    - Label: Edit Product
    - Link Icon: fa-edit
- Actions:
  - Action
    - Label: Create Product
    - Link To: Page 15
    - slot: CREATE
    - Action Type: navigate

### Page 8: Customers Directory
- Description: Customers list
- Comments: Directory
- Pattern: smart-filter
- Page Mode: standard
- Menu: false
- Page Group: Dashboards
#### Regions
##### Region: Customers Smart Filters
- Comments: Filters
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Smart Filters
- Filtered Region: Customers Report
- Filters:
  - Filter
    - Name: P8_F_FULL_NAME
    - Label: Name
    - Render As: checkboxGroup
    - Database Column: FULL_NAME
    - Datatype: varchar2
  - Filter
    - Name: P8_F_EMAIL_ADDRESS
    - Label: Email
    - Render As: checkboxGroup
    - Database Column: EMAIL_ADDRESS
    - Datatype: varchar2

##### Region: Customers Report
- Comments: Customers Target
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Classic Report
  - Qualifier: Standard
- Data Source:
  - Type: SQL
  - Primary Keys: CUSTOMER_ID
  - SQL:
```sql
select c.customer_id,
       c.full_name,
       c.email_address,
       count(distinct o.order_id) as total_orders,
       sum(oi.quantity * oi.unit_price) as total_sales
from oren_customers c
left join oren_orders o on o.customer_id = c.customer_id
left join oren_order_items oi on oi.order_id = o.order_id
group by c.customer_id, c.full_name, c.email_address
```
  - Summary: Customers SQL
- Columns:
  - Column Name: CUSTOMER_ID
    - Label: Customer ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: FULL_NAME
    - Label: Name
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: EMAIL_ADDRESS
    - Label: Email
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: TOTAL_ORDERS
    - Label: Orders
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: TOTAL_SALES
    - Label: Sales
    - Datatype: number
    - Render As: plainText
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
- Links:
  - Link:
    - Link To: Page 12
    - Link Passing: CUSTOMER_ID
    - Link Target Items: P12_CUSTOMER_ID
    - Label: Customer 360
    - Link Icon: fa-user
- Actions:
  - Action
    - Label: Create Customer
    - Link To: Page 17
    - slot: CREATE
    - Action Type: navigate

### Page 9: Customer Order Details (Faceted)
- Description: Faceted
- Comments: Faceted exploration
- Pattern: faceted-search
- Page Mode: standard
- Menu: false
- Page Group: Dashboards
#### Regions
##### Region: Customer Order Details Facets
- Comments: Sidebar facets
- Position: left-column
- Colstart: 1
- Colspan: 3
- Component:
  - Component Type: Faceted Search
- Filtered Region: Customer Order Details Results
- Filters:
  - Filter
    - Name: P9_F_PRODUCT_ID
    - Label: Product
    - Render As: checkboxGroup
    - LOV: LOV_PRODUCT
    - Database Column: PRODUCT_ID
    - Datatype: number
  - Filter
    - Name: P9_F_ORDER_DATETIME
    - Label: Order Date
    - Render As: range
    - Database Column: ORDER_DATETIME
    - Datatype: timestamp
  - Filter
    - Name: P9_F_ORDER_STATUS
    - Label: Status
    - Render As: checkboxGroup
    - LOV: LOV_ORDER_STATUS
    - Database Column: ORDER_STATUS
    - Datatype: varchar2
  - Filter
    - Name: P9_F_STORE_ID
    - Label: Store
    - Render As: checkboxGroup
    - LOV: LOV_STORE
    - Database Column: STORE_ID
    - Datatype: number

##### Region: Customer Order Details Results
- Comments: Results target
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Classic Report
  - Qualifier: Standard
- Data Source:
  - Type: SQL
  - Primary Keys: ORDER_ITEM_ID
  - SQL:
```sql
select o.order_id,
       oi.order_item_id,
       o.order_datetime,
       o.order_channel,
       o.order_status,
       oi.product_id,
       p.product_name,
       o.store_id,
       s.store_name,
       o.customer_id,
       c.full_name as customer_name,
       oi.quantity,
       oi.unit_price,
       (oi.quantity * oi.unit_price) as line_total
from oren_orders o
join oren_order_items oi on oi.order_id = o.order_id
join oren_products p on p.product_id = oi.product_id
join oren_stores s on s.store_id = o.store_id
left join oren_customers c on c.customer_id = o.customer_id
```
  - Summary: Search target
- Columns:
  - Column Name: ORDER_ID
    - Label: Order ID
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_ITEM_ID
    - Label: Order Line ID
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_DATETIME
    - Label: Orders Date
    - Datatype: timestamp
    - Render As: plainText
    - Visible: true
    - Format Mask: YYYY-MM-DD
  - Column Name: ORDER_CHANNEL
    - Label: Order Channel
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_STATUS
    - Label: Order Status
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: PRODUCT_ID
    - Label: Product ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: PRODUCT_NAME
    - Label: Product
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: STORE_ID
    - Label: Store ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: STORE_NAME
    - Label: Store
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: CUSTOMER_ID
    - Label: Customer ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: CUSTOMER_NAME
    - Label: Customer
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: QUANTITY
    - Label: Quantity
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: UNIT_PRICE
    - Label: Unit Price
    - Datatype: number
    - Render As: plainText
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
  - Column Name: LINE_TOTAL
    - Label: Line Total
    - Datatype: number
    - Render As: plainText
    - Visible: true
    - Format Mask: 999G999G999G999G990D00

### Page 10: Stores Map
- Description: Stores map page
- Comments: Shows store map and list
- Pattern: smart-filter
- Page Mode: standard
- Menu: false
- Page Group: Stores
#### Regions
##### Region: Stores Smart Filters
- Comments: Store map filters
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Smart Filters
- Filtered Region: Store Locations Map
- Filters:
  - Filter
    - Name: P10_F_STORE_NAME
    - Label: Name
    - Render As: checkboxGroup
    - Database Column: STORE_NAME
    - Datatype: varchar2
  - Filter
    - Name: P10_F_STORE_ADDRESS
    - Label: Address
    - Render As: checkboxGroup
    - Database Column: STORE_ADDRESS
    - Datatype: varchar2

##### Region: Store Locations Map
- Comments: Map of stores
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Map
  - Qualifier: longitudeLatitude
- Data Source:
  - Type: SQL
  - Primary Keys: STORE_ID
  - SQL:
```sql
select store_id,
       store_name,
       web_address,
       physical_address,
       latitude,
       longitude,
       coalesce(physical_address, web_address) as store_address,
       store_name || ' - ' || coalesce(physical_address, web_address) as map_tooltip
from oren_stores
where latitude is not null and longitude is not null
```
  - Summary: Stores SQL
- Columns:
  - Column Name: STORE_ID
    - Label: Store
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: STORE_NAME
    - Label: Name
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: WEB_ADDRESS
    - Label: Web
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: PHYSICAL_ADDRESS
    - Label: Address
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: LATITUDE
    - Label: Lat
    - Datatype: number
    - Render As: latitudeCol
    - Visible: true
  - Column Name: LONGITUDE
    - Label: Lon
    - Datatype: number
    - Render As: longitudeCol
    - Visible: true
  - Column Name: STORE_ADDRESS
    - Label: Derived Address
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: MAP_TOOLTIP
    - Label: Tooltip
    - Datatype: varchar2
    - Render As: tooltip
    - Visible: true
- Links:
  - Link:
    - Link To: Page 16
    - Link Type: Edit
    - Link Passing: STORE_ID
    - Link Target Items: P16_STORE_ID

##### Region: Stores Report
- Comments: List of stores
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Classic Report
  - Qualifier: Standard
- Data Source:
  - Type: Table
  - Name: OREN_STORES
  - Primary Keys: STORE_ID
  - Summary: Stores Table
- Columns:
  - Column Name: STORE_ID
    - Label: Store ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: STORE_NAME
    - Label: Store Name
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: WEB_ADDRESS
    - Label: Web
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: PHYSICAL_ADDRESS
    - Label: Physical Address
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
- Links:
  - Link:
    - Link To: Page 16
    - Link Passing: STORE_ID
    - Link Target Items: P16_STORE_ID
    - Label: Edit Store
    - Link Icon: fa-edit

### Page 11: Product Gallery
- Description: Gallery of products
- Comments: Products cards with images
- Pattern: smart-filter
- Page Mode: standard
- Menu: false
- Page Group: Dashboards
#### Regions
##### Region: Product Gallery Smart Filters
- Comments: Gallery filters
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Smart Filters
- Filtered Region: Products Cards
- Filters:
  - Filter
    - Name: P11_F_PRODUCT_NAME
    - Label: Name
    - Render As: checkboxGroup
    - Database Column: PRODUCT_NAME
    - Datatype: varchar2
  - Filter
    - Name: P11_F_UNIT_PRICE
    - Label: Price
    - Render As: checkboxGroup
    - Database Column: UNIT_PRICE
    - Datatype: number

##### Region: Products Cards
- Comments: Gallery view
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Cards
- Data Source:
  - Type: Table
  - Name: OREN_PRODUCTS
  - Primary Keys: PRODUCT_ID
  - Summary: Gallery
- Columns:
  - Column Name: PRODUCT_ID
    - Label: Product ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: PRODUCT_NAME
    - Label: Name
    - Datatype: varchar2
    - Render As: title
    - Visible: true
  - Column Name: UNIT_PRICE
    - Label: Price
    - Datatype: number
    - Render As: secondaryBody
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
  - Column Name: PRODUCT_IMAGE
    - Label: Image
    - Datatype: blob
    - Render As: displayImage
    - Visible: true
    - Storage:
      - Mime Type Column: IMAGE_MIME_TYPE
      - Filename Column: IMAGE_FILENAME
      - Blob Last Updated Column: IMAGE_LAST_UPDATED
      - Char Set Column: IMAGE_CHARSET
  - Column Name: IMAGE_MIME_TYPE
    - Label: Mime
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: IMAGE_FILENAME
    - Label: File
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
  - Column Name: IMAGE_LAST_UPDATED
    - Label: Updated
    - Datatype: timestamp
    - Render As: hidden
    - Visible: false
  - Column Name: IMAGE_CHARSET
    - Label: Charset
    - Datatype: varchar2
    - Render As: hidden
    - Visible: false
- Links:
  - Link:
    - Link To: Page 15
    - Link Type: fullCard
    - Link Passing: PRODUCT_ID
    - Link Target Items: P15_PRODUCT_ID

### Page 12: Customer 360
- Description: 360 view for customer
- Comments: Customer context and orders
- Pattern: vertical-stack
- Page Mode: standard
- Menu: false
- Page Group: Dashboards
#### Regions
##### Region: Customer Overview Context
- Comments: Customer metrics
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Content Row
- Data Source:
  - Type: SQL
  - Primary Keys: CUSTOMER_ID
  - SQL:
```sql
select c.customer_id,
       c.full_name,
       c.email_address,
       count(distinct o.order_id) as total_orders,
       sum(oi.quantity * oi.unit_price) as total_sales
from oren_customers c
left join oren_orders o on o.customer_id = c.customer_id
left join oren_order_items oi on oi.order_id = o.order_id
where c.customer_id = to_number(:P12_CUSTOMER_ID)
group by c.customer_id, c.full_name, c.email_address
```
  - Summary: 360 overview
- Hidden Page Items: P12_CUSTOMER_ID
- Columns:
  - Column Name: CUSTOMER_ID
    - Label: Customer ID
    - Datatype: number
    - Render As: hidden
    - Visible: false
  - Column Name: FULL_NAME
    - Label: Name
    - Datatype: varchar2
    - Render As: title2
    - Visible: true
  - Column Name: EMAIL_ADDRESS
    - Label: Email
    - Datatype: varchar2
    - Render As: overline
    - Visible: true
  - Column Name: TOTAL_ORDERS
    - Label: Total Orders
    - Datatype: number
    - Render As: description
    - Visible: true
  - Column Name: TOTAL_SALES
    - Label: Total Sales
    - Datatype: number
    - Render As: miscellaneous
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
- Links:
  - Link:
    - Link To: Page 17
    - Link Type: primaryActions
    - Link Passing: CUSTOMER_ID
    - Link Target Items: P17_CUSTOMER_ID
    - Label: Edit Customer

##### Region: Customer Spend Chart
- Comments: Spend last 12 months
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Chart
  - Qualifier: Bar
- Data Source:
  - Type: SQL
  - SQL:
```sql
select to_char(o.order_datetime, 'YYYY-MM') as label, sum(oi.quantity * oi.unit_price) as value
from oren_orders o
join oren_order_items oi on o.order_id = o.order_id
where o.customer_id = to_number(:P12_CUSTOMER_ID)
and o.order_datetime >= systimestamp - interval '12' month
group by to_char(o.order_datetime, 'YYYY-MM')
order by label
```
  - Summary: Customer Spend
- Columns:
  - Column Name: LABEL
    - Label: Month
    - Datatype: varchar2
    - Render As: label
    - Visible: true
  - Column Name: VALUE
    - Label: Spend
    - Datatype: number
    - Render As: value
    - Visible: true

##### Region: Customer Orders Report
- Comments: Recent orders
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Classic Report
  - Qualifier: Standard
- Data Source:
  - Type: SQL
  - Primary Keys: ORDER_ID
  - SQL:
```sql
select o.order_id,
       o.order_datetime,
       o.order_channel,
       o.order_status,
       s.store_name,
       z.order_total
from oren_orders o
join oren_stores s on s.store_id = o.store_id
left join (
    select order_id, sum(quantity * unit_price) as order_total
    from oren_order_items
    group by order_id
) z on z.order_id = o.order_id
where o.customer_id = to_number(:P12_CUSTOMER_ID)
order by o.order_datetime desc
```
  - Summary: Customer Orders
- Columns:
  - Column Name: ORDER_ID
    - Label: Order ID
    - Datatype: number
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_DATETIME
    - Label: Orders Date
    - Datatype: timestamp
    - Render As: plainText
    - Visible: true
    - Format Mask: YYYY-MM-DD
  - Column Name: ORDER_CHANNEL
    - Label: Channel
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_STATUS
    - Label: Status
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: STORE_NAME
    - Label: Store
    - Datatype: varchar2
    - Render As: plainText
    - Visible: true
  - Column Name: ORDER_TOTAL
    - Label: Total
    - Datatype: number
    - Render As: plainText
    - Visible: true
    - Format Mask: 999G999G999G999G990D00
- Links:
  - Link:
    - Link To: Page 13
    - Link Passing: ORDER_ID
    - Link Target Items: P13_ORDER_ID
    - Label: Edit Order
    - Link Icon: fa-edit

### Page 13: Order Form
- Description: Order Form
- Comments: modal form
- Pattern: modal-drawer
- Page Mode: modalDialog
- Menu: false
- Page Group: Orders
#### Regions
##### Region: Order Form
- Comments: Order details
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Form
- Data Source:
  - Type: Table
  - Name: OREN_ORDERS
  - Primary Keys: ORDER_ID
  - Summary: Order Update
- Columns:
  - Column Name: ORDER_ID
    - Label: Order ID
    - Datatype: number
    - Page Item Name: P13_ORDER_ID
    - Render As: hidden
    - Visible: false
  - Column Name: ORDER_DATETIME
    - Label: Orders Date
    - Datatype: timestamp
    - Page Item Name: P13_ORDER_DATETIME
    - Render As: datePicker
    - Visible: true
    - Required: true
  - Column Name: ORDER_CHANNEL
    - Label: Channel
    - Datatype: varchar2
    - Page Item Name: P13_ORDER_CHANNEL
    - Render As: selectList
    - LOV: LOV_ORDER_CHANNEL
    - Visible: true
    - Required: true
  - Column Name: ORDER_STATUS
    - Label: Status
    - Datatype: varchar2
    - Page Item Name: P13_ORDER_STATUS
    - Render As: selectList
    - LOV: LOV_ORDER_STATUS
    - Visible: true
    - Required: true
  - Column Name: STORE_ID
    - Label: Store
    - Datatype: number
    - Page Item Name: P13_STORE_ID
    - Render As: selectList
    - LOV: LOV_STORE
    - Visible: true
    - Required: true
  - Column Name: CUSTOMER_ID
    - Label: Customer
    - Datatype: number
    - Page Item Name: P13_CUSTOMER_ID
    - Render As: selectList
    - LOV: LOV_CUSTOMER
    - Visible: true
- Actions:
  - Action
    - Label: Cancel
    - slot: CLOSE
    - Action Type: navigate
    - Process: cancelDialog
  - Action
    - Label: Create
    - slot: CREATE
    - Action Type: submit
    - Process: Create
  - Action
    - Label: Apply Changes
    - slot: CHANGE
    - Action Type: submit
    - Process: Apply
  - Action
    - Label: Delete
    - slot: DELETE
    - Action Type: submit
    - Process: Delete

### Page 14: Order Item Form
- Description: Order Item Form
- Comments: modal form
- Pattern: modal-drawer
- Page Mode: modalDialog
- Menu: false
- Page Group: Orders
#### Regions
##### Region: Order Item Form
- Comments: Order item details
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Form
- Data Source:
  - Type: Table
  - Name: OREN_ORDER_ITEMS
  - Primary Keys: ORDER_ITEM_ID
  - Summary: Order Item Update
- Columns:
  - Column Name: ORDER_ITEM_ID
    - Label: Order Line ID
    - Datatype: number
    - Page Item Name: P14_ORDER_ITEM_ID
    - Render As: hidden
    - Visible: false
  - Column Name: ORDER_ID
    - Label: Order
    - Datatype: number
    - Page Item Name: P14_ORDER_ID
    - Render As: hidden
    - Visible: false
  - Column Name: PRODUCT_ID
    - Label: Product
    - Datatype: number
    - Page Item Name: P14_PRODUCT_ID
    - Render As: selectList
    - LOV: LOV_PRODUCT
    - Visible: true
    - Required: true
  - Column Name: QUANTITY
    - Label: Quantity
    - Datatype: number
    - Page Item Name: P14_QUANTITY
    - Render As: numberField
    - Visible: true
    - Required: true
  - Column Name: UNIT_PRICE
    - Label: Price
    - Datatype: number
    - Page Item Name: P14_UNIT_PRICE
    - Render As: numberField
    - Visible: true
    - Required: true
- Actions:
  - Action
    - Label: Cancel
    - slot: CLOSE
    - Action Type: navigate
    - Process: cancelDialog
  - Action
    - Label: Create
    - slot: CREATE
    - Action Type: submit
    - Process: Create
  - Action
    - Label: Apply Changes
    - slot: CHANGE
    - Action Type: submit
    - Process: Apply
  - Action
    - Label: Delete
    - slot: DELETE
    - Action Type: submit
    - Process: Delete

### Page 15: Product Form
- Description: Product Form
- Comments: modal form
- Pattern: modal-drawer
- Page Mode: modalDialog
- Menu: false
- Page Group: Dashboards
#### Regions
##### Region: Product Form
- Comments: Product details
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Form
- Data Source:
  - Type: Table
  - Name: OREN_PRODUCTS
  - Primary Keys: PRODUCT_ID
  - Summary: Product Update
- Columns:
  - Column Name: PRODUCT_ID
    - Label: Product ID
    - Datatype: number
    - Page Item Name: P15_PRODUCT_ID
    - Render As: hidden
    - Visible: false
  - Column Name: PRODUCT_NAME
    - Label: Name
    - Datatype: varchar2
    - Page Item Name: P15_PRODUCT_NAME
    - Render As: textField
    - Visible: true
    - Required: true
  - Column Name: UNIT_PRICE
    - Label: Price
    - Datatype: number
    - Page Item Name: P15_UNIT_PRICE
    - Render As: numberField
    - Visible: true
    - Required: true
  - Column Name: PRODUCT_IMAGE
    - Label: Image
    - Datatype: blob
    - Page Item Name: P15_PRODUCT_IMAGE
    - Render As: imageUpload
    - Visible: true
    - Storage:
      - Mime Type Column: IMAGE_MIME_TYPE
      - Filename Column: IMAGE_FILENAME
      - Blob Last Updated Column: IMAGE_LAST_UPDATED
      - Char Set Column: IMAGE_CHARSET
  - Column Name: IMAGE_MIME_TYPE
    - Label: Mime
    - Datatype: varchar2
    - Page Item Name: P15_IMAGE_MIME_TYPE
    - Render As: hidden
    - Visible: false
  - Column Name: IMAGE_FILENAME
    - Label: File
    - Datatype: varchar2
    - Page Item Name: P15_IMAGE_FILENAME
    - Render As: hidden
    - Visible: false
  - Column Name: IMAGE_CHARSET
    - Label: Charset
    - Datatype: varchar2
    - Page Item Name: P15_IMAGE_CHARSET
    - Render As: hidden
    - Visible: false
  - Column Name: IMAGE_LAST_UPDATED
    - Label: Updated
    - Datatype: timestamp
    - Page Item Name: P15_IMAGE_LAST_UPDATED
    - Render As: hidden
    - Visible: false
- Actions:
  - Action
    - Label: Cancel
    - slot: CLOSE
    - Action Type: navigate
    - Process: cancelDialog
  - Action
    - Label: Create
    - slot: CREATE
    - Action Type: submit
    - Process: Create
  - Action
    - Label: Apply Changes
    - slot: CHANGE
    - Action Type: submit
    - Process: Apply
  - Action
    - Label: Delete
    - slot: DELETE
    - Action Type: submit
    - Process: Delete

### Page 16: Store Form
- Description: Store Form
- Comments: modal form
- Pattern: modal-drawer
- Page Mode: modalDialog
- Menu: false
- Page Group: Stores
#### Regions
##### Region: Store Form
- Comments: Store details
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Form
- Data Source:
  - Type: Table
  - Name: OREN_STORES
  - Primary Keys: STORE_ID
  - Summary: Store Update
- Columns:
  - Column Name: STORE_ID
    - Label: Store ID
    - Datatype: number
    - Page Item Name: P16_STORE_ID
    - Render As: hidden
    - Visible: false
  - Column Name: STORE_NAME
    - Label: Name
    - Datatype: varchar2
    - Page Item Name: P16_STORE_NAME
    - Render As: textField
    - Visible: true
    - Required: true
  - Column Name: WEB_ADDRESS
    - Label: Web
    - Datatype: varchar2
    - Page Item Name: P16_WEB_ADDRESS
    - Render As: textField
    - Visible: true
  - Column Name: PHYSICAL_ADDRESS
    - Label: Physical Address
    - Datatype: varchar2
    - Page Item Name: P16_PHYSICAL_ADDRESS
    - Render As: textField
    - Visible: true
  - Column Name: LATITUDE
    - Label: Lat
    - Datatype: number
    - Page Item Name: P16_LATITUDE
    - Render As: numberField
    - Visible: true
  - Column Name: LONGITUDE
    - Label: Lon
    - Datatype: number
    - Page Item Name: P16_LONGITUDE
    - Render As: numberField
    - Visible: true
- Actions:
  - Action
    - Label: Cancel
    - slot: CLOSE
    - Action Type: navigate
    - Process: cancelDialog
  - Action
    - Label: Create
    - slot: CREATE
    - Action Type: submit
    - Process: Create
  - Action
    - Label: Apply Changes
    - slot: CHANGE
    - Action Type: submit
    - Process: Apply
  - Action
    - Label: Delete
    - slot: DELETE
    - Action Type: submit
    - Process: Delete

### Page 17: Customer Form
- Description: Customer Form
- Comments: modal form
- Pattern: modal-drawer
- Page Mode: modalDialog
- Menu: false
- Page Group: Dashboards
#### Regions
##### Region: Customer Form
- Comments: Customer details
- Position: body
- Colstart: 1
- Colspan: 12
- Component:
  - Component Type: Form
- Data Source:
  - Type: Table
  - Name: OREN_CUSTOMERS
  - Primary Keys: CUSTOMER_ID
  - Summary: Customer Update
- Columns:
  - Column Name: CUSTOMER_ID
    - Label: Customer ID
    - Datatype: number
    - Page Item Name: P17_CUSTOMER_ID
    - Render As: hidden
    - Visible: false
  - Column Name: FULL_NAME
    - Label: Name
    - Datatype: varchar2
    - Page Item Name: P17_FULL_NAME
    - Render As: textField
    - Visible: true
    - Required: true
  - Column Name: EMAIL_ADDRESS
    - Label: Email
    - Datatype: varchar2
    - Page Item Name: P17_EMAIL_ADDRESS
    - Render As: textField
    - Visible: true
    - Required: true
- Actions:
  - Action
    - Label: Cancel
    - slot: CLOSE
    - Action Type: navigate
    - Process: cancelDialog
  - Action
    - Label: Create
    - slot: CREATE
    - Action Type: submit
    - Process: Create
  - Action
    - Label: Apply Changes
    - slot: CHANGE
    - Action Type: submit
    - Process: Apply
  - Action
    - Label: Delete
    - slot: DELETE
    - Action Type: submit
    - Process: Delete