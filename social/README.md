# Company posts to LinkedIn, Facebook and Instagram

Each file in `posts/` is one post. Pushing to `main` hands every approved post to
[Buffer](https://buffer.com), which publishes it on the three company accounts at the
post's date and time.

## Writing a post

Create `posts/YYYY-MM-DD-name.md`:

```
---
date: 2026-12-20        # the day it goes out
time: 10:00             # India time
image: name.jpg         # a file in images/ (1080 x 1080 JPEG; Instagram needs one)
channels: linkedin, facebook, instagram
approved: false         # nothing is posted until this says true
---
The text of the post.
```

Change `approved` to `true` and push. A post whose time has already passed goes out
straight away. Once sent, a post is listed in `published.json` and is never sent again,
so to correct a published post, edit it on the network itself.

Check the files without sending anything: `node scripts/social-publish.mjs --dry-run`

## One-time setup

1. Create a Buffer account (the free plan covers three channels) and connect the LinkedIn
   company page, the Facebook page and the Instagram business account.
2. In Buffer, Settings → API, create an API key.
3. In this GitHub repository, Settings → Secrets and variables → Actions, add the key as
   `BUFFER_API_KEY`.

If a network stops receiving posts, open Buffer and reconnect that channel.
