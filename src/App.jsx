
import { useEffect, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";

const modules = {
  Students: {
    endpoint: "/api/students",
    key: "student_id",
    prefix: "STU",
    fields: [
      { name: "student_id", label: "Student ID" },
      { name: "name", label: "Student Name" },
      { name: "email", label: "Email", type: "email" },
      { name: "course", label: "Course" },
    ],
    columns: ["student_id", "name", "email", "course"],
  },
  Faculty: {
    endpoint: "/api/faculty",
    key: "faculty_id",
    prefix: "FAC",
    fields: [
      { name: "faculty_id", label: "Faculty ID" },
      { name: "name", label: "Faculty Name" },
      { name: "email", label: "Email", type: "email" },
      { name: "department", label: "Department" },
      { name: "designation", label: "Designation" },
      { name: "phone", label: "Phone" },
    ],
    columns: [
      "faculty_id", "name", "email", "department", "designation", "phone",
    ],
  },
  Attendance: {
    endpoint: "/api/attendance",
    key: "id",
    fields: [
      { name: "student_id", label: "Student ID" },
      { name: "attendance_date", label: "Attendance Date", type: "date" },
      {
        name: "status",
        label: "Status",
        type: "select",
        options: ["Present", "Absent", "Late"],
      },
    ],
    columns: [
      "id", "student_id", "student_name", "attendance_date", "status",
    ],
  },
  Courses: {
    endpoint: "/api/courses",
    key: "course_code",
    prefix: "CRS",
    fields: [
      { name: "course_code", label: "Course Code" },
      { name: "course_name", label: "Course Name" },
      { name: "department", label: "Department" },
      { name: "duration", label: "Duration" },
      { name: "description", label: "Description" },
    ],
    columns: [
      "course_code", "course_name", "department", "duration", "description",
    ],
  },
  Departments: {
    endpoint: "/api/departments",
    key: "department_code",
    prefix: "DEP",
    fields: [
      { name: "department_code", label: "Department Code" },
      { name: "department_name", label: "Department Name" },
      { name: "head_of_department", label: "Head of Department" },
      { name: "description", label: "Description" },
    ],
    columns: [
      "department_code", "department_name", "head_of_department", "description",
    ],
  },
  Examinations: {
    endpoint: "/api/examinations",
    key: "exam_code",
    prefix: "EXM",
    fields: [
      { name: "exam_code", label: "Examination Code" },
      { name: "exam_name", label: "Examination Name" },
      { name: "course", label: "Course" },
      { name: "exam_date", label: "Examination Date", type: "date" },
      { name: "total_marks", label: "Total Marks", type: "number" },
    ],
    columns: [
      "exam_code", "exam_name", "course", "exam_date", "total_marks",
    ],
  },
  Results: {
    endpoint: "/api/results",
    key: "id",
    fields: [
      { name: "exam_code", label: "Examination Code" },
      { name: "student_id", label: "Student ID" },
      { name: "marks_obtained", label: "Marks Obtained", type: "number" },
    ],
    columns: [
      "id", "exam_code", "exam_name", "student_id",
      "student_name", "marks_obtained", "total_marks", "percentage", "grade",
    ],
  },
};

const emptyForm = (fields) =>
  Object.fromEntries(fields.map((field) => [field.name, ""]));

function getNextCode(records, prefix, key) {
  const highest = records.reduce((max, item) => {
    const match = String(item[key] || "").match(/(\d+)$/);
    return match ? Math.max(max, Number(match[1])) : max;
  }, 0);

  return `${prefix}${String(highest + 1).padStart(3, "0")}`;
}

function Dashboard({ counts, onNavigate }) {
  const stats = [
    ["Total Students", counts.Students, "users"],
    ["Total Faculty", counts.Faculty, "user"],
    ["Courses", counts.Courses, "book"],
    ["Departments", counts.Departments, "building"],
    ["Attendance Records", counts.Attendance, "calendar"],
    ["Examinations", counts.Examinations, "file"],
    ["Results", counts.Results, "award"],
  ];

  return (
    <>
      <div className="welcome">
        <h1>Welcome to College Management System</h1>
        <p>Manage your college operations from one central dashboard.</p>
      </div>

      <div className="stats">
        {stats.map(([label, value]) => (
          <div className="stat-card" key={label}>
            <h3>{label}</h3>
            <h1>{value}</h1>
            <p>Records in database</p>
          </div>
        ))}
      </div>

      <div className="content-card">
        <h2>Quick Access</h2>
        <p>Choose a module to manage your college records.</p>
        <div className="quick-links">
          {Object.keys(modules).map((name) => (
            <button
              className="add-button"
              key={name}
              onClick={() => onNavigate(name)}
            >
              {name}
            </button>
          ))}
        </div>
      </div>
    </>
  );
}

function ManagementPage({ name, records, refresh, notify }) {
  const config = modules[name];
  const [form, setForm] = useState(() => emptyForm(config.fields));
  const [editing, setEditing] = useState(null);
  const [search, setSearch] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setForm(emptyForm(config.fields));
    setEditing(null);
    setSearch("");
    setShowForm(false);
  }, [name]);

  function startAdd() {
    const newForm = emptyForm(config.fields);

    if (config.prefix) {
      newForm[config.key] = getNextCode(records, config.prefix, config.key);
    }

    setForm(newForm);
    setEditing(null);
    setShowForm(true);
  }

  function startEdit(record) {
    const updatedForm = emptyForm(config.fields);

    config.fields.forEach((field) => {
      updatedForm[field.name] = record[field.name] ?? "";
    });

    setForm(updatedForm);
    setEditing(record[config.key]);
    setShowForm(true);
  }

  async function saveRecord(event) {
    event.preventDefault();
    setLoading(true);

    try {
      const payload = { ...form };

      if (name === "Examinations" || name === "Results") {
        if (payload.total_marks !== undefined) {
          payload.total_marks = Number(payload.total_marks);
        }
        if (payload.marks_obtained !== undefined) {
          payload.marks_obtained = Number(payload.marks_obtained);
        }
      }

      const url = editing !== null
        ? `${API}${config.endpoint}/${encodeURIComponent(editing)}`
        : `${API}${config.endpoint}`;

      const response = await fetch(url, {
        method: editing !== null ? "PUT" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to save record");
      }

      notify(data.message || "Record saved successfully!");
      setShowForm(false);
      setEditing(null);
      setForm(emptyForm(config.fields));
      await refresh();
    } catch (error) {
      notify(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function deleteRecord(record) {
    if (!window.confirm("Are you sure you want to delete this record?")) {
      return;
    }

    try {
      const id = record[config.key];
      const response = await fetch(
        `${API}${config.endpoint}/${encodeURIComponent(id)}`,
        { method: "DELETE" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to delete record");
      }

      notify(data.message || "Record deleted successfully!");
      await refresh();
    } catch (error) {
      notify(error.message);
    }
  }

  const filteredRecords = records.filter((record) =>
    Object.values(record).some((value) =>
      String(value ?? "").toLowerCase().includes(search.toLowerCase())
    )
  );

  function formatColumn(column) {
    return column
      .replaceAll("_", " ")
      .replace(/\b\w/g, (letter) => letter.toUpperCase());
  }

  return (
    <div className="student-section">
      <div className="student-heading">
        <div>
          <h2>{name} Management</h2>
          <p>Manage, search, edit and maintain {name.toLowerCase()} records.</p>
        </div>

        <button className="add-button" onClick={startAdd}>
          + Add {name === "Results" ? "Result" : name === "Examinations" ? "Examination" : name === "Attendance" ? "Attendance" : name.slice(0, -1)}
        </button>
      </div>

      {showForm && (
        <form className="student-form" onSubmit={saveRecord}>
          <h3>{editing !== null ? "Edit" : "Add"} {name} Record</h3>

          {config.fields.map((field) => (
            <label className="field-group" key={field.name}>
              <span>{field.label}</span>

              {field.type === "select" ? (
                <select
                  value={form[field.name]}
                  onChange={(event) =>
                    setForm({ ...form, [field.name]: event.target.value })
                  }
                  required
                >
                  <option value="">Select {field.label}</option>
                  {field.options.map((option) => (
                    <option key={option} value={option}>{option}</option>
                  ))}
                </select>
              ) : (
                <input
                  type={field.type || "text"}
                  value={form[field.name]}
                  onChange={(event) =>
                    setForm({ ...form, [field.name]: event.target.value })
                  }
                  placeholder={field.label}
                  required={field.name !== "description"}
                  readOnly={field.name === config.key}
                  min={field.type === "number" ? "0" : undefined}
                  step={field.type === "number" ? "any" : undefined}
                />
              )}
            </label>
          ))}

          <div className="form-actions">
            <button className="add-button" type="submit" disabled={loading}>
              {loading ? "Saving..." : editing !== null ? "Update Record" : "Save Record"}
            </button>

            <button
              className="cancel-button"
              type="button"
              onClick={() => {
                setShowForm(false);
                setEditing(null);
              }}
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      <input
        className="search-input"
        type="text"
        placeholder={`Search ${name.toLowerCase()} records...`}
        value={search}
        onChange={(event) => setSearch(event.target.value)}
      />

      <div className="table-container">
        <table>
          <thead>
            <tr>
              {config.columns.map((column) => (
                <th key={column}>{formatColumn(column)}</th>
              ))}
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            {filteredRecords.length === 0 ? (
              <tr>
                <td colSpan={config.columns.length + 1} className="empty-message">
                  No {name.toLowerCase()} records found.
                </td>
              </tr>
            ) : (
              filteredRecords.map((record) => (
                <tr key={record[config.key]}>
                  {config.columns.map((column) => (
                    <td key={column}>
                      {record[column] ?? "—"}
                      {column === "percentage" && record[column] !== undefined ? "%" : ""}
                    </td>
                  ))}

                  <td className="action-buttons">
                    <button
                      className="edit-button"
                      onClick={() => startEdit(record)}
                    >
                      Edit
                    </button>
                    <button
                      className="delete-button"
                      onClick={() => deleteRecord(record)}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <p className="student-count">
        Total records: {filteredRecords.length}
      </p>
    </div>
  );
}

function App() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [data, setData] = useState({
    Students: [],
    Faculty: [],
    Attendance: [],
    Courses: [],
    Departments: [],
    Examinations: [],
    Results: [],
  });
  const [message, setMessage] = useState("");

  async function refreshAll() {
    const entries = await Promise.all(
      Object.entries(modules).map(async ([name, config]) => {
        const response = await fetch(`${API}${config.endpoint}`);

        if (!response.ok) {
          throw new Error(`Could not load ${name}`);
        }

        return [name, await response.json()];
      })
    );

    setData(Object.fromEntries(entries));
  }

  useEffect(() => {
    refreshAll().catch((error) => setMessage(error.message));
  }, []);

  function notify(text) {
    setMessage(text);
    window.setTimeout(() => setMessage(""), 4000);
  }

  const counts = Object.fromEntries(
    Object.entries(data).map(([name, records]) => [name, records.length])
  );

  const navigation = [
    "Dashboard",
    "Students",
    "Faculty",
    "Attendance",
    "Examinations",
    "Results",
    "Courses",
    "Departments",
  ];

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>NOVA<span>COLLEGE</span></h2>
        <p className="menu-title">MAIN MENU</p>

        <nav>
          {navigation.map((item) => (
            <button
              key={item}
              className={activePage === item ? "active" : ""}
              onClick={() => setActivePage(item)}
            >
              {item === "Dashboard" ? "▦ " : "• "}
              {item}
            </button>
          ))}
        </nav>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h2>{activePage === "Dashboard" ? "Dashboard" : `${activePage} Management`}</h2>
            <p>College Management System</p>
          </div>

          <div className="admin">
            <div className="avatar">A</div>
            <span>Administrator</span>
          </div>
        </header>

        {message && <p className="status-message">{message}</p>}

        {activePage === "Dashboard" ? (
          <Dashboard counts={counts} onNavigate={setActivePage} />
        ) : (
          <ManagementPage
            key={activePage}
            name={activePage}
            records={data[activePage] || []}
            refresh={refreshAll}
            notify={notify}
          />
        )}
      </main>
    </div>
  );
}

export default App;
