# AI Reels Factory V4
Original template-based SVG cartoon animation, Gemini script, ElevenLabs narration with character timestamps, Remotion rendering. Not a generative video model. Mouth movement is approximate, not phoneme lip sync. Two recurring characters, four settings, three actions, synthesized background loop. No Instagram scraping. Google Trends RSS is best effort.

## Install
Back up existing repository. Replace main.py, requirements.txt, package.json, README.md, add src/index.jsx, replace .github/workflows/reels.yml (do not leave duplicate scheduled workflows). Existing secrets GEMINI_API_KEY and ELEVENLABS_API_KEY, variable ELEVENLABS_VOICE_ID remain. GEMINI_MODEL must be a model available to your key; default gemini-2.5-flash-lite. Existing model variable overrides default. Run Actions > AI Reels Factory V4 > Run workflow, leave publish unchecked. Download artifact. Every run generates paid ElevenLabs audio; no automatic retry. Check remaining credits and voice eligibility. Set AUTO_GENERATE=true only after successful preview; schedules 12:00 and 19:00 IST, GitHub may delay.

## Optional Instagram posting
Requires professional Instagram account connected to Facebook Page, authorized Meta Graph API token with publishing permissions, IG_USER_ID and supported IG_API_VERSION. Requires S3-compatible storage: VIDEO_BUCKET, optional S3_ENDPOINT, AWS_DEFAULT_REGION, secrets AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY. Configure storage lifecycle deletion and restrict credentials to the bucket. Presigned video URL must be accessible to Meta. Storage may cost money. Test manual publishing first, then AUTO_PUBLISH=true. No posting by default. Do not rerun a successful publish without checking Instagram for duplicates. No credentials included. Remotion license terms and third-party quotas apply.

## Testing status
Python syntax and ZIP structure checked; dependency installation, actual API calls, rendering and publishing require live GitHub test. No guarantee of viral quality or exact reference match.
