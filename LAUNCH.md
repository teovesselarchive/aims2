# AIMS launch checklist

## Build and review

- [x] Preserve the public /appointments path and the intro-session link.
- [x] List Oscar, Rodrigo and CJ in that order. Keep CJ’s booking link by phone.
- [x] Label the treatment groups under Our treatments and explain how to choose a technique.
- [x] Center Read more reviews, remove the slide counter and rotate reviews every five seconds.
- [x] Collapse secondary links on phones and keep the shared studio phone number visible.
- [x] Use native desktop motion. Keep mobile page navigation instant and show a fixed image beside each first-visit step.
- [x] Use a compact phone header and tap feedback. Group treatments into three expandable lists.
- [x] Serve smaller studio frames to phones. Use a text-first reading list with three relevant in-article images.
- [x] Use 95814 consistently (also listed in the California HCD address inventory) as the USPS-confirmed ZIP code for 1210 G St in addresses, directions and structured data.
- [x] Keep Acuity for scheduling and use tap-to-call for CJ.
- [x] Include both location maps, exact addresses, directions, the shared phone number and weekday hours.
- [x] Add 18 sourced articles with topic filters, related reading, booking links and article metadata.
- [x] Keep the Pages demo out of search results. Produce a separate, indexable domain build.
- [x] Use smaller video on phones, defer media and honor reduced motion.
- [x] Validate preview and production output with the commands below.
- [x] Check the published demo at a 320 px viewport. Check article citations and booking destinations for all 18 posts in both builds.
- [x] Check both Google Maps embeds and automatic review changes on phone and desktop layouts.
- [x] Verify the booking choices and link destinations without submitting an appointment.

Run these commands from the project root with Python 3 and a new, empty output directory.

```sh
python3 -B build.py
python3 -B verify.py
python3 -B build.py --production ../aims-release
```

The first command generates the preview files. Pushing them to main updates GitHub Pages. The second builds a temporary production copy and checks both versions. The last writes the files to deploy at the root of www.aimssportsrecovery.com. Only upload the contents of that directory. Keep the production build outside the demo repository.

## SEO preparation

- [x] Add 14 linked landing pages: two studio pages, a treatments directory, and eleven distinct treatment pages.
- [x] Restore the city names in the homepage H1 and keep title tags at or below 60 characters.
- [x] Include Twitter title, description and image metadata with a single layer of HTML escaping.
- [x] Generate production-domain canonical and image URLs and an indexable production robots.txt.
- [x] Include /home and /services along with the six earlier redirects and generate a static 404 page.
- [ ] Before DNS cutover, select a static host that honors server redirects and 404 status codes. Netlify: deploy the production output directly; _redirects provides forced HTTP 301 rules and 404.html handles missing routes. Vercel: deploy the production output as a static site using the included vercel.json. Do not add an SPA catch-all rewrite. Test every URL, including a made-up path. Lovable's older Vite hosting does not honor these files.
- [x] USPS ZIP Code Lookup confirmed 1210 G ST, SACRAMENTO CA 95814-1516. Reconcile the existing site’s 95811 at launch. The California address inventory also supports 95814: https://www.hcd.ca.gov/housing-elements/docs/sacramento-6th-draft040821.pdf#page=654.
- [ ] Ask Oscar or CJ to review the 18 articles and approve their named authorship or review credit. The visible company byline reflects the current record; do not add unverified review claims or invent dates.
- [ ] Verify each studio's Google Business Profile and update its website link to the corresponding city landing page at domain cutover.

## Browser caching and hosting

- [x] Generate Netlify/Cloudflare Pages `_headers` and Vercel `vercel.json` rules for all shipped assets. Replaceable images, fonts, video, styles and scripts have a seven-day browser cache. HTML, robots and sitemap revalidate at every request.
- [ ] After deployment, verify HTTP response headers from the production domain with `curl -I` for HTML, an image, a CSS file, a JS file, a font and a video. Cache-Control max-age is the modern equivalent of Expires; a fixed Expires date would grow stale. Third-party resources and GitHub Pages/Lovable host-controlled caching may still be flagged by older audit tools.
- [ ] Do not use a service worker or HTML meta tags to simulate server-side response headers.

## Policy review before publication

- [x] Expanded terms and privacy disclosures using Elysian Tattoo Gallery's policy structure as a reference, AIMS' existing website policies and the current site's booking and integration configuration.
- [ ] AIMS owner and qualified California counsel should confirm cancellation/deposit/refund arrangements, minors and consent procedures, liability wording, actual payment and message providers, record retention, health data handling and photo/testimonial consent. No new cancellation fees or fixed refund restrictions were invented.
- [ ] Verify the production Google Ads configuration, any Meta/Analytics integrations and the advertising partners' data practices. Confirm no intake/health data is included in advertising events. Determine applicable privacy laws and required notice/opt-out mechanisms, including California GPC handling, before making the new policy effective. The current build does not implement a dedicated browser-level GPC control; the policy invites direct requests. Confirm the SMS consent and independent marketing restrictions with the provider.
- [ ] Check that privacy requests can be received and answered at the listed email/phone. Review the updated policy date on actual publication.

## Domain cutover

- [ ] Confirm the client has reviewed public pricing, policies, tracking disclosures and article copy.
- [ ] Enable HTTPS, choose www as the canonical hostname and serve directory indexes. Redirect /appointments to /appointments/ while preserving query strings. Check both sidewalk QR codes and all eight legacy paths.
- [ ] Test new and returning client handoffs on the published domain, along with phone links, Calendly, maps, Vimeo and the Google reviews dialog.
- [ ] Check the existing Google Ads tag on the client domain. Confirm any appointment-completion event with the scheduler. Preview visits do not fire production tracking.
- [ ] Confirm the public robots file and submit https://www.aimssportsrecovery.com/sitemap.xml through the verified Search Console property.
