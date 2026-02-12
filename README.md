# AI Support Ticket Automation

An intelligent automation tool designed to streamline IT support triage. This project leverages Google's **Gemini 1.5 Flash** model to analyze incoming support tickets, categorize them by intent and urgency, and automatically suggest the correct Standard Operating Procedure (SOP).

## 🚀 Key Features

* **AI-Powered Analysis:** Uses Google's Gen AI SDK (`google-genai`) to extract structured data (Intent, Sentiment, Urgency) from unstructured ticket text.
* **Smart SOP Matching:** Automatically maps the detected intent to internal SOP IDs (e.g., "Password Reset" -> "SOP-105").
* **Resilient API Handling:** Implements **exponential backoff retry logic** to gracefully handle Google API rate limits (429 errors), ensuring uninterrupted batch processing.
* **Structured Reporting:** Outputs a clean CSV report ready for dashboard integration or manual review.

## 🛠️ Tech Stack

* **Python 3.x**
* **Google Gen AI SDK** (New `google-genai` library)
* **Pandas** (Data manipulation)
* **Python-Dotenv** (Environment security)

## 📂 Project Structure

```
ai-support-automation/
├── data/
│   ├── tickets.csv          # Input: Raw support tickets
│   ├── sops.csv             # Input: Database of SOPs
│   └── processed_report.csv # Output: Final AI analysis
├── src/
│   ├── automation.py        # Main logic script
│   └── check_models.py      # Utility to verify API access
├── .env                     # API Keys (Not committed to Git)
└── README.md
```

⚙️ Setup & Installation
Clone the repository

```
git clone [https://github.com/Adnan1902/ai-support-automation.git](https://github.com/Adnan1902/ai-support-automation.git)
cd ai-support-automation
Install dependencies
```

```
pip install google-genai pandas python-dotenv
Configure Environment
Create a .env file in the root directory and add your Google API key:
```

Ini, TOML
```
GEMINI_API_KEY=your_api_key_here
```

🏃‍♂️ Usage
Ensure your input data is in data/tickets.csv.

Run the automation script:

Bash
python src/automation.py
The script will process tickets in batches, applying retry logic if rate limits are hit.

Check data/processed_report.csv for the results.

🧠 Logic Overview
The system operates in three stages:

Ingestion: Loads raw ticket data and the SOP lookup table.

AI Processing: Sends prompts to the gemini-flash-latest model. If the API is busy (HTTP 429), the script pauses (5s, 10s, 20s) before retrying.

Mapping & Output: Merges the AI's intent classification with the SOP database and exports the final dataset.
