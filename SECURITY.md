# Security Policy

## Reporting a Vulnerability

If you find a security issue, please do not open a public issue with exploit details. Contact the maintainer privately through the email listed on the GitHub profile, then include:

- A short description of the issue
- Steps to reproduce
- Impact and affected area
- Suggested fix, if known

## Scope

Security-sensitive areas include uploaded job text, API endpoints, extension behavior, stored scan history, CSV export, and model or dataset handling.

## Secret Handling

Never commit `.env` files, API keys, tokens, private datasets, user data, or production scan exports. Use local environment files and deployment-provider secret storage.
