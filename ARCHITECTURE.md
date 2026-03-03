# 🛠️ Aiden CSR — IT Ticket AI Agent Architecture

This document describes the high-level architecture of the Aiden CSR application, focusing on high safety, privacy, and controlled use of the Google Gemini API for IT ticket triage and support.

## System Overview

Aiden CSR is built using:
- **Streamlit** (internal web UI)
- **Google Gemini 2.5 Flash** (reasoning engine)
- **CSR Knowledge Base Uploads** (SOPs, KB PDFs/TXTs)
- Optional **Local Sanitized Audit Log**
- Optional future **Ticket System Tool Layer** (ServiceDesk/Zoho/Jira/Freshservice)

## Data Flow Diagram

graph TD
    classDef user fill:#f9f,stroke:#333,stroke-width:2px;
    classDef ui fill:#bbf,stroke:#333,stroke-width:2px;
    classDef logic fill:#bfb,stroke:#333,stroke-width:2px;
    classDef safety fill:#ffd,stroke:#333,stroke-width:2px;
    classDef api fill:#ff9,stroke:#333,stroke-width:2px;
    classDef tool fill:#ffd1dc,stroke:#333,stroke-width:2px;

    IT([👤 IT Staff / IT Admin]) -->|Issue + Context| UI[💻 Streamlit UI (Aiden CSR)]
    class IT user
    class UI ui

    subgraph Application Logic
        UI --> Intake[🎫 Ticket Intake]
        class Intake logic

        UI --> RespSettings[🌐 Output Settings\n(Language + Length)]
        class RespSettings logic

        UI --> KBUpload[📚 CSR KB Upload (PDF/TXT)]
        class KBUpload logic

        KBUpload --> KBProc[📄 Text Extraction]
        class KBProc logic

        Intake --> Safety1[🧼 Input Redaction & Minimization]
        UI --> Safety1
        class Safety1 safety

        Safety1 --> Safety2[🚫 Secret Guard\n(No passwords/OTP/MFA)]
        class Safety2 safety

        Safety2 --> Safety3[⚠️ High-Risk Guard]
        class Safety3 safety

        KBProc --> Ctx[🧠 KB Context Manager (limited excerpt)]
        class Ctx logic

        RespSettings --> Builder[🔨 Prompt Builder\n(IT-first structured output)]
        Safety3 --> Builder
        Ctx --> Builder
        class Builder logic

        Builder --> Policy[🛡️ Aiden CSR Policy Layer]
        class Policy safety
    end

    Policy -->|Sanitized Prompt| Gemini[🤖 Gemini 2.5 Flash]
    class Gemini api
    ESCALATION RULE (MANDATORY):

        If the issue cannot be resolved with high confidence OR requires physical intervention OR requires account privilege changes:

        DO NOT say you will escalate.
        DO NOT suggest internal teams.
        DO NOT generate admin summary only.

        Instead, instruct the user to create a ticket at:

        https://helpdesk.central-sugars.com.my/app/itdesk/HomePage.do

        Provide:
            - Clear reason for escalation
            - What information to include in the ticket
            - Short summary the user can copy-paste

    Gemini -->|Response| Safety4[🧽 Output Redaction]
    class Safety4 safety

    Safety4 --> UI

    UI --> Out1[✅ IT Resolution Plan (Default)]
    UI --> Out2[🧾 IT Admin Handoff Summary (If unresolved/low confidence)]
    UI --> Out3[(Optional) ✉️ Draft Reply to Requester (Manual mode)]
    class Out1,Out2 logic
    class Out3 tool

    Safety1 --> Audit[(📝 Optional Sanitized Audit Log)]
    class Audit safety

    UI --> Tools[(Future) 🎟 Ticket System API Tools]
    class Tools tool
