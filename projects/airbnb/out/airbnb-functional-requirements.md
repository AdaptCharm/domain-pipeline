# Short-Term Rental Application - Functional Requirements (v1, EARS)

## 1. Scope
REQ-1.1 The system shall provide an Oracle APEX application for user, property, amenity, booking, and review operations for the ABNB schema.
REQ-1.2 The system shall use only the following base tables as persistent data sources: `ABNB_USERS`, `ABNB_PROPERTIES`, `ABNB_AMENITIES`, `ABNB_PROPERTY_AMENITIES`, `ABNB_BOOKINGS`, and `ABNB_REVIEWS`.
REQ-1.3 The system shall not require any additional tables, views, columns, or JSON attributes beyond the objects defined in the supplied 19c schema document.
REQ-1.4 The system may use SQL joins and aggregations across the ABNB base tables to derive reporting columns, KPIs, charts, and totals.
REQ-1.5 The system shall treat `ABNB_USERS.USER_ROLE` as constrained to `HOST`, `GUEST`, and `BOTH`.
REQ-1.6 The system shall treat `ABNB_BOOKINGS.BOOKING_STATUS` as constrained to `PENDING`, `CONFIRMED`, `CANCELLED`, and `COMPLETED`.
REQ-1.7 The system shall treat booking revenue as `ABNB_BOOKINGS.TOTAL_PRICE`.
REQ-1.8 The system shall treat `ABNB_BOOKINGS.BOOKING_ID` as the booking primary key.
REQ-1.9 The system shall manage property images using `ABNB_PROPERTIES.PROPERTY_IMAGE` and its companion metadata columns `IMAGE_MIME_TYPE`, `IMAGE_FILENAME`, `IMAGE_CHARSET`, and `IMAGE_LAST_UPDATED`.

## 2. Global navigation and interaction
REQ-2.1 The system shall provide top-level main menu navigation for the following non-modal pages only, in this order: Home Dashboard, Bookings Workbench, Property Map, Booking Calendar, and Management Hub.
REQ-2.2 The system shall expose Property Gallery, Users Directory, and Amenities Management through the Management Hub page and shall not expose those pages as top-level main menu destinations.
REQ-2.3 The system shall expose User 360 and all modal form pages through contextual links, row actions, card links, calendar selections, list entries, or create actions rather than top-level main menu entries.
REQ-2.4 The system shall support cross-page navigation through report links, card links, calendar selections, list entries, and page-level create actions where specified in page requirements.
REQ-2.5 When a user launches a modal form from a source page, the system shall return the user to the launching page after save or cancel.
REQ-2.6 Where a page includes contextual parent-child behavior, the system shall preserve the selected parent context while child data is displayed.
REQ-2.7 The system shall use SQL data sources for chart regions and metric regions.
REQ-2.8 Where a page includes Faceted Search or Smart Filters, every declared filter column shall exist in the targeted results dataset.
REQ-2.9 When a user attempts to delete a row that is still referenced by related child data, the system shall prevent the delete and explain that the dependent data must be removed first.
REQ-2.10 Wherever `ABNB_BOOKINGS.CHECK_IN_DATE` or `CHECK_OUT_DATE` is displayed in the application, the visible date values shall use the format mask `DD-MON-YYYY`.

## 3. Pages and UI patterns
### 3.1 Home Dashboard
REQ-3.1.1 The system shall provide a Home Dashboard page.
REQ-3.1.2 The Home Dashboard page shall use the pattern analytics-workspace.
REQ-3.1.3 The Home Dashboard page shall render regions in the following layout: Row 1: 4 KPI tiles side-by-side. Row 2: 1 donut chart and 1 pie chart side-by-side. Row 3: 1 line chart using the whole row. Row 4: 1 cards region using the whole row.
REQ-3.1.4 The system shall include a KPI metric card titled "Total Revenue" defined as the sum of `TOTAL_PRICE` from `ABNB_BOOKINGS` where `BOOKING_STATUS = 'COMPLETED'`, using Metric Icon `fa-usd` with Metric Icon Style `subtle`.
REQ-3.1.5 The system shall include a KPI metric card titled "Total Bookings" defined as the count of `ABNB_BOOKINGS`, using Metric Icon `fa-calendar-check-o` with Metric Icon Style `subtle`.
REQ-3.1.6 The system shall include a KPI metric card titled "Active Properties" defined as the count of `ABNB_PROPERTIES`, using Metric Icon `fa-home` with Metric Icon Style `subtle`.
REQ-3.1.7 The system shall include a KPI metric card titled "Total Users" defined as the count of `ABNB_USERS`, using Metric Icon `fa-users` with Metric Icon Style `subtle`.
REQ-3.1.8 The system shall include a donut chart titled "Bookings by Status" sourced from `ABNB_BOOKINGS`.
REQ-3.1.9 The system shall include a pie chart titled "Properties by Host" sourced from a join of `ABNB_PROPERTIES` and `ABNB_USERS`.
REQ-3.1.10 The system shall include a line chart titled "Revenue Trend" aggregating `TOTAL_PRICE` by `CHECK_IN_DATE` month from `ABNB_BOOKINGS`.
REQ-3.1.11 The system shall include a Cards region titled "Top Rated Properties" based on a join of `ABNB_PROPERTIES`, `ABNB_BOOKINGS`, and `ABNB_REVIEWS`, ranking properties by average `RATING` descending.
REQ-3.1.12 The "Top Rated Properties" cards shall display `PROPERTY_IMAGE`, `PROPERTY_NAME`, and a derived average `RATING`.

### 3.2 Bookings Workbench
REQ-3.2.1 The system shall provide a Bookings Workbench page.
REQ-3.2.2 The Bookings Workbench page shall use the parent-child pattern.
REQ-3.2.3 The parent region shall be a Content Row region titled "Properties" sourced from `ABNB_PROPERTIES` joined to `ABNB_USERS`.
REQ-3.2.4 The parent Properties region shall include `PROPERTY_ID`, `PROPERTY_NAME`, `NIGHTLY_RATE`, host `FULL_NAME`, and a derived display alias `PROPERTY_LABEL`.
REQ-3.2.5 The parent region shall provide an Edit Property action that opens the Property Form modal and passes `PROPERTY_ID`.
REQ-3.2.6 The child region shall be a Classic Report titled "Bookings" contextual to the selected `PROPERTY_ID`.
REQ-3.2.7 The child Bookings region shall display `BOOKING_ID`, guest `FULL_NAME`, `CHECK_IN_DATE`, `CHECK_OUT_DATE`, `BOOKING_STATUS`, and `TOTAL_PRICE`.
REQ-3.2.8 The child Bookings region shall provide an edit link that opens the Booking Form modal for the selected `BOOKING_ID`.

### 3.3 Property Map
REQ-3.3.1 The system shall provide a Property Map page.
REQ-3.3.2 The Property Map page shall use the map/geo-workspace pattern.
REQ-3.3.3 The Property Map page shall include a Map region sourced from `ABNB_PROPERTIES` using `LATITUDE` and `LONGITUDE`.
REQ-3.3.4 The map dataset shall include a derived tooltip `MAP_TOOLTIP` combining `PROPERTY_NAME` and `NIGHTLY_RATE`.
REQ-3.3.5 The map shall plot only properties where both latitude and longitude are present.

### 3.4 Booking Calendar
REQ-3.4.1 The system shall provide a Booking Calendar page.
REQ-3.4.2 The system shall configure the Booking Calendar page to use the calendar pattern.
REQ-3.4.3 The Booking Calendar region shall use `ABNB_BOOKINGS.CHECK_IN_DATE` as the start date and `CHECK_OUT_DATE` as the end date.
REQ-3.4.4 The calendar dataset shall include a derived `DISPLAY_VALUE` formatted as `Booking <BOOKING_ID> - <BOOKING_STATUS>`.
REQ-3.4.5 When a user selects a calendar slot, the system shall open the Booking Form modal in create mode.

### 3.5 Management Hub
REQ-3.5.1 The system shall provide a Management Hub page.
REQ-3.5.2 The Management Hub page shall use a simple single-region launcher layout.
REQ-3.5.3 The Management Hub page shall include a Media List region titled `Management Links`.
REQ-3.5.4 The `Management Links` region shall target Property Gallery, Users Directory, and Amenities Management.

### 3.6 Property Gallery
REQ-3.6.1 The system shall provide a Property Gallery page.
REQ-3.6.2 The Property Gallery page shall use the faceted-search pattern.
REQ-3.6.3 The Property Gallery page shall include a Faceted Search region and a Cards results region titled "Properties".
REQ-3.6.4 The Cards region shall display `PROPERTY_IMAGE`, `PROPERTY_NAME`, and `NIGHTLY_RATE`.
REQ-3.6.5 The Faceted Search region shall provide Host and Nightly Rate facets.

### 3.7 Users Directory
REQ-3.7.1 The system shall provide a Users Directory page.
REQ-3.7.2 The Users Directory page shall use the smart-filter pattern.
REQ-3.7.3 The Users Directory page shall include a Smart Filters region and a Classic Report results region titled "Users".
REQ-3.7.4 The Users report shall include `USER_ID`, `FULL_NAME`, `EMAIL_ADDRESS`, and `USER_ROLE`.
REQ-3.7.5 When a user selects the User 360 link in the report, the system shall open User 360 for the selected `USER_ID`.

### 3.8 User 360
REQ-3.8.1 The system shall provide a User 360 page.
REQ-3.8.2 The User 360 page shall provide user-centric context for a selected `USER_ID`.
REQ-3.8.3 The User 360 page shall include a Content Row region displaying `FULL_NAME`, `EMAIL_ADDRESS`, and `USER_ROLE`.
REQ-3.8.4 The User 360 page shall include a Classic Report showing recent bookings for the selected `USER_ID`.

### 3.9 Amenities Management
REQ-3.9.1 The system shall provide an Amenities Management page.
REQ-3.9.2 The Amenities Management page shall use the smart-filter pattern.
REQ-3.9.3 The Amenities report shall list `AMENITY_ID` and `AMENITY_NAME`.
REQ-3.9.4 The Amenities Management page shall provide a Create action to open the Amenity Form.

### 3.10 Property Form
REQ-3.10.1 The system shall provide a Property Form page.
REQ-3.10.2 The Property Form page shall run in modal mode.
REQ-3.10.3 The Property Form shall support create, save, delete, and cancel actions for `ABNB_PROPERTIES` records.
REQ-3.10.4 The Property Form shall include `PROPERTY_ID`, `HOST_ID`, `PROPERTY_NAME`, `DESCRIPTION`, `NIGHTLY_RATE`, `LATITUDE`, `LONGITUDE`, and `PROPERTY_IMAGE`.
REQ-3.10.5 The Property Form shall enforce `NIGHTLY_RATE > 0`.
REQ-3.10.6 The Property Form shall validate latitude within `-90` to `90` and longitude within `-180` to `180`.
REQ-3.10.7 The Property Form shall provide `HOST_ID` as a select list sourced from `ABNB_USERS` using `FULL_NAME` as the display value.

### 3.11 Booking Form
REQ-3.11.1 The system shall provide a Booking Form page.
REQ-3.11.2 The Booking Form page shall run in modal mode.
REQ-3.11.3 The Booking Form shall support create, save, delete, and cancel actions for `ABNB_BOOKINGS` records.
REQ-3.11.4 The Booking Form shall include `BOOKING_ID`, `PROPERTY_ID`, `GUEST_ID`, `CHECK_IN_DATE`, `CHECK_OUT_DATE`, `BOOKING_STATUS`, and `TOTAL_PRICE`.
REQ-3.11.5 The Booking Form shall enforce that `CHECK_OUT_DATE` is strictly after `CHECK_IN_DATE`.
REQ-3.11.6 The Booking Form shall provide `BOOKING_STATUS` as a select list with the values `PENDING`, `CONFIRMED`, `CANCELLED`, and `COMPLETED`.
REQ-3.11.7 The Booking Form shall enforce `TOTAL_PRICE >= 0`.
REQ-3.11.8 The Booking Form shall provide `PROPERTY_ID` and `GUEST_ID` as select lists.

### 3.12 User Form
REQ-3.12.1 The system shall provide a User Form page.
REQ-3.12.2 The User Form page shall run in modal mode.
REQ-3.12.3 The User Form shall support create, save, delete, and cancel actions for `ABNB_USERS` records.
REQ-3.12.4 The User Form shall enforce uniqueness for `EMAIL_ADDRESS`.

### 3.13 Amenity Form
REQ-3.13.1 The system shall provide an Amenity Form page.
REQ-3.13.2 The Amenity Form page shall run in modal mode.
REQ-3.13.3 The Amenity Form shall enforce uniqueness for `AMENITY_NAME`.

### 3.14 Review Form
REQ-3.14.1 The system shall provide a Review Form page.
REQ-3.14.2 The Review Form page shall run in modal mode.
REQ-3.14.3 The Review Form shall enforce that `RATING` is between 1 and 5.

## 4. Exclusions for this version
REQ-4.1 The system shall exclude messaging and inbox features because the schema does not define user-to-user communication.
REQ-4.2 The system shall exclude payment gateway processing and refunds because no payment transaction tables exist in the schema.
REQ-4.3 The system shall exclude dynamic or seasonal pricing rules because the schema stores a single `NIGHTLY_RATE` per property.

## 5. Non-functional requirements
REQ-5.1 The system shall use standard Oracle APEX components for all specified pages and regions.
REQ-5.2 The system shall use concise, user-readable labels for page titles, actions, filters, and region names.
REQ-5.3 The system shall ensure every SQL-backed page region references only columns that exist in the ABNB base tables.

## 6. Acceptance criteria
REQ-6.1 The system shall implement the pages specified in section 3 and keep section 4 exclusions out of scope.
REQ-6.2 The Home Dashboard page shall render exactly four KPI metric cards, two charts, and one Cards region.
REQ-6.3 The Bookings Workbench page shall preserve parent-child context while displaying properties and their associated bookings.
REQ-6.4 The Property Form shall enforce positive nightly rates and valid geolocation coordinates.
REQ-6.5 The Booking Form shall enforce valid check-in and check-out date logic.
