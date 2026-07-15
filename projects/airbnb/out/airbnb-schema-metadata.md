# Table: ABNB_USERS
Comment: Platform users acting as hosts, guests, or both.

## Columns:
  - USER_ID - NUMBER NOT NULL [pk]
  - FULL_NAME - VARCHAR2(255) NOT NULL
  - EMAIL_ADDRESS - VARCHAR2(255) NOT NULL [uk]
  - USER_ROLE - VARCHAR2(20) NOT NULL

## Column Comments:
  - USER_ID - Surrogate primary key
  - FULL_NAME - User name used in forms, reports, and dashboards
  - EMAIL_ADDRESS - Email address used to uniquely identify a user
  - USER_ROLE - Role of the user. Valid values are HOST, GUEST, or BOTH

## Column Display Attributes:
  - USER_ID
    - description: Surrogate primary key.
    - display-label: User ID
    - read-only: true
    - semantic-type: identifier
  - FULL_NAME
    - description: User name used in forms, reports, and dashboards.
    - display-label: User Name
    - primary-display-column: true
    - semantic-type: person_name
    - value-required: true
  - EMAIL_ADDRESS
    - description: Email address used to uniquely identify a user.
    - display-label: Email Address
    - semantic-type: email_address
    - value-required: true
  - USER_ROLE
    - ai-context: Valid values are HOST, GUEST, or BOTH.
    - description: Role of the user.
    - display-label: User Role
    - semantic-type: enumeration
    - value-required: true

## Constraints:
  - ABNB_USERS_PK - PRIMARY KEY (USER_ID)
  - ABNB_USERS_EMAIL_UK - UNIQUE (EMAIL_ADDRESS)
  - ABNB_USERS_ROLE_CK - CHECK (USER_ROLE)

## Table Attributes:
  - description: Platform users acting as hosts, guests, or both.
  - display-label: Users

# Table: ABNB_PROPERTIES
Comment: Rental listings managed by hosts.

## Columns:
  - PROPERTY_ID - NUMBER NOT NULL [pk]
  - HOST_ID - NUMBER NOT NULL [fk]
  - PROPERTY_NAME - VARCHAR2(255) NOT NULL
  - DESCRIPTION - VARCHAR2(4000)
  - NIGHTLY_RATE - NUMBER(10,2) NOT NULL
  - LATITUDE - NUMBER(9,6)
  - LONGITUDE - NUMBER(9,6)
  - PROPERTY_IMAGE - BLOB
  - IMAGE_MIME_TYPE - VARCHAR2(255)
  - IMAGE_FILENAME - VARCHAR2(255)
  - IMAGE_CHARSET - VARCHAR2(128)
  - IMAGE_LAST_UPDATED - TIMESTAMP

## Column Comments:
  - PROPERTY_ID - Surrogate primary key
  - HOST_ID - Host managing the rental property
  - PROPERTY_NAME - Name of the property listing
  - DESCRIPTION - Detailed description of the property
  - NIGHTLY_RATE - Price per night to rent the property
  - LATITUDE - Latitude used to plot the property on a map
  - LONGITUDE - Longitude used to plot the property on a map
  - PROPERTY_IMAGE - Optional property image stored as a BLOB
  - IMAGE_MIME_TYPE - MIME type for the stored property image
  - IMAGE_FILENAME - Original filename for the uploaded property image
  - IMAGE_CHARSET - Character set associated with the uploaded property image when supplied
  - IMAGE_LAST_UPDATED - Timestamp when the property image was last changed

## Column Display Attributes:
  - PROPERTY_ID
    - description: Surrogate primary key.
    - display-label: Property ID
    - read-only: true
    - semantic-type: identifier
  - HOST_ID
    - description: Host managing the rental property.
    - display-as-lov: select-list
    - display-label: Host
    - semantic-type: identifier
    - value-required: true
  - PROPERTY_NAME
    - description: Name of the property listing.
    - display-label: Property Name
    - primary-display-column: true
    - semantic-type: name
    - value-required: true
  - DESCRIPTION
    - description: Detailed description of the property.
    - display-label: Description
    - semantic-type: long_text
  - NIGHTLY_RATE
    - description: Price per night to rent the property.
    - display-label: Nightly Rate
    - format-mask: FM999G999G990D00
    - semantic-type: currency_amount
    - value-required: true
  - LATITUDE
    - description: Latitude used to plot the property on a map.
    - display-label: Latitude
    - semantic-type: latitude
  - LONGITUDE
    - description: Longitude used to plot the property on a map.
    - display-label: Longitude
    - semantic-type: longitude
  - PROPERTY_IMAGE
    - description: Optional property image stored as a BLOB.
    - display-in-report: false
    - display-label: Property Image
    - semantic-type: binary_image
  - IMAGE_MIME_TYPE
    - description: MIME type for the stored property image.
    - display-in-form: false
    - display-in-report: false
    - display-label: Image MIME Type
    - semantic-type: mime_type
  - IMAGE_FILENAME
    - description: Original filename for the uploaded property image.
    - display-in-form: false
    - display-in-report: false
    - display-label: Image Filename
    - semantic-type: file_name
  - IMAGE_CHARSET
    - description: Character set associated with the uploaded property image when supplied.
    - display-in-form: false
    - display-in-report: false
    - display-label: Image Charset
    - semantic-type: character_set
  - IMAGE_LAST_UPDATED
    - description: Timestamp when the property image was last changed.
    - display-in-form: false
    - display-in-report: false
    - display-label: Image Last Updated
    - semantic-type: date_time

## Constraints:
  - ABNB_PROPERTIES_PK - PRIMARY KEY (PROPERTY_ID)
  - ABNB_PROPERTIES_HOST_FK - FOREIGN KEY (HOST_ID) -> ABNB_USERS(USER_ID)
  - ABNB_PROPERTIES_RATE_CK - CHECK (NIGHTLY_RATE)
  - ABNB_PROPERTIES_LAT_CK - CHECK (LATITUDE)
  - ABNB_PROPERTIES_LON_CK - CHECK (LONGITUDE)

## Table Attributes:
  - description: Rental listings managed by hosts.
  - display-label: Properties

# Table: ABNB_AMENITIES
Comment: Lookup table for property features (e.g., WiFi, Pool).

## Columns:
  - AMENITY_ID - NUMBER NOT NULL [pk]
  - AMENITY_NAME - VARCHAR2(255) NOT NULL [uk]

## Column Comments:
  - AMENITY_ID - Surrogate primary key
  - AMENITY_NAME - Name of the amenity feature

## Column Display Attributes:
  - AMENITY_ID
    - description: Surrogate primary key.
    - display-label: Amenity ID
    - read-only: true
    - semantic-type: identifier
  - AMENITY_NAME
    - description: Name of the amenity feature.
    - display-label: Amenity Name
    - primary-display-column: true
    - semantic-type: name
    - value-required: true

## Constraints:
  - ABNB_AMENITIES_PK - PRIMARY KEY (AMENITY_ID)
  - ABNB_AMENITIES_NAME_UK - UNIQUE (AMENITY_NAME)

## Table Attributes:
  - description: Lookup table for property features (e.g., WiFi, Pool).
  - display-label: Amenities

# Table: ABNB_PROPERTY_AMENITIES
Comment: Intersection table linking properties to amenities.

## Columns:
  - PROPERTY_AMENITY_ID - NUMBER NOT NULL [pk]
  - PROPERTY_ID - NUMBER NOT NULL [fk]
  - AMENITY_ID - NUMBER NOT NULL [fk]

## Column Comments:
  - PROPERTY_AMENITY_ID - Surrogate primary key
  - PROPERTY_ID - Property associated with the amenity
  - AMENITY_ID - Amenity available at the property

## Column Display Attributes:
  - PROPERTY_AMENITY_ID
    - description: Surrogate primary key.
    - display-label: Property Amenity ID
    - read-only: true
    - semantic-type: identifier
  - PROPERTY_ID
    - description: Property associated with the amenity.
    - display-as-lov: select-list
    - display-label: Property
    - semantic-type: identifier
    - value-required: true
  - AMENITY_ID
    - description: Amenity available at the property.
    - display-as-lov: select-list
    - display-label: Amenity
    - primary-display-column: true
    - semantic-type: identifier
    - value-required: true

## Constraints:
  - ABNB_PROP_AMEN_PK - PRIMARY KEY (PROPERTY_AMENITY_ID)
  - ABNB_PROP_AMEN_UK - UNIQUE (PROPERTY_ID, AMENITY_ID)
  - ABNB_PROP_AMEN_PROP_FK - FOREIGN KEY (PROPERTY_ID) -> ABNB_PROPERTIES(PROPERTY_ID)
  - ABNB_PROP_AMEN_AMEN_FK - FOREIGN KEY (AMENITY_ID) -> ABNB_AMENITIES(AMENITY_ID)

## Table Attributes:
  - description: Intersection table linking properties to amenities.
  - display-label: Property Amenities

# Table: ABNB_BOOKINGS
Comment: Reservations made by guests for properties.

## Columns:
  - BOOKING_ID - NUMBER NOT NULL [pk]
  - PROPERTY_ID - NUMBER NOT NULL [fk]
  - GUEST_ID - NUMBER NOT NULL [fk]
  - CHECK_IN_DATE - DATE NOT NULL
  - CHECK_OUT_DATE - DATE NOT NULL
  - BOOKING_STATUS - VARCHAR2(20) NOT NULL
  - TOTAL_PRICE - NUMBER(10,2) NOT NULL

## Column Comments:
  - BOOKING_ID - Surrogate primary key
  - PROPERTY_ID - Property booked by the guest
  - GUEST_ID - Guest who made the reservation
  - CHECK_IN_DATE - Date the stay begins
  - CHECK_OUT_DATE - Date the stay ends
  - BOOKING_STATUS - Status of the reservation. Valid values are PENDING, CONFIRMED, CANCELLED, or COMPLETED
  - TOTAL_PRICE - Total cost of the booking

## Column Display Attributes:
  - BOOKING_ID
    - description: Surrogate primary key.
    - display-label: Booking ID
    - primary-display-column: true
    - read-only: true
    - semantic-type: identifier
  - PROPERTY_ID
    - description: Property booked by the guest.
    - display-as-lov: select-list
    - display-label: Property
    - semantic-type: identifier
    - value-required: true
  - GUEST_ID
    - description: Guest who made the reservation.
    - display-as-lov: select-list
    - display-label: Guest
    - semantic-type: identifier
    - value-required: true
  - CHECK_IN_DATE
    - description: Date the stay begins.
    - display-label: Check In Date
    - format-mask: DD-MON-YYYY
    - semantic-type: date
    - value-required: true
  - CHECK_OUT_DATE
    - ai-context: Must be strictly after CHECK_IN_DATE.
    - description: Date the stay ends.
    - display-label: Check Out Date
    - format-mask: DD-MON-YYYY
    - semantic-type: date
    - value-required: true
  - BOOKING_STATUS
    - ai-context: Valid values are PENDING, CONFIRMED, CANCELLED, or COMPLETED.
    - description: Status of the reservation.
    - display-label: Booking Status
    - semantic-type: enumeration
    - value-required: true
  - TOTAL_PRICE
    - description: Total cost of the booking.
    - display-label: Total Price
    - format-mask: FM999G999G990D00
    - semantic-type: currency_amount
    - value-required: true

## Constraints:
  - ABNB_BOOKINGS_PK - PRIMARY KEY (BOOKING_ID)
  - ABNB_BOOKINGS_PROP_FK - FOREIGN KEY (PROPERTY_ID) -> ABNB_PROPERTIES(PROPERTY_ID)
  - ABNB_BOOKINGS_GUEST_FK - FOREIGN KEY (GUEST_ID) -> ABNB_USERS(USER_ID)
  - ABNB_BOOKINGS_DATES_CK - CHECK (CHECK_OUT_DATE, CHECK_IN_DATE)
  - ABNB_BOOKINGS_STATUS_CK - CHECK (BOOKING_STATUS)
  - ABNB_BOOKINGS_PRICE_CK - CHECK (TOTAL_PRICE)

## Table Attributes:
  - description: Reservations made by guests for properties.
  - display-label: Bookings

# Table: ABNB_REVIEWS
Comment: Ratings and comments left by guests for their stays.

## Columns:
  - REVIEW_ID - NUMBER NOT NULL [pk]
  - BOOKING_ID - NUMBER NOT NULL [uk] [fk]
  - REVIEWER_ID - NUMBER NOT NULL [fk]
  - RATING - NUMBER(1) NOT NULL
  - REVIEW_COMMENTS - VARCHAR2(4000)

## Column Comments:
  - REVIEW_ID - Surrogate primary key
  - BOOKING_ID - Associated booking for this review
  - REVIEWER_ID - Guest who wrote the review
  - RATING - Numeric score given by the reviewer. Valid values are integers between 1 and 5
  - REVIEW_COMMENTS - Free-text feedback provided by the guest

## Column Display Attributes:
  - REVIEW_ID
    - description: Surrogate primary key.
    - display-label: Review ID
    - read-only: true
    - semantic-type: identifier
  - BOOKING_ID
    - description: Associated booking for this review.
    - display-as-lov: select-list
    - display-label: Booking
    - semantic-type: identifier
    - value-required: true
  - REVIEWER_ID
    - description: Guest who wrote the review.
    - display-as-lov: select-list
    - display-label: Reviewer
    - semantic-type: identifier
    - value-required: true
  - RATING
    - ai-context: Valid values are integers between 1 and 5.
    - description: Numeric score given by the reviewer.
    - display-label: Rating
    - semantic-type: enumeration
    - value-required: true
  - REVIEW_COMMENTS
    - description: Free-text feedback provided by the guest.
    - display-label: Review Comments
    - primary-display-column: true
    - semantic-type: free_text

## Constraints:
  - ABNB_REVIEWS_PK - PRIMARY KEY (REVIEW_ID)
  - ABNB_REVIEWS_BKG_UK - UNIQUE (BOOKING_ID)
  - ABNB_REVIEWS_BKG_FK - FOREIGN KEY (BOOKING_ID) -> ABNB_BOOKINGS(BOOKING_ID)
  - ABNB_REVIEWS_REV_FK - FOREIGN KEY (REVIEWER_ID) -> ABNB_USERS(USER_ID)
  - ABNB_REVIEWS_RATING_CK - CHECK (RATING)

## Table Attributes:
  - description: Ratings and comments left by guests for their stays.
  - display-label: Reviews
