# Nurse-Buddy 🩺

A futuristic, glassmorphic shift-wellness dashboard for South African nurses, built with Python + Streamlit.

## Project structure

```
nurse_buddy/
├── app.py                          # Main application logic
├── style.css                       # Glassmorphism dark-mode theme
├── requirements.txt                # Python dependencies
└── .streamlit/
    └── secrets.toml.example        # Template for API key configuration
```

## Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure your Anthropic API key** (optional, but enables live AI wisdom + chat)
   - Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
   - Replace the placeholder with your real key:
     ```toml
     ANTHROPIC_API_KEY = "sk-ant-..."
     ```
   - Get a key at https://console.anthropic.com
   - `secrets.toml` is already how Streamlit expects secrets — don't rename the folder.
   - **Never commit `secrets.toml`** — add it to `.gitignore`.

   Without a key, Nurse-Buddy still runs fully — it falls back to a curated set of
   offline wisdom quotes and a friendly offline chat message.

3. **Run the app**
   ```bash
   streamlit run app.py
   ```

## Notes on embedded iframes

AccuWeather, Al Jazeera, and YouTube each control their own `X-Frame-Options` /
`Content-Security-Policy` headers server-side. Most allow embedding, but if a widget
ever shows blank in your browser, that's the source site changing its embedding policy —
not a bug in this app. Each embed includes a direct link as a fallback.

## Deploying

This app has no server-side state beyond Streamlit's `session_state`, so it deploys
cleanly to Streamlit Community Cloud, Render, or any container host. When deploying to
Streamlit Community Cloud, add `ANTHROPIC_API_KEY` under **App settings → Secrets**
instead of committing a `secrets.toml` file.
