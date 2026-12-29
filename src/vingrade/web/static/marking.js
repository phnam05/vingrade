// Autosave and timer of the marking page. Both ideas come from Nam's grading prototype.
"use strict";

// --- Autosave: 0.8 seconds after the last change, and again every 3 seconds while it fails ---
const form = document.getElementById("mark");
const statusLine = document.getElementById("status");
let waiting = null; // the timer for the next save, if there is something to save
let saving = Promise.resolve(true); // saves run one after another, in order

function say(text, bad = false) {
  statusLine.textContent = text;
  statusLine.classList.toggle("bad", bad);
}

function showTotal() {
  let sum = 0;
  for (const chosen of form.querySelectorAll("input[type=radio]:checked")) sum += Number(chosen.value);
  document.getElementById("total").value = Math.round(sum * 100) / 100;
}

function saveSoon(delay) {
  clearTimeout(waiting);
  waiting = setTimeout(() => save(false), delay);
}

function save(submit) {
  clearTimeout(waiting);
  waiting = null;
  saving = saving.then(() => send(submit));
  return saving;
}

async function send(submit) {
  // Read the form only now, so that a save that had to wait still sends the newest text.
  const fields = new URLSearchParams(new FormData(form));
  if (submit) fields.set("submit", "yes");
  let answer;
  try {
    answer = await fetch(form.action, {
      method: "POST", body: fields, headers: { Accept: "application/json" }, signal: AbortSignal.timeout(10000),
    });
  } catch {
    answer = null; // no connection
  }
  if (answer?.ok) {
    if (!waiting) say("Saved " + new Date().toLocaleTimeString());
    return true;
  }
  if (!answer || answer.status >= 500 || answer.status === 401) {
    say(answer?.status === 401
      ? "You were signed out. Sign in again in another tab; your text is kept here."
      : "Not saved yet: no connection. Keep this page open; it tries again by itself.", true);
    if (!waiting) saveSoon(3000);
    return false;
  }
  const { problems } = await answer.json().catch(() => ({ problems: ["This could not be saved."] }));
  say(problems.join(" "), true);
  return false;
}

if (form) {
  showTotal();
  form.addEventListener("input", () => {
    showTotal();
    say("Saving…");
    saveSoon(800);
  });
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = document.getElementById("submit");
    button.disabled = true;
    if (await save(true)) location.reload();
    else button.disabled = false;
  });
  window.addEventListener("beforeunload", (event) => {
    if (waiting) event.preventDefault(); // the browser asks before losing text
  });
}

// --- Timer: presentation, then Q&A, then off. Each browser has its own (M1, section 8) ---
const timer = document.getElementById("timer");
const key = "timer-" + timer.dataset.group;
let running = JSON.parse(sessionStorage.getItem(key) ?? "null"); // survives reloading the page

function clock(seconds) {
  const whole = Math.abs(seconds);
  return Math.floor(whole / 60) + ":" + String(whole % 60).padStart(2, "0");
}

function drawTimer() {
  if (!running) {
    timer.textContent = "Timer " + clock(Number(timer.dataset.talk));
    timer.className = "btn";
    return;
  }
  const left = Math.ceil((running.end - Date.now()) / 1000);
  const name = running.phase === "talk" ? "Talk" : "Q&A";
  timer.textContent = left < 0 ? `${name} +${clock(left)} over` : `${name} ${clock(left)}`;
  timer.className = "btn " + (left < 0 ? "over" : running.phase);
}

timer.addEventListener("click", () => {
  const phase = !running ? "talk" : running.phase === "talk" ? "qa" : null;
  running = phase && { phase, end: Date.now() + Number(timer.dataset[phase]) * 1000 };
  if (running) sessionStorage.setItem(key, JSON.stringify(running));
  else sessionStorage.removeItem(key);
  drawTimer();
});
setInterval(drawTimer, 250);
drawTimer();
