# How full-length videos get to YouTube

**2026-12-17 (daily ep056, ~09:50Z):** Sonap's Honey Bunny GitHub store WORKS again: import_media github_path OK (ep056 + a test import of ep054). The 12-16 ep055/mini011 retries also PUBLISHED. ep056 scheduled 12-18 00:00Z. ep054 is still marked manual upload (not re-scheduled, to avoid a duplicate if the user already uploaded it).

**2026-12-16 (daily ep055, ~09:42Z):** still broken: import_media github_path = 'GitHub Bad credentials', media_url (19.7 MB AAC-LC, destination drive) = 'Bad Request'. ep055 = manual upload. Manual-upload backlog in videos/: ep053, ep054, mini011, ep055.

**2026-12-16 (mini011, ~06:25Z):** still broken: media_storage reports github for the Honey Bunny channel, but import_media github_path = 'GitHub Bad credentials' and media_url (23 MB 720p AAC-LC, destination drive) = 'Bad Request'. mini011 = manual upload. User must reconnect GitHub in Sonap (Library) or save a fresh PAT (Settings → Social networks).

**2026-12-15 (daily ep054, ~09:35Z):** the 12-14 backlog posts (mini009, ep051, mini010, comp007, ep052) all PUBLISHED, but the Honey Bunny Sonap GitHub token is expired again for new imports: import_media github_path and schedule_post media_url = 'GitHub Bad credentials', media_url to drive = 'Bad Request'. ep054 and ep053 = manual upload.

**2026-12-14 (daily ep053, ~09:45Z):** the Honey Bunny Sonap GitHub token is expired AGAIN only hours after the backlog run: import_media github_path and schedule_post media_url = 'GitHub Bad credentials', media_url to drive = 'Bad Request'. ep053 = manual upload. The 5 backlog posts already scheduled for 12-14 20Z-12-15 01Z (mini009, ep051, mini010, comp007, ep052) may fail too - check list_posts after they are due.

**2026-12-14 (backlog run, user request):** Sonap's Honey Bunny GitHub store works again after the user reconnected it (github_path import OK). The deleted backlog videos (ep045, ep046, ep048, mini008, mini009, comp006) were re-rendered from their JSONs and re-committed; all 10 backlog videos are scheduled via Sonap: 12-13 20/21/22/23Z (ep045, ep046, mini008, comp006), 12-14 01Z ep048, 12-14 20/21/22/23Z (mini009, ep051, mini010, comp007), 12-15 01Z ep052 (00:00Z stays free for the daily episode). Each log entry has its sonap_post_id; cleanup deletes the file once list_posts shows it published.

**2026-12-13 (daily ep052, ~09:45Z):** still broken: github_path import = 'GitHub Bad credentials', schedule_post media_url (20 MB AAC-LC) = 'Bad Request'. ep052 = manual upload. Backlog not on YouTube (unless uploaded by hand): ep045, ep046, mini008, comp006, ep048, mini009, mini010, ep051, comp007, ep052.

**2026-12-13 (comp007, ~06:30Z):** still broken: import_media github_path = 'GitHub Bad credentials'. comp007 (88.7 MB, too big for media_url) = manual upload. Backlog not on YouTube (unless uploaded by hand): ep045, ep046, mini008, comp006, ep048, mini009, mini010, ep051, comp007. Note: 45-min comps no longer fit 95 MB at crf 29-35 (159/104+/102+ MB); 1280x720 2-pass 200k video + 64k audio = 88.7 MB.

**2026-12-12 (daily ep051, ~09:45Z):** still broken: github_path import = 'GitHub Bad credentials', media_url import (drive) = 'Bad Request'. ep051 = manual upload. Backlog not on YouTube (unless uploaded by hand): ep045, ep046, mini008, comp006, ep048, mini009, mini010, ep051.

**2026-12-12 (mini010, ~06:30Z):** still broken: media_storage says github:true for the Honey Bunny channel, but import_media github_path and schedule_post media_url both = 'GitHub Bad credentials'; import_media media_url with destination 'drive' = 'Bad Request'. mini010 = manual upload. User must reconnect GitHub in Sonap (Library) or save a fresh PAT (Settings → Social networks).

**2026-12-09 (daily ep048, ~09:45Z):** still broken: github_path import = 'Bad credentials', media_url (15.3 MB AAC-LC) import AND schedule_post = 'Bad Request'. ep048 = manual upload. Backlog not on YouTube: ep045, ep046, mini008, comp006, mini009, ep048.

**2026-12-09 (mini009, ~06:25Z):** the Honey Bunny channel's Sonap GitHub token is expired AGAIN ('Bad credentials' on github_path import), and media_url (18.7 MB, AAC-LC) still returns 'Bad Request'. mini009 = manual upload. Needs GitHub reconnected in Sonap (Library) or a fresh PAT under Settings → Social networks.

**2026-12-08 (daily run ~15:15 Colombo):** Sonap works again: `import_media` with the Honey Bunny channel_id + github_path succeeded, and the 12-08 backlog retry actually PUBLISHED ep044 (post 6710860f, 05:26Z). ep045, ep046, mini008 and comp006 are still NOT on YouTube (their Sonap posts were cancelled) — re-schedule them or upload by hand.

**2026-12-07/08:** the Honey Bunny channel's Sonap GitHub token is expired again ('Bad credentials'). Importing through the E Positive store still returns a media id, but the actual YouTube publish then FAILS (ep046 12-08 00:05Z, ep044 retry 12-08 04:45Z). A successful import is not proof the upload will work — check list_posts after the scheduled time. Fix: reconnect GitHub in Sonap (Library) for the Honey Bunny Kidz channel.

**US-time schedule (user, 2026-11-23 — OVERRIDES the Asia/Colombo Sonap times written in the daily / 10-minute / Sunday task prompts):** full-length videos go to YouTube through Sonap at **US evening (Eastern time)**: daily episode **7:00 PM America/New_York** on the run's date (EST until 2027-03-14 = 00:00Z next day; EDT = 23:00Z), Wed/Sat mini compilation **6:00 PM ET**, Sunday compilation **6:00 PM ET**. If two long videos would land in the same hour, move the older/backlog one to 5:00 PM ET. YouTube Shorts and Facebook stay on Buffer (unchanged).
**Storage fixed (2026-11-23):** the Honey Bunny Kidz Sonap channel (adfe09aa-…) now has its own GitHub store (honeybunny-media). Use `import_media` with `channel_id` = adfe09aa-76f1-48e7-940e-cbdf839012ad, `github_path` "videos/<file>.mp4", `destination` "github" (no size limit), then `schedule_post` with `media_ids`. The E Positive workaround below is no longer needed.

User's rule (2026-11-22): **full-length videos (daily full episodes, Wed/Sat mini compilations and Sunday compilations) are uploaded to YouTube with the Sonap app. Everything else (YouTube Shorts, Facebook Reels and Facebook video posts) stays on Buffer.** Metricool is no longer used for Honey Bunny Kidz (it only has the "වටේ" brand 7599584 — never post Honey Bunny videos there).

## Sonap route (default)
1. Load the Sonap tools with ToolSearch (`mcp__Sonap__*`). Channel: **"Honey Bunny Kidz" YouTube, id `adfe09aa-76f1-48e7-940e-cbdf839012ad`** (confirm with `list_channels`; never use the other channels on the desk: කලටි පොල්, Political Exposed, E Positive, Mimzi).
2. Media: call `media_storage` with that channel_id.
   - If it reports GitHub storage for this channel (repo honey-bunny-kidz/honeybunny-media), pass `github_path` = `videos/<file>.mp4` (no size limit).
   - Otherwise pass `media_url` = the raw.githubusercontent.com URL. `media_url` imports are limited to **25 MB**: re-encode first if needed, e.g. `ffmpeg -i in.mp4 -c:v libx264 -preset slow -crf 30 -pix_fmt yuv420p -c:a aac -profile:a aac_low -b:a 96k -movflags +faststart out.mp4` (5:20 episode -> ~22 MB; raise crf to 32–34 for longer videos). Use AAC-LC audio (Sonap: xHE-AAC often fails on YouTube). Commit the smaller file over videos/<file>.mp4 so the URL serves it.
3. `schedule_post` with channel_ids [that id], `scheduled_at` in UTC ISO-8601 (daily episode 17:30 Asia/Colombo = 12:00Z; mini compilation 17:00 = 11:30Z; Sunday compilation 16:00 = 10:30Z; if the time has passed, ~30 min from now), `title` = the YouTube title (≤100 chars), `body` = the YouTube description (2–3 lines for parents + chapters + "👍 Follow us on Facebook: https://facebook.com/1432376496625170" + hashtags), `timezone` "Asia/Colombo", plus `media_url`/`github_path`, `filename`, `mime` "video/mp4".
3b. Do NOT pass `tags` to schedule_post: Sonap splits them into single-word hashtags (#for #kids ...) appended to the description. Keep 4–6 hashtags inside the body instead.
3c. Two-step form that works (2026-11-22): `import_media` with `github_path` "videos/<file>.mp4" (+ `destination` "github") returns a media id; then `schedule_post` with `media_ids` [that id].
4. Sonap has no fields for made-for-kids, the AI-content label, custom thumbnail or captions: in the summary, give the user the thumbnail link and .srt link and remind them to set "Made for kids" + "Altered or synthetic content" + thumbnail in YouTube Studio (once per video) unless Sonap later adds these options.
5. Log `"youtube_long": "sonap"` and `"sonap_post_id": "<id>"` in log.json. The daily cleanup may delete the video from GitHub once `list_posts` shows that Sonap post as `published` (delivery_status published); if it is `failed`, keep the file and report it.
6. If Sonap fails (e.g. "Token has been expired or revoked", tool missing in this task), keep the file, log `"youtube_long": "manual upload by user"` and list the manual upload details (title, description, tags, video, thumbnail and .srt links) in the summary, plus the Sonap error.

## Storage note (2026-11-22)
The user linked the honeybunny-media repo in Sonap, but it landed on the **E Positive** channel's media store (github_override honey-bunny-kidz/honeybunny-media), not on the Honey Bunny Kidz channel. Until that is moved, import with `channel_id` = E Positive's id d8e05f0e-9a0f-4d37-923c-63248f5a6c02 and `github_path` (this only READS the file from our repo), then schedule_post with channel_ids = ONLY the Honey Bunny Kidz channel adfe09aa-76f1-48e7-940e-cbdf839012ad. Never publish Honey Bunny videos to E Positive. Once `list_channels` shows github_repo honeybunny-media on the Honey Bunny Kidz channel itself, use that channel_id instead.
