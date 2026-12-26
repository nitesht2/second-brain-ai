---
name: caption-and-hashtags
description: >
  Write the caption, hashtag set, and first comment for a reel or post. Use when
  the user says "caption", "hashtags", "write the description", "what do I write
  under this", "first comment", or "post copy".
user-invokable: true
argument-hint: "[what the reel/post is about]"
license: MIT
metadata:
  author: Ootto
  version: "1.1.0"
  category: content
---

# Caption & Hashtags

Write the caption, up to 5 hashtags, and a first comment that drives saves, follows, and reach.

## When to use
The video's done — now you need the copy that gets it shared and the hashtags that get it found, without looking spammy.

## What you'll need
What the reel is about, the platform, your niche, and the goal (saves / follows / comments / link). Optional: your handle and brand voice.

**Hashtags:** use the 5 from [hashtag-keyword-research](../hashtag-keyword-research/SKILL.md) if it has
already run for this topic. If not, and the Monid connector is available, run that skill's lookup first, so
the tags are picked on real sizes. Otherwise suggest tags and say their sizes were not checked.

## Instructions
Run this prompt:

```
You are my social copywriter. Write the post copy for this reel.

Reel: [what it's about]   Platform: [Reels/TikTok/Shorts]   Niche: [niche]
Goal: [saves / follows / comments / DMs]

Give me:
1. CAPTION — a strong first line (it's the only line shown before "more"), then 2-4 short lines of value, then one clear CTA. No hashtag soup in the caption.
2. HASHTAGS — 5 at most (Instagram's limit per post): 1 broad (1M+), 2 mid (100k-1M), 2 niche (<100k). Put them in the first comment, not the caption.
3. FIRST COMMENT — the hashtags + a question that sparks replies (comments boost reach).
4. ALT TEXT — one accessible description of the video.

Match the niche's language. No emojis-as-bullets unless on-brand.
```

**Obsidian memory tip:** With your vault connected (Filesystem MCP), ask Claude to "reuse the hashtag sets and CTA style from my best-saved posts." Your proven tags beat a generic list.

**Tip:** The first line of the caption is a second hook. Make it earn the "…more" tap.

---

Built by **[Ootto](https://www.ootto.ai)** — the AI autopilot that connects your tools once and runs the busywork for you, automatically. [Book a demo →](https://www.ootto.ai)
