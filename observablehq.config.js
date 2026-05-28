export default {
  title: "AMSAT Status Survey",
  root: "site",
  output: "dist",
  base: "/amsat-status-page-survey/",
  theme: "air",
  sidebar: true,
  toc: true,
  preserveExtension: true,
  pages: [
    {name: "Findings", path: "/"},
    {name: "Audience profile", path: "/audience"},
    {
      name: "LLM summaries",
      path: "/summaries",
      open: true,
      pages: [
        {name: "Primary use", path: "/summaries/primary-use"},
        {name: "Frustrations", path: "/summaries/frustrations"},
        {name: "One improvement", path: "/summaries/one-improvement"},
        {name: "Other tools", path: "/summaries/other-tools"},
        {name: "Missing data", path: "/summaries/missing-data"}
      ]
    },
    {name: "Method", path: "/method"}
  ],
  footer: "AMSAT Satellite Status Page user survey analysis. Built as a static Observable Framework site."
};
