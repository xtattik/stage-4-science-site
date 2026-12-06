window.MathJax = {
  // mhchem gives \ce{...} for chemical formulas and equations (Chemistry pages)
  loader: { load: ["[tex]/mhchem"] },
  tex: {
    packages: { "[+]": ["mhchem"] },
    inlineMath: [["\\(", "\\)"]],
    displayMath: [["\\[", "\\]"]],
    processEscapes: true,
    processEnvironments: true
  },
  options: {
    ignoreHtmlClass: ".*|",
    processHtmlClass: "arithmatex"
  }
};

document$.subscribe(() => {
  // On a full page load MathJax may still be starting up — it typesets the
  // page itself once ready, so there's nothing to reset yet.
  if (!MathJax.startup || !MathJax.startup.output) return;
  MathJax.startup.output.clearCache();
  MathJax.typesetClear();
  MathJax.texReset();
  MathJax.typesetPromise();
});
