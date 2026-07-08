"""
All slide content for the Ride-ON-X presentation, in the exact order of the
provided project description. Wording for bullet content is preserved
verbatim from the source description; content is only distributed across
slides (with section dividers) for readability.
"""

SLIDES = [

    # -------------------------------------------------------------- Title
    {"type": "title", "bg": "bg_hero"},

    # -------------------------------------------------------------- Agenda
    {"type": "agenda", "bg": "bg_network",
     "items": [
         ("icon_server", "System Architecture", "blue"),
         ("icon_bicycle", "Rider Features", "green"),
         ("icon_gps", "Coach Features", "blue"),
         ("icon_gear", "Administration Features (Filament)", "green"),
         ("icon_ai", "Automation & Artificial Intelligence", "blue"),
         ("icon_warning", "Road Safety & Road Condition Analysis", "green"),
         ("icon_chart", "Expected Project Outcomes", "blue"),
     ]},

    # ------------------------------------------------------------ Overview
    {"type": "overview", "bg": "bg_network", "accent": "blue",
     "title": "Project Overview",
     "paragraph": ("Ride-ON-X is a comprehensive cycling platform consisting of a mobile "
                   "application, Laravel backend, Filament admin panel, n8n automation "
                   "workflows, and AI-powered services. The platform is designed to enhance "
                   "the cycling experience by managing rides and events, tracking rider "
                   "performance, improving safety, providing an integrated e-commerce store, "
                   "and delivering intelligent pre-ride notifications."),
     "tags": [
         ("icon_bicycle", "Managing Rides & Events", "blue"),
         ("icon_chart", "Tracking Rider Performance", "green"),
         ("icon_shield", "Improving Safety", "blue"),
         ("icon_cart", "Integrated E-Commerce Store", "green"),
         ("icon_bell", "Intelligent Pre-Ride Notifications", "blue"),
     ]},

    # ============================================================= SEC 01
    {"type": "divider", "bg": "bg_network", "accent": "blue", "number": "01",
     "title": "System Architecture",
     "subtitle": ("Mobile application, Laravel backend, Filament admin panel, n8n automation "
                  "workflows, and AI-powered services working together.")},

    {"type": "diagram", "bg": "bg_network", "accent": "blue",
     "kicker": "System Architecture", "title": "How the Platform Fits Together",
     "section_label": "System Architecture",
     "nodes": [
         [("icon_mobile", "Mobile Application (Rider & Coach)", "blue")],
         [("icon_server", "Laravel Backend (API & Business Logic)", "green")],
         [("icon_gear", "Filament Admin Panel", "blue"),
          ("icon_gear", "n8n Automation Workflows", "green"),
          ("icon_ai", "AI Layer (Gemini / LLMs)", "blue")],
         [("icon_weather", "Weather Service", "green"),
          ("icon_bell", "Firebase Cloud Messaging (FCM)", "blue")],
     ]},

    {"type": "content", "bg": "bg_mobile", "accent": "blue", "icon": "icon_mobile",
     "kicker": "System Architecture", "title": "Mobile Application (Rider & Coach)",
     "section_label": "System Architecture",
     "bullets": [
         "Browse and join rides",
         "Manage ride requests",
         "Receive notifications",
         "Monitor performance",
         "Access the integrated online store",
     ]},

    {"type": "content", "bg": "bg_network", "accent": "green", "icon": "icon_server",
     "kicker": "System Architecture", "title": "Laravel Backend (API & Business Logic)",
     "section_label": "System Architecture",
     "lead": "The backend is responsible for:",
     "bullets": [
         "User authentication and authorization",
         "Ride and user management",
         "Join/cancel ride business rules",
         "Shopping cart, wishlist, and order management",
         "Notification storage",
         "Sending push notifications through Firebase Cloud Messaging (FCM)",
     ]},

    {"type": "content", "bg": "bg_dashboard", "accent": "blue", "icon": "icon_gear",
     "kicker": "System Architecture", "title": "Filament Admin Panel",
     "section_label": "System Architecture",
     "lead": "The administration dashboard enables administrators to manage the entire platform, including:",
     "bullets": [
         "Products, categories, and brands",
         "Coupons and promotions",
         "Orders, payments, and delivery status",
         "Product reviews",
         "Group ride requests",
         "Other platform content and resources",
     ]},

    {"type": "content", "bg": "bg_automation", "accent": "green", "icon": "icon_gear",
     "kicker": "System Architecture", "title": "Automation Workflows (n8n)",
     "section_label": "System Architecture",
     "lead": "Automated workflows execute scheduled tasks before upcoming rides by:",
     "bullets": [
         "Retrieving ride participants",
         "Calling AI services",
         "Sending generated results to the backend for storage",
         "Triggering notifications to users",
     ]},

    {"type": "content", "bg": "bg_ai", "accent": "blue", "icon": "icon_ai",
     "kicker": "System Architecture", "title": "AI Layer (Gemini / Large Language Models)",
     "section_label": "System Architecture",
     "lead": "AI generates personalized Arabic recommendations before each ride, including:",
     "bullets": [
         "Health advice",
         "Weather-based clothing recommendations",
         "Safety guidance",
     ],
     "note": "The generated recommendations are based on rider information, ride details, and environmental conditions."},

    {"type": "content", "bg": "bg_weather", "accent": "green", "icon": "icon_weather",
     "kicker": "System Architecture", "title": "Weather Service (e.g., Open-Meteo)",
     "section_label": "System Architecture",
     "bullets": [
         "Retrieves forecasts using the ride's starting coordinates and scheduled time",
         "Enables personalized clothing and safety recommendations",
     ]},

    {"type": "content", "bg": "bg_mobile", "accent": "blue", "icon": "icon_bell",
     "kicker": "System Architecture", "title": "Firebase Cloud Messaging (FCM)",
     "section_label": "System Architecture",
     "bullets": [
         "Delivers push notifications to registered devices",
         "Keeps the complete notification history available inside the application (In-App Notifications)",
     ]},

    # ============================================================= SEC 02
    {"type": "divider", "bg": "bg_cyclists", "accent": "green", "number": "02",
     "title": "Rider Features",
     "subtitle": "Ride management, profile, group ride requests, notifications, and the integrated e-commerce store."},

    {"type": "content", "bg": "bg_cyclists", "accent": "green", "icon": "icon_bicycle",
     "kicker": "Rider Features", "title": "Ride Management",
     "section_label": "Rider Features",
     "bullets": [
         "Browse available rides",
         "View ride details",
         "Join rides",
         "Cancel participation within the allowed timeframe",
         "View ride history and results",
         "Receive ride-related notifications",
     ]},

    {"type": "content", "bg": "bg_growth", "accent": "blue", "icon": "icon_heart",
     "kicker": "Rider Features", "title": "User Profile",
     "section_label": "Rider Features",
     "bullets": [
         "View and update account information",
         "Manage health and fitness information (when applicable)",
     ]},

    {"type": "content", "bg": "bg_cyclists", "accent": "green", "icon": "icon_group",
     "kicker": "Rider Features", "title": "Group Ride Requests",
     "section_label": "Rider Features",
     "lead": "Users can:",
     "bullets": [
         "Create private/group ride requests",
         "Track request status (Pending, Approved, Rejected)",
         "Edit requests while they remain pending",
     ]},

    {"type": "content", "bg": "bg_mobile", "accent": "blue", "icon": "icon_bell",
     "kicker": "Rider Features", "title": "Notifications",
     "section_label": "Rider Features",
     "bullets": [
         "Receive push notifications",
         "View notification list",
         "Read notification details inside the application",
     ]},

    {"type": "content", "bg": "bg_ecommerce", "accent": "green", "icon": "icon_cart",
     "kicker": "Rider Features · E-Commerce Store", "title": "E-Commerce Store — Browsing & Cart",
     "section_label": "Rider Features",
     "lead": "The store includes:",
     "columns": 2,
     "bullets": [
         "Product catalog browsing",
         "Categories and brands",
         "Product details",
         "Customer reviews",
         "Shopping cart management",
         "Quantity updates",
         "Stock validation",
         "Wishlist management",
     ]},

    {"type": "content", "bg": "bg_ecommerce", "accent": "blue", "icon": "icon_delivery",
     "kicker": "Rider Features · E-Commerce Store", "title": "E-Commerce Store — Checkout & Orders",
     "section_label": "Rider Features",
     "bullets": [
         "Coupon application during checkout",
         "Order creation",
         "Order tracking",
         "Order cancellation (according to business rules)",
         "Product review submission",
     ]},

    # ============================================================= SEC 03
    {"type": "divider", "bg": "bg_gps_road", "accent": "blue", "number": "03",
     "title": "Coach Features",
     "subtitle": "If Enabled — supporting coaches who guide and monitor rides in real time."},

    {"type": "content", "bg": "bg_gps_road", "accent": "blue", "icon": "icon_gps",
     "kicker": "Coach Features (If Enabled)", "title": "Coach Capabilities",
     "section_label": "Coach Features",
     "lead": "Coaches can:",
     "bullets": [
         "Sign in securely",
         "View assigned rides",
         "Monitor rider GPS locations",
         "Track attendance",
         "Handle ride exceptions",
         "Receive ride notifications",
     ]},

    # ============================================================= SEC 04
    {"type": "divider", "bg": "bg_dashboard", "accent": "green", "number": "04",
     "title": "Administration Features (Filament)",
     "subtitle": "Store management, coupons, orders, reviews, group ride requests, and platform content."},

    {"type": "content", "bg": "bg_ecommerce", "accent": "green", "icon": "icon_cart",
     "kicker": "Administration · Store Management", "title": "Store Management",
     "section_label": "Administration Features",
     "lead": "Administrators can manage:",
     "columns": 2,
     "bullets": [
         "Products",
         "Categories",
         "Brands",
         "Product activation/deactivation",
         "Product editing",
         "Product deletion",
     ]},

    {"type": "content", "bg": "bg_ecommerce", "accent": "blue", "icon": "icon_tag",
     "kicker": "Administration · Store Management", "title": "Coupon Management",
     "section_label": "Administration Features",
     "lead": "Support includes:",
     "bullets": [
         "Percentage discounts",
         "Fixed amount discounts",
         "Validity periods",
         "Usage limits",
     ]},

    {"type": "content", "bg": "bg_ecommerce", "accent": "green", "icon": "icon_delivery",
     "kicker": "Administration · Store Management", "title": "Order Management",
     "section_label": "Administration Features",
     "lead": "Administrators can update:",
     "bullets": [
         "Order status",
         "Payment status",
         "Delivery status",
         "Delivery dates",
         "Internal administrative notes",
     ],
     "note": "Order items and totals remain read-only."},

    {"type": "content", "bg": "bg_ecommerce", "accent": "blue", "icon": "icon_star",
     "kicker": "Administration · Store Management", "title": "Product Reviews",
     "section_label": "Administration Features",
     "lead": "Administrators can:",
     "bullets": [
         "Approve reviews",
         "Hide reviews",
         "Delete reviews",
     ]},

    {"type": "content", "bg": "bg_automation", "accent": "green", "icon": "icon_checklist",
     "kicker": "Administration Features", "title": "Group Ride Requests",
     "section_label": "Administration Features",
     "lead": "Administrators can:",
     "bullets": [
         "View submitted requests",
         "Review request details",
         "Approve or reject requests",
         "Add administrative notes",
         "Prevent duplicate processing of completed requests",
     ]},

    {"type": "content", "bg": "bg_dashboard", "accent": "blue", "icon": "icon_gear",
     "kicker": "Administration Features", "title": "Platform Content Management",
     "section_label": "Administration Features",
     "lead": "Additional resources managed through Filament include:",
     "columns": 2,
     "bullets": [
         "Rides",
         "Participants",
         "Events",
         "Coaches",
         "Memories",
         "Fitness records",
         "Other platform resources",
     ]},

    # ============================================================= SEC 05
    {"type": "divider", "bg": "bg_ai", "accent": "blue", "number": "05",
     "title": "Automation & Artificial Intelligence",
     "subtitle": "Before each scheduled ride, n8n automatically executes predefined workflows."},

    {"type": "steps", "bg": "bg_ai", "accent": "blue", "icon": "icon_heart",
     "kicker": "Automation & AI", "title": "Health Tip Workflow",
     "section_label": "Automation & Artificial Intelligence",
     "lead": "The workflow:",
     "steps": [
         "Retrieves participants of upcoming rides",
         "Reads ride information",
         "Retrieves rider fitness profiles (if available)",
         "Generates personalized health advice in Arabic using AI",
         "Sends the generated recommendation to the backend",
         "Stores it as a pre_ride_health_tip notification",
         "Sends push notifications through FCM (if enabled)",
         "Prevents duplicate notifications within a configured time window",
     ]},

    {"type": "steps", "bg": "bg_weather", "accent": "green", "icon": "icon_weather",
     "kicker": "Automation & AI", "title": "Weather & Clothing Workflow",
     "section_label": "Automation & Artificial Intelligence",
     "lead": "The workflow:",
     "steps": [
         "Retrieves ride information and participants",
         "Obtains ride coordinates and start time",
         "Requests weather forecasts",
         "Generates an AI summary: weather conditions, recommended clothing, and safety precautions",
         "Sends the generated advice to the backend",
         "Stores it as a pre_ride_weather notification",
         "Optionally sends a push notification through FCM",
     ],
     "note": "Even when push notifications are disabled, all generated notifications remain accessible inside the application."},

    # ============================================================= SEC 06
    {"type": "divider", "bg": "bg_gps_road", "accent": "green", "number": "06",
     "title": "Road Safety & Road Condition Analysis",
     "subtitle": "If Included — intelligent road monitoring through smartphone sensors and deep learning."},

    {"type": "content", "bg": "bg_gps_road", "accent": "green", "icon": "icon_gps",
     "kicker": "Road Safety (If Included)", "title": "Road Tracking Mode",
     "section_label": "Road Safety",
     "lead": "The platform supports intelligent road monitoring through smartphone sensors. The mobile application collects:",
     "bullets": [
         "GPS location",
         "Accelerometer data",
         "Gyroscope data",
     ],
     "note": "The collected information is transmitted to the backend."},

    {"type": "content", "bg": "bg_ai", "accent": "blue", "icon": "icon_warning",
     "kicker": "Road Safety (If Included)", "title": "Deep Learning Road Classification",
     "section_label": "Road Safety",
     "lead": "An LSTM deep learning model classifies road conditions into categories such as: normal road, pothole, and speed bump. When an obstacle is detected:",
     "bullets": [
         "Its location is stored in the database",
         "It may be displayed on the map",
         "It can be used for future safety alerts",
     ],
     "note": "If a rider approaches an obstacle within a configurable distance (e.g., 5 meters), the application can issue a warning notification."},

    # ============================================================= SEC 07
    {"type": "divider", "bg": "bg_growth", "accent": "blue", "number": "07",
     "title": "Expected Project Outcomes",
     "subtitle": "What Ride-ON-X delivers to riders, coaches, and administrators."},

    {"type": "grid", "bg": "bg_growth", "accent": "blue",
     "kicker": "Expected Project Outcomes", "title": "Ride-ON-X Delivers",
     "section_label": "Expected Project Outcomes",
     "items": [
         ("icon_bicycle", "A fully organized cycling experience with rides, events, groups, and performance tracking.", "blue"),
         ("icon_cart", "A complete e-commerce experience from browsing products to placing orders and submitting reviews.", "green"),
         ("icon_ai", "Intelligent pre-ride communication powered by AI, including health, weather, clothing, and safety recommendations.", "blue"),
         ("icon_bell", "Reliable notifications through both in-app storage and Firebase Cloud Messaging.", "green"),
         ("icon_gear", "Efficient platform management through the Filament Admin Panel, including products, orders, reviews, coupons, group ride requests, and platform content management.", "blue"),
     ]},

    # -------------------------------------------------------------- Closing
    {"type": "closing", "bg": "bg_hero"},
]
