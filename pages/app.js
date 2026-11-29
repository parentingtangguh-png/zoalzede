const TYPE_LABELS = { DIA: "Diagnostik", PGT: "Penguatan", PYN: "Pengayaan", CU: "Cek ulang" };
const TYPE_ORDER = ["DIA", "PGT", "PYN", "CU"];
const $ = (id) => document.getElementById(id);
const state = { manifest: [], activeBank: null, questions: [], visibleQuestions: [], index: 0, parentMode: false };

const els = {
  phase: $("phase-filter"), grade: $("grade-filter"), subject: $("subject-filter"), indicator: $("indicator-filter"), search: $("search-filter"),
  count: $("data-count"), footer: $("footer-count"), mode: $("mode-toggle"), position: $("position-label"), stage: $("stage-label"),
  progress: $("progress-fill"), prev: $("previous-button"), next: $("next-button"), typeNav: $("type-navigation"),
  concept: $("concept-card"), conceptText: $("concept-text"), conceptAfter: $("concept-after"), conceptAfterText: $("concept-after-text"),
  parent: $("parent-card"), guide: $("guide-text"), rubricDetails: $("rubric-details"), rubric: $("rubric-list"),
  visualDetails: $("visual-details"), visualDesc: $("visual-description"), visualData: $("visual-data"),
  visual: $("visual-frame"), stimulusKind: $("stimulus-kind"), question: $("question-text"), category: $("category-label"), method: $("method-label"),
  activeId: $("active-indicator"), summaryTypes: $("summary-types"), summaryTotal: $("summary-total"), summaryMethods: $("summary-methods"), error: $("load-error")
};

function partsFromId(id) {
  const parts = id.split("-");
  return { subject: parts[1] || "", phase: parts[2] || "", grade: parts[3] || "" };
}

function optionsFor(select, values, firstLabel) {
  const current = select.value;
  select.replaceChildren(new Option(firstLabel, ""));
  for (const value of values) {
    const label = select.id === "phase-filter" ? `Fase ${value}`
      : select.id === "grade-filter" ? `Kelas ${value.slice(1)}`
        : select.id === "subject-filter" && value === "MTK" ? "Matematika" : value;
    select.add(new Option(label, value));
  }
  if (values.includes(current)) select.value = current;
}

function fillBaseFilters() {
  const metadata = state.manifest.map((bank) => partsFromId(bank.id));
  const phases = [...new Set(metadata.map((x) => x.phase).filter(Boolean))].sort();
  const grades = [...new Set(metadata.map((x) => x.grade).filter(Boolean))].sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)));
  const subjects = [...new Set(metadata.map((x) => x.subject).filter(Boolean))].sort();
  optionsFor(els.phase, phases, "Semua fase");
  optionsFor(els.grade, grades, "Semua kelas");
  optionsFor(els.subject, subjects, "Semua mapel");
}

function filteredBanks() {
  const q = els.search.value.trim().toLowerCase();
  return state.manifest.filter((bank) => {
    const meta = partsFromId(bank.id);
    return (!els.phase.value || meta.phase === els.phase.value)
      && (!els.grade.value || meta.grade === els.grade.value)
      && (!els.subject.value || meta.subject === els.subject.value)
      && (!q || bank.id.toLowerCase().includes(q));
  });
}

function updateBankChoices(keepSelection = true) {
  const available = filteredBanks();
  const previous = keepSelection ? els.indicator.value : "";
  els.indicator.replaceChildren(new Option("Pilih indikator", ""));
  for (const bank of available) els.indicator.add(new Option(bank.id, bank.id));
  if (available.some((bank) => bank.id === previous)) els.indicator.value = previous;
  else if (available.length === 1) els.indicator.value = available[0].id;
  els.count.textContent = `${available.length} indikator tersedia`;
  if (els.indicator.value) loadBank(els.indicator.value);
  else if (!state.activeBank || !available.some((bank) => bank.id === state.activeBank.id)) clearBank();
}

function clearBank() {
  state.loadRequestId = (state.loadRequestId || 0) + 1;
  state.activeBank = null;
  state.questions = [];
  state.visibleQuestions = [];
  state.index = 0;
  els.position.textContent = "Pilih indikator";
  els.stage.textContent = "—";
  els.progress.style.width = "0";
  els.prev.disabled = true;
  els.next.disabled = true;
  els.typeNav.querySelectorAll("button").forEach((b) => b.classList.remove("active"));
  els.visual.innerHTML = '<p class="empty-state">Pilih indikator untuk melihat stimulus.</p>';
  els.stimulusKind.textContent = "";
  els.question.textContent = "Soal akan tampil di sini.";
  els.activeId.textContent = "Belum dipilih";
  els.summaryTypes.textContent = "—";
  els.summaryTotal.textContent = "—";
  els.summaryMethods.textContent = "—";
  els.concept.hidden = true;
  els.conceptAfter.hidden = true;
  els.parent.hidden = true;
  els.error.hidden = true;
}

async function loadBank(id) {
  const bank = state.manifest.find((item) => item.id === id);
  if (!bank) return clearBank();
  if (state.activeBank?.id === id && state.questions.length) return;
  const requestId = (state.loadRequestId || 0) + 1;
  state.loadRequestId = requestId;
  els.error.hidden = true;
  els.position.textContent = "Memuat soal…";
  try {
    const response = await fetch(`./${bank.file}`, { cache: "no-cache" });
    if (!response.ok) throw new Error(`Data tidak ditemukan (${response.status}).`);
    const data = await response.json();
    if (requestId !== state.loadRequestId || els.indicator.value !== id) return;
    if (!Array.isArray(data.soal)) throw new Error("Format berkas indikator tidak sesuai.");
    state.activeBank = bank;
    state.questions = data.soal;
    state.visibleQuestions = data.soal;
    state.index = 0;
    const methods = [...new Set(data.soal.map((item) => item.metode_penilaian).filter(Boolean))];
    const types = [...new Set(data.soal.map((item) => item.jenis))].sort((a, b) => TYPE_ORDER.indexOf(a) - TYPE_ORDER.indexOf(b));
    els.activeId.textContent = bank.id;
    els.summaryTypes.textContent = types.join(", ") || "—";
    els.summaryTotal.textContent = String(data.soal.length);
    els.summaryMethods.textContent = methods.join(", ") || "—";
    els.error.hidden = true;
    updateTypeButtons(types);
    renderQuestion();
  } catch (error) {
    if (requestId !== state.loadRequestId) return;
    clearBank();
    els.error.textContent = `Tidak dapat memuat ${id}: ${error.message}`;
    els.error.hidden = false;
  }
}

function updateTypeButtons(types = []) {
  els.typeNav.querySelectorAll("button").forEach((button) => {
    const enabled = types.includes(button.dataset.type);
    button.disabled = !enabled;
    button.classList.toggle("active", enabled && state.visibleQuestions.length === state.questions.length);
  });
}

function changeType(type) {
  if (!state.questions.length) return;
  const current = state.visibleQuestions[state.index];
  const wasAtStart = state.index === 0;
  state.visibleQuestions = state.questions.filter((question) => question.jenis === type);
  state.index = wasAtStart ? 0 : Math.max(0, state.visibleQuestions.findIndex((question) => question.id === current?.id));
  updateTypeButtons([type]);
  renderQuestion();
}

function renderQuestion() {
  const question = state.visibleQuestions[state.index];
  if (!question) return clearBank();
  const total = state.visibleQuestions.length;
  const position = state.index + 1;
  els.position.textContent = `Soal ${position} dari ${total}`;
  els.stage.textContent = TYPE_LABELS[question.jenis] || question.jenis || "—";
  els.progress.style.width = `${total ? position / total * 100 : 0}%`;
  els.prev.disabled = state.index === 0;
  els.next.disabled = state.index >= total - 1;
  els.stimulusKind.textContent = question.stimulus || "";
  els.question.textContent = question.pertanyaan || "";
  els.category.textContent = question.kategori_kecakapan ? `Kategori ${question.kategori_kecakapan}` : "";
  els.method.textContent = question.metode_penilaian || "";

  els.visual.replaceChildren();
  const image = document.createElement("img");
  image.alt = `Stimulus ${question.jenis || "soal"} ${question.no || position}`;
  image.loading = "lazy";
  image.src = `./visuals/${encodeURIComponent(question.id)}.svg`;
  image.addEventListener("error", () => {
    const fallback = document.createElement("p");
    fallback.className = "empty-state";
    fallback.textContent = question.stimulus === "Teks cerita" ? (question.teks || question.spesifikasi_visual?.data?.teks || "Stimulus teks belum tersedia.") : "Pratinjau gambar stimulus belum tersedia.";
    els.visual.replaceChildren(fallback);
  }, { once: true });
  els.visual.append(image);

  const hasConcept = Boolean(question.penjelasan_konsep);
  const conceptBefore = hasConcept && question.jenis === "PGT";
  els.concept.hidden = !conceptBefore;
  els.conceptText.textContent = conceptBefore ? question.penjelasan_konsep : "";
  const conceptAfter = hasConcept && !conceptBefore;
  els.conceptAfter.hidden = !conceptAfter;
  els.conceptAfterText.textContent = conceptAfter ? question.penjelasan_konsep : "";

  els.parent.hidden = !state.parentMode;
  if (state.parentMode) {
    els.guide.textContent = question.panduan || "Panduan orang tua belum tersedia.";
    els.rubric.replaceChildren();
    const rubric = Array.isArray(question.rubrik) ? question.rubrik : [];
    for (const line of rubric) {
      const item = document.createElement("li");
      item.textContent = line;
      els.rubric.append(item);
    }
    els.rubricDetails.hidden = rubric.length === 0;
    els.visualDesc.textContent = question.deskripsi_gambar || "Deskripsi gambar belum tersedia.";
    els.visualData.textContent = JSON.stringify(question.spesifikasi_visual || {}, null, 2);
  }
}

function setParentMode(enabled) {
  state.parentMode = enabled;
  els.mode.setAttribute("aria-pressed", String(enabled));
  els.mode.innerHTML = enabled ? 'Mode orang tua <span aria-hidden="true">✓</span>' : 'Mode orang tua <span aria-hidden="true">＋</span>';
  els.parent.hidden = !enabled || !state.visibleQuestions.length;
  if (state.visibleQuestions.length) renderQuestion();
}

els.phase.addEventListener("change", () => updateBankChoices(false));
els.grade.addEventListener("change", () => updateBankChoices(false));
els.subject.addEventListener("change", () => updateBankChoices(false));
els.search.addEventListener("input", () => updateBankChoices());
els.indicator.addEventListener("change", () => loadBank(els.indicator.value));
els.prev.addEventListener("click", () => { if (state.index > 0) { state.index -= 1; renderQuestion(); } });
els.next.addEventListener("click", () => { if (state.index < state.visibleQuestions.length - 1) { state.index += 1; renderQuestion(); } });
els.typeNav.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-type]");
  if (button && !button.disabled) changeType(button.dataset.type);
});
els.mode.addEventListener("click", () => setParentMode(!state.parentMode));

fetch("./bank-manifest.json", { cache: "no-cache" })
  .then((response) => { if (!response.ok) throw new Error(`Manifest tidak ditemukan (${response.status}).`); return response.json(); })
  .then((manifest) => {
    state.manifest = manifest.indicators || [];
    fillBaseFilters();
    els.footer.textContent = `${manifest.question_count || 0} soal · ${state.manifest.length} indikator`;
    updateBankChoices(false);
  })
  .catch((error) => {
    els.count.textContent = "Data belum tersedia";
    els.error.textContent = `Bank soal tidak dapat dimuat: ${error.message}`;
    els.error.hidden = false;
  });
