# APEX plugin

APEX helps you run compliance scans and review potential concerns in websites, documents, and marketing content. The plugin connects your AI app to the APEX MCP server. Its shared skills guide scan selection, file uploads, reporting of completed findings, and DOCX compliance reviews.

Findings are potential compliance concerns for a person to review. They are not legal advice or a determination that content is compliant.

## Requirements

- An APEX account. Some features depend on your subscription, and APEX may require multi-factor authentication.
- To upload a file from your computer, an app that can run commands and read the file. Otherwise, the app shows you the upload command to run yourself.
- To create a reviewed DOCX copy, an app that can run commands, Python 3.10 or newer, and a local `.docx` file of up to 10 MB.

## Connect and authenticate

Install the plugin in your app, then use the connection flow provided by the host application for APEX. Sign in through the OAuth flow shown by your app. Once connected, ask the app to list your APEX scan projects or explain the available scan types to confirm the connection.

## Example prompts

- "What types of content can I scan with APEX?" explains the supported scan types and what each one needs.
- "Create an APEX exact website scan for https://example.com/ using my default settings." starts a scan of that single page and returns a report link.
- "Show my recent APEX scan projects." lists the scans your account can access.
- "Summarize the findings from my latest completed APEX scan." reports the keywords found, their risk ratings, and the Context Overview when available.
- "Review label.docx for compliance and create a compliant version." saves suggested wording changes in a separate copy for you to review.

## Skills

| Skill | What it does |
| --- | --- |
| `apex-mpc` | Routes requests to the APEX MCP tools and explains scan types. |
| `apex-file-upload` | Uploads a file you name for a document, image, audio, or video scan. |
| `apex-scan-findings` | Presents completed scan findings in a consistent format. |
| `docx-compliance-review` | Reviews the text of a local DOCX with the APEX compliance expert and creates a separate reviewed copy when you ask for one. Sends DOCX scan requests to an APEX document scan. |

## Data and document review

The plugin connects to one MCP server, `https://apex-mcp-production.apex-devops.workers.dev/mcp`. Requests made through the plugin are sent to APEX so it can create scans and return findings. When you scan a document, audio, or video file, the app uploads that file using a short-lived upload URL returned by APEX. The upload command is written in the `apex-file-upload` skill. APEX supplies only the URL, and the plugin does not run commands returned by the server.

When you ask the APEX compliance expert a question, the question and any document text included in it are sent to APEX, which starts a new conversation and returns the answer. The expert receives text only, not the DOCX file. Its answer is guidance, not legal advice.

### Reviewed DOCX copies

The plugin includes a Python script, `apply_docx_plan.py`, that runs on your computer. It reads the text of the DOCX you name and saves approved wording changes in `<original name>-reviewed.docx`, next to the original. It does not change the original, connect to the internet, or install anything.

Asking for a compliant version approves the suggested changes. If you ask only for a review, the app shows you the changes first and waits for your approval.

Your AI app drafts the changes from the APEX compliance expert's guidance. Have a person review the copy before you use it: it is not guaranteed to be compliant. The script changes existing text only. It cannot add paragraphs or change text inside images.

## Troubleshooting

- **APEX tools are missing or ask you to sign in:** open the plugin or connector settings in your app, reconnect APEX, and complete the sign-in.
- **A subscription or multi-factor authentication message appears:** resolve it in the APEX web app, then retry.
- **A scan has no results yet:** scans run in the background. Ask for the scan's status again later.

## Support and policies

See [APEX Help](https://apexcomplianceprogram.com/help), the [Privacy Policy](https://apexcomplianceprogram.com/help?legal=privacy-policy), and the [Terms of Use](https://apexcomplianceprogram.com/help?legal=terms-of-use).
