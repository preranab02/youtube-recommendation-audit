# Platform, privacy, and research-ethics notes

## YouTube data access

The official YouTube Data API exposes resources such as video and channel metadata, search results, playlists, and comments. Its `videos.list` method retrieves video resources for supplied IDs or supported chart queries, but it isn't a documented endpoint for a viewer's personalized Home or Up Next feed.

YouTube's API developer policies prohibit scraping YouTube applications, so this project has no browser automation, DOM scraping, hidden endpoint calls, cookie extraction, or automated account activity.

## Manual observations

I record observations manually, including for the completed pilot. Before the full 8-week collection starts in summer 2027, I'll review the procedure against the current YouTube Terms of Service. I don't automate views, likes, subscriptions, or comments, I don't try to manipulate recommendation metrics, and I record only what the audit needs.

## Privacy and security

- Data files use pseudonymous profile IDs only.
- No passwords, session cookies, auth tokens, or recovery details are stored anywhere.
- I don't collect information about other viewers.
- Screenshots stay private and local, and are never uploaded to GitHub. Public outputs use video IDs and category labels only.
- The AWS buckets are private and use least-privilege IAM permissions, and I check costs before enabling anything paid.

## Official references checked (December 15, 2026)

- [YouTube Data API overview](https://developers.google.com/youtube/data)
- [YouTube Data API `videos.list` method](https://developers.google.com/youtube/data/reference/rest/v3/videos/list)
- [YouTube API Services Developer Policies](https://developers.google.com/youtube/terms/developer-policies)
- [YouTube Terms of Service](https://www.youtube.com/t/terms)
- [YouTube Researcher Program](https://research.youtube/)
