/* T-SQL Schema & Alias-Aware Autocomplete Engine + Caret Popup */
(function (root) {
  "use strict";

  const RESERVED_KEYWORDS = new Set([
    "WHERE", "ON", "JOIN", "LEFT", "RIGHT", "INNER", "OUTER", "FULL", "CROSS",
    "SET", "GROUP", "ORDER", "HAVING", "UNION", "INTERSECT", "EXCEPT", "VALUES",
    "SELECT", "AND", "OR", "FOR", "AFTER", "AS", "BEGIN", "END", "GO", "INTO",
    "FROM", "UPDATE", "DELETE", "INSERT", "TOP", "DISTINCT", "WITH", "CHECK",
    "CONSTRAINT", "PRIMARY", "FOREIGN", "REFERENCES", "NOT", "NULL", "IF",
    "ADD", "ALTER", "TABLE",
  ]);

  const TABLE_CLAUSE_WORDS = new Set([
    "FROM", "JOIN", "INTO", "UPDATE", "TABLE", "REFERENCES",
  ]);

  const EXPR_CLAUSE_WORDS = new Set([
    "SELECT", "WHERE", "AND", "OR", "BY", "ON", "SET", "HAVING", "DISTINCT",
  ]);

  const MULTI_WORD_PHRASES = [
    { label: "CREATE TABLE", insertText: "CREATE TABLE " },
    { label: "CREATE TRIGGER", insertText: "CREATE TRIGGER " },
    { label: "CREATE DATABASE", insertText: "CREATE DATABASE " },
    { label: "ALTER TABLE", insertText: "ALTER TABLE " },
    { label: "ADD CONSTRAINT", insertText: "ADD CONSTRAINT " },
    { label: "PRIMARY KEY", insertText: "PRIMARY KEY " },
    { label: "FOREIGN KEY", insertText: "FOREIGN KEY " },
    { label: "NOT NULL", insertText: "NOT NULL" },
    { label: "NOT EXISTS", insertText: "NOT EXISTS" },
    { label: "LEFT JOIN", insertText: "LEFT JOIN " },
    { label: "INNER JOIN", insertText: "INNER JOIN " },
    { label: "RIGHT JOIN", insertText: "RIGHT JOIN " },
    { label: "GROUP BY", insertText: "GROUP BY " },
    { label: "ORDER BY", insertText: "ORDER BY " },
    { label: "TOP 1 WITH TIES", insertText: "TOP 1 WITH TIES " },
    { label: "ROLLBACK TRANSACTION", insertText: "ROLLBACK TRANSACTION" },
    { label: "IS NOT NULL", insertText: "IS NOT NULL" },
    { label: "IS NULL", insertText: "IS NULL" },
    { label: "SET DATEFORMAT DMY", insertText: "SET DATEFORMAT DMY" },
    { label: "SELECT DISTINCT", insertText: "SELECT DISTINCT " },
  ];

  const SINGLE_KEYWORDS = [
    { label: "SELECT", insertText: "SELECT " },
    { label: "FROM", insertText: "FROM " },
    { label: "WHERE", insertText: "WHERE " },
    { label: "JOIN", insertText: "JOIN " },
    { label: "ON", insertText: "ON " },
    { label: "AS", insertText: "AS " },
    { label: "AND", insertText: "AND " },
    { label: "OR", insertText: "OR " },
    { label: "NOT", insertText: "NOT " },
    { label: "IN", insertText: "IN " },
    { label: "EXISTS", insertText: "EXISTS " },
    { label: "BETWEEN", insertText: "BETWEEN " },
    { label: "LIKE", insertText: "LIKE " },
    { label: "DISTINCT", insertText: "DISTINCT " },
    { label: "HAVING", insertText: "HAVING " },
    { label: "ASC", insertText: "ASC" },
    { label: "DESC", insertText: "DESC" },
    { label: "UNION", insertText: "UNION" },
    { label: "INTERSECT", insertText: "INTERSECT" },
    { label: "EXCEPT", insertText: "EXCEPT" },
    { label: "INSERT", insertText: "INSERT " },
    { label: "INTO", insertText: "INTO " },
    { label: "VALUES", insertText: "VALUES " },
    { label: "UPDATE", insertText: "UPDATE " },
    { label: "SET", insertText: "SET " },
    { label: "DELETE", insertText: "DELETE " },
    { label: "REFERENCES", insertText: "REFERENCES " },
    { label: "CHECK", insertText: "CHECK " },
    { label: "DEFAULT", insertText: "DEFAULT " },
    { label: "UNIQUE", insertText: "UNIQUE" },
    { label: "CONSTRAINT", insertText: "CONSTRAINT " },
    { label: "FOR", insertText: "FOR " },
    { label: "AFTER", insertText: "AFTER " },
    { label: "BEGIN", insertText: "BEGIN" },
    { label: "END", insertText: "END" },
    { label: "IF", insertText: "IF " },
    { label: "ELSE", insertText: "ELSE " },
    { label: "DECLARE", insertText: "DECLARE " },
    { label: "RAISERROR", insertText: "RAISERROR" },
    { label: "GO", insertText: "GO" },
    { label: "CASE", insertText: "CASE " },
    { label: "WHEN", insertText: "WHEN " },
    { label: "THEN", insertText: "THEN " },
    { label: "NULL", insertText: "NULL" },
    { label: "inserted", insertText: "inserted" },
    { label: "deleted", insertText: "deleted" },
  ];

  const TSQL_FUNCTIONS = [
    { label: "COUNT()", insertText: "COUNT()", cursorOffset: -1, detail: "Hàm gộp" },
    { label: "SUM()", insertText: "SUM()", cursorOffset: -1, detail: "Hàm gộp" },
    { label: "AVG()", insertText: "AVG()", cursorOffset: -1, detail: "Hàm gộp" },
    { label: "MIN()", insertText: "MIN()", cursorOffset: -1, detail: "Hàm gộp" },
    { label: "MAX()", insertText: "MAX()", cursorOffset: -1, detail: "Hàm gộp" },
    { label: "ISNULL()", insertText: "ISNULL()", cursorOffset: -1, detail: "Xử lý NULL" },
    { label: "YEAR()", insertText: "YEAR()", cursorOffset: -1, detail: "Ngày tháng" },
    { label: "MONTH()", insertText: "MONTH()", cursorOffset: -1, detail: "Ngày tháng" },
    { label: "DAY()", insertText: "DAY()", cursorOffset: -1, detail: "Ngày tháng" },
    { label: "GETDATE()", insertText: "GETDATE()", cursorOffset: 0, detail: "Ngày hiện tại" },
    { label: "DATEDIFF()", insertText: "DATEDIFF()", cursorOffset: -1, detail: "Khoảng ngày" },
  ];

  const SQL_DATA_TYPES = [
    "char(5)",
    "varchar(15)",
    "nvarchar(50)",
    "nvarchar(100)",
    "nvarchar(255)",
    "int",
    "float",
    "money",
    "smalldatetime",
    "datetime",
    "date",
  ];

  const DDL_BOOST_SET = new Set([
    "CREATE TABLE", "PRIMARY KEY", "FOREIGN KEY", "REFERENCES",
    "ALTER TABLE", "ADD CONSTRAINT", "NOT NULL",
  ]);
  const CHECK_BOOST_SET = new Set([
    "ALTER TABLE", "ADD CONSTRAINT", "CHECK", "BETWEEN", "IN", "AND", "OR",
  ]);
  const TRIGGER_BOOST_SET = new Set([
    "CREATE TRIGGER", "FOR", "AFTER", "BEGIN", "END", "IF", "EXISTS",
    "RAISERROR", "ROLLBACK TRANSACTION", "INSERTED", "DELETED",
  ]);

  function scanSqlStringsAndComments(sql, limit) {
    const end = typeof limit === "number" ? Math.min(limit, sql.length) : sql.length;
    const masked = [];
    let inSingleQuote = false;
    let inLineComment = false;
    let inBlockComment = false;

    for (let i = 0; i < end; i++) {
      const ch = sql[i];
      const next = i + 1 < end ? sql[i + 1] : "";

      if (inLineComment) {
        if (ch === "\n") {
          inLineComment = false;
          masked.push("\n");
        } else {
          masked.push(" ");
        }
        continue;
      }

      if (inBlockComment) {
        if (ch === "*" && next === "/") {
          inBlockComment = false;
          masked.push(" ", " ");
          i += 1;
        } else {
          masked.push(ch === "\n" ? "\n" : " ");
        }
        continue;
      }

      if (inSingleQuote) {
        if (ch === "'" && next === "'") {
          masked.push(" ", " ");
          i += 1;
        } else if (ch === "'") {
          inSingleQuote = false;
          masked.push(" ");
        } else {
          masked.push(ch === "\n" ? "\n" : " ");
        }
        continue;
      }

      if (ch === "-" && next === "-") {
        inLineComment = true;
        masked.push(" ", " ");
        i += 1;
        continue;
      }
      if (ch === "/" && next === "*") {
        inBlockComment = true;
        masked.push(" ", " ");
        i += 1;
        continue;
      }
      if (ch === "'") {
        inSingleQuote = true;
        masked.push(" ");
        continue;
      }
      masked.push(ch);
    }

    return {
      insideProtected: inSingleQuote || inLineComment || inBlockComment,
      maskedText: masked.join(""),
    };
  }

  function isInsideStringOrComment(sql, caretPos) {
    return scanSqlStringsAndComments(sql, caretPos).insideProtected;
  }

  function extractTableAliases(sql, schemaTables) {
    const tables = Array.isArray(schemaTables) ? schemaTables : [];
    const tablesByUpper = Object.create(null);
    for (const tbl of tables) {
      if (tbl && tbl.table) {
        tablesByUpper[tbl.table.toUpperCase()] = tbl;
      }
    }

    const aliasMap = Object.create(null);
    const referencedTables = new Set();
    const cleaned = scanSqlStringsAndComments(sql, sql.length).maskedText;

    const trgRe = /CREATE\s+TRIGGER\s+\[?[A-Za-z_]\w*\]?\s+ON\s+\[?([A-Za-z_]\w*)\]?/gi;
    let m;
    while ((m = trgRe.exec(cleaned)) !== null) {
      const targetUpper = m[1].toUpperCase();
      const targetTbl = tablesByUpper[targetUpper];
      if (targetTbl) {
        aliasMap.INSERTED = targetTbl;
        aliasMap.DELETED = targetTbl;
        referencedTables.add(targetUpper);
      }
    }

    const refRe = /\b(FROM|JOIN|UPDATE|INTO|ALTER\s+TABLE)\s+\[?([A-Za-z_]\w*)\]?(?:[ \t]+(?:AS[ \t]+)?\[?([A-Za-z_]\w*)\]?)?/gi;
    while ((m = refRe.exec(cleaned)) !== null) {
      const clauseUpper = m[1].toUpperCase().replace(/\s+/g, " ");
      const sourceUpper = m[2].toUpperCase();
      const targetTbl =
        tablesByUpper[sourceUpper] ||
        (sourceUpper === "INSERTED" || sourceUpper === "DELETED"
          ? aliasMap[sourceUpper]
          : null);
      if (!targetTbl) continue;

      referencedTables.add(targetTbl.table.toUpperCase());
      const candidateAlias = m[3];
      if (candidateAlias) {
        const allowsInlineAlias = clauseUpper === "FROM" || clauseUpper === "JOIN";
        if (!allowsInlineAlias || RESERVED_KEYWORDS.has(candidateAlias.toUpperCase())) {
          const rewindAt = m[0].lastIndexOf(candidateAlias);
          if (rewindAt > 0) {
            refRe.lastIndex = m.index + rewindAt;
          }
        } else {
          aliasMap[candidateAlias.toUpperCase()] = targetTbl;
        }
      }
    }

    return { tablesByUpper, aliasMap, referencedTables };
  }

  function scoreMatch(labelLower, prefixLower) {
    if (!prefixLower) return 100;
    if (labelLower.startsWith(prefixLower)) return 100;
    return -1;
  }

  function findMatchingOpenParen(maskedText, closeIdx) {
    let depth = 0;
    for (let i = closeIdx; i >= 0; i--) {
      const ch = maskedText[i];
      if (ch === ")") {
        depth += 1;
      } else if (ch === "(") {
        depth -= 1;
        if (depth === 0) return i;
      }
    }
    return -1;
  }

  function isDerivedTableCloseParen(beforeCaret, replaceStart) {
    const maskedPre = scanSqlStringsAndComments(beforeCaret, replaceStart).maskedText;
    const closeIdx = maskedPre.lastIndexOf(")");
    if (closeIdx < 0) return false;
    if (maskedPre.slice(closeIdx + 1).trim() !== "") return false;

    const openIdx = findMatchingOpenParen(maskedPre, closeIdx);
    if (openIdx < 0) return false;

    const inside = maskedPre.slice(openIdx + 1, closeIdx);
    if (!/^\s*\(*\s*SELECT\b/i.test(inside)) return false;

    const beforeOpen = maskedPre.slice(0, openIdx).trimEnd();
    return /(?:^|[\s(])(?:FROM|JOIN|APPLY)$/i.test(beforeOpen);
  }

  function isNamingPosition(beforeCaret, replaceStart) {
    const preRaw = beforeCaret.slice(0, replaceStart);
    if (preRaw.endsWith("@")) return true;

    const lineStart = preRaw.lastIndexOf("\n") + 1;
    const preLine = preRaw.slice(lineStart);

    // Same-line table alias after FROM / JOIN (e.g. "FROM GIANGVIEN gv")
    if (
      /(?:^|[\s(])(?:FROM|JOIN)[ \t]+\[?[A-Za-z_]\w*\]?(?:[ \t]+AS)?[ \t]+$/i.test(
        preLine
      )
    ) {
      return true;
    }

    // Same-line derived-table alias after ")" in FROM/JOIN/APPLY subquery (e.g. ") t", ") dt")
    if (/\)[ \t]+$/i.test(preLine) && isDerivedTableCloseParen(beforeCaret, replaceStart)) {
      return true;
    }

    // Same-line column/expression alias after "AS" (excluding trigger "FOR INSERT AS ..." and "CAST(x AS type)")
    if (
      /\S[ \t]+AS[ \t]+$/i.test(preLine) &&
      !/\b(?:INSERT|UPDATE|DELETE)[ \t]+AS[ \t]+$/i.test(preLine) &&
      !/\bCAST[ \t]*\([^)]*\S[ \t]+AS[ \t]+$/i.test(preLine)
    ) {
      return true;
    }

    // Same-line new trigger/database/constraint/CTE identifier
    if (/\bCREATE[ \t]+(?:TRIGGER|DATABASE)[ \t]+$/i.test(preLine)) {
      return true;
    }
    if (/\bCONSTRAINT[ \t]+$/i.test(preLine)) {
      return true;
    }
    if (/^\s*WITH[ \t]+$/i.test(preLine)) {
      return true;
    }

    return false;
  }

  function computeSuggestions(sql, caretPos, schemaTables, questionType, options) {
    const manualTrigger = Boolean(options && options.manualTrigger);
    const allowSchemaColumns = questionType !== "ddl";
    const pos = Math.max(0, Math.min(caretPos, sql.length));

    if (isInsideStringOrComment(sql, pos)) {
      return null;
    }

    const beforeCaret = sql.slice(0, pos);
    const { tablesByUpper, aliasMap, referencedTables } = extractTableAliases(
      sql,
      schemaTables
    );

    // Mode 1: Dot completion (<TableOrAlias>. or <TableOrAlias>.<colPrefix>)
    const dotMatch = beforeCaret.match(/([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z0-9_]*)$/);
    if (dotMatch) {
      if (!allowSchemaColumns) {
        return null;
      }
      const qualifierUpper = dotMatch[1].toUpperCase();
      const colPrefix = dotMatch[2] || "";
      const colPrefixLower = colPrefix.toLowerCase();
      const targetTbl =
        aliasMap[qualifierUpper] ||
        (referencedTables.has(qualifierUpper) ? tablesByUpper[qualifierUpper] : null);
      if (!targetTbl || !Array.isArray(targetTbl.columns)) {
        return null;
      }

      const items = [];
      targetTbl.columns.forEach((col, idx) => {
        const nameLower = col.name.toLowerCase();
        let score = 0;
        if (!colPrefixLower) {
          score = 1000 - idx;
        } else if (nameLower.startsWith(colPrefixLower)) {
          score = 100 - idx * 0.01;
        } else {
          return;
        }
        items.push({
          label: col.name,
          insertText: col.name,
          cursorOffset: 0,
          kind: "col",
          badge: col.pk ? "PK" : col.fk ? "FK" : "COL",
          detail: col.type || "",
          desc: col.desc || "",
          table: targetTbl.table,
          score,
          order: idx,
        });
      });

      if (!items.length) return null;
      items.sort((a, b) => b.score - a.score || a.order - b.order);

      if (
        !manualTrigger &&
        colPrefixLower &&
        items.some((item) => item.label.toLowerCase() === colPrefixLower)
      ) {
        return null;
      }

      return {
        mode: "dot",
        prefix: colPrefix,
        replaceStart: pos - colPrefix.length,
        replaceEnd: pos,
        items: items.slice(0, 12),
      };
    }

    // Mode 2: General word / keyword / table / column completion
    const wordMatch = beforeCaret.match(/([A-Za-z_][A-Za-z0-9_]*)$/);
    const prefix = wordMatch ? wordMatch[1] : "";
    const replaceStart = pos - prefix.length;

    if (!manualTrigger && prefix.length < 1) {
      return null;
    }

    if (manualTrigger && !prefix) {
      const charBefore = beforeCaret.slice(-1);
      if (charBefore && !/[\s(,]/.test(charBefore)) {
        return null;
      }
    }

    if (!manualTrigger && isNamingPosition(beforeCaret, replaceStart)) {
      return null;
    }

    if (
      !manualTrigger &&
      prefix &&
      Object.prototype.hasOwnProperty.call(aliasMap, prefix.toUpperCase())
    ) {
      return null;
    }

    const prefixLower = prefix.toLowerCase();
    const beforeWordTrimmed = beforeCaret.slice(0, replaceStart).trimEnd();
    const prevWordMatch = beforeWordTrimmed.match(/([A-Za-z_][A-Za-z0-9_]*)$/);
    const prevWordUpper = prevWordMatch ? prevWordMatch[1].toUpperCase() : "";

    const afterTableClause = TABLE_CLAUSE_WORDS.has(prevWordUpper);
    const afterExprClause = EXPR_CLAUSE_WORDS.has(prevWordUpper);

    const candidates = [];

    for (const kw of MULTI_WORD_PHRASES) {
      candidates.push({
        label: kw.label,
        insertText: kw.insertText,
        cursorOffset: 0,
        kind: "kw",
        badge: "KW",
        detail: "Từ khóa",
        desc: "",
      });
    }

    for (const kw of SINGLE_KEYWORDS) {
      candidates.push({
        label: kw.label,
        insertText: kw.insertText,
        cursorOffset: 0,
        kind: "kw",
        badge: "KW",
        detail: "Từ khóa",
        desc: "",
      });
    }

    for (const fn of TSQL_FUNCTIONS) {
      candidates.push({
        label: fn.label,
        insertText: fn.insertText,
        cursorOffset: fn.cursorOffset,
        kind: "fn",
        badge: "FN",
        detail: fn.detail,
        desc: "",
      });
    }

    for (const dt of SQL_DATA_TYPES) {
      candidates.push({
        label: dt,
        insertText: dt,
        cursorOffset: 0,
        kind: "type",
        badge: "TYPE",
        detail: "Kiểu dữ liệu",
        desc: "",
      });
    }

    const tables = Array.isArray(schemaTables) ? schemaTables : [];
    const colAggMap = new Map();
    for (const tbl of tables) {
      candidates.push({
        label: tbl.table,
        insertText: tbl.table,
        cursorOffset: 0,
        kind: "table",
        badge: "TBL",
        detail: "Bảng",
        desc: tbl.description || "",
      });

      const tblUpper = tbl.table.toUpperCase();
      const tblReferenced = referencedTables.has(tblUpper);
      if (!allowSchemaColumns || !tblReferenced) {
        continue;
      }
      for (const col of tbl.columns || []) {
        const colKey = col.name.toUpperCase();
        const existing = colAggMap.get(colKey);
        if (!existing) {
          colAggMap.set(colKey, {
            name: col.name,
            badge: col.pk ? "PK" : col.fk ? "FK" : "COL",
            type: col.type || "",
            desc: col.desc || "",
            tables: [tbl.table],
            inReferencedTable: tblReferenced,
          });
        } else {
          if (!existing.tables.includes(tbl.table)) {
            existing.tables.push(tbl.table);
          }
          if (col.pk && existing.badge !== "PK") {
            existing.badge = "PK";
            existing.desc = col.desc || existing.desc;
          }
          if (tblReferenced) {
            existing.inReferencedTable = true;
          }
        }
      }
    }

    for (const info of colAggMap.values()) {
      candidates.push({
        label: info.name,
        insertText: info.name,
        cursorOffset: 0,
        kind: "col",
        badge: info.badge,
        detail: `${info.tables.join(", ")} · ${info.type}`,
        desc: info.desc,
        inReferencedTable: info.inReferencedTable,
      });
    }

    const scored = [];
    const seenLabels = new Set();

    for (const item of candidates) {
      const labelUpper = item.label.toUpperCase();
      if (seenLabels.has(labelUpper)) continue;

      const base = scoreMatch(item.label.toLowerCase(), prefixLower);
      if (base < 0) continue;
      seenLabels.add(labelUpper);

      let score = base;
      if (afterTableClause && item.kind === "table") {
        score += 50;
      } else if (afterExprClause && item.kind === "col") {
        score += 35 + (item.inReferencedTable ? 25 : 0);
      } else if (item.kind === "col" && item.inReferencedTable) {
        score += 15;
      }

      if (questionType === "ddl" && (DDL_BOOST_SET.has(labelUpper) || item.kind === "type")) {
        score += 25;
      } else if (questionType === "check" && CHECK_BOOST_SET.has(labelUpper)) {
        score += 25;
      } else if (questionType === "trigger" && TRIGGER_BOOST_SET.has(labelUpper)) {
        score += 25;
      }

      if (labelUpper === "CREATE TABLE" && questionType !== "trigger") {
        score += 5;
      }

      scored.push({ ...item, score });
    }

    if (!scored.length) return null;

    scored.sort(
      (a, b) =>
        b.score - a.score ||
        a.label.length - b.label.length ||
        a.label.localeCompare(b.label)
    );

    if (
      !manualTrigger &&
      prefixLower &&
      scored[0].label.toLowerCase() === prefixLower
    ) {
      return null;
    }

    return {
      mode: "word",
      prefix,
      replaceStart,
      replaceEnd: pos,
      items: scored.slice(0, 10),
    };
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function highlightMatch(label, prefix) {
    if (!prefix) return escapeHtml(label);
    const idx = label.toLowerCase().indexOf(prefix.toLowerCase());
    if (idx < 0) return escapeHtml(label);
    const before = escapeHtml(label.slice(0, idx));
    const match = escapeHtml(label.slice(idx, idx + prefix.length));
    const after = escapeHtml(label.slice(idx + prefix.length));
    return `${before}<mark>${match}</mark>${after}`;
  }

  function measureCaretViewportPos(textarea, caretPos) {
    const mirror = document.createElement("div");
    const cs = window.getComputedStyle(textarea);
    const props = [
      "fontFamily", "fontSize", "fontWeight", "fontStyle", "letterSpacing",
      "lineHeight", "textTransform", "paddingTop", "paddingRight", "paddingBottom",
      "paddingLeft", "borderTopWidth", "borderLeftWidth", "boxSizing", "tabSize",
    ];
    for (const p of props) {
      mirror.style[p] = cs[p];
    }
    mirror.style.position = "fixed";
    mirror.style.top = "-9999px";
    mirror.style.left = "-9999px";
    mirror.style.visibility = "hidden";
    mirror.style.pointerEvents = "none";
    mirror.style.whiteSpace = "pre";
    mirror.style.width = `${textarea.clientWidth}px`;

    mirror.textContent = textarea.value.slice(0, caretPos);
    const marker = document.createElement("span");
    marker.textContent = "\u200b";
    mirror.appendChild(marker);
    document.body.appendChild(mirror);

    const taRect = textarea.getBoundingClientRect();
    const mirrorRect = mirror.getBoundingClientRect();
    const markerRect = marker.getBoundingClientRect();
    const lineH =
      markerRect.height || parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.5 || 20;

    const x = taRect.left + (markerRect.left - mirrorRect.left) - textarea.scrollLeft;
    const y = taRect.top + (markerRect.top - mirrorRect.top) - textarea.scrollTop;

    document.body.removeChild(mirror);
    return { x, y, lineH };
  }

  function attach({ textarea, popup, getSchema, getQuestionType, onAccept }) {
    let activeResult = null;
    let activeIndex = 0;
    let isComposing = false;

    function isOpen() {
      return Boolean(activeResult && activeResult.items.length && !popup.classList.contains("hidden"));
    }

    function close() {
      activeResult = null;
      activeIndex = 0;
      popup.classList.add("hidden");
      popup.innerHTML = "";
    }

    function renderList() {
      if (!activeResult || !activeResult.items.length) {
        close();
        return;
      }

      const itemsHtml = activeResult.items
        .map((item, idx) => {
          const isActive = idx === activeIndex ? " active" : "";
          const badgeCls =
            item.badge === "PK"
              ? "pk"
              : item.badge === "FK"
                ? "fk"
                : item.kind;
          const titleAttr = item.desc ? ` title="${escapeHtml(item.desc)}"` : "";
          return `
            <div class="ac-item${isActive}" data-index="${idx}" role="option" aria-selected="${idx === activeIndex}"${titleAttr}>
              <span class="ac-badge ac-badge-${badgeCls}">${escapeHtml(item.badge || item.kind.toUpperCase())}</span>
              <span class="ac-label">${highlightMatch(item.label, activeResult.prefix)}</span>
              <span class="ac-detail">${escapeHtml(item.detail || "")}</span>
            </div>
          `;
        })
        .join("");

      popup.innerHTML =
        `<div class="ac-list">${itemsHtml}</div>` +
        `<div class="ac-footer-hint">↑↓ chọn · Tab / Enter chèn · Esc đóng</div>`;
      popup.classList.remove("hidden");

      const activeEl = popup.querySelector(".ac-item.active");
      if (activeEl) {
        activeEl.scrollIntoView({ block: "nearest" });
      }
    }

    function positionPopup(anchorOffset) {
      const { x, y, lineH } = measureCaretViewportPos(textarea, anchorOffset);
      const pw = popup.offsetWidth || 320;
      const ph = popup.offsetHeight || 220;

      const left = Math.max(8, Math.min(x, window.innerWidth - pw - 8));
      let top = y + lineH + 4;
      if (top + ph > window.innerHeight - 12) {
        top = Math.max(8, y - ph - 4);
      }
      popup.style.left = `${Math.round(left)}px`;
      popup.style.top = `${Math.round(top)}px`;
    }

    function update(manualTrigger) {
      if (isComposing) return;
      const caretPos = textarea.selectionStart;
      if (caretPos !== textarea.selectionEnd) {
        close();
        return;
      }

      const schema = (typeof getSchema === "function" ? getSchema() : []) || [];
      const qType = typeof getQuestionType === "function" ? getQuestionType() : null;
      const res = computeSuggestions(textarea.value, caretPos, schema, qType, {
        manualTrigger: Boolean(manualTrigger),
      });

      if (!res || !res.items.length) {
        close();
        return;
      }

      activeResult = res;
      activeIndex = 0;
      renderList();
      positionPopup(res.replaceStart);
    }

    function acceptIndex(idx) {
      if (!activeResult || !activeResult.items[idx]) return;
      const item = activeResult.items[idx];
      const val = textarea.value;
      const before = val.slice(0, activeResult.replaceStart);
      const after = val.slice(activeResult.replaceEnd);
      const nextVal = before + item.insertText + after;
      const nextCaret = before.length + item.insertText.length + (item.cursorOffset || 0);

      textarea.value = nextVal;
      textarea.selectionStart = textarea.selectionEnd = nextCaret;
      textarea.focus();
      close();

      if (typeof onAccept === "function") {
        onAccept(item);
      }
    }

    function handleKeyDown(e) {
      if (!isOpen()) return false;

      if (e.key === "ArrowDown") {
        e.preventDefault();
        activeIndex = (activeIndex + 1) % activeResult.items.length;
        renderList();
        return true;
      }
      if (e.key === "ArrowUp") {
        e.preventDefault();
        activeIndex = (activeIndex - 1 + activeResult.items.length) % activeResult.items.length;
        renderList();
        return true;
      }
      if (e.key === "Enter" || e.key === "Tab") {
        e.preventDefault();
        acceptIndex(activeIndex);
        return true;
      }
      if (e.key === "Escape") {
        e.preventDefault();
        close();
        return true;
      }
      return false;
    }

    popup.addEventListener("mousedown", (e) => {
      const itemEl = e.target.closest(".ac-item");
      if (!itemEl) return;
      e.preventDefault();
      const idx = Number(itemEl.dataset.index);
      if (!Number.isNaN(idx)) {
        acceptIndex(idx);
      }
    });

    textarea.addEventListener("compositionstart", () => {
      isComposing = true;
      close();
    });
    textarea.addEventListener("compositionend", () => {
      isComposing = false;
      update(false);
    });
    textarea.addEventListener("input", () => update(false));
    textarea.addEventListener("scroll", () => {
      if (isOpen()) close();
    });
    textarea.addEventListener("blur", () => {
      close();
    });
    document.addEventListener("mousedown", (e) => {
      if (isOpen() && e.target !== textarea && !popup.contains(e.target)) {
        close();
      }
    });

    return {
      isOpen,
      triggerManual: () => update(true),
      handleKeyDown,
      close,
      refresh: () => update(false),
    };
  }

  const api = {
    computeSuggestions,
    extractTableAliases,
    isInsideStringOrComment,
    attach,
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  root.UITSqlAutocomplete = api;
})(typeof window !== "undefined" ? window : globalThis);
