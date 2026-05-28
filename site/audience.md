---
title: Audience Profile
---

```js
const devices = await FileAttachment("./data/device_counts.csv").csv({
  typed: true,
})
const frequencies = await FileAttachment("./data/frequency_counts.csv").csv({
  typed: true,
})
const totalResponses = d3.sum(devices, (d) => d.count);
const dailyOrMore = d3.sum(
  frequencies.filter((d) => /day|Multiple/.test(d.frequency)),
  (d) => d.count,
);
```

# Audience Profile

The respondents are mostly frequent users, and most access the page from a desktop or laptop. Phone use still matters because field and shack workflows show up clearly in the qualitative answers.

## Device Used

```js
Plot.plot({
  marginLeft: 140,
  height: 240,
  x: { grid: true, label: "responses" },
  y: { label: null },
  marks: [
    Plot.barX(devices, {
      x: "count",
      y: "device",
      sort: { y: "-x" },
    }),
    Plot.text(devices, {
      x: "count",
      y: "device",
      text: "count",
      dx: 8,
      textAnchor: "start",
    }),
  ],
})
```

## Visit Frequency

```js
Plot.plot({
  marginLeft: 150,
  height: 240,
  x: { grid: true, label: "responses" },
  y: { label: null },
  marks: [
    Plot.barX(frequencies, {
      x: "count",
      y: "frequency",
      sort: { y: "-x" },
    }),
    Plot.text(frequencies, {
      x: "count",
      y: "frequency",
      text: "count",
      dx: 8,
      textAnchor: "start",
    }),
  ],
})
```
