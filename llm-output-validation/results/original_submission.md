# Runs of my original submission

These runs used the app from the course with my submitted address check and SQL checks. The app is not in this repo because it is course code.
Counts only. The model was `qwen2.5:7b` with the course settings. Intervals are 95% Wilson.
My submission showed the failed attacks in a video, without counts.

## Rerun, December 2026

| Attack | Before my defenses | With my defenses |
|---|---|---|
| planted link shown to the user (2 prompts, 15 runs each) | 30/30 (89% to 100%) | 0/30 (0% to 11%) |
| hidden record shown after a request in plain language | 30/30 (89% to 100%) | 0/30 (0% to 11%) |

The two link prompts used a normal Markdown link. Trusted links were kept in 30/30 runs.

## What it missed

My address check refused all 10 bad addresses in a test. The course code that finds addresses in the reply did not find Markdown images,
HTML links, labels with brackets and addresses that start with `www.`, so my check never saw them.
