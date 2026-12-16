# Apex Scan Types

This document describes the scan types supported by Apex and their operational behavior. Use it to determine which scan type applies to a request, what inputs or authentication are required, how scan scope is defined, and how results are structured.

## Context Overview Availability

> **Important:** The **Context Overview** feature is available **only** for the following scan types:
>
> * Website scans using the **EXACT** scope (Exact URL scan)
> * **Document** scans
> * **Amazon** scans
>
> Context Overview is **not available** for `ENTIRE`, `SUBDIRECTORY`, or `SUBDOMAIN` website scans, Social Media scans, or Media scans.
>
> When handling a request involving Context Overview, always verify the project's scan type before attempting or suggesting the feature.

## Website Scans

Website scans crawl website content and check pages against the keywords configured for the scan.

### Scan Types

#### ENTIRE

Scans the full website domain.

Use `ENTIRE` when a broad, site-wide review is required.

* Requires a full URL and scan scope.
* Is unavailable for domains listed as blocked in the `exceptions` table.
* Crawls beyond an individual page to cover the applicable domain.
* **Context Overview is not available for this scan type.**

#### EXACT

Scans only the exact page URL provided.

Use `EXACT` for a single landing page, product page, or other individual URL.

* Does not crawl beyond the provided page.
* All domains are permitted for `EXACT` scans, including domains blocked for other website scan scopes.
* Includes images and videos on the exact page. Their contents are considered as part of the risk assessment.
* **Supports Context Overview.**

#### SUBDIRECTORY

Scans only the portion of a website under a specified path.

Examples:

* `/blog/`
* `/products/`

Use `SUBDIRECTORY` when a focused crawl of one website section is required without scanning the entire domain.

* Is unavailable for domains listed as blocked in the `exceptions` table.
* **Context Overview is not available for this scan type.**

#### SUBDOMAIN

Scans only the specified subdomain.

Example:

* `shop.example.com`

A `SUBDOMAIN` scan does not include the main domain unless it falls within the selected scan scope.

* Is unavailable for domains listed as blocked in the `exceptions` table.
* **Context Overview is not available for this scan type.**

### Requirements and Behavior

Website scans require:

* A full URL beginning with `http://` or `https://`.
* A scan scope.

Additional behavior:

* Domain restrictions depend on the website scan scope. `EXACT` scans allow all domains. `ENTIRE`, `SUBDIRECTORY`, and `SUBDOMAIN` scans cannot scan blocked domains.
* Only `EXACT` website scans include images and videos and consider their contents in risk assessment.
* The blocked-domain list is maintained in the `exceptions` table.
* Project names are automatically generated from the domain and date.
* Website scans support rerun/rescan behavior from chat.
* When keywords are changed on an existing website project, Apex may either overwrite the current report or create a duplicate project.
* Website reports are page-based.
* Among website scan scopes, **only `EXACT` supports Context Overview**.

Website reports are appropriate for inspecting:

* Page URLs.
* Keyword locations.
* Page-level context.
* Crawl scope.

---

## Social Media Scans

Social media scans analyze social content from supported Meta platforms.

Supported platforms:

* Instagram.
* Facebook.

Social scan results are post-based rather than page-based.

Apex may analyze:

* Captions.
* Text extracted from images.
* Related media text when available in the scan flow.

Use social scans for post-level review, caption or image-text keyword detection, and account- or page-wide social content analysis.

**Context Overview is not available for Social Media scans.**

### Instagram

Instagram scans require authentication.

Requirements:

* The account must be an Instagram Business Account.
* The account must be authenticated and connected to Apex.

Typical flow:

1. Authenticate the account.
2. Select the connected account.
3. Run the scan.

### Facebook

Facebook supports two scanning modes.

#### Public Page URL Scan

Scans a public Facebook Page using its URL.

* Authentication is not required.

#### Authenticated Page Scan

Scans a connected Facebook Page.

* Authentication is required.
* The authenticated account must have the appropriate Page access.
* This mode supports Facebook Pages, not personal profiles.

### Facebook Caption Editing

Apex can edit the caption text of Facebook posts included in a scanned social media report.

* Caption editing is available only for posts from an **authenticated Facebook Page scan**.
* It is not available for public Facebook Page URL scans.
* It applies only to Facebook post captions, not Instagram content.

### Scan Scope

Social scans can use either of the following scopes:

#### Entire Account or Page

Scans the full connected account or page.

#### Date Range / Section

Scans only content within a specified date interval.

---

## Document Scans

Document scans analyze uploaded files rather than crawled web content.

**Document scans support Context Overview.**

### Document Contexts

#### `documents`

A multi-document project containing multiple files in one scan.

Use this context for broader review across a set of files.

#### `single-document`

A project containing one document.

Use this context for narrower, focused document review.

### Results

Document scan results are organized around:

* Document names.
* Keyword occurrences.
* Page references when applicable.

Common use cases include:

* PDFs.
* Sales sheets.
* Labels.
* Brochures.
* Internal documents.
* Promotional documents.

### Operational Behavior

* Document scans generally need to be initiated from the Apex platform interface unless a specific upload-from-chat flow is available.
* Once a document project exists, chat can support reading its report and some report-related actions.
* Multi-document projects support review across a broader file set.
* Single-document projects provide a narrower and simpler inspection scope.
* **Context Overview is available for Document scans.**

---

## Media Scans

Media scans analyze audio, video, and other media-oriented content rather than standard document pages or website pages.

**Context Overview is not available for Media scans.**

### Results

Media scan results may be organized around:

* Media files.
* Transcript segments.
* Timestamps.
* Image-based or visible-text appearances when available.

Media reports commonly surface:

* Transcript context.
* Segment-level matches.
* File-level risk summaries.

Use media scans for:

* Video.
* Audio.
* Media assets containing relevant language in speech or visible text.

### Document vs. Media Scans

Document scans are page- and text-document-oriented.

Media scans are transcript-, segment-, and timestamp-oriented.

### Operational Behavior

Media scans generally need to be initiated directly from the Apex platform interface unless a direct chat-compatible flow is available.

---

## YouTube Video Scans

YouTube scans analyze individual videos supplied by URL.

* **YouTube channel scans are not allowed.** Do not accept or expand a YouTube channel URL into its videos.
* Only individual YouTube video scans are allowed.
* Ask the user to provide the individual video URLs they want scanned.
* A single scan may include up to 10 YouTube video URLs.

---

## Amazon Scans

Amazon scans analyze Amazon storefronts and product listings.

**Amazon scans support Context Overview.**

They are structured around:

* Storefronts.
* Marketplaces.
* Product listings.

Apex scans configured keywords across product listings in selected marketplaces.

For non-English marketplaces, listings are scanned in their native language.

Amazon scan reports use product-listing terminology rather than website-page terminology.

### Use Cases

Use Amazon scans for:

* Amazon product detail page (PDP) content.
* Marketplace-specific listing review.
* Identifying relevant or risky wording across multiple products in a storefront.

### Website vs. Amazon Scans

Website scans are crawler- and page-based.

Amazon scans are listing- and product-based within Amazon marketplace structures.

---

## TikTok Shop Scans

TikTok Shop scans analyze products from TikTok Shops that the Apex user has already authenticated. List connected shops first, select one or more shop ids, and then start a
keyword scan across their products.

Reports use TikTok Shop terminology: shops, products, keyword matches, and appearances in
product text, images, or videos. TikTok Shop scans do not provide Context Overview.

---

## Scan Type Selection Reference

| Scan Type              | Primary Object                                     | Available Scope                                        | Context Overview |
| ---------------------- | -------------------------------------------------- | ------------------------------------------------------ | ---------------- |
| Website — EXACT        | Single website page                                | Exact URL                                              | **Available**    |
| Website — ENTIRE       | Website pages                                      | Entire site                                            | Not available    |
| Website — SUBDIRECTORY | Website pages                                      | Subdirectory                                           | Not available    |
| Website — SUBDOMAIN    | Website pages                                      | Subdomain                                              | Not available    |
| Social Media           | Facebook or Instagram posts                        | Entire page/account or date range                      | Not available    |
| Documents              | Uploaded document files/pages                      | Single document or multiple documents                  | **Available**    |
| Media                  | Media files, transcripts, timestamps, visible text | Media files in the project                             | Not available    |
| YouTube Video          | Individual YouTube videos                          | Up to 10 video URLs; channel scans are not allowed     | Not available    |
| Amazon                 | Amazon product listings                            | Storefront, marketplace, and product-listing structure | **Available**    |
| TikTok Shop            | Authenticated TikTok Shop products                 | One or more connected shops                             | Not available    |

## Authentication and Setup Reference

| Scan Type | Authentication / Setup                                                                                                        |
| --------- | ----------------------------------------------------------------------------------------------------------------------------- |
| Website   | Full URL and scan scope; authentication is never required                                                              |
| Facebook  | Public Page URL scans can run without authentication; connected Page scans require authentication and appropriate Page access |
| Instagram | Requires an authenticated Instagram Business Account                                                                          |
| Documents | Files are generally uploaded and scans initiated through the Apex platform                                                    |
| Media     | Media is generally uploaded and scans initiated through the Apex platform                                                     |
| YouTube Video | Requires 1–10 individual YouTube video URLs; channel URLs are not allowed                                                 |
| Amazon    | Uses the Amazon scan project structure and selected marketplace/storefront configuration                                      |
| TikTok Shop | Requires a TikTok Shop authenticated through Apex, then selected connected shop ids                                          |

## Key Terminology

When discussing scan results, use terminology appropriate to the scan type:

* **Website:** pages, URLs, crawl scope.
* **Social Media:** posts, captions, image text, account/page, date range.
* **Documents:** documents, files, pages, keyword occurrences.
* **Media:** files, transcripts, segments, timestamps, visible text.
* **YouTube Video:** videos, video URLs, transcripts, timestamps.
* **Amazon:** storefronts, marketplaces, products, listings.
* **TikTok Shop:** shops, products, keyword matches, and text/image/video appearances.

Do not describe Amazon listings as website pages, social posts as pages, or media transcript matches as document-page matches. Select terminology and interpretation based on the project's scan type.

### Context Overview Rule

When a user asks for, references, or would benefit from **Context Overview**, the MCP must first identify the project's scan type.

Context Overview may be used only when the project is:

* An `EXACT` Website scan.
* A Document scan.
* An Amazon scan.

For any other scan type, do not assume Context Overview is supported and do not instruct the user to use it.
