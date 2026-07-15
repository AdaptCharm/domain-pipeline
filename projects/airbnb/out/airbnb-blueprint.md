# Provenance
- Source Prompt: airbnb-functional-requirements.md
- Functional Requirements: airbnb-functional-requirements.md
- Schema Metadata: airbnb-schema-metadata.md
- UX Patterns: blueprint-template.md

# Application Definition
- Name: Short-Term Rental Application
- Description: Oracle APEX application for user, property, amenity, booking, and review operations for the ABNB schema.
- Primary Application Language: en
- Home Page: 1
- Comments: Generated application based on EARS functional requirements v1.

## Page Groups
- Group Name: Dashboards
- Group Name: Workbench
- Group Name: Management

## Lists of Values
- Type: SQL
  LOV Name: LOV_USERS
  SQL Query: |
      select full_name as d,
             user_id as r
        from abnb_users
       order by full_name
- Type: SQL
  LOV Name: LOV_PROPERTIES
  SQL Query: |
      select property_name as d,
             property_id as r
        from abnb_properties
       order by property_name
- Type: Static
  LOV Name: LOV_USER_ROLE
  Static Values: HOST, GUEST, BOTH
- Type: Static
  LOV Name: LOV_BOOKING_STATUS
  Static Values: PENDING, CONFIRMED, CANCELLED, COMPLETED
- Type: Static
  LOV Name: LOV_RATING
  Static Values: 1, 2, 3, 4, 5

## Lists
- List Name: Management Links

## Navigation Menu
- Label: Home Dashboard
  Page: 1
  Icon: fa-dashboard
- Label: Bookings Workbench
  Page: 2
  Icon: fa-table
- Label: Property Map
  Page: 3
  Icon: fa-map-o
- Label: Booking Calendar
  Page: 4
  Icon: fa-calendar
- Label: Management Hub
  Page: 5
  Icon: fa-gears

## Pages
### Page 1: Home Dashboard
- Page Group: Dashboards
- Pattern: analytics-workspace
- Page Mode: normal
- Comments: Main dashboard displaying platform KPIs and charts.
#### Regions
##### Region: Total Revenue KPI
- Component Type: Metric Card
- Position: body
- Colstart: 1
- Colspan: 3
- Data Source Type: SQL
- Sql Query: |
    select sum(total_price) as metric_value
      from abnb_bookings
     where booking_status = 'COMPLETED'
- Comments: Metric card for total revenue.
###### Columns
- Database Column: METRIC_VALUE
  Render As: metric
  Format Mask: 999G999G999G999G990D00
##### Region: Total Bookings KPI
- Component Type: Metric Card
- Position: body
- Colstart: 4
- Colspan: 3
- Data Source Type: SQL
- Sql Query: |
    select count(*) as metric_value
      from abnb_bookings
- Comments: Metric card for total bookings.
###### Columns
- Database Column: METRIC_VALUE
  Render As: metric
##### Region: Active Properties KPI
- Component Type: Metric Card
- Position: body
- Colstart: 7
- Colspan: 3
- Data Source Type: SQL
- Sql Query: |
    select count(*) as metric_value
      from abnb_properties
- Comments: Metric card for active properties.
###### Columns
- Database Column: METRIC_VALUE
  Render As: metric
##### Region: Total Users KPI
- Component Type: Metric Card
- Position: body
- Colstart: 10
- Colspan: 3
- Data Source Type: SQL
- Sql Query: |
    select count(*) as metric_value
      from abnb_users
- Comments: Metric card for total users.
###### Columns
- Database Column: METRIC_VALUE
  Render As: metric
##### Region: Bookings by Status Chart
- Component Type: Chart
- Qualifier: Donut
- Position: body
- Colstart: 1
- Colspan: 6
- Data Source Type: SQL
- Sql Query: |
    select booking_status,
           count(*) as status_count
      from abnb_bookings
     group by booking_status
     order by status_count desc
- Comments: Chart showing bookings broken down by status.
###### Columns
- Database Column: BOOKING_STATUS
  Render As: label
- Database Column: STATUS_COUNT
  Render As: value
##### Region: Properties by Host Chart
- Component Type: Chart
- Qualifier: Pie
- Position: body
- Colstart: 7
- Colspan: 6
- Data Source Type: SQL
- Sql Query: |
    select u.full_name,
           count(p.property_id) as property_count
      from abnb_properties p
      join abnb_users u on p.host_id = u.user_id
     group by u.full_name
     order by property_count desc
- Comments: Chart showing properties grouped by host.
###### Columns
- Database Column: FULL_NAME
  Render As: label
- Database Column: PROPERTY_COUNT
  Render As: value
##### Region: Revenue Trend Chart
- Component Type: Chart
- Qualifier: Line
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: SQL
- Sql Query: |
    select to_char(check_in_date, 'YYYY-MM') as month_label,
           sum(total_price) as monthly_revenue
      from abnb_bookings
     group by to_char(check_in_date, 'YYYY-MM')
     order by month_label
- Comments: Chart displaying the revenue trend over time.
###### Columns
- Database Column: MONTH_LABEL
  Render As: label
- Database Column: MONTHLY_REVENUE
  Render As: value
##### Region: Top Rated Properties
- Component Type: Cards
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: SQL
- Data Source Primary Keys: PROPERTY_ID
- Sql Query: |
    select p.property_id,
           p.property_name,
           p.property_image,
           p.image_mime_type,
           p.image_filename,
           p.image_charset,
           p.image_last_updated,
           round(avg(r.rating), 1) as avg_rating
      from abnb_properties p
      join abnb_bookings b on p.property_id = b.property_id
      join abnb_reviews r on b.booking_id = r.booking_id
     group by p.property_id,
              p.property_name,
              p.property_image,
              p.image_mime_type,
              p.image_filename,
              p.image_charset,
              p.image_last_updated
     order by avg_rating desc
- Comments: Cards region highlighting top-rated properties.
###### Columns
- Database Column: PROPERTY_ID
  Render As: hidden
- Database Column: PROPERTY_NAME
  Render As: title
- Database Column: AVG_RATING
  Render As: secondaryBody
- Database Column: PROPERTY_IMAGE
  Render As: displayImage
  Storage:
  - Mime Type Column: IMAGE_MIME_TYPE
  - Filename Column: IMAGE_FILENAME
  - Blob Last Updated Column: IMAGE_LAST_UPDATED
  - Char Set Column: IMAGE_CHARSET
  - Table Name: abnb_properties
- Database Column: IMAGE_MIME_TYPE
  Render As: hidden
- Database Column: IMAGE_FILENAME
  Render As: hidden
- Database Column: IMAGE_CHARSET
  Render As: hidden
- Database Column: IMAGE_LAST_UPDATED
  Render As: hidden

### Page 2: Bookings Workbench
- Page Group: Workbench
- Pattern: parent-child
- Page Mode: normal
- Comments: Master-detail view of properties and their bookings.
#### Regions
##### Region: Properties Context
- Component Type: Content Row
- Position: body
- Colstart: 1
- Colspan: 4
- Data Source Type: SQL
- Data Source Primary Keys: PROPERTY_ID
- Sql Query: |
    select p.property_id,
           p.property_name,
           p.nightly_rate,
           u.full_name,
           p.property_name || ' (' || u.full_name || ')' as property_label
      from abnb_properties p
      join abnb_users u on p.host_id = u.user_id
- Comments: Parent region displaying properties.
###### Links
- Target Page: 10
  Link Type: button
  Link Icon: fa-edit
  Label: Edit Property
  Link Passing:
  - Value: PROPERTY_ID
###### Columns
- Database Column: PROPERTY_ID
  Render As: hidden
- Database Column: PROPERTY_NAME
  Render As: title2
- Database Column: NIGHTLY_RATE
  Render As: description
  Format Mask: 999G999G999G999G990D00
- Database Column: FULL_NAME
  Render As: miscellaneous
- Database Column: PROPERTY_LABEL
  Render As: hidden
##### Region: Bookings in Properties Context
- Component Type: Classic Report
- Qualifier: Standard
- Position: body
- Colstart: 5
- Colspan: 8
- Data Source Type: SQL
- Data Source Primary Keys: BOOKING_ID
- Sql Query: |
    select b.booking_id,
           u.full_name,
           b.check_in_date,
           b.check_out_date,
           b.booking_status,
           b.total_price
      from abnb_bookings b
      join abnb_users u on b.guest_id = u.user_id
     where b.property_id = to_number(:P2_PROPERTY_ID)
- Parent Child Role: Child
- Comments: Child region showing bookings for the selected property.
###### Links
- Target Page: 11
  Link Type: region-level
  Link Icon: fa-edit
  Label: Edit
  Link Passing:
  - Value: BOOKING_ID
###### Columns
- Database Column: BOOKING_ID
  Render As: plainText
- Database Column: FULL_NAME
  Render As: plainText
- Database Column: CHECK_IN_DATE
  Render As: plainText
  Format Mask: DD-MON-YYYY
- Database Column: CHECK_OUT_DATE
  Render As: plainText
  Format Mask: DD-MON-YYYY
- Database Column: BOOKING_STATUS
  Render As: plainText
- Database Column: TOTAL_PRICE
  Render As: plainText
  Format Mask: 999G999G999G999G990D00

### Page 3: Property Map
- Page Group: Workbench
- Pattern: map/geo-workspace
- Page Mode: normal
- Comments: Geospatial visualization of property listings.
#### Regions
##### Region: Property Map
- Component Type: Map
- Qualifier: longitudeLatitude
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: SQL
- Data Source Primary Keys: PROPERTY_ID
- Sql Query: |
    select property_id,
           latitude,
           longitude,
           property_name || ' - $' || nightly_rate as map_tooltip
      from abnb_properties
     where latitude is not null
       and longitude is not null
- Comments: Map of available properties.
###### Columns
- Database Column: PROPERTY_ID
  Render As: hidden
- Database Column: LATITUDE
  Render As: latitudeCol
- Database Column: LONGITUDE
  Render As: longitudeCol
- Database Column: MAP_TOOLTIP
  Render As: tooltip

### Page 4: Booking Calendar
- Page Group: Workbench
- Pattern: calendar
- Page Mode: normal
- Comments: Calendar view of reservations.
#### Regions
##### Region: Booking Calendar
- Component Type: Calendar
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: SQL
- Data Source Primary Keys: BOOKING_ID
- Sql Query: |
    select booking_id,
           check_in_date,
           check_out_date,
           'Booking ' || booking_id || ' - ' || booking_status as display_value
      from abnb_bookings
- Comments: Booking reservations plotted on a calendar.
###### Links
- Target Page: 11
  Link Type: region-level
  Link Icon: fa-edit
  Label: Edit Booking
  Link Passing:
  - Value: BOOKING_ID
###### Columns
- Database Column: BOOKING_ID
  Render As: hidden
- Database Column: CHECK_IN_DATE
  Render As: startDateCol
- Database Column: CHECK_OUT_DATE
  Render As: endDateCol
- Database Column: DISPLAY_VALUE
  Render As: displayCol

### Page 5: Management Hub
- Page Group: Management
- Pattern: simple
- Page Mode: normal
- Comments: Central navigation hub for administrative pages.
#### Regions
##### Region: Management Links
- Component Type: List
- Qualifier: Media List
- Position: body
- Colstart: 1
- Colspan: 12
- Comments: List of management destinations.
###### List Entries
- Target Page: 6
  Label: Property Gallery
  Description: Manage and view property details.
- Target Page: 7
  Label: Users Directory
  Description: Manage platform users.
- Target Page: 9
  Label: Amenities Management
  Description: Manage available property amenities.

### Page 6: Property Gallery
- Page Group: Management
- Pattern: faceted-search
- Page Mode: normal
- Comments: Faceted search page for property exploration.
#### Regions
##### Region: Properties Facets
- Component Type: Faceted Search
- Position: left-column
- Colstart: 1
- Colspan: 3
- Filtered Region: Properties Search Results
- Comments: Filters for properties.
###### Filters
- Name: P6_HOST_ID
  Database Column: HOST_ID
  Data Type: number
  UI Component: checkboxGroup
  LOV Name: LOV_USERS
- Name: P6_NIGHTLY_RATE
  Database Column: NIGHTLY_RATE
  Data Type: number
  UI Component: range
##### Region: Properties Search Results
- Component Type: Cards
- Position: body
- Colstart: 4
- Colspan: 9
- Data Source Type: Table
- Data Source Name: ABNB_PROPERTIES
- Data Source Primary Keys: PROPERTY_ID
- Comments: Filtered properties.
###### Columns
- Database Column: PROPERTY_ID
  Render As: hidden
- Database Column: HOST_ID
  Render As: hidden
- Database Column: PROPERTY_NAME
  Render As: title
- Database Column: NIGHTLY_RATE
  Render As: subtitle
  Format Mask: 999G999G999G999G990D00
- Database Column: PROPERTY_IMAGE
  Render As: displayImage
  Storage:
  - Mime Type Column: IMAGE_MIME_TYPE
  - Filename Column: IMAGE_FILENAME
  - Blob Last Updated Column: IMAGE_LAST_UPDATED
  - Char Set Column: IMAGE_CHARSET
  - Table Name: ABNB_PROPERTIES
- Database Column: IMAGE_MIME_TYPE
  Render As: hidden
- Database Column: IMAGE_FILENAME
  Render As: hidden
- Database Column: IMAGE_CHARSET
  Render As: hidden
- Database Column: IMAGE_LAST_UPDATED
  Render As: hidden

### Page 7: Users Directory
- Page Group: Management
- Pattern: smart-filter
- Page Mode: normal
- Comments: Directory of platform users.
#### Regions
##### Region: Users Smart Filters
- Component Type: Smart Filters
- Position: body
- Colstart: 1
- Colspan: 12
- Filtered Region: Users Search Results
- Comments: Smart filter region for users.
###### Filters
- Name: P7_SEARCH
  Database Column: FULL_NAME
  Data Type: varchar2
  UI Component: search
- Name: P7_USER_ROLE
  Database Column: USER_ROLE
  Data Type: varchar2
  UI Component: checkboxGroup
  LOV Name: LOV_USER_ROLE
##### Region: Users Search Results
- Component Type: Classic Report
- Qualifier: Standard
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: Table
- Data Source Name: ABNB_USERS
- Data Source Primary Keys: USER_ID
- Comments: Report of users matching filters.
###### Links
- Target Page: 8
  Link Type: region-level
  Link Icon: fa-user
  Label: User 360
  Link Passing:
  - Value: USER_ID
###### Columns
- Database Column: USER_ID
  Render As: plainText
- Database Column: FULL_NAME
  Render As: plainText
- Database Column: EMAIL_ADDRESS
  Render As: plainText
- Database Column: USER_ROLE
  Render As: plainText

### Page 8: User 360
- Page Group: Management
- Pattern: parent-child
- Page Mode: normal
- Comments: Detailed 360 view of a single user.
#### Regions
##### Region: User Context
- Component Type: Content Row
- Position: body
- Colstart: 1
- Colspan: 4
- Data Source Type: SQL
- Data Source Primary Keys: USER_ID
- Sql Query: |
    select user_id,
           full_name,
           email_address,
           user_role
      from abnb_users
- Comments: User profile summary.
###### Columns
- Database Column: USER_ID
  Render As: hidden
- Database Column: FULL_NAME
  Render As: title2
- Database Column: EMAIL_ADDRESS
  Render As: description
- Database Column: USER_ROLE
  Render As: miscellaneous
##### Region: Recent Bookings in User Context
- Component Type: Classic Report
- Qualifier: Standard
- Position: body
- Colstart: 5
- Colspan: 8
- Data Source Type: SQL
- Data Source Primary Keys: BOOKING_ID
- Sql Query: |
    select booking_id,
           property_id,
           check_in_date,
           check_out_date,
           booking_status,
           total_price
      from abnb_bookings
     where guest_id = to_number(:P8_USER_ID)
- Parent Child Role: Child
- Comments: Recent bookings associated with the user.
###### Columns
- Database Column: BOOKING_ID
  Render As: plainText
- Database Column: PROPERTY_ID
  Render As: plainText
- Database Column: CHECK_IN_DATE
  Render As: plainText
  Format Mask: DD-MON-YYYY
- Database Column: CHECK_OUT_DATE
  Render As: plainText
  Format Mask: DD-MON-YYYY
- Database Column: BOOKING_STATUS
  Render As: plainText
- Database Column: TOTAL_PRICE
  Render As: plainText
  Format Mask: 999G999G999G999G990D00

### Page 9: Amenities Management
- Page Group: Management
- Pattern: smart-filter
- Page Mode: normal
- Comments: Management interface for property amenities.
#### Regions
##### Region: Amenities Smart Filters
- Component Type: Smart Filters
- Position: body
- Colstart: 1
- Colspan: 12
- Filtered Region: Amenities Search Results
- Comments: Smart filter region for amenities.
###### Filters
- Name: P9_SEARCH
  Database Column: AMENITY_NAME
  Data Type: varchar2
  UI Component: search
##### Region: Amenities Search Results
- Component Type: Classic Report
- Qualifier: Standard
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: Table
- Data Source Name: ABNB_AMENITIES
- Data Source Primary Keys: AMENITY_ID
- Comments: Report of amenities.
###### Actions
- Target Page: 13
  Action Type: navigate
  Slot: CREATE
  Label: Create Amenity
###### Columns
- Database Column: AMENITY_ID
  Render As: plainText
- Database Column: AMENITY_NAME
  Render As: plainText

### Page 10: Property Form
- Page Group: Management
- Pattern: modal-drawer
- Page Mode: modalDialog
- Comments: Form for creating and editing properties.
#### Regions
##### Region: Property Form
- Component Type: Form
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: Table
- Data Source Name: ABNB_PROPERTIES
- Data Source Primary Keys: PROPERTY_ID
- Comments: Data entry form for ABNB_PROPERTIES.
###### Actions
- Action Type: navigate
  Slot: CLOSE
  Process: cancelDialog
  Label: Cancel
- Action Type: submit
  Slot: DELETE
  Process: deleteRow
  Label: Delete
- Action Type: submit
  Slot: CHANGE
  Process: processRow
  Label: Apply Changes
- Action Type: submit
  Slot: CREATE
  Process: processRow
  Label: Create
###### Columns
- Page Item Name: P10_PROPERTY_ID
  Database Column: PROPERTY_ID
  Render As: hidden
- Page Item Name: P10_HOST_ID
  Database Column: HOST_ID
  Render As: selectList
  Required: true
  LOV Name: LOV_USERS
- Page Item Name: P10_PROPERTY_NAME
  Database Column: PROPERTY_NAME
  Render As: textField
  Required: true
- Page Item Name: P10_DESCRIPTION
  Database Column: DESCRIPTION
  Render As: textarea
- Page Item Name: P10_NIGHTLY_RATE
  Database Column: NIGHTLY_RATE
  Render As: numberField
  Required: true
- Page Item Name: P10_LATITUDE
  Database Column: LATITUDE
  Render As: numberField
- Page Item Name: P10_LONGITUDE
  Database Column: LONGITUDE
  Render As: numberField
- Page Item Name: P10_PROPERTY_IMAGE
  Database Column: PROPERTY_IMAGE
  Render As: fileUpload
  Storage:
  - Mime Type Column: IMAGE_MIME_TYPE
  - Filename Column: IMAGE_FILENAME
  - Blob Last Updated Column: IMAGE_LAST_UPDATED
  - Char Set Column: IMAGE_CHARSET
  - Table Name: ABNB_PROPERTIES
- Page Item Name: P10_IMAGE_MIME_TYPE
  Database Column: IMAGE_MIME_TYPE
  Render As: hidden
- Page Item Name: P10_IMAGE_FILENAME
  Database Column: IMAGE_FILENAME
  Render As: hidden
- Page Item Name: P10_IMAGE_CHARSET
  Database Column: IMAGE_CHARSET
  Render As: hidden
- Page Item Name: P10_IMAGE_LAST_UPDATED
  Database Column: IMAGE_LAST_UPDATED
  Render As: hidden

### Page 11: Booking Form
- Page Group: Management
- Pattern: modal-drawer
- Page Mode: modalDialog
- Comments: Form for creating and editing bookings.
#### Regions
##### Region: Booking Form
- Component Type: Form
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: Table
- Data Source Name: ABNB_BOOKINGS
- Data Source Primary Keys: BOOKING_ID
- Comments: Data entry form for ABNB_BOOKINGS.
###### Actions
- Action Type: navigate
  Slot: CLOSE
  Process: cancelDialog
  Label: Cancel
- Action Type: submit
  Slot: DELETE
  Process: deleteRow
  Label: Delete
- Action Type: submit
  Slot: CHANGE
  Process: processRow
  Label: Apply Changes
- Action Type: submit
  Slot: CREATE
  Process: processRow
  Label: Create
###### Columns
- Page Item Name: P11_BOOKING_ID
  Database Column: BOOKING_ID
  Render As: hidden
- Page Item Name: P11_PROPERTY_ID
  Database Column: PROPERTY_ID
  Render As: selectList
  Required: true
  LOV Name: LOV_PROPERTIES
- Page Item Name: P11_GUEST_ID
  Database Column: GUEST_ID
  Render As: selectList
  Required: true
  LOV Name: LOV_USERS
- Page Item Name: P11_CHECK_IN_DATE
  Database Column: CHECK_IN_DATE
  Render As: datePicker
  Required: true
- Page Item Name: P11_CHECK_OUT_DATE
  Database Column: CHECK_OUT_DATE
  Render As: datePicker
  Required: true
- Page Item Name: P11_BOOKING_STATUS
  Database Column: BOOKING_STATUS
  Render As: selectList
  Required: true
  LOV Name: LOV_BOOKING_STATUS
- Page Item Name: P11_TOTAL_PRICE
  Database Column: TOTAL_PRICE
  Render As: numberField
  Required: true

### Page 12: User Form
- Page Group: Management
- Pattern: modal-drawer
- Page Mode: modalDialog
- Comments: Form for creating and editing users.
#### Regions
##### Region: User Form
- Component Type: Form
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: Table
- Data Source Name: ABNB_USERS
- Data Source Primary Keys: USER_ID
- Comments: Data entry form for ABNB_USERS.
###### Actions
- Action Type: navigate
  Slot: CLOSE
  Process: cancelDialog
  Label: Cancel
- Action Type: submit
  Slot: DELETE
  Process: deleteRow
  Label: Delete
- Action Type: submit
  Slot: CHANGE
  Process: processRow
  Label: Apply Changes
- Action Type: submit
  Slot: CREATE
  Process: processRow
  Label: Create
###### Columns
- Page Item Name: P12_USER_ID
  Database Column: USER_ID
  Render As: hidden
- Page Item Name: P12_FULL_NAME
  Database Column: FULL_NAME
  Render As: textField
  Required: true
- Page Item Name: P12_EMAIL_ADDRESS
  Database Column: EMAIL_ADDRESS
  Render As: textField
  Required: true
- Page Item Name: P12_USER_ROLE
  Database Column: USER_ROLE
  Render As: selectList
  Required: true
  LOV Name: LOV_USER_ROLE

### Page 13: Amenity Form
- Page Group: Management
- Pattern: modal-drawer
- Page Mode: modalDialog
- Comments: Form for creating and editing amenities.
#### Regions
##### Region: Amenity Form
- Component Type: Form
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: Table
- Data Source Name: ABNB_AMENITIES
- Data Source Primary Keys: AMENITY_ID
- Comments: Data entry form for ABNB_AMENITIES.
###### Actions
- Action Type: navigate
  Slot: CLOSE
  Process: cancelDialog
  Label: Cancel
- Action Type: submit
  Slot: DELETE
  Process: deleteRow
  Label: Delete
- Action Type: submit
  Slot: CHANGE
  Process: processRow
  Label: Apply Changes
- Action Type: submit
  Slot: CREATE
  Process: processRow
  Label: Create
###### Columns
- Page Item Name: P13_AMENITY_ID
  Database Column: AMENITY_ID
  Render As: hidden
- Page Item Name: P13_AMENITY_NAME
  Database Column: AMENITY_NAME
  Render As: textField
  Required: true

### Page 14: Review Form
- Page Group: Management
- Pattern: modal-drawer
- Page Mode: modalDialog
- Comments: Form for creating and editing reviews.
#### Regions
##### Region: Review Form
- Component Type: Form
- Position: body
- Colstart: 1
- Colspan: 12
- Data Source Type: Table
- Data Source Name: ABNB_REVIEWS
- Data Source Primary Keys: REVIEW_ID
- Comments: Data entry form for ABNB_REVIEWS.
###### Actions
- Action Type: navigate
  Slot: CLOSE
  Process: cancelDialog
  Label: Cancel
- Action Type: submit
  Slot: DELETE
  Process: deleteRow
  Label: Delete
- Action Type: submit
  Slot: CHANGE
  Process: processRow
  Label: Apply Changes
- Action Type: submit
  Slot: CREATE
  Process: processRow
  Label: Create
###### Columns
- Page Item Name: P14_REVIEW_ID
  Database Column: REVIEW_ID
  Render As: hidden
- Page Item Name: P14_BOOKING_ID
  Database Column: BOOKING_ID
  Render As: numberField
  Required: true
- Page Item Name: P14_REVIEWER_ID
  Database Column: REVIEWER_ID
  Render As: selectList
  Required: true
  LOV Name: LOV_USERS
- Page Item Name: P14_RATING
  Database Column: RATING
  Render As: selectList
  Required: true
  LOV Name: LOV_RATING
- Page Item Name: P14_REVIEW_COMMENTS
  Database Column: REVIEW_COMMENTS
  Render As: textarea
