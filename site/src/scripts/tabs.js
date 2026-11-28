// Tabs with the WAI-ARIA keyboard model: arrows, Home and End move between
// tabs and select as they go; only the selected tab is in the tab order.
// Inlined ahead of the markup it serves, with handlers on the document, so the
// tabs work from first paint instead of waiting for the page's module bundle.
(() => {
  const tabsOf = (tab) => [...tab.closest("[data-tabs]").querySelectorAll('[role="tab"]')];

  const select = (tab, focus) => {
    for (const t of tabsOf(tab)) {
      const on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute("aria-controls"))?.toggleAttribute("data-on", on);
    }
    if (focus) tab.focus();
  };

  document.addEventListener("click", (event) => {
    const tab = event.target instanceof Element && event.target.closest('[data-tabs] [role="tab"]');
    if (tab) select(tab, false);
  });

  document.addEventListener("keydown", (event) => {
    const tab = event.target instanceof Element && event.target.closest('[data-tabs] [role="tab"]');
    if (!tab) return;
    const tabs = tabsOf(tab);
    const i = tabs.indexOf(tab);
    const next = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    select(tabs[(next + tabs.length) % tabs.length], true);
  });
})();
