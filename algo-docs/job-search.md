## Plan: Crawl listing pages to extract job details

### Overview

Use listing URLs from Tavily as seeds, crawl those pages, extract job-detail links, then fetch and parse each job detail page for structured fields. Store cleaned results in db.json.

### Steps

1. Identify listing URLs per platform
   - Use Tavily results as the initial seed list.
2. Fetch listing pages
   - HTTP GET with a polite User-Agent and short timeout.
3. Extract job detail links
   - Parse HTML and extract links matching platform patterns:
     - LinkedIn: /jobs/view/
     - Naukri: /job-listings-
     - Instahyre: /job/
4. De-duplicate and normalize links
   - Remove duplicates and normalize query params.
5. Fetch each job detail page
   - Skip if blocked (403/401/429), log failures.
6. Parse job details
   - Extract title, company, location, salary (if present), and a short description snippet.
7. Save cleaned results
   - Replace listing URLs with job-detail entries in db.json.

### Notes

- Naukri and Instahyre generally allow scraping; LinkedIn often blocks unauthenticated requests.
- Best-effort: skip blocked pages and continue.
