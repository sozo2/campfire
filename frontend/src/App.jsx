import { useEffect, useState } from "react";

export default function App() {
  const [status, setStatus] = useState("checking");

  useEffect(() => {
    fetch("/api/health")
      .then((response) => {
        if (!response.ok) {
          throw new Error("unhealthy");
        }
        return response.json();
      })
      .then((data) => setStatus(data.status))
      .catch(() => setStatus("unreachable"));
  }, []);

  return (
    <main>
      <h1>Campfire</h1>
      <p>API status: {status}</p>
    </main>
  );
}
