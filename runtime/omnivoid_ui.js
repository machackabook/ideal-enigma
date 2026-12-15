const byId = id => document.getElementById(id);
const token = () => byId("token").value.trim();
const setStatus = message => { byId("status").textContent = message; };
const show = value => { byId("receipt").textContent = JSON.stringify(value, null, 2); };

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {
      Authorization: "Bearer " + token(),
      ...(options.headers || {})
    }
  });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || ("HTTP " + response.status));
  return payload;
}

function renderApps(apps) {
  const container = byId("apps");
  container.replaceChildren();
  if (!apps.length) {
    container.textContent = "No applications absorbed yet.";
    return;
  }
  for (const app of apps) {
    const item = document.createElement("article");
    item.className = "app";
    const title = document.createElement("strong");
    title.textContent = app.name + " · " + app.app_id;
    const meta = document.createElement("p");
    meta.className = "muted";
    meta.textContent = app.file_count + " files · " + app.expanded_bytes + " expanded bytes · SHA-256 " + app.archive_sha256;
    const languages = document.createElement("p");
    languages.className = "tag";
    languages.textContent = Object.keys(app.languages || {}).join(" · ") || "No recognized source languages";
    item.append(title, meta, languages);
    container.append(item);
  }
}

async function refreshApps() {
  const apps = await api("/api/apps");
  renderApps(apps);
  return apps;
}

async function absorb(file) {
  if (!file || !file.name.toLowerCase().endsWith(".zip")) {
    setStatus("Choose a ZIP archive.");
    return;
  }
  const appName = byId("app-name").value.trim() || file.name.replace(/\.zip$/i, "");
  const button = byId("choose");
  button.disabled = true;
  setStatus("Streaming " + file.name + " (" + file.size.toLocaleString() + " bytes)…");
  try {
    const result = await api("/api/absorb", {
      method: "POST",
      headers: {
        "Content-Type": "application/zip",
        "X-App-Name": appName
      },
      body: file
    });
    show(result);
    setStatus("Absorbed " + result.name + ". " + result.files.length + " files indexed; execution remains disabled until explicitly trusted.");
    await refreshApps();
  } catch (error) {
    show({error: error.message});
    setStatus("Absorption failed: " + error.message);
  } finally {
    button.disabled = false;
  }
}

const drop = byId("drop");
const fileInput = byId("file");
byId("choose").addEventListener("click", () => fileInput.click());
fileInput.addEventListener("change", () => absorb(fileInput.files[0]));
drop.addEventListener("click", event => {
  if (event.target.id !== "choose") fileInput.click();
});
drop.addEventListener("keydown", event => {
  if (event.key === "Enter" || event.key === " ") {
    event.preventDefault();
    fileInput.click();
  }
});
for (const eventName of ["dragenter", "dragover"]) {
  drop.addEventListener(eventName, event => {
    event.preventDefault();
    drop.classList.add("active");
  });
}
for (const eventName of ["dragleave", "drop"]) {
  drop.addEventListener(eventName, event => {
    event.preventDefault();
    drop.classList.remove("active");
  });
}
drop.addEventListener("drop", event => absorb(event.dataTransfer.files[0]));
byId("refresh").addEventListener("click", async () => {
  try {
    const apps = await refreshApps();
    setStatus("Registry refreshed: " + apps.length + " applications.");
  } catch (error) {
    setStatus("Registry unavailable: " + error.message);
  }
});
