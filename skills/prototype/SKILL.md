---
name: prototype
description: "Answer a design or empirical question with a small throwaway experiment, then recommend an option."
disable-model-invocation: true
---

# Prototype

State the question and the observation that would settle it. When the repo records its principles or goals (`PRINCIPLES.md`, `GOALS.md`, `DECISIONS.md` or similar), read them first and judge the options against them. If it has none, say which goal you assumed.

Check what is already known: the code, earlier attempts and primary sources. A source's claim is a lead until you see it hold here.

Build the smallest thing that produces the observation, separate from production paths. When the choice is novel, build two or three materially different versions; a second flavor of the first does not count. For visual alternatives, add labels and a shared switcher so the user can give a precise verdict.

Exercise it against the question, not a happy-path demo. Include the case most likely to prove your favorite wrong.

Report what you ran, what you saw and the option you recommend, naming the principle or goal that decided it. Say what the experiment cannot show. Leave choices of taste or product direction to the user. If the result contradicts a recorded principle or goal, propose the edit instead of making it. Carry the work into production only when asked.
