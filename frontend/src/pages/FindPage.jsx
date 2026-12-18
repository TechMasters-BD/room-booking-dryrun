import RoomFinder from "../components/RoomFinder.jsx";

// M6 (US4.2): find a room that fits the group and book it. Shown after the name form
// (App keeps this page behind NameGate, Q3 = A), so the booking carries X-User.
export default function FindPage() {
  return (
    <main className="page">
      <h1 tabIndex={-1}>Find a room</h1>
      <RoomFinder />
    </main>
  );
}
