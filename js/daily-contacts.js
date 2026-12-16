let contactsList = [];

async function loadContacts() {
  const passcode = document.querySelector("#passcode").value;
  if (!passcode) return;

  try {
    const resp = await fetch("/api/contacts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ passcode }),
    });

    const contentType = resp.headers.get("content-type") || "";
    if (!resp.ok || !contentType.includes("application/json")) {
      const text = await resp.text();
      console.error("Non-JSON response:", resp.status, text);
      return;
    }

    const data = await resp.json();
    if (data.success) {
      contactsList = data.contacts || [];
    } else {
      console.error("Contacts API error:", data.error);
    }
  } catch (err) {
    console.error("Failed to load contacts:", err);
  }
}

function syncDate() {
  const mainDate = document.getElementById("date");
  const contactsDate = document.getElementById("contacts-date");
  if (mainDate && contactsDate && mainDate.value) {
    contactsDate.value = mainDate.value;
  }
}

function syncHiddenFields() {
  const passcodeEl = document.getElementById("passcode");
  const contactsPasscode = document.getElementById("contacts-passcode");
  if (passcodeEl && contactsPasscode) {
    contactsPasscode.value = passcodeEl.value;
  }
}

function createContactRow() {
  const row = document.createElement("div");
  row.className = "contact-row";
  row.style.marginBottom = "1rem";
  row.style.padding = "0.5rem";
  row.style.border = "1px solid #ddd";

  // Contact select
  const select = document.createElement("select");
  select.name = "contact_id";
  select.required = true;

  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = "-- Select contact --";
  select.appendChild(placeholder);

  contactsList.forEach(c => {
    const opt = document.createElement("option");
    opt.value = c.contact_id;
    opt.textContent = c.name;
    select.appendChild(opt);
  });

  // Method select
  const method = document.createElement("select");
  method.name = "method";
  method.required = true;

  const methodPlaceholder = document.createElement("option");
  methodPlaceholder.value = "";
  methodPlaceholder.textContent = "-- Method --";
  method.appendChild(methodPlaceholder);

  const methods = ["text", "email", "letter", "call", "meet", "event", "other"];
  methods.forEach(m => {
    const opt = document.createElement("option");
    opt.value = m;
    opt.textContent = m.charAt(0).toUpperCase() + m.slice(1);
    method.appendChild(opt);
  });

  // Notes
  const notes = document.createElement("input");
  notes.type = "text";
  notes.name = "notes";
  notes.placeholder = "Notes";

  // Remove button
  const removeBtn = document.createElement("button");
  removeBtn.type = "button";
  removeBtn.textContent = "Remove";
  removeBtn.onclick = () => row.remove();

  row.appendChild(select);
  row.appendChild(document.createElement("br"));
  row.appendChild(method);
  row.appendChild(document.createElement("br"));
  row.appendChild(notes);
  row.appendChild(document.createElement("br"));
  row.appendChild(removeBtn);

  return row;
}

document.addEventListener("DOMContentLoaded", () => {
  const addBtn = document.getElementById("add-contact-btn");
  const dateInput = document.getElementById("date");
  const passcodeInput = document.getElementById("passcode");

  // Initial sync
  syncDate();
  syncHiddenFields();

  // Keep contacts date in sync with main form date
  if (dateInput) {
    dateInput.addEventListener("change", syncDate);
  }

  // Keep passcode in sync
  if (passcodeInput) {
    passcodeInput.addEventListener("input", () => {
      syncHiddenFields();
      setTimeout(loadContacts, 300);
    });
  }

  // Add contact row button
  if (addBtn) {
    addBtn.addEventListener("click", () => {
      document.getElementById("contact-rows").appendChild(createContactRow());
    });
  }

  // Load contacts on page load if passcode is already filled
  loadContacts();
});
