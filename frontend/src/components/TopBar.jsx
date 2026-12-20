import ApiBadge from "./ApiBadge.jsx";

// The mockup's order: Book, Rooms, My bookings; Day and Find follow.
const PAGES = [
  { id: "book", path: "/book", label: "Book" },
  { id: "rooms", path: "/", label: "Rooms" },
  { id: "myBookings", path: "/my-bookings", label: "My bookings" },
  { id: "day", path: "/day", label: "Day" },
  { id: "find", path: "/find", label: "Find" },
];

// M0: app name, links to the pages that exist, the API badge, and the person's name with
// a Change button once a name is stored.
export default function TopBar({ currentPage, onNavigate, name, onChangeName }) {
  function follow(event, page) {
    if (!onNavigate) return;
    event.preventDefault();
    onNavigate(page.id);
  }

  return (
    <header className="top-bar">
      <div className="top-bar-inner">
        <span className="app-brand">
          <svg
            className="app-icon"
            width="22"
            height="22"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
            focusable="false"
          >
            <rect x="3" y="4" width="18" height="17" rx="2" />
            <path d="M3 9h18M8 2v4M16 2v4" />
          </svg>
          <span className="app-name">Room Booker</span>
        </span>
        <nav className="top-nav" aria-label="Main">
          {PAGES.map((page) => (
            <a
              key={page.id}
              href={page.path}
              className="top-nav-link"
              aria-current={currentPage === page.id ? "page" : undefined}
              onClick={(event) => follow(event, page)}
              data-testid={`top-bar-${page.id}-link`}
            >
              {page.label}
            </a>
          ))}
        </nav>
        <ApiBadge />
        {name && (
          <span className="user-name-area">
            <span className="user-name-label">Booking as</span>
            <span className="user-name" data-testid="top-bar-name">
              {name}
            </span>
            <button
              type="button"
              className="link-button"
              onClick={onChangeName}
              data-testid="top-bar-change-name-button"
            >
              Change
            </button>
          </span>
        )}
      </div>
    </header>
  );
}
