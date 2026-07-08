type SlideSection = {
  heading: string;
  paragraphs?: string[];
  bullets?: string[];
};

type Slide = {
  number: string;
  title: string;
  subtitle?: string;
  sourceCaption: string;
  backgroundImage: string;
  sections: SlideSection[];
};

const slides: Slide[] = [
  {
    number: "Title",
    title: "Ride-ON-X Project",
    subtitle: "Complete System Description",
    sourceCaption: "Source: Ride-ON-X project brief · presentation cover",
    backgroundImage:
      "https://images.unsplash.com/photo-1532298229144-0ec0c57515c7?auto=format&fit=crop&w=1800&q=80",
    sections: [
      {
        heading: "Overview",
        paragraphs: [
          "Ride-ON-X is a comprehensive cycling platform consisting of a mobile application, Laravel backend, Filament admin panel, n8n automation workflows, and AI-powered services.",
          "The platform is designed to enhance the cycling experience by managing rides and events, tracking rider performance, improving safety, providing an integrated e-commerce store, and delivering intelligent pre-ride notifications.",
        ],
      },
    ],
  },
  {
    number: "1",
    title: "System Architecture",
    sourceCaption: "Source: Ride-ON-X project brief · architecture layer",
    backgroundImage:
      "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1800&q=80",
    sections: [
      {
        heading: "Mobile Application (Rider & Coach)",
        paragraphs: [
          "The mobile application allows users to browse and join rides, manage ride requests, receive notifications, monitor performance, and access the integrated online store.",
        ],
      },
      {
        heading: "Laravel Backend (API & Business Logic)",
        bullets: [
          "User authentication and authorization",
          "Ride and user management",
          "Join/cancel ride business rules",
          "Shopping cart, wishlist, and order management",
          "Notification storage",
          "Sending push notifications through Firebase Cloud Messaging (FCM)",
        ],
      },
      {
        heading: "Filament Admin Panel",
        bullets: [
          "Products, categories, and brands",
          "Coupons and promotions",
          "Orders, payments, and delivery status",
          "Product reviews",
          "Group ride requests",
          "Other platform content and resources",
        ],
      },
      {
        heading: "Automation Workflows (n8n)",
        bullets: [
          "Retrieving ride participants",
          "Calling AI services",
          "Sending generated results to the backend for storage",
          "Triggering notifications to users",
        ],
      },
      {
        heading: "AI Layer (Gemini / Large Language Models)",
        paragraphs: [
          "AI generates personalized Arabic recommendations before each ride, including health advice, weather-based clothing recommendations, and safety guidance.",
          "The generated recommendations are based on rider information, ride details, and environmental conditions.",
        ],
      },
      {
        heading: "Weather Service (e.g., Open-Meteo)",
        paragraphs: [
          "The weather service retrieves forecasts using the ride's starting coordinates and scheduled time, enabling personalized clothing and safety recommendations.",
        ],
      },
      {
        heading: "Firebase Cloud Messaging (FCM)",
        paragraphs: [
          "FCM delivers push notifications to registered devices while keeping the complete notification history available inside the application (In-App Notifications).",
        ],
      },
    ],
  },
  {
    number: "2",
    title: "Rider Features",
    sourceCaption: "Source: Ride-ON-X project brief · rider features",
    backgroundImage:
      "https://images.unsplash.com/photo-1473448912268-2022ce9509d8?auto=format&fit=crop&w=1800&q=80",
    sections: [
      {
        heading: "Ride Management",
        bullets: [
          "Browse available rides",
          "View ride details",
          "Join rides",
          "Cancel participation within the allowed timeframe",
          "View ride history and results",
          "Receive ride-related notifications",
        ],
      },
      {
        heading: "User Profile",
        bullets: [
          "View and update account information",
          "Manage health and fitness information (when applicable)",
        ],
      },
      {
        heading: "Group Ride Requests",
        bullets: [
          "Create private/group ride requests",
          "Track request status (Pending, Approved, Rejected)",
          "Edit requests while they remain pending",
        ],
      },
      {
        heading: "Notifications",
        bullets: [
          "Receive push notifications",
          "View notification list",
          "Read notification details inside the application",
        ],
      },
      {
        heading: "E-Commerce Store",
        bullets: [
          "Product catalog browsing",
          "Categories and brands",
          "Product details",
          "Customer reviews",
          "Shopping cart management",
          "Quantity updates",
          "Stock validation",
          "Wishlist management",
          "Coupon application during checkout",
          "Order creation",
          "Order tracking",
          "Order cancellation (according to business rules)",
          "Product review submission",
        ],
      },
    ],
  },
  {
    number: "3",
    title: "Coach Features (If Enabled)",
    sourceCaption: "Source: Ride-ON-X project brief · coach capabilities",
    backgroundImage:
      "https://images.unsplash.com/photo-1517940310602-26535839fe84?auto=format&fit=crop&w=1800&q=80",
    sections: [
      {
        heading: "Coaches can:",
        bullets: [
          "Sign in securely",
          "View assigned rides",
          "Monitor rider GPS locations",
          "Track attendance",
          "Handle ride exceptions",
          "Receive ride notifications",
        ],
      },
    ],
  },
  {
    number: "4",
    title: "Administration Features (Filament)",
    sourceCaption: "Source: Ride-ON-X project brief · administration features",
    backgroundImage:
      "https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=1800&q=80",
    sections: [
      {
        heading: "Store Management",
        paragraphs: ["Administrators can manage:"],
        bullets: [
          "Products",
          "Categories",
          "Brands",
          "Product activation/deactivation",
          "Product editing",
          "Product deletion",
        ],
      },
      {
        heading: "Coupon Management",
        paragraphs: ["Support includes:"],
        bullets: [
          "Percentage discounts",
          "Fixed amount discounts",
          "Validity periods",
          "Usage limits",
        ],
      },
      {
        heading: "Order Management",
        paragraphs: ["Administrators can update:"],
        bullets: [
          "Order status",
          "Payment status",
          "Delivery status",
          "Delivery dates",
          "Internal administrative notes",
          "Order items and totals remain read-only.",
        ],
      },
      {
        heading: "Product Reviews",
        paragraphs: ["Administrators can:"],
        bullets: ["Approve reviews", "Hide reviews", "Delete reviews"],
      },
      {
        heading: "Group Ride Requests",
        paragraphs: ["Administrators can:"],
        bullets: [
          "View submitted requests",
          "Review request details",
          "Approve or reject requests",
          "Add administrative notes",
          "Prevent duplicate processing of completed requests",
        ],
      },
      {
        heading: "Platform Content Management",
        paragraphs: ["Additional resources managed through Filament include:"],
        bullets: [
          "Rides",
          "Participants",
          "Events",
          "Coaches",
          "Memories",
          "Fitness records",
          "Other platform resources",
        ],
      },
    ],
  },
  {
    number: "5",
    title: "Automation & Artificial Intelligence",
    sourceCaption: "Source: Ride-ON-X project brief · n8n + AI workflows",
    backgroundImage:
      "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1800&q=80",
    sections: [
      {
        heading: "Before each scheduled ride",
        paragraphs: [
          "n8n automatically executes predefined workflows.",
        ],
      },
      {
        heading: "Health Tip Workflow",
        bullets: [
          "Retrieves participants of upcoming rides",
          "Reads ride information",
          "Retrieves rider fitness profiles (if available)",
          "Generates personalized health advice in Arabic using AI",
          "Sends the generated recommendation to the backend",
          "Stores it as a pre_ride_health_tip notification",
          "Sends push notifications through FCM (if enabled)",
          "Prevents duplicate notifications within a configured time window",
        ],
      },
      {
        heading: "Weather & Clothing Workflow",
        bullets: [
          "Retrieves ride information and participants",
          "Obtains ride coordinates and start time",
          "Requests weather forecasts",
          "Generates an AI summary including weather conditions, recommended clothing, and safety precautions",
          "Sends the generated advice to the backend",
          "Stores it as a pre_ride_weather notification",
          "Optionally sends a push notification through FCM",
          "Even when push notifications are disabled, all generated notifications remain accessible inside the application.",
        ],
      },
    ],
  },
  {
    number: "6",
    title: "Road Safety & Road Condition Analysis (If Included)",
    sourceCaption: "Source: Ride-ON-X project brief · road intelligence",
    backgroundImage:
      "https://images.unsplash.com/photo-1473621038790-b778b4750efe?auto=format&fit=crop&w=1800&q=80",
    sections: [
      {
        heading: "Road Tracking Mode",
        paragraphs: ["The mobile application collects:"],
        bullets: [
          "GPS location",
          "Accelerometer data",
          "Gyroscope data",
          "The collected information is transmitted to the backend.",
        ],
      },
      {
        heading: "Deep Learning Road Classification",
        paragraphs: [
          "An LSTM deep learning model classifies road conditions into categories such as:",
        ],
        bullets: ["Normal road", "Pothole", "Speed bump"],
      },
      {
        heading: "When an obstacle is detected",
        bullets: [
          "Its location is stored in the database.",
          "It may be displayed on the map.",
          "It can be used for future safety alerts.",
          "If a rider approaches an obstacle within a configurable distance (e.g., 5 meters), the application can issue a warning notification.",
        ],
      },
    ],
  },
  {
    number: "7",
    title: "Expected Project Outcomes",
    sourceCaption: "Source: Ride-ON-X project brief · expected outcomes",
    backgroundImage:
      "https://images.unsplash.com/photo-1461896836934-ffe607ba8211?auto=format&fit=crop&w=1800&q=80",
    sections: [
      {
        heading: "Ride-ON-X delivers:",
        bullets: [
          "A fully organized cycling experience with rides, events, groups, and performance tracking.",
          "A complete e-commerce experience from browsing products to placing orders and submitting reviews.",
          "Intelligent pre-ride communication powered by AI, including health, weather, clothing, and safety recommendations.",
          "Reliable notifications through both in-app storage and Firebase Cloud Messaging.",
          "Efficient platform management through the Filament Admin Panel, including products, orders, reviews, coupons, group ride requests, and platform content management.",
        ],
      },
    ],
  },
];

const styles = {
  page: {
    width: "100%",
    display: "flex",
    flexDirection: "column" as const,
    gap: "24px",
    padding: "20px",
    background: "#05070b",
    color: "#e8ecf3",
    fontFamily:
      "Inter, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif",
  },
  slide: {
    minHeight: "92vh",
    borderRadius: "18px",
    overflow: "hidden",
    border: "1px solid rgba(136, 164, 198, 0.24)",
    position: "relative" as const,
    display: "flex",
  },
  imageLayer: {
    position: "absolute" as const,
    inset: 0,
    backgroundPosition: "center",
    backgroundSize: "cover",
    filter: "saturate(1.1)",
  },
  overlay: {
    position: "absolute" as const,
    inset: 0,
    background:
      "linear-gradient(135deg, rgba(2, 7, 16, 0.92) 0%, rgba(4, 11, 23, 0.84) 42%, rgba(6, 24, 19, 0.78) 100%)",
  },
  content: {
    position: "relative" as const,
    zIndex: 2,
    width: "100%",
    padding: "34px 36px 30px",
    display: "grid",
    gridTemplateRows: "auto 1fr auto",
    gap: "16px",
  },
  topRow: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: "12px",
  },
  badge: {
    padding: "6px 12px",
    borderRadius: "999px",
    background: "rgba(36, 89, 166, 0.34)",
    border: "1px solid rgba(90, 162, 255, 0.46)",
    fontSize: "12px",
    letterSpacing: "0.06em",
    textTransform: "uppercase" as const,
    color: "#b8d4ff",
    fontWeight: 700,
  },
  mainTitle: {
    margin: 0,
    fontSize: "34px",
    lineHeight: 1.1,
    color: "#f4f8ff",
    letterSpacing: "-0.02em",
  },
  subtitle: {
    margin: "8px 0 0",
    color: "#9ad5b2",
    fontWeight: 600,
    fontSize: "17px",
  },
  sectionGrid: {
    marginTop: "8px",
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
    gap: "12px",
    alignContent: "start",
  },
  sectionCard: {
    background: "rgba(7, 15, 27, 0.58)",
    border: "1px solid rgba(126, 150, 182, 0.28)",
    borderRadius: "14px",
    padding: "12px 14px",
  },
  sectionTitle: {
    margin: 0,
    fontSize: "15px",
    lineHeight: 1.3,
    color: "#8eceff",
    fontWeight: 700,
  },
  paragraph: {
    margin: "8px 0 0",
    fontSize: "13px",
    lineHeight: 1.5,
    color: "#d9e4f7",
  },
  list: {
    margin: "8px 0 0",
    paddingLeft: "18px",
    display: "grid",
    gap: "4px",
  },
  listItem: {
    fontSize: "13px",
    lineHeight: 1.45,
    color: "#deebff",
  },
  footer: {
    marginTop: "6px",
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    borderTop: "1px solid rgba(135, 160, 194, 0.24)",
    paddingTop: "8px",
    fontSize: "12px",
    color: "#8aa0bf",
  },
};

export default function RideOnXProjectDefensePresentation() {
  return (
    <div style={styles.page}>
      {slides.map((slide, index) => (
        <section key={slide.number} style={styles.slide}>
          <div
            style={{
              ...styles.imageLayer,
              backgroundImage: `url("${slide.backgroundImage}")`,
            }}
          />
          <div style={styles.overlay} />

          <div style={styles.content}>
            <div style={styles.topRow}>
              <div style={styles.badge}>Slide {slide.number}</div>
              <div style={styles.badge}>Ride-ON-X</div>
            </div>

            <div>
              <h1 style={styles.mainTitle}>{slide.title}</h1>
              {slide.subtitle ? (
                <p style={styles.subtitle}>{slide.subtitle}</p>
              ) : null}

              <div style={styles.sectionGrid}>
                {slide.sections.map((section) => (
                  <article key={section.heading} style={styles.sectionCard}>
                    <h3 style={styles.sectionTitle}>{section.heading}</h3>

                    {section.paragraphs?.map((paragraph) => (
                      <p key={paragraph} style={styles.paragraph}>
                        {paragraph}
                      </p>
                    ))}

                    {section.bullets ? (
                      <ul style={styles.list}>
                        {section.bullets.map((bullet) => (
                          <li key={bullet} style={styles.listItem}>
                            {bullet}
                          </li>
                        ))}
                      </ul>
                    ) : null}
                  </article>
                ))}
              </div>
            </div>

            <footer style={styles.footer}>
              <span>{slide.sourceCaption}</span>
              <span>
                {index + 1} / {slides.length}
              </span>
            </footer>
          </div>
        </section>
      ))}
    </div>
  );
}
