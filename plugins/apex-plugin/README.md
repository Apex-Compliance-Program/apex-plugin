# APEX plugin

APEX helps you run compliance scans and review potential concerns in websites, documents, and marketing content. The plugin connects your AI app to the APEX MCP server. Its shared skills guide scan selection, reporting of completed findings, and DOCX compliance requests.

Findings are potential compliance concerns for a person to review. They are not legal advice or a determination that content is compliant.

## Requirements

- An APEX account. Some features depend on your subscription, and APEX may require multi-factor authentication.

## Connect and authenticate

Install the plugin in your app, then use the connection flow provided by the host application for APEX. Sign in through the OAuth flow shown by your app. Once connected, ask the app to list your APEX scan projects or explain the available scan types to confirm the connection.

## Example prompts

- "What types of content can I scan with APEX?" explains the supported scan types and what each one needs.
- "Create an APEX exact website scan for https://example.com/ using my default settings." starts a scan of that single page and returns a report link.
- "Show my recent APEX scan projects." lists the scans your account can access.
- "Summarize the findings from my latest completed APEX scan." reports the keywords found, their risk ratings, and the Context Overview when available.

## Skills

| Skill | What it does |
| --- | --- |
| `apex-mpc` | Routes requests to the APEX MCP tools and explains scan types. |
| `apex-scan-findings` | Presents completed scan findings in a consistent format. |
| `docx-compliance-review` | Routes Apex document scans to the attachment-scan tool and supports reviewed DOCX copies when the required review tools are available. |

## Data and document review

The plugin connects to one MCP server, `https://apex-mcp-production.apex-devops.workers.dev/mcp`. Requests made through the plugin are sent to APEX so it can create scans and return findings. When you scan a document, audio, or video file, the app uploads that file using a short-lived upload URL returned by APEX.

When you ask the APEX compliance expert a question, the question and any document text included in it are sent to APEX, which starts a new conversation and returns the answer. The expert receives text only, not the DOCX file. Its answer is guidance, not legal advice.

The plugin does not produce a reviewed or compliant copy of a DOCX.

## Troubleshooting

- **APEX tools are missing or ask you to sign in:** open the plugin or connector settings in your app, reconnect APEX, and complete the sign-in.
- **A subscription or multi-factor authentication message appears:** resolve it in the [APEX web app](https://app.apexcomplianceprogram.com), then retry.
- **A scan has no results yet:** scans run in the background. Ask for the scan's status again later.

## Support and policies

See [APEX Help](https://apexcomplianceprogram.com/help), the [Privacy Policy](https://apexcomplianceprogram.com/help?legal=privacy-policy), and the [Terms of Use](https://apexcomplianceprogram.com/help?legal=terms-of-use).
