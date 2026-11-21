# brave-search

A skill for an AI agent that connects it to live internet search via Brave Search. Instead of relying on outdated "from-memory" knowledge, the assistant works with fresh, verified sources.

## What It Can Do

- **Find answers and documents:** locates websites, articles, guides, reviews, and official rules.
- **Follow current events:** gathers fresh news from the past day, week, month, or a chosen date range.
- **Find visual materials:** retrieves photos, illustrations, and videos on a given topic.
- **Research a topic in depth:** collects excerpts from dozens of authoritative publications at once to examine a question from every angle.

## Understands Tasks Without Special Commands

You don't have to say "search the web." The skill activates both on direct search requests and whenever a task benefits from external experience:

- *"Find this week's latest news on electric vehicles"*
- *"Pick three winter photos of Lake Baikal and a couple of videos"*
- *"This process is failing on our side. Check industrial and best practices, and suggest how to build it properly"*
- *"Study how market leaders handle this according to world standards, compare the options, and adapt the best one for us"*

## Why You Can Trust the Results

- **Cross-checks multiple sources.** The assistant doesn't take the first blog post or random forum reply at face value. It compares information across several independent, authoritative publications and flags any disagreements openly.
- **Never fabricates.** If search is temporarily unavailable or not configured, the assistant states that directly instead of inventing a plausible-sounding answer.
- **Runs carefully and reliably.** The skill conserves your search quota, avoids redundant requests, and automatically switches to a backup retrieval method if the primary one isn't working on your machine.

## What You Need to Get Started

1. Sign up on the Brave Search portal (https://api-dashboard.search.brave.com/) and get an access key. The free monthly tier covers roughly a thousand search requests.
2. Place the `brave-search` folder into your AI agent's skills directory.
3. Add your key to your operating system's environment settings under the name `BRAVE_API_KEY` (the names `BRAVE_SEARCH_API` and `BRAVE_KEY_API` are also supported). Never paste the key inside the skill's own files — for security, it is always stored separately.
