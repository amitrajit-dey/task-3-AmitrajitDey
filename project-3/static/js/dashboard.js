const API = "";  

function kw(s)  { return `<span class="kw">${s}</span>`; }
function tbl(s) { return `<span class="tbl">${s}</span>`; }
function val(s) { return `<span class="val">'${s}'</span>`; }

function setSQL(html) {
  document.getElementById("sqlLog").innerHTML = html;
}

function toast(msg, type = "success") {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.className = `show ${type}`;
  setTimeout(() => (t.className = ""), 2800);
}

function clearForm() {
  ["userId", "name", "email", "age"].forEach(
    (id) => (document.getElementById(id).value = "")
  );
  document.getElementById("role").value = "user";
}

function rolePill(r) {
  return `<span class="role-pill role-${r}">${r}</span>`;
}

function fmtDate(s) {
  return s ? s.slice(0, 10) : "—";
}

async function loadUsers() {
  setSQL(
    `${kw("SELECT")} * ${kw("FROM")} ${tbl("users")} ${kw("ORDER BY")} created_at ${kw("DESC")};`
  );

  const res   = await fetch(`${API}/users`);
  const users = await res.json();
  const tbody = document.getElementById("userTable");

  if (!users.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="empty">No users yet — create one!</td></tr>`;
  } else {
    tbody.innerHTML = users
      .map(
        (u) => `
      <tr>
        <td><code style="color:var(--muted);font-size:11px">#${u.id}</code></td>
        <td>${u.name}</td>
        <td style="color:var(--subtext);font-family:var(--mono);font-size:11px">${u.email}</td>
        <td>${u.age}</td>
        <td>${rolePill(u.role)}</td>
        <td style="color:var(--muted);font-family:var(--mono);font-size:11px">${fmtDate(u.created_at)}</td>
        <td>
          <button class="action-btn" onclick='loadEdit(${JSON.stringify(u)})'>Edit</button>
          <button class="action-btn del" onclick="deleteUser(${u.id})">Del</button>
        </td>
      </tr>`
      )
      .join("");
  }

  document.getElementById("statTotal").textContent  = users.length;
  document.getElementById("statAdmins").textContent = users.filter((u) => u.role === "admin").length;
  const ages = users.map((u) => u.age);
  document.getElementById("statAvgAge").textContent =
    ages.length ? Math.round(ages.reduce((a, b) => a + b, 0) / ages.length) : "—";
}

// ── CREATE — POST /users
async function submitCreate() {
  const name  = document.getElementById("name").value.trim();
  const email = document.getElementById("email").value.trim();
  const age   = parseInt(document.getElementById("age").value);
  const role  = document.getElementById("role").value;

  setSQL(
    `${kw("INSERT INTO")} ${tbl("users")} (name, email, age, role)<br>` +
    `${kw("VALUES")} (${val(name)}, ${val(email)}, ${val(age)}, ${val(role)});`
  );

  const res = await fetch(`${API}/users`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email, age, role }),
  });
  const data = await res.json();

  if (!res.ok) { toast(data.error, "error"); return; }
  toast(`✓ User '${data.name}' created (id: ${data.id})`);
  clearForm();
  loadUsers();
}

function loadEdit(u) {
  document.getElementById("userId").value = u.id;
  document.getElementById("name").value   = u.name;
  document.getElementById("email").value  = u.email;
  document.getElementById("age").value    = u.age;
  document.getElementById("role").value   = u.role;
  toast(`Editing user #${u.id} — make changes and click UPDATE`, "success");
}

async function submitUpdate() {
  const id = document.getElementById("userId").value;
  if (!id) { toast("Select a user to edit first (click Edit)", "error"); return; }

  const name  = document.getElementById("name").value.trim();
  const email = document.getElementById("email").value.trim();
  const age   = parseInt(document.getElementById("age").value);
  const role  = document.getElementById("role").value;

  setSQL(
    `${kw("UPDATE")} ${tbl("users")}<br>` +
    `${kw("SET")} name=${val(name)}, email=${val(email)}, age=${val(age)}, role=${val(role)}<br>` +
    `${kw("WHERE")} id = ${val(id)};`
  );

  const res = await fetch(`${API}/users/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email, age, role }),
  });
  const data = await res.json();

  if (!res.ok) { toast(data.error, "error"); return; }
  toast(`✓ User #${id} updated successfully`);
  clearForm();
  loadUsers();
}
async function deleteUser(id) {
  if (!confirm(`Delete user #${id}? This cannot be undone.`)) return;

  setSQL(
    `${kw("DELETE FROM")} ${tbl("users")} ${kw("WHERE")} id = ${val(id)};`
  );

  const res  = await fetch(`${API}/users/${id}`, { method: "DELETE" });
  const data = await res.json();

  if (!res.ok) { toast(data.error, "error"); return; }
  toast(`✓ ${data.message}`);
  loadUsers();
}

document.addEventListener("DOMContentLoaded", loadUsers);
