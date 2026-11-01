# Third-Party / Public Plugin Lifecycle

Only relevant when the user explicitly chose the **Third-Party/Public Plugin** path in Step 1 (see [trmnl-overview.md](trmnl-overview.md)) — this is the path that requires the user to host and maintain their own web server, in exchange for full control and the ability to distribute to other TRMNL users. Don't pull this into a Private Plugin build; it's a materially bigger commitment (OAuth, standing infrastructure, per-user token management).

## Registration

`POST https://usetrmnl.com/plugins/my/new` with:

| Field | Required | Purpose |
|---|---|---|
| Name | yes | Branded title |
| Description | yes | Differentiates it in the marketplace |
| Icon | no | PNG preferred |
| Installation URL | yes | Where TRMNL sends users to begin install (your OAuth authorize redirect) |
| Installation Success Webhook URL | yes | TRMNL POSTs here once a user completes install |
| Plugin Management URL | yes | Where TRMNL redirects an installed user to manage their settings |
| Plugin Markup URL | yes | TRMNL POSTs here to request rendered screen content |
| Uninstallation Webhook URL | yes | TRMNL POSTs here when a user uninstalls |

## Install flow (OAuth2, authorization-code style)

1. TRMNL redirects the user to your Installation URL with a `code`.
2. Your server exchanges it: `POST https://usetrmnl.com/oauth/token` with `code`, `client_id`, `client_secret`, `grant_type: authorization_code` → response `{"access_token": "..."}`.
3. TRMNL then POSTs to your Installation Success Webhook URL with the installed user's profile:

```json
{
  "user": {
    "name": "Ronak J", "email": "ronak@usetrmnl.com",
    "first_name": "Ronak", "last_name": "J", "locale": "en",
    "time_zone": "Pacific Time (US & Canada)", "time_zone_iana": "America/Los_Angeles",
    "utc_offset": -28800, "plugin_setting_id": 1234,
    "uuid": "674c9d99-cea1-4e52-9025-9efbe0e30901"
  }
}
```
Headers: `Authorization: Bearer <access_token>`, `Content-Type: application/json`.

`plugin_setting_id` is what lets you build a working redirect URI back into this specific user's settings later.

## Plugin management redirect

When a user opens their installed plugin's settings, TRMNL redirects to your Plugin Management URL with a `uuid` query param identifying them (`GET https://yourapp.com/manage?uuid={uuid}`) — your server is responsible for looking up and rendering that user's own settings UI.

## Screen generation (the core render loop)

TRMNL polls your Plugin Markup URL on the plugin's refresh schedule:

```
POST plugin_markup_url
Authorization: Bearer <access_token>
Content-Type: application/x-www-form-urlencoded

user_uuid=xx&trmnl=<metadata-object>
```

The `trmnl` metadata object mirrors what a Private Plugin template receives automatically — `user` (name/locale/timezone), `device` (friendly_id, percent_charged, wifi_strength, height, width), `system.timestamp_utc`, `plugin_settings.instance_name`. Your server must respond with **all four** markup keys for marketplace publication eligibility:

```json
{
  "markup": "<div class=\"view view--full\">...</div>",
  "markup_half_horizontal": "<div class=\"view view--half_horizontal\">...</div>",
  "markup_half_vertical": "<div class=\"view view--half_vertical\">...</div>",
  "markup_quadrant": "<div class=\"view view--quadrant\">...</div>",
  "shared": ""
}
```

The Framework classes and Liquid-equivalent markup patterns are the same as a Private Plugin's — see [trmnl-framework-css.md](trmnl-framework-css.md) — the difference is *who* renders the HTML (your server, not TRMNL's Liquid engine) and *when* (on-demand ping, not a hosted template).

## Uninstall

`POST` to your Uninstallation Webhook URL with `{"user_uuid": "..."}` — use this to tear down any stored per-user state/tokens.

## What this skill will not do automatically

Registering a real plugin (`POST /plugins/my/new`), completing a live OAuth exchange, or standing up server infrastructure are all outward-facing, credential-bearing actions with real consequences (a public marketplace listing, a running service). This skill scaffolds the *shape* of the server code and the design doc describing this flow, then hands off to `/qrspi` for the actual implementation — it does not call these endpoints on the user's behalf.
