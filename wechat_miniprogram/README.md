# WeChat Mini Program

Native WeChat Mini Program source. It connects to the same Django API and production database as the Web client and Flutter app.

## Import and configure

1. Open this directory in WeChat DevTools.
2. Replace `touristappid` in `project.config.json` with the organization-owned WeChat Mini Program AppID. Do not commit AppSecret or any login secret.
3. In the WeChat public platform server-domain settings, add `https://dream.bj.cn` to the request, uploadFile, and downloadFile domain lists. The existing server already terminates HTTPS and proxies the application under the domain.
4. Add `dream.bj.cn` to the WeChat business-domain list for the embedded complete Web workspace.
5. Preview or upload from WeChat DevTools after verifying the AppID and approved domains.

The current backend login endpoint accepts the system's existing account and password and returns its session fields. It is exempted from CSRF at the URL route because `wx.request` cannot use the browser CSRF-cookie flow. The mini program sends `token`, `operator`, and `session` headers on authenticated API calls.

## Available flows

- Guest inventory search, with no business actions while signed out
- Existing account login and sign out
- Borrow requests, borrow history, deposit screenshot upload, extension application, cancellation, and QR return scan
- Profile, email/password update, and role-gated manager approval queues
- Embedded full Web workspace for features that remain Web-first

Opening the embedded Web workspace clears the mini program's stored session and requires a separate Web login. The backend's existing single-device session policy means logging in there invalidates the previous mini program session. Returning to native mini program flows requires logging in again.

The Web client remains unchanged and all clients share its business records, authorization rules, uploads, and operational logs.
