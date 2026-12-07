# AI Reels Factory — Deep Hindi Voice

Upload main.py, requirements.txt and .github/workflows/reels.yml to the root of your GitHub repository, replacing the old versions. Keep existing secrets GEMINI_API_KEY, IG_USER_ID and IG_ACCESS_TOKEN. No new voice API key is needed.

Default voice: hi-IN-MadhurNeural, rate -5%, pitch -8Hz. FFmpeg applies gentle EQ, compression and loudness normalization. Optional repository variables VOICE, VOICE_RATE and VOICE_PITCH override defaults. Try -4Hz if the voice sounds too deep.

Actions > AI Reels Factory > Run workflow: leave publish unchecked to preview. Download reel artifact after success. Set AUTO_PUBLISH=true only after checking the preview. Existing schedule is 12 PM and 7 PM IST. To stop automatic publishing set AUTO_PUBLISH=false.

Edge TTS uses an unofficial online service, without a guaranteed free quota or availability. Check service terms for intended publishing use. Gemini script generation and GitHub Actions remain subject to quotas. Instagram requires a professional account, valid token and publishing permission. No live API or Instagram publishing test has been performed. Voice is synthetic, not a human recording. Existing visual and publishing code is retained.
