const conversation = document.querySelector("#conversation");
const form = document.querySelector("#ask");
const questionInput = document.querySelector("#question");
const roleSelect = document.querySelector("#role");
const retrievalModeSelect = document.querySelector("#retrieval-mode");
const statusMessage = document.querySelector("#status");
const policiesPanel = document.querySelector("#policies");

const METRICS_UNAVAILABLE = "Available in Week 4.";
const EVALUATION_UNAVAILABLE = "Available in Week 5.";

function escapeHtml(value) {
  const replacements = {
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    "'": "&#39;",
    '"': "&quot;",
  };

  return String(value).replace(/[&<>'"]/g, (character) => replacements[character]);
}

async function loadOptionalPanel(path, selector, fallbackMessage) {
  const response = await fetch(path);
  const panel = document.querySelector(selector);

  panel.textContent = response.ok
    ? JSON.stringify(await response.json(), null, 2)
    : fallbackMessage;
}

async function refreshOptionalPanels() {
  await Promise.all([
    loadOptionalPanel("/api/metrics", "#metrics", METRICS_UNAVAILABLE),
    loadOptionalPanel("/api/evaluate", "#evaluation", EVALUATION_UNAVAILABLE),
  ]);
}

function renderPolicies(policies) {
  policiesPanel.innerHTML = policies
    .map(
      (policy) => `
        <article>
          <h3>${escapeHtml(policy.title)}</h3>
          <p>
            ${escapeHtml(policy.owner)}
            - Updated ${escapeHtml(policy.updated)}
          </p>
        </article>
      `,
    )
    .join("");
}

function addUserMessage(text) {
  conversation.insertAdjacentHTML(
    "beforeend",
    `<article class="user"><p>${escapeHtml(text)}</p></article>`,
  );
}

function addAssistantPlaceholder() {
  const message = document.createElement("article");

  message.className = "assistant";
  message.textContent = "Checking approved policy passages...";
  conversation.append(message);

  return message;
}

function renderCitations(citations = []) {
  if (citations.length === 0) {
    return "";
  }

  const citationItems = citations
    .map(
      (citation) => `
        <li>
          ${escapeHtml(citation.policy)} -
          ${escapeHtml(citation.section)}
          <span>Updated ${escapeHtml(citation.updated)}</span>
        </li>
      `,
    )
    .join("");

  return `<ul class="citations">${citationItems}</ul>`;
}

function renderAssistantResponse(message, data) {
  const citations = renderCitations(data.citations);

  message.innerHTML = `
    <p>${escapeHtml(data.answer)}</p>
    ${citations}
  `;
}

async function askQuestion(question, role, retrievalMode) {
  const response = await fetch("/api/chat", {
    method: "POST",
    headers: {
      "content-type": "application/json",
      "X-Demo-Role": role,
    },
    body: JSON.stringify({ question, role, retrieval_mode: retrievalMode }),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error);
  }

  return data;
}

async function loadPage() {
  const [response, modesResponse] = await Promise.all([
    fetch("/api/policies"),
    fetch("/api/retrieval-modes"),
  ]);
  const data = await response.json();
  const modes = (await modesResponse.json()).modes;

  renderPolicies(data.policies);
  retrievalModeSelect.innerHTML = modes
    .map((mode) => `<option value="${escapeHtml(mode.id)}" ${mode.configured ? "" : "disabled"}>${escapeHtml(mode.label)}${mode.configured ? "" : " (configure AWS)"}</option>`)
    .join("");
  statusMessage.textContent = "Policy documents loaded";

  await refreshOptionalPanels();
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const text = questionInput.value.trim();

  if (!text) {
    return;
  }

  addUserMessage(text);
  questionInput.value = "";

  const assistantMessage = addAssistantPlaceholder();

  try {
    const data = await askQuestion(text, roleSelect.value, retrievalModeSelect.value);

    renderAssistantResponse(assistantMessage, data);
    await refreshOptionalPanels();
  } catch (error) {
    assistantMessage.textContent = error.message;
  }
});

loadPage().catch(() => {
  statusMessage.textContent = "Unable to load policy documents";
});
