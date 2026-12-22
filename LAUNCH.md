# AIMS launch checklist

## Build and review

- [x] Preserve the public /appointments path and the intro-session link.
- [x] List Oscar, Rodrigo and CJ in that order. Keep CJ’s booking link by phone.
- [x] Use simple text descriptions for treatments and rotate featured reviews every six seconds.
- [x] Include both location maps, exact addresses, directions, phone numbers and weekday hours.
- [x] Add six sourced articles with a blog index, homepage links and article metadata.
- [x] Keep the Pages demo out of search results. Produce a separate, indexable domain build.
- [x] Use smaller video on phones, defer media and honor reduced motion.
- [x] Validate preview and production output with the commands below.
- [x] Check the published demo at a 320 px viewport. Open all six articles and check the citation and intro-session links.
- [x] Check both Google Maps embeds and automatic review changes on phone and desktop layouts.
- [x] Verify the booking choices and link destinations without submitting an appointment.

Run these commands from the project root with Python 3 and a new, empty output directory.

```sh
python3 -B build.py
python3 -B verify.py
python3 -B build.py --production ../aims-release
```

The first command refreshes GitHub Pages. The second builds a temporary production copy and checks both versions. The last writes the files to deploy at the root of www.aimssportsrecovery.com. Only upload the contents of that directory. Keep the production build outside the demo repository.

## Domain cutover

- [ ] Confirm the Sacramento ZIP code for 1210 G St. Google Maps displays 95814, while the current AIMS website and project brief use 95811. If it changes, update LOCATIONS in build.py, the check in verify.py and the business listings before launch.
- [ ] Confirm the scheduler in build.py. The current form still uses Acuity. Use the approved Mangomint link when the migration is complete.
- [ ] Confirm the client has reviewed public pricing, policies, tracking disclosures and article copy.
- [ ] Enable HTTPS, choose www as the canonical hostname and serve directory indexes. Redirect /appointments to /appointments/ while preserving query strings. Check both sidewalk QR codes and the six legacy paths.
- [ ] Test new and returning client handoffs on the published domain, along with phone links, Calendly, maps, Vimeo and the Google reviews dialog.
- [ ] Check the existing Google Ads tag on the client domain. Confirm any appointment-completion event with the scheduler. Preview visits do not fire production tracking.
- [ ] Confirm the public robots file and submit https://www.aimssportsrecovery.com/sitemap.xml through the verified Search Console property.
