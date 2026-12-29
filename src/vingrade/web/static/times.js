// Show times in the reader's own time zone. Without this script they are shown in UTC.
for (const one of document.querySelectorAll("time[datetime]")) {
  one.title = one.textContent;
  one.textContent = new Date(one.dateTime).toLocaleString(undefined, {
    dateStyle: "medium", timeStyle: "medium",
  });
}
