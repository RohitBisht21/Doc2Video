# Setup Guide - doc2video on GitHub Actions (free)

## 1. Create the GitHub repo

```bash
cd doc2video
git init && git add -A && git commit -m "doc2video pipeline"
gh repo create doc2video --public --source=. --push   # or push manually
```

Public repo = unlimited free Actions minutes (private = 2,000 min/month free,
a render uses ~5-8 min).

## 2. Get your free Gemini API key

aistudio.google.com -> Get API key -> create key (free tier).

## 3. Salesforce Connected App (for the workflow to call your org)

Setup -> App Manager -> New Connected App:
- Enable OAuth Settings, callback URL can be `https://localhost` (unused)
- OAuth scopes: `api`, plus `refresh_token` if you want
- Enable **Client Credentials Flow**
- After saving: Manage -> Edit Policies -> Client Credentials Flow ->
  set a "Run As" integration user (needs read on ContentVersion, create on
  ContentVersion / ContentDocumentLink)
- Copy the **Consumer Key** and **Consumer Secret**

## 4. Add repo secrets

Repo -> Settings -> Secrets and variables -> Actions -> New repository secret:

| Secret | Value |
|--------|-------|
| `GEMINI_API_KEY` | from step 2 |
| `SF_INSTANCE_URL` | `https://yourdomain.my.salesforce.com` |
| `SF_CLIENT_ID` | Consumer Key |
| `SF_CLIENT_SECRET` | Consumer Secret |

## 5. Test it

Actions tab -> "Render walkthrough video" -> Run workflow.
- Leave inputs empty: renders the bundled FlowDesk sample (no Salesforce needed)
- Or paste a ContentVersion Id (068...) of a Word/PDF doc in your org:
  it downloads the doc, renders, and uploads the MP4 back to Files

## 6. Trigger from Salesforce (Phase 4 preview)

Apex fires `repository_dispatch` (one HTTP callout):

```
POST https://api.github.com/repos/<owner>/doc2video/dispatches
Authorization: Bearer <github_pat>       // fine-grained PAT, contents:write
Accept: application/vnd.github+json

{"event_type":"render-video",
 "client_payload":{
   "content_version_id":"068xxxxxxxxxxxx",
   "record_id":"001xxxxxxxxxxxx",
   "title":"My Product Walkthrough"}}
```

Store the PAT in a Named Credential. The finished video appears in the org's
Files (linked to `record_id`) ~5-8 minutes later. The Phase 4 Salesforce app
(LWC + Apex) automates exactly this.

## Cost summary

GitHub Actions free tier + Gemini free tier + edge-tts (free) +
Remotion (free for individuals) = $0.
