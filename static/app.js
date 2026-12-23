/* UIT SQL Judge Frontend Controller */

const SNIPPETS = {
  create_table: `CREATE TABLE TenBang (\n    MaKhoa char(5) NOT NULL PRIMARY KEY,\n    TenCot nvarchar(50) NULL,\n    MaThamChieu char(5) NULL,\n    CONSTRAINT FK_TenBang_BangCha FOREIGN KEY (MaThamChieu) REFERENCES BangCha(MaCha)\n);`,
  check: `ALTER TABLE Ten_Bang\nADD CONSTRAINT CK_TenRangBuoc CHECK (...);`,
  trigger: `CREATE TRIGGER TRG_Ten\nON Ten_Bang\nFOR INSERT\nAS\nBEGIN\n    -- Viết câu lệnh xử lý tại đây\nEND;`,
  not_exists: `SELECT DISTINCT ...\nFROM BangChinh a\nWHERE ...\n  AND NOT EXISTS (\n      SELECT 1\n      FROM BangPhu b\n      WHERE b.Khoa = a.Khoa\n        AND ...\n  );`,
  left_join: `SELECT a.Ma, a.Ten, COUNT(t.MaDem) AS SoLuong\nFROM BangGoc a\nLEFT JOIN (\n    SELECT b.Ma, b.MaDem\n    FROM BangPhu b\n    WHERE ...\n) t ON a.Ma = t.Ma\nGROUP BY a.Ma, a.Ten;`,
  top_ties: `SELECT a.Ma, a.Ten\nFROM BangGoc a\nJOIN ...\nWHERE a.Ma IN (\n    SELECT TOP 1 WITH TIES Ma\n    FROM BangDem\n    GROUP BY Ma\n    ORDER BY COUNT(*) DESC\n)\nGROUP BY a.Ma, a.Ten\nHAVING SUM(...) > ...;`,
};

const state = {
  exams: [],
  currentExamId: null,
  currentQuestionId: null,
  schemaCache: {},
  activeDataTable: null,
  resultsByKey: {}, // { `${examId}:${qId}`: { passed, score } }
  timerSeconds: 75 * 60,
  timerInterval: null,
  isRunning: false,
};

const els = {
  dbStatusText: document.getElementById("dbStatusText"),
  examSelect: document.getElementById("examSelect"),
  examScoreValue: document.getElementById("examScoreValue"),
  timerDisplay: document.getElementById("timerDisplay"),
  timerToggleBtn: document.getElementById("timerToggleBtn"),
  timerResetBtn: document.getElementById("timerResetBtn"),
  resetDbBtn: document.getElementById("resetDbBtn"),
  themeToggleBtn: document.getElementById("themeToggleBtn"),

  questionStrip: document.getElementById("questionStrip"),
  examBanner: document.getElementById("examBanner"),
  qTitle: document.getElementById("qTitle"),
  qTypeBadge: document.getElementById("qTypeBadge"),
  qHardBadge: document.getElementById("qHardBadge"),
  qPointBadge: document.getElementById("qPointBadge"),
  qPrompt: document.getElementById("qPrompt"),
  openSchemaTabBtn: document.getElementById("openSchemaTabBtn"),
  toggleHintBtn: document.getElementById("toggleHintBtn"),
  toggleSolutionBtn: document.getElementById("toggleSolutionBtn"),
  hintBox: document.getElementById("hintBox"),
  qHint: document.getElementById("qHint"),
  solutionBox: document.getElementById("solutionBox"),
  qSolution: document.getElementById("qSolution"),
  copySolutionBtn: document.getElementById("copySolutionBtn"),

  schemaDbChip: document.getElementById("schemaDbChip"),
  schemaTableBody: document.getElementById("schemaTableBody"),
  dataTablePills: document.getElementById("dataTablePills"),
  liveDataWrap: document.getElementById("liveDataWrap"),
  refreshDataBtn: document.getElementById("refreshDataBtn"),

  sqlEditor: document.getElementById("sqlEditor"),
  editorGutter: document.getElementById("editorGutter"),
  clearEditorBtn: document.getElementById("clearEditorBtn"),
  runBtn: document.getElementById("runBtn"),
  gradeBtn: document.getElementById("gradeBtn"),

  resultPlaceholder: document.getElementById("resultPlaceholder"),
  resultBody: document.getElementById("resultBody"),
  resultStatus: document.getElementById("resultStatus"),
  statusIcon: document.getElementById("statusIcon"),
  statusTitle: document.getElementById("statusTitle"),
  statusSub: document.getElementById("statusSub"),
  statusScore: document.getElementById("statusScore"),
  warningsBox: document.getElementById("warningsBox"),
  diagnosticsBox: document.getElementById("diagnosticsBox"),
  sqlErrorBox: document.getElementById("sqlErrorBox"),
  testCasesWrap: document.getElementById("testCasesWrap"),
  testCasesList: document.getElementById("testCasesList"),
  tablesOutput: document.getElementById("tablesOutput"),
  expectedTabBtn: document.getElementById("expectedTabBtn"),
  studentCountBadge: document.getElementById("studentCountBadge"),
  expectedCountBadge: document.getElementById("expectedCountBadge"),
  outStudent: document.getElementById("out-student"),
  outExpected: document.getElementById("out-expected"),
  acPopup: document.getElementById("acPopup"),
  toast: document.getElementById("toast"),
};

let sqlAutocomplete = null;

function showToast(msg) {
  els.toast.textContent = msg;
  els.toast.classList.remove("hidden");
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => els.toast.classList.add("hidden"), 2500);
}

function getCurrentExam() {
  return state.exams.find((e) => e.id === state.currentExamId) || null;
}

function getCurrentQuestion() {
  const exam = getCurrentExam();
  if (!exam) return null;
  return exam.questions.find((q) => q.id === state.currentQuestionId) || null;
}

function codeStorageKey(examId, qId) {
  return `uit_sql_code:${examId}:${qId}`;
}

function loadSavedProgress() {
  try {
    const raw = localStorage.getItem("uit_sql_progress");
    if (raw) state.resultsByKey = JSON.parse(raw);
  } catch (_) {}
}

function saveProgress() {
  try {
    localStorage.setItem("uit_sql_progress", JSON.stringify(state.resultsByKey));
  } catch (_) {}
}

function updateGutter() {
  const lines = els.sqlEditor.value.split("\n").length;
  let text = "";
  for (let i = 1; i <= lines; i++) {
    text += i + (i < lines ? "\n" : "");
  }
  els.editorGutter.textContent = text;
  els.editorGutter.scrollTop = els.sqlEditor.scrollTop;
}

function ensureCaretVisible(ta) {
  const cs =
    typeof window !== "undefined" && window.getComputedStyle
      ? window.getComputedStyle(ta)
      : {};
  const lineHeight =
    parseFloat(cs.lineHeight) || (parseFloat(cs.fontSize) || 13.5) * 1.5 || 20.25;
  const padTop = parseFloat(cs.paddingTop) || 12;
  const padBottom = parseFloat(cs.paddingBottom) || 12;

  const lineIndex = ta.value.slice(0, ta.selectionStart).split("\n").length - 1;
  const caretTop = padTop + lineIndex * lineHeight;
  const caretBottom = caretTop + lineHeight + padBottom;

  if (ta.clientHeight > 0) {
    if (caretBottom > ta.scrollTop + ta.clientHeight) {
      ta.scrollTop = caretBottom - ta.clientHeight;
    } else if (caretTop < ta.scrollTop + padTop) {
      ta.scrollTop = Math.max(0, caretTop - padTop);
    }
  }

  const lineStart = ta.value.lastIndexOf("\n", ta.selectionStart - 1) + 1;
  const col = ta.selectionStart - lineStart;
  if (col <= 16 && ta.scrollLeft > 0) {
    ta.scrollLeft = 0;
  }

  if (els && els.editorGutter) {
    els.editorGutter.scrollTop = ta.scrollTop;
  }
}

function insertAtCursor(text) {
  const ta = els.sqlEditor;
  const start = ta.selectionStart;
  const end = ta.selectionEnd;
  const val = ta.value;
  ta.value = val.slice(0, start) + text + val.slice(end);
  ta.selectionStart = ta.selectionEnd = start + text.length;
  ta.focus();
  saveCurrentCode();
  updateGutter();
  ensureCaretVisible(ta);
}

function stripSqlStringsAndComments(sql) {
  const out = [];
  let inSingleQuote = false;
  let inLineComment = false;
  let inBlockComment = false;

  for (let i = 0; i < sql.length; i++) {
    const ch = sql[i];
    const next = i + 1 < sql.length ? sql[i + 1] : "";

    if (inLineComment) {
      if (ch === "\n") {
        inLineComment = false;
        out.push("\n");
      } else {
        out.push(" ");
      }
      continue;
    }

    if (inBlockComment) {
      if (ch === "*" && next === "/") {
        inBlockComment = false;
        out.push(" ", " ");
        i += 1;
      } else {
        out.push(ch === "\n" ? "\n" : " ");
      }
      continue;
    }

    if (inSingleQuote) {
      if (ch === "'" && next === "'") {
        out.push(" ", " ");
        i += 1;
      } else if (ch === "'") {
        inSingleQuote = false;
        out.push(" ");
      } else {
        out.push(ch === "\n" ? "\n" : " ");
      }
      continue;
    }

    if (ch === "-" && next === "-") {
      inLineComment = true;
      out.push(" ", " ");
      i += 1;
      continue;
    }
    if (ch === "/" && next === "*") {
      inBlockComment = true;
      out.push(" ", " ");
      i += 1;
      continue;
    }
    if (ch === "'") {
      inSingleQuote = true;
      out.push(" ");
      continue;
    }
    out.push(ch);
  }

  return out.join("");
}

function countChar(str, targetCh) {
  let count = 0;
  for (let i = 0; i < str.length; i++) {
    if (str[i] === targetCh) count += 1;
  }
  return count;
}

function hasUnclosedBegin(sql) {
  const cleaned = stripSqlStringsAndComments(sql);
  const opens = (cleaned.match(/\b(?:BEGIN|CASE)\b/gi) || []).length;
  const closes = (cleaned.match(/\bEND\b/gi) || []).length;
  return opens > closes;
}

function handleSmartEnter() {
  const ta = els.sqlEditor;
  const val = ta.value;
  const start = ta.selectionStart;
  const end = ta.selectionEnd;
  const lineStart = val.lastIndexOf("\n", start - 1) + 1;
  const currentLine = val.slice(lineStart, start);
  const leading = (currentLine.match(/^[ \t]*/) || [""])[0];
  const trimmed = currentLine.trimEnd();
  const endsWithBegin = /\bBEGIN$/i.test(trimmed);
  const needsIndent = trimmed.endsWith("(") || endsWithBegin;
  const nextIndent = leading + (needsIndent ? "    " : "");

  const prevScrollTop = ta.scrollTop;
  const prevScrollLeft = ta.scrollLeft;

  let insertText = "\n" + nextIndent;
  if (trimmed.endsWith("(") && val.slice(end).trimStart().startsWith(")")) {
    insertText = "\n" + nextIndent + "\n" + leading;
  } else if (endsWithBegin && hasUnclosedBegin(val)) {
    const endKw = /\bbegin$/.test(trimmed) ? "end" : "END";
    insertText = "\n" + nextIndent + "\n" + leading + endKw;
  }

  ta.value = val.slice(0, start) + insertText + val.slice(end);
  const nextCaret = start + 1 + nextIndent.length;
  ta.selectionStart = ta.selectionEnd = nextCaret;
  ta.scrollTop = prevScrollTop;
  ta.scrollLeft = prevScrollLeft;
  saveCurrentCode();
  updateGutter();
  ensureCaretVisible(ta);
}

function handleAutoPairKey(e) {
  if (e.ctrlKey || e.altKey || e.metaKey || e.isComposing) return false;

  const ta = els.sqlEditor;
  const val = ta.value;
  const start = ta.selectionStart;
  const end = ta.selectionEnd;

  const applyEdit = (nextVal, nextStart, nextEnd) => {
    const prevScrollTop = ta.scrollTop;
    const prevScrollLeft = ta.scrollLeft;
    ta.value = nextVal;
    ta.selectionStart = nextStart;
    ta.selectionEnd = nextEnd;
    ta.scrollTop = prevScrollTop;
    ta.scrollLeft = prevScrollLeft;
    if (typeof sqlAutocomplete !== "undefined" && sqlAutocomplete) {
      sqlAutocomplete.close();
    }
    saveCurrentCode();
    updateGutter();
    ensureCaretVisible(ta);
  };

  if (e.key === "Backspace" && start === end && start > 0) {
    const pair = val.slice(start - 1, start + 1);
    if (pair === "()" || pair === "[]" || pair === "''") {
      e.preventDefault();
      applyEdit(
        val.slice(0, start - 1) + val.slice(start + 1),
        start - 1,
        start - 1
      );
      return true;
    }
    return false;
  }

  if (e.key === "(" || e.key === "[") {
    const openCh = e.key;
    const closeCh = openCh === "(" ? ")" : "]";
    if (start !== end) {
      e.preventDefault();
      const selected = val.slice(start, end);
      applyEdit(
        val.slice(0, start) + openCh + selected + closeCh + val.slice(end),
        start + 1,
        end + 1
      );
      return true;
    }
    const nextChar = val[end] || "";
    const boundaryRe = openCh === "(" ? /[\s),;\]]/ : /[\s),;\].]/;
    if (nextChar === "" || boundaryRe.test(nextChar)) {
      e.preventDefault();
      applyEdit(
        val.slice(0, start) + openCh + closeCh + val.slice(end),
        start + 1,
        start + 1
      );
      return true;
    }
    return false;
  }

  if ((e.key === ")" || e.key === "]") && start === end && val[end] === e.key) {
    const closeCh = e.key;
    const openCh = closeCh === ")" ? "(" : "[";
    const cleaned = stripSqlStringsAndComments(val);
    if (countChar(cleaned, openCh) <= countChar(cleaned, closeCh)) {
      e.preventDefault();
      ta.selectionStart = ta.selectionEnd = start + 1;
      if (typeof sqlAutocomplete !== "undefined" && sqlAutocomplete) {
        sqlAutocomplete.close();
      }
      ensureCaretVisible(ta);
      return true;
    }
    return false;
  }

  if (e.key === "'") {
    if (start !== end) {
      e.preventDefault();
      const selected = val.slice(start, end);
      applyEdit(
        val.slice(0, start) + "'" + selected + "'" + val.slice(end),
        start + 1,
        end + 1
      );
      return true;
    }
    const lineStart = val.lastIndexOf("\n", start - 1) + 1;
    const quotesBefore = countChar(val.slice(lineStart, start), "'");
    if (quotesBefore % 2 === 1) {
      if (val[end] === "'") {
        e.preventDefault();
        ta.selectionStart = ta.selectionEnd = start + 1;
        if (typeof sqlAutocomplete !== "undefined" && sqlAutocomplete) {
          sqlAutocomplete.close();
        }
        ensureCaretVisible(ta);
        return true;
      }
      return false;
    }
    const nextChar = val[end] || "";
    if (nextChar === "" || /[\s),;\]]/.test(nextChar)) {
      e.preventDefault();
      applyEdit(
        val.slice(0, start) + "''" + val.slice(end),
        start + 1,
        start + 1
      );
      return true;
    }
  }

  return false;
}

function outdentCurrentLine() {
  const ta = els.sqlEditor;
  const val = ta.value;
  const start = ta.selectionStart;
  const end = ta.selectionEnd;
  const lineStart = val.lastIndexOf("\n", start - 1) + 1;
  const effectiveEnd = end > start && val[end - 1] === "\n" ? end - 1 : end;
  const rawLineEnd = val.indexOf("\n", effectiveEnd);
  const lineEnd = rawLineEnd === -1 ? val.length : rawLineEnd;

  const lines = val.slice(lineStart, lineEnd).split("\n");
  const removed = [];
  const nextLines = lines.map((line) => {
    const m = line.match(/^(?:\t| {1,4})/);
    const cut = m ? m[0].length : 0;
    removed.push(cut);
    return line.slice(cut);
  });

  const totalRemoved = removed.reduce((sum, n) => sum + n, 0);
  if (totalRemoved === 0) return;

  const prevScrollTop = ta.scrollTop;
  const prevScrollLeft = ta.scrollLeft;
  ta.value = val.slice(0, lineStart) + nextLines.join("\n") + val.slice(lineEnd);
  const newStart = Math.max(lineStart, start - removed[0]);
  const newEnd = start === end ? newStart : Math.max(newStart, end - totalRemoved);
  ta.selectionStart = newStart;
  ta.selectionEnd = newEnd;
  ta.scrollTop = prevScrollTop;
  ta.scrollLeft = prevScrollLeft;
  saveCurrentCode();
  updateGutter();
  ensureCaretVisible(ta);
}

function saveCurrentCode() {
  if (state.currentExamId && state.currentQuestionId) {
    localStorage.setItem(
      codeStorageKey(state.currentExamId, state.currentQuestionId),
      els.sqlEditor.value
    );
  }
}

/* Theme */
function initTheme() {
  const saved = localStorage.getItem("uit_sql_theme") || "dark";
  document.documentElement.setAttribute("data-theme", saved);
  els.themeToggleBtn.textContent = saved === "dark" ? "☀️" : "🌙";
}

function toggleTheme() {
  const cur = document.documentElement.getAttribute("data-theme");
  const next = cur === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem("uit_sql_theme", next);
  els.themeToggleBtn.textContent = next === "dark" ? "☀️" : "🌙";
}

/* Timer */
function renderTimer() {
  const mins = Math.floor(state.timerSeconds / 60);
  const secs = state.timerSeconds % 60;
  els.timerDisplay.textContent = `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
  els.timerDisplay.classList.toggle("urgent", state.timerSeconds <= 300);
}

function toggleTimer() {
  if (state.timerInterval) {
    clearInterval(state.timerInterval);
    state.timerInterval = null;
    els.timerToggleBtn.textContent = "▶";
    return;
  }
  els.timerToggleBtn.textContent = "⏸";
  state.timerInterval = setInterval(() => {
    if (state.timerSeconds > 0) {
      state.timerSeconds -= 1;
      renderTimer();
    } else {
      clearInterval(state.timerInterval);
      state.timerInterval = null;
      els.timerToggleBtn.textContent = "▶";
      showToast("Hết 75 phút làm bài!");
    }
  }, 1000);
}

function resetTimer() {
  if (state.timerInterval) {
    clearInterval(state.timerInterval);
    state.timerInterval = null;
  }
  els.timerToggleBtn.textContent = "▶";
  const exam = getCurrentExam();
  state.timerSeconds = (exam ? exam.duration_minutes : 75) * 60;
  renderTimer();
}

/* Data fetching & rendering */
async function checkHealth() {
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    if (data.ok) {
      const prefix = data.mode === "azure_sql" ? "Azure SQL Ready" : "SQL Server Ready";
      els.dbStatusText.textContent =
        data.mode === "azure_sql"
          ? `${prefix} (${data.practice_databases[0] || "Cloud"})`
          : `${prefix} (${data.practice_databases.length} DBs)`;
      els.dbStatusText.className = "brand-sub ok";
    } else if (data.needs_setup) {
      els.dbStatusText.textContent = "Chưa cấu hình Azure SQL (xem DEPLOY_VERCEL.md)";
      els.dbStatusText.className = "brand-sub err";
    } else {
      els.dbStatusText.textContent = `Lỗi SQL Server: ${data.error}`;
      els.dbStatusText.className = "brand-sub err";
    }
  } catch (err) {
    els.dbStatusText.textContent = "Mất kết nối server";
    els.dbStatusText.className = "brand-sub err";
  }
}

async function loadExams() {
  const res = await fetch("/api/exams");
  const data = await res.json();
  state.exams = data.exams || [];

  const groups = {
    qlpt: { label: "Quản lý phòng trọ (QLPT — Đề UIT)", items: [] },
    qlkb: { label: "Quản lý khám bệnh (QLKB — Đề UIT)", items: [] },
    qlsc: { label: "Quản lý sửa chữa ô tô (QLSC — Bộ đề luyện)", items: [] },
    qltv: { label: "Quản lý thư viện (QLTV — Trigger & Chặn điểm)", items: [] },
    qldt: { label: "Quản lý đào tạo & thi cử (QLDT — Nâng cao chuẩn QLGV)", items: [] },
    qlks: { label: "Quản lý đặt phòng khách sạn (QLKS — Đề test mẫu)", items: [] },
  };
  for (const ex of state.exams) {
    (groups[ex.db_key]?.items || groups.qlsc.items).push(ex);
  }

  els.examSelect.innerHTML = "";
  for (const grp of Object.values(groups)) {
    if (!grp.items.length) continue;
    const og = document.createElement("optgroup");
    og.label = grp.label;
    for (const ex of grp.items) {
      const opt = document.createElement("option");
      opt.value = ex.id;
      opt.textContent = `${ex.code} — ${ex.title.split("—")[0].trim()}`;
      og.appendChild(opt);
    }
    els.examSelect.appendChild(og);
  }

  const savedExam = localStorage.getItem("uit_sql_last_exam");
  const initialExam =
    state.exams.find((e) => e.id === savedExam) || state.exams[0];
  if (initialExam) {
    await selectExam(initialExam.id);
  }
}

async function selectExam(examId) {
  state.currentExamId = examId;
  localStorage.setItem("uit_sql_last_exam", examId);
  els.examSelect.value = examId;

  const exam = getCurrentExam();
  if (!exam) return;

  els.examBanner.innerHTML = `
    <span><strong>${exam.code}</strong> · ${exam.subtitle}</span>
    <span class="db-chip" id="bannerDbChip">DB: ...</span>
  `;

  renderQuestionStrip();
  updateExamScore();
  await loadSchemaAndData(exam.db_key);
  const schemaData = state.schemaCache[exam.db_key];
  const bannerChip = document.getElementById("bannerDbChip");
  if (bannerChip && schemaData) {
    bannerChip.textContent = `DB: ${schemaData.db_name}`;
  }

  const firstQ = exam.questions[0];
  if (firstQ) selectQuestion(firstQ.id);
}

function renderQuestionStrip() {
  const exam = getCurrentExam();
  if (!exam) return;
  els.questionStrip.innerHTML = "";
  for (const q of exam.questions) {
    const btn = document.createElement("button");
    const isHard = q.difficulty === "hard";
    btn.className =
      "q-pill" +
      (isHard ? " hard" : "") +
      (q.id === state.currentQuestionId ? " active" : "");
    const status = state.resultsByKey[`${exam.id}:${q.id}`];
    let dotCls = "q-dot";
    if (status?.passed === true) dotCls += " pass";
    else if (status?.passed === false) dotCls += " fail";
    const starHtml = isHard
      ? `<span class="q-hard-star" title="Câu khó chặn điểm">★</span>`
      : "";
    btn.innerHTML = `<span class="${dotCls}"></span><span>${q.id}</span>${starHtml}<small style="opacity:.7">(${q.points}đ)</small>`;
    btn.addEventListener("click", () => selectQuestion(q.id));
    els.questionStrip.appendChild(btn);
  }
}

function updateExamScore() {
  const exam = getCurrentExam();
  if (!exam) return;
  let earned = 0;
  for (const q of exam.questions) {
    const r = state.resultsByKey[`${exam.id}:${q.id}`];
    if (r?.passed) earned += q.points;
  }
  els.examScoreValue.textContent = `${earned.toFixed(1)} / ${exam.total_points.toFixed(1)}`;
}

function selectQuestion(qId) {
  state.currentQuestionId = qId;
  const exam = getCurrentExam();
  const q = getCurrentQuestion();
  if (!exam || !q) return;

  renderQuestionStrip();

  els.qTitle.textContent = q.label;
  const typeLabel =
    q.type === "ddl"
      ? "TẠO BẢNG (DDL)"
      : q.type === "check"
        ? "CHECK"
        : q.type === "trigger"
          ? "TRIGGER"
          : "TRUY VẤN (SELECT)";
  els.qTypeBadge.textContent = typeLabel;
  if (els.qHardBadge) {
    els.qHardBadge.classList.toggle("hidden", q.difficulty !== "hard");
  }
  els.qPointBadge.textContent = `${q.points} điểm`;
  els.qPrompt.textContent = q.prompt;
  els.qHint.textContent = q.hint;
  els.qSolution.textContent = q.solution;

  els.openSchemaTabBtn.classList.toggle("hidden", q.type !== "ddl");
  els.hintBox.classList.add("hidden");
  els.solutionBox.classList.add("hidden");

  const savedCode = localStorage.getItem(codeStorageKey(exam.id, q.id));
  els.sqlEditor.value = savedCode ?? "";
  updateGutter();
  if (sqlAutocomplete) sqlAutocomplete.close();

  // Reset result view when switching question
  els.resultPlaceholder.classList.remove("hidden");
  els.resultBody.classList.add("hidden");
}

async function loadSchemaAndData(dbKey, forceRefresh = false) {
  if (!forceRefresh && state.schemaCache[dbKey]) {
    renderSchema(state.schemaCache[dbKey]);
    renderLiveData(state.schemaCache[dbKey]);
    return;
  }
  const res = await fetch(`/api/schema/${dbKey}`);
  const data = await res.json();
  state.schemaCache[dbKey] = data;
  renderSchema(data);
  renderLiveData(data);
}

function renderSchema(data) {
  els.schemaDbChip.textContent = data.db_name;
  els.schemaTableBody.innerHTML = "";

  for (const tbl of data.schema) {
    tbl.columns.forEach((col, idx) => {
      const tr = document.createElement("tr");
      if (idx === 0) {
        const tdTbl = document.createElement("td");
        tdTbl.rowSpan = tbl.columns.length;
        tdTbl.innerHTML = `
          <div><span class="clickable-ident" data-insert="${tbl.table}">${tbl.table}</span></div>
          <div style="font-size:11px;color:var(--text-muted);margin-top:4px">${tbl.description}</div>
        `;
        tr.appendChild(tdTbl);
      }

      const tags = [
        col.pk ? `<span class="pk-tag">PK</span>` : "",
        col.fk ? `<span class="fk-tag" title="Tham chiếu ${col.fk}">FK</span>` : "",
      ].join("");

      const tdCol = document.createElement("td");
      tdCol.innerHTML = `<span class="clickable-ident" data-insert="${col.name}">${col.name}</span>${tags}`;

      const tdDesc = document.createElement("td");
      tdDesc.innerHTML =
        escapeHtml(col.desc) +
        (col.fk ? `<div class="fk-ref">FK → ${escapeHtml(col.fk)}</div>` : "");

      const tdType = document.createElement("td");
      tdType.style.fontFamily = "'Cascadia Code', Consolas, monospace";
      tdType.textContent = col.type;

      tr.appendChild(tdCol);
      tr.appendChild(tdDesc);
      tr.appendChild(tdType);
      els.schemaTableBody.appendChild(tr);
    });
  }

  els.schemaTableBody.querySelectorAll(".clickable-ident").forEach((el) => {
    el.addEventListener("click", () => {
      insertAtCursor(el.dataset.insert + " ");
      showToast(`Đã chèn: ${el.dataset.insert}`);
    });
  });
}

function renderLiveData(data) {
  if (data.db_not_configured) {
    els.dataTablePills.innerHTML = "";
    els.liveDataWrap.innerHTML = `
      <p class="muted">
        Chưa cấu hình biến môi trường Azure SQL trên Vercel.<br />
        Hãy thêm 4 biến <code>SQL_SERVER_HOST</code>, <code>SQL_SERVER_DATABASE</code>,
        <code>SQL_SERVER_USER</code>, <code>SQL_SERVER_PASSWORD</code> trong Vercel Settings
        (xem hướng dẫn trong <strong>DEPLOY_VERCEL.md</strong>).
      </p>`;
    return;
  }
  if (data.db_error) {
    els.dataTablePills.innerHTML = "";
    els.liveDataWrap.innerHTML = `<p class="muted">Lỗi tải dữ liệu: ${escapeHtml(data.db_error)}</p>`;
    return;
  }
  const tables = data.tables || [];
  if (!tables.length) {
    els.dataTablePills.innerHTML = "";
    els.liveDataWrap.innerHTML = `<p class="muted">Không có dữ liệu bảng.</p>`;
    return;
  }
  if (!tables.some((t) => t.table === state.activeDataTable)) {
    state.activeDataTable = tables[0].table;
  }

  els.dataTablePills.innerHTML = "";
  for (const tbl of tables) {
    const btn = document.createElement("button");
    btn.className = "data-pill" + (tbl.table === state.activeDataTable ? " active" : "");
    btn.textContent = `${tbl.table} (${tbl.row_count})`;
    btn.addEventListener("click", () => {
      state.activeDataTable = tbl.table;
      renderLiveData(data);
    });
    els.dataTablePills.appendChild(btn);
  }

  const activeTbl = tables.find((t) => t.table === state.activeDataTable);
  els.liveDataWrap.innerHTML = buildHtmlTable(activeTbl.columns, activeTbl.rows);
}

function buildHtmlTable(columns, rows) {
  if (!columns || !columns.length) {
    return `<p class="muted">Không có dữ liệu bảng.</p>`;
  }
  const thead = `<thead><tr>${columns.map((c) => `<th>${escapeHtml(c)}</th>`).join("")}</tr></thead>`;
  const tbodyRows = rows
    .map((r) => {
      const cells = r
        .map((v) => {
          if (v === null || v === undefined) return `<td class="null-val">NULL</td>`;
          return `<td>${escapeHtml(String(v))}</td>`;
        })
        .join("");
      return `<tr>${cells}</tr>`;
    })
    .join("");
  const emptyMsg = !rows.length
    ? `<tbody><tr><td colspan="${columns.length}" class="muted">(0 dòng)</td></tr></tbody>`
    : `<tbody>${tbodyRows}</tbody>`;
  return `<table>${thead}${emptyMsg}</table>`;
}

function escapeHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/* Execution & Grading */
function setLoading(busy) {
  state.isRunning = busy;
  els.runBtn.disabled = busy;
  els.gradeBtn.disabled = busy;
}

function renderWarningsAndErrors(warnings, diagnostics, sqlError) {
  if (warnings && warnings.length) {
    els.warningsBox.innerHTML = warnings.map((w) => `⚠️ ${escapeHtml(w)}`).join("<br>");
    els.warningsBox.classList.remove("hidden");
  } else {
    els.warningsBox.classList.add("hidden");
  }

  if (diagnostics && diagnostics.length) {
    els.diagnosticsBox.innerHTML = diagnostics.map((d) => `💡 ${escapeHtml(d)}`).join("<br>");
    els.diagnosticsBox.classList.remove("hidden");
  } else {
    els.diagnosticsBox.classList.add("hidden");
  }

  if (sqlError) {
    els.sqlErrorBox.textContent = sqlError;
    els.sqlErrorBox.classList.remove("hidden");
  } else {
    els.sqlErrorBox.classList.add("hidden");
  }
}

async function runPreview() {
  if (state.isRunning) return;
  const exam = getCurrentExam();
  if (!exam) return;
  setLoading(true);
  try {
    const res = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        db_key: exam.db_key,
        sql: els.sqlEditor.value,
        question_type: getCurrentQuestion()?.type || null,
      }),
    });
    const data = await res.json();

    els.resultPlaceholder.classList.add("hidden");
    els.resultBody.classList.remove("hidden");
    els.testCasesWrap.classList.add("hidden");

    if (!data.ok) {
      els.resultStatus.className = "result-status fail";
      els.statusIcon.textContent = "✖";
      els.statusTitle.textContent = "Lỗi thực thi SQL";
      els.statusSub.textContent = "Kiểm tra lại cú pháp bên dưới";
      els.statusScore.textContent = "Chạy thử";
      renderWarningsAndErrors(data.warnings, [], data.error);
      els.tablesOutput.classList.add("hidden");
      return;
    }

    els.resultStatus.className = "result-status info";
    els.statusIcon.textContent = "▶";
    els.statusTitle.textContent = "Chạy thử thành công";
    els.statusSub.textContent = data.message || `${data.row_count} dòng (${data.duration_ms} ms)`;
    els.statusScore.textContent = `${data.duration_ms ?? 0} ms`;
    renderWarningsAndErrors(data.warnings, [], null);

    if (data.has_result_set) {
      els.tablesOutput.classList.remove("hidden");
      els.expectedTabBtn.classList.add("hidden");
      activateOutputTab("student");
      els.studentCountBadge.textContent = `(${data.row_count} dòng)`;
      els.outStudent.innerHTML = buildHtmlTable(data.columns, data.rows);
    } else {
      els.tablesOutput.classList.add("hidden");
    }
  } finally {
    setLoading(false);
  }
}

async function gradeSubmission() {
  if (state.isRunning) return;
  const exam = getCurrentExam();
  const q = getCurrentQuestion();
  if (!exam || !q) return;

  setLoading(true);
  try {
    const res = await fetch("/api/grade", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        exam_id: exam.id,
        question_id: q.id,
        sql: els.sqlEditor.value,
      }),
    });
    const data = await res.json();

    state.resultsByKey[`${exam.id}:${q.id}`] = {
      passed: !!data.passed,
      score: data.score || 0,
    };
    saveProgress();
    renderQuestionStrip();
    updateExamScore();

    els.resultPlaceholder.classList.add("hidden");
    els.resultBody.classList.remove("hidden");

    els.resultStatus.className = "result-status " + (data.passed ? "pass" : "fail");
    els.statusIcon.textContent = data.passed ? "✅" : "❌";
    els.statusTitle.textContent = data.passed ? "Đạt yêu cầu (PASSED)" : "Chưa đạt (FAILED)";
    els.statusSub.textContent = data.message || "";
    els.statusScore.textContent = `${Number(data.score || 0).toFixed(1)} / ${Number(data.max_score || q.points).toFixed(1)} điểm`;

    renderWarningsAndErrors(data.warnings, data.diagnostics, data.sql_error);

    if (data.test_cases && data.test_cases.length) {
      els.testCasesWrap.classList.remove("hidden");
      els.testCasesList.innerHTML = data.test_cases
        .map((tc) => {
          const icon = tc.passed ? "✅" : "❌";
          const det = tc.detail ? `<div class="tc-detail">${escapeHtml(tc.detail)}</div>` : "";
          return `<li class="tc-item"><div class="tc-row"><span>${icon}</span><span>${escapeHtml(tc.name)}</span></div>${det}</li>`;
        })
        .join("");
    } else {
      els.testCasesWrap.classList.add("hidden");
    }

    if (data.student_columns || data.expected_columns) {
      els.tablesOutput.classList.remove("hidden");
      els.expectedTabBtn.classList.remove("hidden");
      activateOutputTab("student");
      const sRows = data.student_rows || [];
      const eRows = data.expected_rows || [];
      els.studentCountBadge.textContent = `(${sRows.length} dòng)`;
      els.expectedCountBadge.textContent = `(${eRows.length} dòng)`;
      els.outStudent.innerHTML = buildHtmlTable(data.student_columns || [], sRows);
      els.outExpected.innerHTML = buildHtmlTable(data.expected_columns || [], eRows);
    } else {
      els.tablesOutput.classList.add("hidden");
    }
  } finally {
    setLoading(false);
  }
}

function activateOutputTab(target) {
  document.querySelectorAll(".out-tab").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.out === target);
  });
  document.querySelectorAll(".out-pane").forEach((pane) => {
    pane.classList.toggle("active", pane.id === `out-${target}`);
  });
}

async function resetCurrentDatabase() {
  const exam = getCurrentExam();
  if (!exam) return;
  const res = await fetch(`/api/reset/${exam.db_key}`, { method: "POST" });
  const data = await res.json();
  if (data.ok) {
    await loadSchemaAndData(exam.db_key, true);
    showToast(data.message);
  } else {
    showToast(data.message || "Không thể reset CSDL.");
  }
}

function activateLeftTab(tabName) {
  document.querySelectorAll(".tab-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === tabName);
  });
  document.querySelectorAll(".tab-content").forEach((c) => {
    c.classList.toggle("active", c.id === `tab-${tabName}`);
  });
}

/* Event Bindings */
function bindEvents() {
  if (window.UITSqlAutocomplete && els.acPopup) {
    sqlAutocomplete = window.UITSqlAutocomplete.attach({
      textarea: els.sqlEditor,
      popup: els.acPopup,
      getSchema: () => state.schemaCache[getCurrentExam()?.db_key]?.schema || [],
      getQuestionType: () => getCurrentQuestion()?.type || null,
      onAccept: () => {
        saveCurrentCode();
        updateGutter();
        ensureCaretVisible(els.sqlEditor);
      },
    });
  }

  els.themeToggleBtn.addEventListener("click", toggleTheme);
  els.timerToggleBtn.addEventListener("click", toggleTimer);
  els.timerResetBtn.addEventListener("click", resetTimer);
  els.resetDbBtn.addEventListener("click", resetCurrentDatabase);

  els.examSelect.addEventListener("change", (e) => selectExam(e.target.value));

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => activateLeftTab(btn.dataset.tab));
  });

  els.openSchemaTabBtn.addEventListener("click", () => activateLeftTab("schema"));

  document.querySelectorAll(".out-tab").forEach((btn) => {
    btn.addEventListener("click", () => activateOutputTab(btn.dataset.out));
  });

  els.toggleHintBtn.addEventListener("click", () => {
    els.hintBox.classList.toggle("hidden");
  });
  els.toggleSolutionBtn.addEventListener("click", () => {
    els.solutionBox.classList.toggle("hidden");
  });
  els.copySolutionBtn.addEventListener("click", () => {
    const q = getCurrentQuestion();
    if (!q) return;
    els.sqlEditor.value = q.solution;
    saveCurrentCode();
    updateGutter();
    showToast("Đã chép đáp án mẫu vào khung soạn SQL.");
  });

  els.refreshDataBtn.addEventListener("click", async () => {
    const exam = getCurrentExam();
    if (exam) {
      await loadSchemaAndData(exam.db_key, true);
      showToast("Đã làm mới dữ liệu bảng từ SQL Server.");
    }
  });

  document.querySelectorAll(".chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const snippet = SNIPPETS[btn.dataset.snippet];
      if (snippet) insertAtCursor(snippet);
    });
  });

  els.clearEditorBtn.addEventListener("click", () => {
    els.sqlEditor.value = "";
    saveCurrentCode();
    updateGutter();
    if (sqlAutocomplete) sqlAutocomplete.close();
    els.sqlEditor.focus();
  });

  els.sqlEditor.addEventListener("input", () => {
    saveCurrentCode();
    updateGutter();
  });

  els.sqlEditor.addEventListener("scroll", () => {
    els.editorGutter.scrollTop = els.sqlEditor.scrollTop;
  });

  els.sqlEditor.addEventListener("keydown", (e) => {
    if (e.ctrlKey && e.shiftKey && e.key === "Enter") {
      e.preventDefault();
      if (sqlAutocomplete) sqlAutocomplete.close();
      gradeSubmission();
    } else if (e.ctrlKey && e.key === "Enter") {
      e.preventDefault();
      if (sqlAutocomplete) sqlAutocomplete.close();
      runPreview();
    } else if (e.ctrlKey && !e.altKey && (e.code === "Space" || e.key === " ")) {
      e.preventDefault();
      if (sqlAutocomplete) sqlAutocomplete.triggerManual();
    } else if (sqlAutocomplete && sqlAutocomplete.handleKeyDown(e)) {
      return;
    } else if (e.key === "Enter" && !e.ctrlKey && !e.altKey && !e.metaKey && !e.isComposing) {
      e.preventDefault();
      handleSmartEnter();
    } else if (e.key === "Tab" && e.shiftKey) {
      e.preventDefault();
      outdentCurrentLine();
    } else if (e.key === "Tab") {
      e.preventDefault();
      insertAtCursor("    ");
    } else if (handleAutoPairKey(e)) {
      return;
    }
  });

  els.runBtn.addEventListener("click", runPreview);
  els.gradeBtn.addEventListener("click", gradeSubmission);
}

/* Boot */
(async function init() {
  initTheme();
  loadSavedProgress();
  bindEvents();
  renderTimer();
  await checkHealth();
  await loadExams();
})();
