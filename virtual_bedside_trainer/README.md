# Local Virtual Bedside Trainer

## What this app does
The Local Virtual Bedside Trainer is a clinical reasoning practice web application for medical students. It uses a local LLM to act as a virtual patient and various educational agents to track progress, suggest questions, provide coaching, and generate a final feedback report.

**Key features:**
- Focused on clinical reasoning, not just chatting.
- Tracks must-not-miss red flags and key discriminators.
- Provides a personalized learning plan based on your questioning habits.
- 100% local and privacy-conscious. No cloud APIs required.

## Safety Disclaimer
**For education and simulation only. Not for diagnosis, treatment, or medical decision-making. Do not enter real patient information.** The Patient Agent is simulated and does not provide valid medical advice.

## Prerequisites & Installation

1. **Install LM Studio**
   Download and install [LM Studio](https://lmstudio.ai/).

2. **Download a Model**
   In LM Studio, download an instruction-tuned model. A good default for medical tasks is `medgemma-4b-it` or a similar robust chat model.

3. **Start the Local Server**
   - Open LM Studio.
   - Go to the **Developer** tab (the `<->` icon on the left).
   - Click **Start Server**.
   - Note: The default URL is `http://localhost:1234/v1`.

4. **Verify the Model ID (Windows PowerShell)**
   You need the exact model ID to put into the app's settings. In PowerShell, run:
   ```powershell
   curl.exe http://localhost:1234/v1/models
   ```
   *(Note: Use `curl.exe` instead of just `curl` in PowerShell to avoid invoking `Invoke-WebRequest`.)*

5. **Python Environment Setup (Windows)**
   Open a terminal in the `virtual_bedside_trainer` directory and run:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

## Running the App

Start the application by running:
```bash
streamlit run app.py
```
This will open the app in your default web browser.

## Troubleshooting

- **Browser shows `{"error":"Unexpected endpoint or method. (GET /)"}`**:
  This means the LM Studio API server is running, but you tried to open the API root in your browser. Open the Streamlit app URL instead (usually `http://localhost:8501`), or test the API via `/v1/models`.
- **Model not found error**:
  Ensure the model name in the sidebar settings exactly matches the `id` returned by the `/v1/models` endpoint.
- **JSON parsing errors or app hangs**:
  Local smaller models may struggle to output perfect JSON. If parsing fails consistently:
  - Reduce the temperature in the sidebar.
  - Try a more capable instruction model.
  - Check the **Debug** tab in the app to see raw model outputs.
- **Slow responses**:
  Reduce `max_tokens` or use a smaller/more heavily quantized model.
- **Patient breaks character**:
  Use a lower temperature setting.

## Privacy

- All chat transcripts and sessions are saved locally in the `sessions/` folder on your machine.
- Do not enter real patient data into this application.
