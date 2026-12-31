const analyzeButton = document.getElementById("analyze");

analyzeButton.addEventListener("click", async () => {
  const source = document.getElementById("source").value;
  analyzeButton.disabled = true;
  analyzeButton.textContent = "Analyzing...";

  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({source})
    });
    const result = await response.json();
    showTokens(result.tokens);
    showMessages(result);
  } catch (error) {
    document.getElementById("errors").innerHTML =
      '<p class="message error">Could not contact the Flask server.</p>';
  } finally {
    analyzeButton.disabled = false;
    analyzeButton.textContent = "Analyze program";
  }
});

function showTokens(tokens) {
  const body = document.getElementById("tokens");
  document.getElementById("token-count").textContent = `${tokens.length} tokens`;
  if (!tokens.length) {
    body.innerHTML = '<tr><td colspan="4" class="empty">No tokens found.</td></tr>';
    return;
  }
  body.innerHTML = tokens.map(t =>
    `<tr><td>${escapeHtml(t.value)}</td><td>${t.type}</td><td>${t.line}</td><td>${t.column}</td></tr>`
  ).join("");
}

function showMessages(result) {
  const area = document.getElementById("errors");
  const status = document.getElementById("status");
  const groups = [
    ["Lexical errors", result.lexical_errors],
    ["Syntax errors", result.syntax_errors],
    ["Semantic errors", result.semantic_errors]
  ];
  const messages = groups.flatMap(([title, items]) =>
    items.map(item => `<div class="message error"><strong>${title}:</strong> ${escapeHtml(item)}</div>`)
  );
  if (result.success) {
    status.textContent = "Success";
    area.innerHTML = '<div class="message success">No lexical, syntax, or semantic errors found.</div>';
  } else {
    status.textContent = "Errors found";
    area.innerHTML = messages.join("");
  }
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, ch => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"
  })[ch]);
}
