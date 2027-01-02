// Local Explorer has a sibling study page. The single-file export has none.
(() => {
  const tabs = document.getElementById("tabs");
  if (!tabs) return;
  const row = document.createElement("p");
  row.className = "small";
  const link = document.createElement("a");
  link.href = "field-notes.html";
  link.target = "_blank";
  link.rel = "noopener";
  link.textContent = "Field notes";
  row.append(link, " · Local media");
  tabs.after(row);
})();
