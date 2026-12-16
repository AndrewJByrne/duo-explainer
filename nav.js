// Shared "back to the demo menu" button. Loaded by every demo page.
(function () {
  const a = document.createElement("a");
  a.href = "/menu";
  a.textContent = "☰";
  a.title = "All demos";
  a.setAttribute("aria-label", "All demos");
  a.style.cssText = [
    "position:fixed", "top:4px", "left:50%", "transform:translateX(-50%)", "z-index:50",
    "width:30px", "height:26px", "line-height:26px", "text-align:center", "border-radius:8px",
    "background:rgba(20,25,32,.75)", "border:1px solid #26303b", "color:#8a96a3",
    "font:15px/26px system-ui,sans-serif", "text-decoration:none", "opacity:.55",
  ].join(";");
  a.onmouseenter = () => (a.style.opacity = "1");
  a.onmouseleave = () => (a.style.opacity = ".55");
  document.body.appendChild(a);
})();
