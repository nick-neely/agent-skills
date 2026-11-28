// Tabs with the WAI-ARIA keyboard model: arrows, Home and End move between
// tabs and select as they go; only the selected tab is in the tab order.

for (const root of document.querySelectorAll<HTMLElement>("[data-tabs]")) {
  const tabs = [...root.querySelectorAll<HTMLButtonElement>('[role="tab"]')];

  const select = (tab: HTMLButtonElement, focus = false) => {
    for (const t of tabs) {
      const on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute("aria-controls") ?? "")?.toggleAttribute("data-on", on);
    }
    if (focus) tab.focus();
    // A command measured while its panel was hidden has no width to fit to.
    document.getElementById(tab.getAttribute("aria-controls") ?? "")?.querySelectorAll<HTMLElement>("[data-cmd]").forEach((pre) => window.commandFit.fit(pre));
  };

  root.addEventListener("click", (event) => {
    const tab = (event.target as Element).closest<HTMLButtonElement>('[role="tab"]');
    if (tab) select(tab);
  });

  root.addEventListener("keydown", (event) => {
    const i = tabs.indexOf(event.target as HTMLButtonElement);
    if (i < 0) return;
    const next = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    select(tabs[(next + tabs.length) % tabs.length], true);
  });
}
