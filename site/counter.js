// Counts one visit per browser session, then only reads the total on reloads.
(async () => {
  const status = document.getElementById("visits");
  let counted = false;
  try { counted = sessionStorage.getItem("counted") === "yes"; } catch {}

  try {
    const start = performance.now();
    const response = await fetch("/api/visits", { method: counted ? "GET" : "POST" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const { visits } = await response.json();
    const ms = Math.round(performance.now() - start);
    try { sessionStorage.setItem("counted", "yes"); } catch {}
    status.textContent =
      `${visits.toLocaleString("en-IN")} ${visits === 1 ? "visit" : "visits"} so far. ` +
      `That number took ${ms} ms to travel the red line and back.`;
  } catch {
    status.textContent = "The visit count isn't available right now. The rest of the page doesn't depend on it.";
  }
})();
