(() => {
  const dataset = window.ILOS_DATA || window.ILO_DATA || { items: [], iloCount: 0, sessionCount: 0 };

  const VALID_CONTENT_TYPES = [
    "Lecture",
    "Flipped Classroom",
    "Coursework",
    "Seminar",
    "CBL",
    "CCBL",
    "Practical"
  ];

  const BLOCK_ORDER = [
    "Musculoskeletal Teaching Block",
    "Neurological Teaching Block",
    "Veterinary Public Health and Disease Teaching Block",
    "Reproduction, Endocrine and Urinary Teaching Block",
    "Cardiorespiratory and Dentistry Teaching Block"
  ];

  const ILO_VERBS = [
    "apply", "appreciate", "briefly describe", "briefly explain", "briefly state",
    "be able to list", "choose", "compare", "compare and contrast", "complete",
    "create", "define", "demonstrate", "describe", "discuss", "explain",
    "identify", "list", "manipulate", "name", "on a", "outline", "palpate",
    "place", "provide", "recognise", "select", "state", "summarise", "use",
    "with reference to"
  ];

  const refs = {
    totalCount: document.getElementById("total-count"),
    poolCount: document.getElementById("pool-count"),
    cycleCount: document.getElementById("cycle-count"),
    progressText: document.getElementById("progress-text"),
    progressPercent: document.getElementById("progress-percent"),
    progressFill: document.getElementById("progress-fill"),
    randomButton: document.getElementById("random-button"),
    detailCard: document.getElementById("detail-card"),
    blockFilterList: document.getElementById("block-filter-list"),
    weekFilterList: document.getElementById("week-filter-list"),
    typeFilterList: document.getElementById("type-filter-list"),
    blockWhitelistAll: document.getElementById("block-whitelist-all"),
    blockBlacklistAll: document.getElementById("block-blacklist-all"),
    weekWhitelistAll: document.getElementById("week-whitelist-all"),
    weekBlacklistAll: document.getElementById("week-blacklist-all"),
    typeWhitelistAll: document.getElementById("type-whitelist-all"),
    typeBlacklistAll: document.getElementById("type-blacklist-all"),
    searchFilter: document.getElementById("search-filter"),
    allowRepeatsToggle: document.getElementById("allow-repeats-toggle"),
    generateExamButton: document.getElementById("generate-exam-button"),
    clearButton: document.getElementById("clear-button"),
    resetCycleButton: document.getElementById("reset-cycle-button"),
    resetCompletedButton: document.getElementById("reset-completed-button"),
    copySeedButton: document.getElementById("copy-seed-button"),
    seedInput: document.getElementById("seed-input"),
    applySeedButton: document.getElementById("apply-seed-button"),
    seedStatus: document.getElementById("seed-status"),
    resultsMeta: document.getElementById("results-meta"),
    resultsList: document.getElementById("results-list"),
    completedMeta: document.getElementById("completed-meta"),
    completedList: document.getElementById("completed-list"),
    examModal: document.getElementById("exam-modal"),
    examCountSlider: document.getElementById("exam-count-slider"),
    examCountOutput: document.getElementById("exam-count-output"),
    examConfirmButton: document.getElementById("exam-confirm-button"),
    examCancelButton: document.getElementById("exam-cancel-button")
  };

  const state = {
    filters: {
      excludedBlocks: new Set(),
      excludedWeeks: new Set(),
      excludedTypes: new Set(),
      search: ""
    },
    allowRepeats: false,
    completedIds: new Set(),
    seenIds: new Set(),
    currentId: null,
    detailMode: "single",
    examQuestions: [],
    currentQuizAnswers: {},
    examAnswers: {}
  };

  function cleanText(value) {
    return String(value || "")
      .replace(/\u00a0/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function normalizeContentType(value) {
    const text = cleanText(value).toLowerCase();
    if (!text) return null;
    const map = {
      lecture: "Lecture",
      "flipped classroom": "Flipped Classroom",
      coursework: "Coursework",
      seminar: "Seminar",
      cbl: "CBL",
      ccbl: "CCBL",
      practical: "Practical"
    };
    return map[text] || null;
  }

  function looksLikeIlo(value) {
    const text = cleanText(value).toLowerCase();
    return ILO_VERBS.some((verb) => text.startsWith(verb));
  }

  function normalizeWeek(value) {
    const text = cleanText(value);
    if (!text) return "Week 0";
    if (/^p1$/i.test(text) || /^week\s*p1$/i.test(text)) return "Week P1";
    const match = text.match(/week\s*(\d+)/i);
    if (match) return `Week ${match[1]}`;
    return text;
  }

  function blockFromWeek(week) {
    if (/^Week P1$/i.test(week)) return "Reproduction, Endocrine and Urinary Teaching Block";
    const match = week.match(/Week\s+(\d+)/i);
    const number = match ? Number(match[1]) : 0;
    if (number >= 0 && number <= 4) return "Musculoskeletal Teaching Block";
    if (number >= 5 && number <= 9) return "Neurological Teaching Block";
    if (number >= 10 && number <= 12) return "Veterinary Public Health and Disease Teaching Block";
    if (number >= 13 && number <= 18) return "Reproduction, Endocrine and Urinary Teaching Block";
    return "Cardiorespiratory and Dentistry Teaching Block";
  }

  function sanitizeItem(item, index) {
    const rawType = cleanText(item.contentType);
    const rawTitle = cleanText(item.title);
    let contentType = normalizeContentType(rawType);
    let title = rawTitle;

    if (!contentType && normalizeContentType(rawTitle)) {
      contentType = normalizeContentType(rawTitle);
      title = rawType || rawTitle;
    } else if (!contentType && looksLikeIlo(rawTitle)) {
      contentType = "Lecture";
      title = rawType || rawTitle;
    } else if (!contentType) {
      contentType = "Lecture";
    }

    const quiz = Array.isArray(item.quiz)
      ? item.quiz
          .map((entry) => ({
            prompt: cleanText(entry.prompt),
            options: Array.isArray(entry.options) ? entry.options.map(cleanText).filter(Boolean) : [],
            correctIndex: Number(entry.correctIndex),
            correctFeedback: cleanText(entry.correctFeedback)
          }))
          .filter((entry) => entry.prompt && entry.options.length >= 2 && Number.isInteger(entry.correctIndex))
          .map(shuffleQuestion)
      : [];

    const week = normalizeWeek(item.week);

    return {
      id: cleanText(item.id) || `ilo-${index + 1}`,
      block: blockFromWeek(week),
      week,
      contentType,
      title: cleanText(title) || `${contentType} Session`,
      link: cleanText(item.link),
      ilo: cleanText(item.ilo),
      quiz
    };
  }

  const items = (Array.isArray(dataset.items) ? dataset.items : []).map(sanitizeItem);
  const itemsById = new Map(items.map((item) => [item.id, item]));
  const blockValues = BLOCK_ORDER.filter((block) => items.some((item) => item.block === block));
  const weekValues = Array.from(new Set(items.map((item) => item.week))).sort(compareWeeks);
  const typeValues = VALID_CONTENT_TYPES.slice();

  function compareWeeks(a, b) {
    if (a === "Week P1" && b === "Week P1") return 0;
    if (a === "Week P1") return 1;
    if (b === "Week P1") return -1;
    const aMatch = a.match(/(\d+)/);
    const bMatch = b.match(/(\d+)/);
    return Number(aMatch ? aMatch[1] : 999) - Number(bMatch ? bMatch[1] : 999);
  }

  function shuffle(values) {
    const copy = values.slice();
    for (let i = copy.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [copy[i], copy[j]] = [copy[j], copy[i]];
    }
    return copy;
  }

  function hashText(value) {
    let hash = 2166136261;
    const text = String(value || "");
    for (let i = 0; i < text.length; i += 1) {
      hash ^= text.charCodeAt(i);
      hash = Math.imul(hash, 16777619);
    }
    return hash >>> 0;
  }

  function createSeededRng(seedText) {
    let seed = hashText(seedText) || 1;
    return () => {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    };
  }

  function shuffleWithSeed(values, seedText) {
    const copy = values.slice();
    const nextRandom = createSeededRng(seedText);
    for (let i = copy.length - 1; i > 0; i -= 1) {
      const j = Math.floor(nextRandom() * (i + 1));
      [copy[i], copy[j]] = [copy[j], copy[i]];
    }
    return copy;
  }

  function shuffleQuestion(question) {
    const entries = question.options.map((option, index) => ({
      option,
      isCorrect: index === question.correctIndex
    }));
    const shuffled = shuffleWithSeed(entries, `${question.prompt}|${question.options.join("|")}|${question.correctIndex}`);
    return {
      prompt: question.prompt,
      options: shuffled.map((entry) => entry.option),
      correctIndex: shuffled.findIndex((entry) => entry.isCorrect),
      correctFeedback: question.correctFeedback
    };
  }

  function getFilteredItems() {
    const query = cleanText(state.filters.search).toLowerCase();
    return items.filter((item) => {
      if (state.filters.excludedBlocks.has(item.block)) return false;
      if (state.filters.excludedWeeks.has(item.week)) return false;
      if (state.filters.excludedTypes.has(item.contentType)) return false;
      if (!query) return true;
      const haystack = `${item.block} ${item.week} ${item.contentType} ${item.title} ${item.ilo}`.toLowerCase();
      return haystack.includes(query);
    });
  }

  function getCurrentPool(filteredItems = getFilteredItems()) {
    return filteredItems.filter((item) => !state.completedIds.has(item.id));
  }

  function getCompletedPool(filteredItems = getFilteredItems()) {
    return filteredItems.filter((item) => state.completedIds.has(item.id));
  }

  function getUnseenPool(currentPool = getCurrentPool()) {
    return currentPool.filter((item) => !state.seenIds.has(item.id));
  }

  function setStatus(message) {
    refs.seedStatus.textContent = message || "";
  }

  function encodeSeed() {
    const payload = {
      version: 2,
      completedIds: Array.from(state.completedIds),
      seenIds: Array.from(state.seenIds),
      currentId: state.currentId,
      allowRepeats: state.allowRepeats,
      filters: {
        excludedBlocks: Array.from(state.filters.excludedBlocks),
        excludedWeeks: Array.from(state.filters.excludedWeeks),
        excludedTypes: Array.from(state.filters.excludedTypes),
        search: state.filters.search
      },
      detailMode: state.detailMode,
      currentQuizAnswers: state.currentQuizAnswers,
      examQuestions: state.examQuestions,
      examAnswers: state.examAnswers
    };
    const bytes = new TextEncoder().encode(JSON.stringify(payload));
    let binary = "";
    bytes.forEach((byte) => {
      binary += String.fromCharCode(byte);
    });
    return btoa(binary);
  }

  function decodeSeed(value) {
    const binary = atob(cleanText(value));
    const bytes = Uint8Array.from(binary, (char) => char.charCodeAt(0));
    return JSON.parse(new TextDecoder().decode(bytes));
  }

  function updateSeedText(force = false) {
    if (!force && document.activeElement === refs.seedInput) return;
    refs.seedInput.value = encodeSeed();
  }

  function ensureSelection(filteredItems = getFilteredItems()) {
    if (state.detailMode === "exam" && state.examQuestions.length) return;
    const currentPool = getCurrentPool(filteredItems);
    const completedPool = getCompletedPool(filteredItems);
    const allowed = new Set([...currentPool, ...completedPool].map((item) => item.id));
    if (state.currentId && allowed.has(state.currentId)) return;
    state.currentId = currentPool[0]?.id || completedPool[0]?.id || null;
    state.detailMode = "single";
  }

  function animateRandomise() {
    refs.randomButton.classList.remove("shuffle");
    refs.detailCard.classList.remove("shuffle");
    void refs.randomButton.offsetWidth;
    refs.randomButton.classList.add("shuffle");
    refs.detailCard.classList.add("shuffle");
    window.setTimeout(() => {
      refs.randomButton.classList.remove("shuffle");
      refs.detailCard.classList.remove("shuffle");
    }, 650);
  }

  function playShuffleSound() {
    const AudioCtor = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtor) return;
    if (!playShuffleSound.ctx) {
      playShuffleSound.ctx = new AudioCtor();
    }
    const ctx = playShuffleSound.ctx;
    if (ctx.state === "suspended") {
      ctx.resume().catch(() => {});
    }
    const now = ctx.currentTime;
    const oscillator = ctx.createOscillator();
    const gain = ctx.createGain();
    oscillator.type = "triangle";
    oscillator.frequency.setValueAtTime(390, now);
    oscillator.frequency.exponentialRampToValueAtTime(700, now + 0.12);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(0.06, now + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.22);
    oscillator.connect(gain);
    gain.connect(ctx.destination);
    oscillator.start(now);
    oscillator.stop(now + 0.24);
  }

  function chooseRandomItem() {
    const filteredItems = getFilteredItems();
    const currentPool = getCurrentPool(filteredItems);
    if (!currentPool.length) {
      setStatus("No ILOs match the current filters and pool.");
      render();
      return;
    }

    const pickPool = state.allowRepeats ? currentPool : getUnseenPool(currentPool);
    if (!pickPool.length) {
      setStatus("No unseen ILOs are left in this filtered pool. Reset the unseen pool or enable repeats.");
      render();
      return;
    }

    const selected = pickPool[Math.floor(Math.random() * pickPool.length)];
    state.currentId = selected.id;
    state.detailMode = "single";
    state.examQuestions = [];
    state.examAnswers = {};
    if (!state.allowRepeats) {
      state.seenIds.add(selected.id);
    }
    animateRandomise();
    playShuffleSound();
    setStatus("");
    render();
  }

  function clearFilters() {
    state.filters.excludedBlocks.clear();
    state.filters.excludedWeeks.clear();
    state.filters.excludedTypes.clear();
    state.filters.search = "";
    refs.searchFilter.value = "";
    setStatus("");
    render();
  }

  function resetCompleted() {
    state.completedIds.clear();
    state.currentQuizAnswers = {};
    state.examAnswers = {};
    setStatus("Completed pool reset.");
    render();
  }

  function resetSeen() {
    state.seenIds.clear();
    setStatus("Unseen pool reset.");
    render();
  }

  function markCurrentComplete() {
    const item = itemsById.get(state.currentId);
    if (!item) return;
    state.completedIds.add(item.id);
    const filteredItems = getFilteredItems();
    const currentPool = getCurrentPool(filteredItems);
    state.currentId = currentPool[0]?.id || getCompletedPool(filteredItems)[0]?.id || null;
    state.detailMode = "single";
    setStatus("ILO marked complete.");
    render();
  }

  function unmarkCurrentComplete() {
    const item = itemsById.get(state.currentId);
    if (!item) return;
    state.completedIds.delete(item.id);
    state.detailMode = "single";
    setStatus("ILO moved back to the current pool.");
    render();
  }

  function copySeed() {
    const seed = encodeSeed();
    refs.seedInput.value = seed;
    if (navigator.clipboard?.writeText) {
      navigator.clipboard.writeText(seed).then(
        () => setStatus("Seed copied."),
        () => setStatus("Seed ready in the box above.")
      );
      return;
    }
    setStatus("Seed ready in the box above.");
  }

  function applySeed() {
    try {
      const seed = decodeSeed(refs.seedInput.value);
      state.completedIds = new Set((seed.completedIds || []).filter((id) => itemsById.has(id)));
      state.seenIds = new Set((seed.seenIds || []).filter((id) => itemsById.has(id)));
      state.currentId = itemsById.has(seed.currentId) ? seed.currentId : null;
      state.allowRepeats = seed.allowRepeats === true;
      state.filters.excludedBlocks = new Set((seed.filters?.excludedBlocks || []).filter((value) => blockValues.includes(value)));
      state.filters.excludedWeeks = new Set((seed.filters?.excludedWeeks || []).filter((value) => weekValues.includes(value)));
      state.filters.excludedTypes = new Set((seed.filters?.excludedTypes || []).filter((value) => typeValues.includes(value)));
      state.filters.search = cleanText(seed.filters?.search);
      state.detailMode = seed.detailMode === "exam" ? "exam" : "single";
      state.currentQuizAnswers = seed.currentQuizAnswers || {};
      state.examQuestions = Array.isArray(seed.examQuestions) ? seed.examQuestions.filter((entry) => itemsById.has(entry.itemId)) : [];
      state.examAnswers = seed.examAnswers || {};
      refs.allowRepeatsToggle.checked = state.allowRepeats;
      refs.searchFilter.value = state.filters.search;
      setStatus("Seed applied.");
      render(true);
    } catch (error) {
      setStatus("Seed could not be read.");
    }
  }

  function toggleFilter(setName, value) {
    const set = state.filters[setName];
    if (set.has(value)) {
      set.delete(value);
    } else {
      set.add(value);
    }
    setStatus("");
    render();
  }

  function whitelistAll(setName) {
    state.filters[setName].clear();
    setStatus("");
    render();
  }

  function blacklistAll(setName, values) {
    state.filters[setName] = new Set(values);
    setStatus("");
    render();
  }

  function renderChips(container, values, setName) {
    container.innerHTML = "";
    values.forEach((value) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = `filter-chip${state.filters[setName].has(value) ? " off" : ""}`;
      button.textContent = value;
      button.addEventListener("click", () => toggleFilter(setName, value));
      container.appendChild(button);
    });
  }

  function updateQuizAnswer(itemId, quizIndex, optionIndex) {
    const item = itemsById.get(itemId);
    const question = item?.quiz?.[quizIndex];
    if (!question) return;
    state.currentQuizAnswers = {
      ...state.currentQuizAnswers,
      [itemId]: {
        ...(state.currentQuizAnswers[itemId] || {}),
        [quizIndex]: {
          selected: optionIndex,
          solved: optionIndex === question.correctIndex
        }
      }
    };
    render();
  }

  function updateExamAnswer(questionId, optionIndex) {
    const examQuestion = state.examQuestions.find((entry) => entry.id === questionId);
    if (!examQuestion || state.examAnswers[questionId]) return;
    state.examAnswers = {
      ...state.examAnswers,
      [questionId]: {
        selected: optionIndex,
        solved: optionIndex === examQuestion.correctIndex
      }
    };
    render();
  }

  function renderQuizCard(item, question, quizIndex) {
    const answer = state.currentQuizAnswers[item.id]?.[quizIndex];
    const solved = Boolean(answer?.solved);
    const wrapper = document.createElement("section");
    wrapper.className = "quiz-card";

    const heading = document.createElement("h3");
    heading.textContent = `Quiz ${quizIndex + 1}`;
    wrapper.appendChild(heading);

    const prompt = document.createElement("p");
    prompt.className = "quiz-q";
    prompt.textContent = question.prompt;
    wrapper.appendChild(prompt);

    const options = document.createElement("div");
    options.className = "options";
    question.options.forEach((option, optionIndex) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "opt";
      if (answer?.selected === optionIndex && optionIndex !== question.correctIndex) {
        button.classList.add("wrong");
      }
      if (solved && optionIndex === question.correctIndex) {
        button.classList.add("correct");
      }
      button.textContent = option;
      button.disabled = solved;
      button.addEventListener("click", () => updateQuizAnswer(item.id, quizIndex, optionIndex));
      options.appendChild(button);
    });
    wrapper.appendChild(options);

    if (answer) {
      const feedback = document.createElement("p");
      const correct = answer.selected === question.correctIndex;
      feedback.className = `feedback${correct ? "" : " bad"}`;
      feedback.textContent = correct ? question.correctFeedback : "Incorrect, try again.";
      wrapper.appendChild(feedback);
    }

    return wrapper;
  }

  function renderSingleCard(item) {
    if (!item) {
      refs.detailCard.innerHTML = `<div class="empty">No ILO matches the current filters. Clear some filters or reset the current pool.</div>`;
      return;
    }

    const inCompletedPool = state.completedIds.has(item.id);
    refs.detailCard.innerHTML = "";

    const eyebrow = document.createElement("div");
    eyebrow.className = "eyebrow";
    [item.block, item.week, item.contentType, item.title, inCompletedPool ? "Completed pool" : "Current pool"].forEach((text) => {
      const tag = document.createElement("span");
      tag.className = "tag";
      tag.textContent = text;
      eyebrow.appendChild(tag);
    });
    refs.detailCard.appendChild(eyebrow);

    const title = document.createElement("h2");
    title.className = "session-title";
    title.textContent = item.title;
    refs.detailCard.appendChild(title);

    const ilo = document.createElement("p");
    ilo.className = "ilo";
    ilo.textContent = item.ilo;
    refs.detailCard.appendChild(ilo);

    const quizWrap = document.createElement("div");
    quizWrap.className = "quiz-wrap";
    item.quiz.forEach((question, quizIndex) => {
      quizWrap.appendChild(renderQuizCard(item, question, quizIndex));
    });
    refs.detailCard.appendChild(quizWrap);

    const actions = document.createElement("div");
    actions.className = "link-row";

    const source = document.createElement(item.link ? "a" : "button");
    source.className = "link-btn";
    source.textContent = "Open source link";
    if (item.link) {
      source.href = item.link;
      source.target = "_blank";
      source.rel = "noreferrer";
    } else {
      source.disabled = true;
    }
    actions.appendChild(source);

    const reroll = document.createElement("button");
    reroll.type = "button";
    reroll.className = "secondary";
    reroll.textContent = "Randomise Again";
    reroll.addEventListener("click", chooseRandomItem);
    actions.appendChild(reroll);

    const complete = document.createElement("button");
    complete.type = "button";
    complete.textContent = inCompletedPool ? "Unmark Completed" : "Mark Complete";
    complete.addEventListener("click", inCompletedPool ? unmarkCurrentComplete : markCurrentComplete);
    actions.appendChild(complete);

    refs.detailCard.appendChild(actions);
  }

  function buildExamQuestions(requestedCount) {
    const currentPool = getCurrentPool(getFilteredItems()).filter((item) => item.quiz.length);
    const grouped = new Map();
    currentPool.forEach((item) => {
      const key = item.title || item.id;
      if (!grouped.has(key)) grouped.set(key, []);
      grouped.get(key).push(item);
    });

    const chosenItems = [];
    shuffle(Array.from(grouped.keys())).forEach((title) => {
      if (chosenItems.length >= requestedCount) return;
      const candidates = grouped.get(title) || [];
      chosenItems.push(candidates[Math.floor(Math.random() * candidates.length)]);
    });

    if (chosenItems.length < requestedCount) {
      const remaining = shuffle(currentPool.filter((item) => !chosenItems.some((chosen) => chosen.id === item.id)));
      while (chosenItems.length < requestedCount && remaining.length) {
        chosenItems.push(remaining.pop());
      }
    }

    return chosenItems.slice(0, requestedCount).map((item, index) => {
      const quiz = item.quiz[Math.floor(Math.random() * item.quiz.length)];
      return {
        id: `exam-${Date.now()}-${index}-${item.id}`,
        itemId: item.id,
        prompt: quiz.prompt,
        options: quiz.options.slice(),
        correctIndex: quiz.correctIndex,
        correctFeedback: quiz.correctFeedback
      };
    });
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function escapeAttribute(value) {
    return escapeHtml(value).replace(/'/g, "&#39;");
  }

  function renderExamCard() {
    refs.detailCard.innerHTML = "";
    if (!state.examQuestions.length) {
      refs.detailCard.innerHTML = `<div class="empty">Build an exam from the current filtered pool to see it here.</div>`;
      return;
    }

    const wrapper = document.createElement("div");
    const head = document.createElement("div");
    head.className = "exam-head";
    const answeredCount = state.examQuestions.filter((question) => state.examAnswers[question.id]).length;
    const score = state.examQuestions.reduce((total, question) => total + (state.examAnswers[question.id]?.solved ? 1 : 0), 0);
    const percent = state.examQuestions.length ? Math.round((score / state.examQuestions.length) * 100) : 0;

    const headingBox = document.createElement("div");
    const title = document.createElement("h2");
    title.className = "session-title";
    title.textContent = "Generated Exam";
    const subtitle = document.createElement("p");
    subtitle.className = "meta";
    subtitle.textContent = `${state.examQuestions.length} questions built from the current filtered pool.`;
    const scoreLine = document.createElement("p");
    scoreLine.className = "meta";
    scoreLine.textContent = answeredCount === state.examQuestions.length
      ? `Score: ${score}/${state.examQuestions.length} (${percent}%)`
      : `Score so far: ${score}/${state.examQuestions.length} (${percent}%). ${answeredCount}/${state.examQuestions.length} answered.`;
    headingBox.append(title, subtitle, scoreLine);
    head.appendChild(headingBox);

    const reroll = document.createElement("button");
    reroll.type = "button";
    reroll.textContent = "Generate Again";
    reroll.style.width = "auto";
    reroll.addEventListener("click", openExamModal);
    head.appendChild(reroll);
    wrapper.appendChild(head);

    const list = document.createElement("div");
    list.className = "exam-list";

    state.examQuestions.forEach((question, index) => {
      const item = itemsById.get(question.itemId);
      const answer = state.examAnswers[question.id];
      const answered = Boolean(answer);

      const article = document.createElement("article");
      article.className = "exam-item";

      const heading = document.createElement("h3");
      heading.textContent = `Question ${index + 1}`;
      article.appendChild(heading);

      const details = document.createElement("details");
      const summary = document.createElement("summary");
      summary.className = "info-toggle";
      summary.textContent = "Show extra info";
      details.appendChild(summary);

      const meta = document.createElement("div");
      meta.className = "exam-meta";
      meta.innerHTML = `
        <div><strong>ILO:</strong> ${escapeHtml(item?.ilo || "")}</div>
        <div><strong>Title:</strong> ${escapeHtml(item?.title || "")}</div>
        <div><strong>Block:</strong> ${escapeHtml(item?.block || "")}</div>
        <div><strong>Week:</strong> ${escapeHtml(item?.week || "")}</div>
        <div><strong>Content Type:</strong> ${escapeHtml(item?.contentType || "")}</div>
        <div><strong>Link:</strong> ${item?.link ? `<a href="${escapeAttribute(item.link)}" target="_blank" rel="noreferrer">${escapeHtml(item.link)}</a>` : "No source link"}</div>
      `;
      details.appendChild(meta);
      article.appendChild(details);

      const prompt = document.createElement("p");
      prompt.className = "quiz-q";
      prompt.textContent = question.prompt;
      article.appendChild(prompt);

      const options = document.createElement("div");
      options.className = "options";
      question.options.forEach((option, optionIndex) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "opt";
        let labelPrefix = "";
        if (answer?.selected === optionIndex && optionIndex !== question.correctIndex) {
          button.classList.add("wrong");
          labelPrefix = "✗ Your answer: ";
        }
        if (answered && optionIndex === question.correctIndex) {
          button.classList.add("correct");
          labelPrefix = answer?.selected === optionIndex ? "✓ Correct answer: " : "✓ Correct answer: ";
        }
        button.textContent = `${labelPrefix}${option}`;
        button.disabled = answered;
        button.addEventListener("click", () => updateExamAnswer(question.id, optionIndex));
        options.appendChild(button);
      });
      article.appendChild(options);

      if (answer) {
        const feedback = document.createElement("p");
        const correct = answer.selected === question.correctIndex;
        feedback.className = `feedback${correct ? "" : " bad"}`;
        feedback.textContent = correct ? `${question.correctFeedback} 1 mark.` : `Incorrect. 0 marks. The correct answer is highlighted in green. ${question.correctFeedback}`;
        article.appendChild(feedback);
      }

      list.appendChild(article);
    });

    wrapper.appendChild(list);
    const finalScore = document.createElement("p");
    finalScore.className = "feedback";
    finalScore.textContent = answeredCount === state.examQuestions.length
      ? `Final score: ${score}/${state.examQuestions.length} (${percent}%).`
      : `Current score: ${score}/${state.examQuestions.length} (${percent}%). Answer the remaining questions to finish the exam.`;
    wrapper.appendChild(finalScore);
    refs.detailCard.appendChild(wrapper);
  }

  function renderPoolList(container, pool, activeId, emptyMessage, completed) {
    container.innerHTML = "";
    if (!pool.length) {
      container.innerHTML = `<div class="empty">${emptyMessage}</div>`;
      return;
    }

    pool.forEach((item) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = `pool-item${item.id === activeId ? " active" : ""}${completed ? " completed" : ""}`;
      button.addEventListener("click", () => {
        state.currentId = item.id;
        state.detailMode = "single";
        render();
      });

      const strong = document.createElement("strong");
      strong.textContent = item.ilo;
      const meta = document.createElement("span");
      meta.textContent = `${item.week} | ${item.contentType} | ${item.title}`;
      button.append(strong, meta);
      container.appendChild(button);
    });
  }

  function openExamModal() {
    const available = getCurrentPool(getFilteredItems()).filter((item) => item.quiz.length);
    const max = Math.max(1, Math.min(50, available.length));
    refs.examCountSlider.max = String(max);
    refs.examCountSlider.value = String(Math.min(Number(refs.examCountSlider.value) || 10, max));
    refs.examCountOutput.textContent = refs.examCountSlider.value;
    refs.examModal.classList.add("show");
  }

  function closeExamModal() {
    refs.examModal.classList.remove("show");
  }

  function buildExamFromModal() {
    const requested = Number(refs.examCountSlider.value);
    const available = getCurrentPool(getFilteredItems()).filter((item) => item.quiz.length);
    if (!available.length) {
      closeExamModal();
      setStatus("No quizzed ILOs are available in the current filtered pool.");
      render();
      return;
    }
    state.examQuestions = buildExamQuestions(Math.min(requested, available.length));
    state.examAnswers = {};
    state.detailMode = "exam";
    closeExamModal();
    setStatus(`Generated ${state.examQuestions.length} exam question${state.examQuestions.length === 1 ? "" : "s"}.`);
    render();
  }

  function render(forceSeed = false) {
    const filteredItems = getFilteredItems();
    const currentPool = getCurrentPool(filteredItems);
    const completedPool = getCompletedPool(filteredItems);
    const unseenPool = getUnseenPool(currentPool);

    ensureSelection(filteredItems);
    renderChips(refs.blockFilterList, blockValues, "excludedBlocks");
    renderChips(refs.weekFilterList, weekValues, "excludedWeeks");
    renderChips(refs.typeFilterList, typeValues, "excludedTypes");

    refs.totalCount.textContent = `${items.length} ILOs loaded`;
    refs.poolCount.textContent = `${currentPool.length} in current pool`;
    refs.cycleCount.textContent = state.allowRepeats ? "Repeats allowed" : `${unseenPool.length} unseen left`;
    refs.progressText.textContent = `${state.completedIds.size} of ${items.length} completed`;
    const percent = items.length ? Math.round((state.completedIds.size / items.length) * 100) : 0;
    refs.progressPercent.textContent = `${percent}%`;
    refs.progressFill.style.width = `${percent}%`;
    refs.resultsMeta.textContent = `${currentPool.length} available with repeats ${state.allowRepeats ? "on" : "off"}`;
    refs.completedMeta.textContent = `${completedPool.length} completed in this filter view`;

    if (state.detailMode === "exam") {
      renderExamCard();
    } else {
      renderSingleCard(itemsById.get(state.currentId) || currentPool[0] || completedPool[0] || null);
    }

    renderPoolList(refs.resultsList, currentPool, state.detailMode === "single" ? state.currentId : null, "No current-pool ILOs match the current filters.", false);
    renderPoolList(refs.completedList, completedPool, state.detailMode === "single" ? state.currentId : null, "No completed ILOs match the current filters yet.", true);

    refs.allowRepeatsToggle.checked = state.allowRepeats;
    updateSeedText(forceSeed);
  }

  refs.searchFilter.addEventListener("input", (event) => {
    state.filters.search = cleanText(event.target.value);
    render();
  });
  refs.allowRepeatsToggle.addEventListener("change", (event) => {
    state.allowRepeats = event.target.checked;
    setStatus("");
    render();
  });
  refs.randomButton.addEventListener("click", chooseRandomItem);
  refs.generateExamButton.addEventListener("click", openExamModal);
  refs.blockWhitelistAll.addEventListener("click", () => whitelistAll("excludedBlocks"));
  refs.blockBlacklistAll.addEventListener("click", () => blacklistAll("excludedBlocks", blockValues));
  refs.weekWhitelistAll.addEventListener("click", () => whitelistAll("excludedWeeks"));
  refs.weekBlacklistAll.addEventListener("click", () => blacklistAll("excludedWeeks", weekValues));
  refs.typeWhitelistAll.addEventListener("click", () => whitelistAll("excludedTypes"));
  refs.typeBlacklistAll.addEventListener("click", () => blacklistAll("excludedTypes", typeValues));
  refs.clearButton.addEventListener("click", clearFilters);
  refs.resetCycleButton.addEventListener("click", resetSeen);
  refs.resetCompletedButton.addEventListener("click", resetCompleted);
  refs.copySeedButton.addEventListener("click", copySeed);
  refs.applySeedButton.addEventListener("click", applySeed);
  refs.examCountSlider.addEventListener("input", () => {
    refs.examCountOutput.textContent = refs.examCountSlider.value;
  });
  refs.examConfirmButton.addEventListener("click", buildExamFromModal);
  refs.examCancelButton.addEventListener("click", closeExamModal);
  refs.examModal.addEventListener("click", (event) => {
    if (event.target === refs.examModal) closeExamModal();
  });

  if (items.length) {
    state.currentId = items[0].id;
  }

  render(true);
})();
