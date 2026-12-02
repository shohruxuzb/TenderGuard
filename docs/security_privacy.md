# TenderGuard – security & privacy

## Data
- **Only public data** from etender.uzex.uz: company names, tax IDs (STIR), prices, dates, number of bidders.
- **No personal data is collected** beyond what the platform publishes. Some suppliers are individual
  entrepreneurs (YaTT / ЧП) whose names are part of the public procurement record; they are shown only as the
  platform shows them.
- **No access protections are bypassed.** Protocol PDFs (losing bidders) are encrypted by the site; we do not decrypt
  them and only download them by hand, through the site's own button, for cases selected for review.
- Collection is polite: one request at a time with pauses, resumable, identified User-Agent.

## Access & accountability
- **Access token:** set `TG_API_TOKEN` to require a key for every API call (dashboard asks once, stores it in the
  browser). Without it the tool runs in demo mode.
- **Audit log:** every API call (time, client address, endpoint, query) is written to `logs/audit.log`, so it is known
  who opened which case.
- The dashboard runs **locally / inside the Committee network**; it needs no internet connection and sends no data out.
- **LLM case notes are optional.** If enabled, only the computed facts of one case (names, numbers) are sent; with no
  key, a local template is used and nothing leaves the machine. For production, a locally hosted model can be used.

## Fairness & explainability
- Every score comes with written reasons and the top model factors (SHAP), so an inspector can see *why* a case was
  flagged and dismiss weak ones.
- Scores are **screening signals, not evidence**. The UI and every export say so. Decisions stay with inspectors.
- Known biases: small customers with few suppliers can look concentrated for legitimate reasons (e.g. a single
  local provider). Rules require minimum deal counts; inspectors should check market context.

## Production checklist
- HTTPS reverse proxy, user accounts with roles (inspector / head / admin) instead of one token.
- Log retention policy and periodic review of the audit log.
- Feedback buttons (confirmed / dismissed) to measure precision and retrain.
