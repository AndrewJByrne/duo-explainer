// Shared "back to the demo menu" button. Loaded by every demo page.
(function () {
  // Small screens and large system text (the Duo): the start and end cards scroll instead of running off the page.
  const fit = document.createElement("style");
  fit.textContent = `
    #overlay { grid-template-rows: minmax(0, 1fr); }
    #overlay .card, #overlay .card2 { max-height: 100%; overflow-y: auto; align-self: safe center; pointer-events: auto; padding: 8px 0; }
    @media (max-height: 560px) {
      #overlay h1 { font-size: 22px; margin-bottom: 4px; }
      #overlay p { font-size: 13px; line-height: 1.35; margin-bottom: 8px; }
      #overlay .qbtn, #overlay .topic { font-size: 14px; line-height: 1.25; padding: 6px 12px; margin-bottom: 5px; }
    }`;
  document.head.appendChild(fit);

  // Keep the hinge width (?gap=) when moving between demos.
  const gap = new URLSearchParams(location.search).get("gap");
  const a = document.createElement("a");
  a.href = gap === null ? "/menu" : "/menu?gap=" + encodeURIComponent(gap);
  a.textContent = "☰";
  a.title = "All demos";
  a.setAttribute("aria-label", "All demos");
  a.style.cssText = [
    // top right of the LEFT screen: the centre of the window is inside the hinge and cannot be seen or tapped
    "position:fixed", "top:4px", `left:calc(var(--seg1, calc(50vw - ${(gap === null ? 34 : +gap || 0) / 2}px)) - 46px)`, "z-index:50",
    "width:40px", "height:32px", "text-align:center", "border-radius:8px",
    "background:rgba(20,25,32,.75)", "border:1px solid #26303b", "color:#e8edf2",
    "font:19px/30px system-ui,sans-serif", "text-decoration:none", "opacity:.85",
  ].join(";");
  a.onmouseenter = () => (a.style.opacity = "1");
  a.onmouseleave = () => (a.style.opacity = ".85");
  document.body.appendChild(a);
})();
