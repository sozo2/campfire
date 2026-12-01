import { useRef, useState } from "react";
import AccountSection from "./components/AccountSection.jsx";
import TotalRow from "./components/TotalRow.jsx";

function parseIsoDate(value) {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
  if (!match) {
    return null;
  }

  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  const date = new Date(Date.UTC(year, month - 1, day));
  if (
    date.getUTCFullYear() !== year ||
    date.getUTCMonth() !== month - 1 ||
    date.getUTCDate() !== day
  ) {
    return null;
  }
  return date;
}

function validate(start, end) {
  const errors = { start: "", end: "", range: "" };

  if (!start.trim()) {
    errors.start = "Choose a start date.";
  } else if (!parseIsoDate(start)) {
    errors.start = "Choose a valid start date.";
  }

  if (!end.trim()) {
    errors.end = "Choose an end date.";
  } else if (!parseIsoDate(end)) {
    errors.end = "Choose a valid end date.";
  }

  const startDate = parseIsoDate(start);
  const endDate = parseIsoDate(end);
  if (startDate && endDate && startDate > endDate) {
    errors.range = "Start date must be on or before the end date.";
  }

  return errors;
}

function hasErrors(errors) {
  return Boolean(errors.start || errors.end || errors.range);
}

function describedBy(fieldErrorId, showField, showRange) {
  const ids = [];
  if (showField) {
    ids.push(fieldErrorId);
  }
  if (showRange) {
    ids.push("range-error");
  }
  return ids.length > 0 ? ids.join(" ") : undefined;
}

function errorMessage(body) {
  if (typeof body?.detail === "string") {
    return body.detail;
  }
  if (Array.isArray(body?.detail)) {
    const messages = body.detail.map((item) => item?.msg).filter(Boolean);
    if (messages.length > 0) {
      return messages.join(" ");
    }
  }
  return "The income statement could not be loaded.";
}

function formatPeriodDate(value) {
  const [year, month, day] = value.split("-").map(Number);
  return new Date(Date.UTC(year, month - 1, day)).toLocaleDateString("en-US", {
    timeZone: "UTC",
    month: "long",
    day: "numeric",
    year: "numeric",
  });
}

export default function App() {
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const [touched, setTouched] = useState({ start: false, end: false });
  const [submitted, setSubmitted] = useState(false);
  const [statement, setStatement] = useState(null);
  const [period, setPeriod] = useState(null);
  const [serverError, setServerError] = useState("");
  const [loading, setLoading] = useState(false);
  const requestSeq = useRef(0);

  const errors = validate(start, end);
  const showStartError = (touched.start || submitted) && errors.start;
  const showEndError = (touched.end || submitted) && errors.end;
  const showRangeError = (submitted || (touched.start && touched.end)) && errors.range;

  function touch(field) {
    setTouched((current) => ({ ...current, [field]: true }));
  }

  async function onSubmit(event) {
    event.preventDefault();
    setSubmitted(true);
    setServerError("");

    if (hasErrors(errors)) {
      return;
    }

    const seq = ++requestSeq.current;
    setLoading(true);
    try {
      const params = new URLSearchParams({ start, end });
      const response = await fetch(`/api/income-statement?${params}`);
      const body = await response.json();
      if (seq !== requestSeq.current) {
        return;
      }
      if (!response.ok) {
        throw new Error(errorMessage(body));
      }
      setStatement(body);
      setPeriod({ start, end });
    } catch (error) {
      if (seq !== requestSeq.current) {
        return;
      }
      setStatement(null);
      setPeriod(null);
      setServerError(
        error instanceof Error
          ? error.message
          : "The income statement could not be loaded.",
      );
    } finally {
      if (seq === requestSeq.current) {
        setLoading(false);
      }
    }
  }

  return (
    <main>
      <h1>Campfire</h1>

      <form onSubmit={onSubmit} noValidate>
        <div className="dates">
          <div>
            <label htmlFor="start">Start date</label>
            <input
              id="start"
              name="start"
              type="date"
              value={start}
              max={end || undefined}
              aria-invalid={Boolean(showStartError || showRangeError)}
              aria-describedby={describedBy("start-error", showStartError, showRangeError)}
              onBlur={() => touch("start")}
              onChange={(event) => setStart(event.target.value)}
            />
            {showStartError ? (
              <p id="start-error" className="error" role="alert">
                {errors.start}
              </p>
            ) : null}
          </div>
          <div>
            <label htmlFor="end">End date</label>
            <input
              id="end"
              name="end"
              type="date"
              value={end}
              min={start || undefined}
              aria-invalid={Boolean(showEndError || showRangeError)}
              aria-describedby={describedBy("end-error", showEndError, showRangeError)}
              onBlur={() => touch("end")}
              onChange={(event) => setEnd(event.target.value)}
            />
            {showEndError ? (
              <p id="end-error" className="error" role="alert">
                {errors.end}
              </p>
            ) : null}
          </div>
        </div>
        {showRangeError ? (
          <p id="range-error" className="error" role="alert">
            {errors.range}
          </p>
        ) : null}
        <button type="submit" disabled={loading}>
          {loading ? "Loading…" : "Generate statement"}
        </button>
      </form>

      {serverError ? (
        <p className="error" role="alert">
          {serverError}
        </p>
      ) : null}

      {statement && period ? (
        <table className="statement">
          <caption>
            <span className="company">{statement.company}</span>
            <span className="title">Income statement</span>
            <span>
              {formatPeriodDate(period.start)} – {formatPeriodDate(period.end)}
            </span>
            <span>{statement.currency}</span>
          </caption>
          <tbody>
            <AccountSection title="Revenue" section={statement.revenue} />
            <AccountSection
              title="Cost of goods sold"
              section={statement.cost_of_goods_sold}
            />
            <TotalRow label="Gross profit" amount={statement.gross_profit} />
            <AccountSection
              title="Operating expenses"
              section={statement.operating_expenses}
            />
            <TotalRow label="Operating income" amount={statement.operating_income} />
            <AccountSection title="Other income" section={statement.other_income} />
            <TotalRow label="Net income" amount={statement.net_income} net />
          </tbody>
        </table>
      ) : null}
    </main>
  );
}
