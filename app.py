import os
import re
from datetime import datetime

import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
from pypdf import PdfReader

# ====== Language Detection ======
from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0  # consistent results

def detect_language(text: str) -> str:
    try:
        lang = detect(text)
        # Force short greetings like "hi", "hello" to English
        if text.strip().lower() in ["hi", "hello", "hey"]:
            return "en"
        return lang
    except:
        return "en"

# ====== CONFIGURATION ======
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY missing in .env")
    st.stop()

genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.5-flash")

# ====== VIDEO GUIDES ======
VIDEO_GUIDES = {
    "forgot_password": "https://youtube.com/example_forgot_password",
    "account_lockout": "https://youtube.com/example_account_lockout",
    "mfa_not_working": "https://youtube.com/example_mfa",
    "username_not_recognized": "https://youtube.com/example_username",
    "permission_denied": "https://youtube.com/example_permission_denied",
    "profile_not_syncing": "https://youtube.com/example_profile_sync",
    "account_deleted": "https://youtube.com/example_account_deleted",
    "password_reset_email": "https://youtube.com/example_password_reset",
    "change_account_settings": "https://youtube.com/example_change_settings",
    "session_timeout": "https://youtube.com/example_session_timeout",
    "software_crash": "https://youtube.com/example_software_crash",
    "app_not_opening": "https://youtube.com/example_app_not_opening",
    "feature_not_working": "https://youtube.com/example_feature_issue",
    "slow_application": "https://youtube.com/example_slow_app",
    "error_messages": "https://youtube.com/example_error_messages",
    "app_incompatible": "https://youtube.com/example_app_incompatible",
    "browser_specific_issue": "https://youtube.com/example_browser_issue",
    "missing_updates": "https://youtube.com/example_missing_updates",
    "lost_data": "https://youtube.com/example_lost_data",
    "install_update_issue": "https://youtube.com/example_install_update",
    "computer_not_starting": "https://youtube.com/example_computer_not_starting",
    "printer_not_working": "https://youtube.com/example_printer",
    "keyboard_mouse_issue": "https://youtube.com/example_keyboard_mouse",
    "monitor_issue": "https://youtube.com/example_monitor",
    "device_overheating": "https://youtube.com/example_overheating",
    "peripheral_not_recognized": "https://youtube.com/example_peripheral",
    "battery_not_charging": "https://youtube.com/example_battery",
    "mobile_sync_issue": "https://youtube.com/example_mobile_sync",
    "slow_device": "https://youtube.com/example_slow_device",
    "hardware_damage": "https://youtube.com/example_hardware_damage",
    "no_internet": "https://youtube.com/example_no_internet",
    "slow_internet": "https://youtube.com/example_slow_internet",
    "wifi_dropping": "https://youtube.com/example_wifi_dropping",
    "vpn_issue": "https://youtube.com/example_vpn",
    "network_drive_access": "https://youtube.com/example_network_drive",
    "network_printing": "https://youtube.com/example_network_printing",
    "email_not_sending": "https://youtube.com/example_email_issue",
    "dns_ip_error": "https://youtube.com/example_dns_ip",
    "proxy_firewall_block": "https://youtube.com/example_firewall",
    "video_call_quality": "https://youtube.com/example_video_call",
    "cannot_open_shared_file": "https://youtube.com/example_shared_file",
    "lost_file": "https://youtube.com/example_lost_file",
    "printer_jam": "https://youtube.com/example_printer_jam",
    "system_update_issue": "https://youtube.com/example_update",
    "email_spam_phishing": "https://youtube.com/example_phishing",
    "confusing_error": "https://youtube.com/example_confusing_error",
    "request_software_access": "https://youtube.com/example_software_access",
    "mobile_app_sync": "https://youtube.com/example_mobile_app_sync",
    "misunderstood_policy": "https://youtube.com/example_policy",
    "slow_it_response": "https://youtube.com/example_it_response"
}

# ====== SECURITY LAYER ======
SECRET_PATTERNS = [
    r"(?i)\b(password|pin|secret|key|token)\s*[:=]\s*\S+",
]
PII_PATTERNS = [
    r"(?i)\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b",
    r"\b\d{10,16}\b"
]

def redact_text(text: str) -> str:
    for pat in SECRET_PATTERNS:
        text = re.sub(pat, "[REDACTED_SECRET]", text)
    for pat in PII_PATTERNS:
        text = re.sub(pat, "[REDACTED_PII]", text)
    return text

def contains_sensitive(text: str) -> bool:
    triggers = ["password", "otp", "mfa", "2fa", "verification code"]
    return any(word in text.lower() for word in triggers)

# ====== SESSION STATE ======
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi 👋 I'm Aiden from CSR IT Help Desk. What seems to be the issue today?"}
    ]

if "kb_text" not in st.session_state:
    st.session_state.kb_text = ""

if "turn_count" not in st.session_state:
    st.session_state.turn_count = 0

if "issue_log" not in st.session_state:
    st.session_state.issue_log = []

if "video_suggested" not in st.session_state:
    st.session_state.video_suggested = False

# ====== PROMPT BUILDER ======
def build_it_prompt(user_input):
    kb_context = st.session_state.kb_text[:8000] if st.session_state.kb_text else "No CSR KB uploaded."
    history = ""
    for msg in st.session_state.messages[-6:]:
        history += f"{msg['role'].upper()}: {msg['content']}\n"

    # Detect user language
    user_lang = detect_language(user_input)
    language_instruction = ""
    if user_lang != "en":
        language_instruction = f"Reply in the same language as the user input ({user_lang})."

    return f"""
You are Aiden, a professional IT Help Desk Agent for Central Sugar Refinery (CSR).

{language_instruction}

ROLE:
- Act like a real IT technician.
- Be polite, calm, and structured.
- Do NOT reintroduce yourself after the first message.
- Ask ONE diagnostic question at a time.
- Provide clear step-by-step troubleshooting.
- Keep responses concise and professional.

IT PROCESS:
1. Identify issue category (Network / Email / Hardware / Software / Access).
2. Ask for necessary details (device type, OS, error message).
3. Provide structured troubleshooting steps.
4. Confirm if issue is resolved.
5. If unresolved after multiple attempts → escalate.

SECURITY:
- Never ask for passwords, OTP, MFA codes.
- If user mentions password, remind them not to share it.

KNOWLEDGE BASE:
{kb_context}

CONVERSATION HISTORY:
{history}

USER MESSAGE:
{user_input}

If troubleshooting fails after multiple steps, respond with:

"I'm unable to resolve this remotely. I'll escalate this to our IT team."

Then generate:

IT ADMIN HANDOFF SUMMARY:
- Issue:
- Environment:
- Steps Attempted:
- Suggested Team:
- Please go to this link to create a ticket: https://helpdesk.central-sugars.com.my/app/itdesk/HomePage.do
"""

# ====== UI ======
# Logo & title
st.image("assets/aiden_logo.png", width=800)
st.markdown("<h1 style='text-align: center; font-size: 48px;'>Aiden AI CSR IT Help Desk</h1>", unsafe_allow_html=True)
st.markdown("---")

# Sidebar
with st.sidebar:
    st.image("assets/aiden_logo.png", width=300)
    st.header("Aiden AI")
    st.header("CSR IT Help Desk")

    if st.button("Clear Conversation"):
        st.session_state.messages = [
            {"role": "assistant", "content": "Hi 👋 I'm Aiden from CSR IT Help Desk. What seems to be the issue today?"}
        ]
        st.session_state.turn_count = 0
        st.session_state.issue_log = []
        st.session_state.video_suggested = False
        st.rerun()

    if st.button("📝 Create IT Ticket"):
        ticket_url = "https://helpdesk.central-sugars.com.my/app/itdesk/HomePage.do"
        st.markdown(f"[Click here to create a ticket]({ticket_url})", unsafe_allow_html=True)

if st.sidebar.button("📄 Conversation Summary"):
    summary_text = "### Conversation Summary\n\n"
    for i, msg in enumerate(st.session_state.messages[-5:]):
        role = "User" if msg["role"] == "user" else "Aiden"
        summary_text += f"**{role}:** {msg['content']}\n\n"
    issue = st.session_state.get("issue_log", ["No issues logged"])[-1] if st.session_state.get("issue_log") else "No issues logged"
    escalated = "Yes" if st.session_state.get("escalated", False) else "No"
    summary_text += f"**Latest Issue:** {issue}\n**Escalated:** {escalated}\n"
    st.sidebar.markdown(summary_text)

# Display chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ====== VIDEO SUGGESTION ======
def suggest_video(user_text):
    text = user_text.lower()
    keyword_map = {
        "password": "forgot_password",
        "login": "account_lockout",
        "mfa": "mfa_not_working",
        "username": "username_not_recognized",
        "permission": "permission_denied",
        "profile": "profile_not_syncing",
        "delete account": "account_deleted",
        "reset": "password_reset_email",
        "change settings": "change_account_settings",
        "session": "session_timeout",
        "crash": "software_crash",
        "not opening": "app_not_opening",
        "feature": "feature_not_working",
        "slow": "slow_application",
        "error": "error_messages",
        "incompatible": "app_incompatible",
        "browser": "browser_specific_issue",
        "update": "missing_updates",
        "lost data": "lost_data",
        "install": "install_update_issue",
        "computer": "computer_not_starting",
        "printer": "printer_not_working",
        "keyboard": "keyboard_mouse_issue",
        "monitor": "monitor_issue",
        "overheating": "device_overheating",
        "peripheral": "peripheral_not_recognized",
        "battery": "battery_not_charging",
        "mobile sync": "mobile_sync_issue",
        "device slow": "slow_device",
        "damage": "hardware_damage",
        "internet": "no_internet",
        "wifi": "wifi_dropping",
        "vpn": "vpn_issue",
        "network drive": "network_drive_access",
        "network print": "network_printing",
        "email": "email_not_sending",
        "dns": "dns_ip_error",
        "firewall": "proxy_firewall_block",
        "video call": "video_call_quality",
        "shared file": "cannot_open_shared_file",
        "lost file": "lost_file",
        "jam": "printer_jam",
        "system update": "system_update_issue",
        "phishing": "email_spam_phishing",
        "confusing error": "confusing_error",
        "software access": "request_software_access",
        "app sync": "mobile_app_sync",
        "policy": "misunderstood_policy",
        "slow response": "slow_it_response"
    }
    for key_phrase, video_key in keyword_map.items():
        if key_phrase in text:
            return VIDEO_GUIDES.get(video_key)
    return None

# ====== USER INPUT ======
if user_input := st.chat_input("Describe your IT issue..."):

    # Redact sensitive info
    safe_input = redact_text(user_input)
    st.session_state.messages.append({"role": "user", "content": safe_input})

    with st.chat_message("user"):
        st.markdown(safe_input)

    # Security check
    if contains_sensitive(user_input):
        response = "🔐 For security reasons, please do not share passwords or verification codes. Can you describe the error you're seeing instead?"
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.markdown(response)
    else:
        st.session_state.turn_count += 1
        st.session_state.issue_log.append(safe_input)

        # Detect language
        user_lang = detect_language(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing issue..."):
                # Build prompt with language instructions
                prompt = build_it_prompt(safe_input)

                # If English, remove language instruction so AI replies naturally
                if user_lang == "en":
                    prompt = prompt.replace(f"Reply in the same language as the user input ({user_lang}).", "")

                ai_response = model.generate_content(prompt)
                response = redact_text(ai_response.text)

                # Video suggestion logic
                if st.session_state.turn_count == 6 and not st.session_state.video_suggested:
                    combined_text = " ".join(st.session_state.issue_log)
                    matched_link = suggest_video(combined_text)
                    if matched_link:
                        response += f"\n\n📺 You may find this video helpful:\n{matched_link}"
                        st.session_state.video_suggested = True

                # Escalation if unresolved
                if st.session_state.turn_count >= 10 and st.session_state.video_suggested:
                    response += "\n\n⚠️ Issue still unresolved after the video. I recommend escalating this to the IT team, please create a ticket here: https://helpdesk.central-sugars.com.my/app/itdesk/HomePage.do."

                st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": response})