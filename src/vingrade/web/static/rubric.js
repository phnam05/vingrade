// Adds and removes criteria and levels on the rubric page. The server checks everything again.
const form = document.getElementById("rubric");
const total = document.getElementById("total");
let next = 1000; // Field names only need to be different from each other.

function copy(templateId, criterion) {
  const number = next++;
  const box = document.getElementById(templateId).content.firstElementChild.cloneNode(true);
  for (const field of box.querySelectorAll("[name]")) {
    field.name = criterion === undefined
      ? field.name.replace("c9999", "c" + number)
      : field.name.replace("c9999", "c" + criterion).replace("l9999", "l" + number);
  }
  if (criterion === undefined) box.dataset.criterion = number;
  return box;
}

function refresh() {
  for (const button of form.querySelectorAll("button[hidden]")) button.hidden = false;
  let sum = 0;
  for (const field of form.querySelectorAll('[name$="-max"]')) sum += Number(field.value.replace(",", ".")) || 0;
  total.value = Math.round(sum * 100) / 100;
}

form?.addEventListener("click", (event) => {
  const { add, remove } = event.target.dataset;
  const criterion = event.target.closest("[data-criterion]");
  let added = null;
  if (add === "criterion") {
    added = copy("new-criterion");
    document.getElementById("criteria").append(added);
  } else if (add === "level") {
    added = copy("new-level", criterion.dataset.criterion);
    criterion.querySelector("[data-levels]").append(added);
  } else if (remove === "level") {
    event.target.closest("[data-level]").remove();
  } else if (remove === "criterion") {
    criterion.remove();
  } else return;
  refresh();
  added?.querySelector("input").focus();
});
form?.addEventListener("input", refresh);
if (form) refresh();
