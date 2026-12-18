import { useEffect, useRef, useState } from "react";
import NameGate from "./components/NameGate.jsx";
import TopBar from "./components/TopBar.jsx";
import { loadName, saveName } from "./name.js";
import BookPage from "./pages/BookPage.jsx";
import DayPage from "./pages/DayPage.jsx";
import FindPage from "./pages/FindPage.jsx";
import MyBookingsPage from "./pages/MyBookingsPage.jsx";
import RoomsPage from "./pages/RoomsPage.jsx";

const PATHS = {
  rooms: "/",
  book: "/book",
  myBookings: "/my-bookings",
  day: "/day",
  find: "/find",
};
// Pages that book need the person's name first (BR5.2, BR8.1, BR11.2): no booking call
// without X-User. The Day view only reads, so it needs no name (Q3 = A).
const NEEDS_NAME = new Set(["book", "myBookings", "find"]);

function pageFromPath(pathname) {
  const found = Object.keys(PATHS).find((page) => PATHS[page] === pathname);
  return found ?? "rooms";
}

// Holds the person's name (sessionStorage via name.js) and the current page; shows the
// "Who are you?" form in place of a page that needs a name, or when Change is pressed.
export default function App() {
  const [page, setPage] = useState(() => pageFromPath(window.location.pathname));
  const [name, setName] = useState(loadName);
  const [isChangingName, setIsChangingName] = useState(false);
  const focusHeading = useRef(false);

  useEffect(() => {
    function followHistory() {
      setPage(pageFromPath(window.location.pathname));
    }
    window.addEventListener("popstate", followHistory);
    return () => window.removeEventListener("popstate", followHistory);
  }, []);

  const showNameGate = isChangingName || (NEEDS_NAME.has(page) && !name);

  useEffect(() => {
    if (focusHeading.current && !showNameGate) {
      focusHeading.current = false;
      document.querySelector("main h1")?.focus();
    }
  }, [showNameGate]);

  function navigate(nextPage) {
    if (window.location.pathname !== PATHS[nextPage]) {
      window.history.pushState({}, "", PATHS[nextPage]);
    }
    setIsChangingName(false);
    setPage(nextPage);
  }

  function handleSaveName(value) {
    setName(saveName(value));
    setIsChangingName(false);
    focusHeading.current = true;
  }

  let content;
  if (showNameGate) {
    content = <NameGate initialName={name} onSave={handleSaveName} />;
  } else if (page === "book") {
    content = <BookPage />;
  } else if (page === "myBookings") {
    content = <MyBookingsPage />;
  } else if (page === "day") {
    content = <DayPage />;
  } else if (page === "find") {
    content = <FindPage />;
  } else {
    content = <RoomsPage />;
  }

  return (
    <>
      <TopBar
        currentPage={page}
        onNavigate={navigate}
        name={showNameGate ? "" : name}
        onChangeName={() => setIsChangingName(true)}
      />
      {content}
    </>
  );
}
