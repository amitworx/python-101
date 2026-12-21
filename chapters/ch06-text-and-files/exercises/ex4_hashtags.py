"""Exercise 6.4: pull hashtags and @mentions out of a social-media post."""

import re

HASHTAG = re.compile(r"(?<!\w)#(\w+)")
MENTION = re.compile(r"(?<!\w)@(\w+)")


def tags(post: str) -> dict[str, list[str]]:
    return {
        "hashtags": [t.lower() for t in HASHTAG.findall(post)],
        "mentions": MENTION.findall(post),
    }
