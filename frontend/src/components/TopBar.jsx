import ApiBadge from "./ApiBadge.jsx";

const PAGES = [
  { id: "rooms", path: "/", label: "Rooms" },
  { id: "book", path: "/book", label: "Book" },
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
      <span className="app-name">Room Booker</span>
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
    </header>
  );
}
