# Aiden-AI (IT-Assistant)

A powerful AI-powered IT assistant built with **Streamlit** and **Google Gemini 2.5**. This tool helps IT staff to respond to common questions by learning from the previous common issues and ticketing data. 


## Features

- **AI IT Agent**: Ask your questions and get simple, step-by-step explanations and troubleshooting.
- **Ask clarifying questions when needed**: to solve the exact problem the AI would ask other questions to understand the problem type, and the cause.
- **Identifying the exact problem**: Based on the data collected from you now the AI will give step-by-step solutions and troubleshooting steps for your IT issue. 
- **Provide a step-by-step troubleshooting**: Aiden-AI would google and other resources to answer you when needed, to provide you the best step-by-step troubleshooting
- **Video Links**: Get you a video link to back up the troubleshooting for an easier troubleshooting
- **Escalate complex cases**: If Aiden-AI could not solve your problem, it will escalate the case to real IT technician by creating a ticket with a summary of the conversation and the exact problem identification. 


## 🏗️ Architecture

The application follows a streamlined architecture connecting the user interface to the Gemini API with safety layers:

```mermaid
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
    
    Prompt -->|Applies| Safety[Safety Guardrails & System Instructions]
    Safety -->|Sends Request| Gemini[Google Gemini API]
    
    Gemini -->|Returns Response| UI
```

## 🛠️ Setup & Installation

Follow these steps to set up the project locally on your machine.

### 1. Prerequisites

- Python 3.8 or higher installed.
- A Google Gemini API Key (Get it from [Google AI Studio](https://aistudio.google.com/)).

### 2. Create a Virtual Environment

It is recommended to use a virtual environment to keep dependencies isolated.

**Windows:**
```powershell

# Open your terminal/command prompt in the project folder
python -m venv venv

# Activate the virtual environment
.\venv\Scripts\activate
```

**macOS / Linux:**
```bash
# Open your terminal in the project folder
python3 -m venv venv

# Activate the virtual environment
source venv/bin/activate
```

### 3. Install Dependencies

Once the virtual environment is active, install the required packages:

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

1. Create a file named `.env` in the root directory (same level as `app.py`).
2. Add your Google Gemini API Key inside it:

```env
GEMINI_API_KEY=your_actual_api_key_here
```

### 5. Run the Application

Start the Streamlit app with the following command:

```bash
streamlit run app.py
```

The app should open automatically in your default browser at `http://localhost:8501`.

## 📂 Project Structure

```
edu-assistant/
├── app.py              # Main application code (Streamlit + Gemini logic)
├── whatsapp_bot.py     # Application code for whatsapp_bot logic
├── requirements.txt    # Python dependencies (streamlit, google-generativeai, etc.)
├── .env                # API Key configuration (kept local, not pushed to git)
└── README.md           # Project documentation
```

---
**Note:** This project is designed for real use purposes. The AI follows strict safety guidelines to ensure safe and relevant interactions.
