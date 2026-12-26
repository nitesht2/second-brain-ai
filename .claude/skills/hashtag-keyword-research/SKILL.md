---
name: hashtag-keyword-research
description: >
  Builds searchable, niche-fit hashtag and keyword sets so your reels surface in Explore and in
  search.
  Use when the user says "hashtags for this", "keyword research", "how do I get in Explore", "what tags should I use".
user-invokable: true
argument-hint: "[your topic or reel]"
license: MIT
metadata:
  author: Ootto
  version: "1.1.0"
  category: content
---

# Hashtag & Keyword Research — get found in search, not just the feed

Builds searchable, niche-fit hashtag and keyword sets so your reels surface in Explore and in
search.


## When to use
You want reels surfacing in search and Explore, not just the follower feed.

## What you'll need
The reel topic and your niche. With the **Monid** connector, Claude checks real hashtag sizes first.
Without it, this still works, but the sizes are guesses and Claude must label them that way.

## Look up real numbers first (Monid)
1. **Hashtag sizes:** run `everyinfra` `/instagram/hashtag_search` with body `{keyword}`, one word with
   no spaces, for 2 to 4 words from the topic. It returns up to about 15 tags that Instagram suggests,
   with post counts, for $0.000556 a call.
2. **What people ask:** run `sft` `/free/reddit/search` with body `{query, sort: "top", postedWithin:
   "this-year"}`. It is free. Use the wording of the titles for the search phrase.
3. **Tags that peers use:** run `sft` `/free/instagram/reels` with body `{handle}` for 1 to 3 peers. It
   is free. Read the tags in the captions of their best reels.

Call `monid_inspect` before each source, and always pass `maxCost` to `monid_run` (`0` for the free ones).
Before the first paid call in a task, tell the user the expected total and get their OK.

## Instructions
Give Claude the input and run this.

```
You are my search strategist. Reel: [TOPIC]. Niche: [NICHE].

1. CAPTION KEYWORDS: the searchable phrase for my first caption line. This matters more than tags now —
   captions are indexed.
2. SPOKEN KEYWORD: the phrase to say out loud in the reel. Transcripts are indexed too.
3. HASHTAGS: 5 at most, which is Instagram's limit per post. Use 1 broad, 2 mid-size and 2 niche, with
   the post count next to each. All-broad means competing with accounts a hundred times my size for nothing.
4. CORE vs ROTATING: which 1 or 2 of the 5 to reuse every post, and 5 spares to swap in per topic.
5. AVOID: banned, spammy or wildly off-fit tags.
6. THE SEARCH I'M TRYING TO WIN, stated as the phrase a real person would type.
```

**Honesty:** Don't pad to 5 for the sake of it. Three tags that fit beat five that don't. A big post count
shows how crowded a tag is, not how many people search for it.

**Next:** [caption-and-hashtags](../caption-and-hashtags/SKILL.md)

---

Built by **[Ootto](https://www.ootto.ai)** — the AI autopilot that connects your tools once and runs the busywork for you, automatically. [Book a demo →](https://www.ootto.ai)
