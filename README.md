# XNITEBOT

A small Vinted deal scanner designed to run from GitHub Actions.

## Important limitation

This package can automatically scan public Vinted search pages and produce matching item links. It does **not** contain a fake WhatsApp API, stolen session, or bypass for WhatsApp authentication.

A GitHub runner can keep scanning while your laptop is off. Sending a private WhatsApp message from that runner requires an authenticated WhatsApp delivery mechanism. This project therefore writes alerts to `alerts.json` and the GitHub Actions run log instead of pretending that WhatsApp can be automated without a communication interface.

## Filters included

- Trackpants / Trainingshosen: <= €11
- Nike / football training suits: <= €20
- Ralph Lauren / Lacoste polos: <= €15
- Nike football track jackets: <= €15

Edit `config.json` if you want to change them.

## GitHub setup

1. Create a GitHub repository, e.g. `vinted-sniper`.
2. Upload all files from this folder, including `.github/workflows/scan.yml`.
3. Open **Actions** in GitHub.
4. Enable workflows if GitHub asks.
5. Open **XNITEBOT Scanner** and click **Run workflow** for the first test.
6. The scheduled workflow runs every 15 minutes. GitHub Actions is not a guaranteed real-time 24/7 service, so there can be delays.
7. Open the workflow run and inspect the generated `alerts.json` artifact.

## Local test

Windows:
- double-click `run.bat`
- or open a terminal in the folder and run `py scanner.py`

The scanner is deliberately conservative: it uses public search URLs and does not attempt to bypass login, CAPTCHA, rate limits, or anti-bot controls.
