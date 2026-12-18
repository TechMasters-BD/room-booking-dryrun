import { useEffect, useRef, useState } from "react";
import { NAME_MAX_LENGTH } from "../name.js";

const NAME_REQUIRED = "Please enter your name.";
const NAME_TOO_LONG = `Your name must be at most ${NAME_MAX_LENGTH} characters.`;

function nameProblem(name) {
  const trimmed = name.trim();
  if (!trimmed) return NAME_REQUIRED;
  if (trimmed.length > NAME_MAX_LENGTH) return NAME_TOO_LONG;
  return null;
}

// M1 "Who are you?" (BR5.1): asks for the person's name; onSave gets it trimmed.
export default function NameGate({ initialName = "", onSave }) {
  const [name, setName] = useState(initialName);
  const [problem, setProblem] = useState(null);
  const field = useRef(null);

  useEffect(() => {
    field.current?.focus();
  }, []);

  function handleSubmit(event) {
    event.preventDefault();
    const found = nameProblem(name);
    setProblem(found);
    if (found) {
      field.current?.focus();
      return;
    }
    onSave(name.trim());
  }

  return (
    <main className="page name-gate">
      <h1>Who are you?</h1>
      <form className="name-form" onSubmit={handleSubmit} noValidate data-testid="name-form">
        <div className="field">
          <label htmlFor="name">Your name</label>
          <input
            id="name"
            ref={field}
            type="text"
            value={name}
            onChange={(event) => setName(event.target.value)}
            aria-describedby={problem ? "name-hint name-problem" : "name-hint"}
            aria-invalid={problem ? "true" : undefined}
            data-testid="name-form-input"
          />
          <p id="name-hint" className="hint">
            Your name is shown on your bookings.
          </p>
          {problem && (
            <p id="name-problem" className="message message-error" role="alert">
              <span aria-hidden="true">! </span>
              {problem}
            </p>
          )}
        </div>
        <button type="submit" data-testid="name-form-submit-button">
          Continue
        </button>
      </form>
    </main>
  );
}
