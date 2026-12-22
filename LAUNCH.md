# AIMS launch checklist

## Build and review

- [x] Preserve the public /appointments path and the intro-session link.
- [x] List Oscar, Rodrigo and CJ in that order. Keep CJ’s booking link by phone.
- [x] Label the treatment groups under Our treatments and explain how to choose a technique.
- [x] Center Read more reviews, remove the slide counter and rotate reviews every five seconds.
- [x] Collapse secondary links on phones and keep both studio phone numbers visible.
- [x] Use native desktop motion. Keep mobile page navigation instant and show a fixed image beside each first-visit step.
- [x] Use a compact phone header and tap feedback. Group treatments into three expandable lists.
- [x] Serve smaller studio frames to phones. Use a text-first reading list with three relevant in-article images.
- [x] Use the Google Maps ZIP code 95814 for 1210 G St in addresses, directions and structured data.
- [x] Keep Acuity for scheduling and use tap-to-call for CJ.
- [x] Include both location maps, exact addresses, directions, phone numbers and weekday hours.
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

## Domain cutover

- [ ] Confirm the client has reviewed public pricing, policies, tracking disclosures and article copy.
- [ ] Enable HTTPS, choose www as the canonical hostname and serve directory indexes. Redirect /appointments to /appointments/ while preserving query strings. Check both sidewalk QR codes and the six legacy paths.
- [ ] Test new and returning client handoffs on the published domain, along with phone links, Calendly, maps, Vimeo and the Google reviews dialog.
- [ ] Check the existing Google Ads tag on the client domain. Confirm any appointment-completion event with the scheduler. Preview visits do not fire production tracking.
- [ ] Confirm the public robots file and submit https://www.aimssportsrecovery.com/sitemap.xml through the verified Search Console property.
