---
title: LLM Summaries
---

```js
const summaries = [
  await FileAttachment("./data/llm_summaries/what-do-you-primarily-use-this-page-for.xhigh.json").json(),
  await FileAttachment("./data/llm_summaries/what-s-the-most-frustrating-thing-about-the-current-page-if-anything.medium.json").json(),
  await FileAttachment("./data/llm_summaries/if-we-could-make-exactly-one-improvement-which-would-have-the-biggest-impact-for.high.json").json(),
  await FileAttachment("./data/llm_summaries/are-there-features-from-other-satellite-tools-that-you-wish-this-site-had.xhigh.json").json(),
  await FileAttachment("./data/llm_summaries/can-you-think-of-data-we-should-be-collecting-that-we-are-not.xhigh.json").json()
];
```

# LLM Summaries

These summaries were generated column-by-column from redacted free-text survey answers. They are useful for synthesis and comparison, but should be checked against the source excerpts before making final decisions.

<div class="grid grid-cols-2">
${summaries.map((item) => html`<article class="card">
  <h2>${item.source_column}</h2>
  <p><strong>${item.summary.response_count}</strong> answers. Model: <code>${item.model}</code>; reasoning: <code>${item.reasoning_effort ?? "default"}</code>.</p>
  <p>${item.summary.summary}</p>
</article>`)}
</div>

## Individual Pages

- [Primary use](./summaries/primary-use)
- [Frustrations](./summaries/frustrations)
- [One improvement](./summaries/one-improvement)
- [Other tools](./summaries/other-tools)
- [Missing data](./summaries/missing-data)
