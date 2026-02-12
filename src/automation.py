import os
import json
import time
import pandas as pd
from google import genai
from dotenv import load_dotenv

# --- CONFIGURATION ---
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("API Key not found! Check your .env file.")

client = genai.Client(api_key=api_key)

# Define paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')

def analyze_ticket_with_ai(ticket_text):
    prompt = f"""
    You are an IT Support Automation Agent.
    Analyze this ticket: "{ticket_text}"

    Return a JSON object with:
    - "intent": (Loan Status, Delivery Status, Technical Issue, Feature Request, or Password Reset)
    - "urgency": (High, Medium, Low)
    - "sentiment": (Neutral, Frustrated, Happy)
    - "summary": (A 1-sentence summary of the issue)

    Return ONLY raw JSON. No markdown.
    """

    # Retry logic with exponential backoff
    delays = [5, 10, 20]
    for attempt, delay in enumerate(delays):
        try:
            response = client.models.generate_content(
                model='gemini-flash-latest', 
                contents=prompt
            )
            clean_text = response.text.replace('```json', '').replace('```', '').strip()
            return json.loads(clean_text)
        except Exception as e:
            if "429" in str(e):
                print(f"  -> Speed limit hit! Cooling down for {delay} seconds...")
                time.sleep(delay) 
                continue
            else:
                print(f"  -> AI Error: {e}")
                return {"intent": "Unknown", "urgency": "Low", "summary": f"Error: {e}"}
    
    return {"intent": "Unknown", "urgency": "Low", "summary": "Max retries exceeded"}

def load_sops():
    """Loads the SOP CSV and creates a lookup dictionary."""
    sops_path = os.path.join(DATA_DIR, 'sops.csv')
    if not os.path.exists(sops_path):
        print("Warning: sops.csv not found. Skipping SOP matching.")
        return {}
    
    try:
        df = pd.read_csv(sops_path)
        # Creates a dictionary { "Intent Name": "SOP Name" }
        # Assumes Column 1 is Intent, Column 2 is SOP Name
        return dict(zip(df.iloc[:, 0], df.iloc[:, 1]))
    except Exception as e:
        print(f"Error loading SOPs: {e}")
        return {}

def main():
    print("--- STARTING AI AUTOMATION RUN (FINAL) ---\n")

    tickets_path = os.path.join(DATA_DIR, 'tickets.csv')
    if not os.path.exists(tickets_path):
        print(f"Error: tickets.csv not found at {tickets_path}")
        return

    # Load Data
    tickets_df = pd.read_csv(tickets_path)
    sop_lookup = load_sops() # <--- NEW STEP
    
    results = []
    
    for index, row in tickets_df.iterrows():
        print(f"Processing Ticket {row['Ticket_ID']}...")
        ticket_text = row['Description']
        
        # 1. Get AI Analysis
        ai_data = analyze_ticket_with_ai(ticket_text)
        intent = ai_data.get('intent', 'Unknown')
        
        # 2. Match with SOP
        suggested_sop = sop_lookup.get(intent, "Needs Manual Review")

        if intent != 'Unknown':
             print(f"  -> Intent: {intent} | SOP: {suggested_sop}")
        
        results.append({
            "Ticket_ID": row['Ticket_ID'],
            "AI_Intent": intent,
            "AI_Urgency": ai_data.get('urgency'),
            "Suggested_SOP": suggested_sop,
            "Status": "Processed"
        })
        
        # Safe pause
        time.sleep(4)

    print("\n--- PROCESSING COMPLETE ---")
    results_df = pd.DataFrame(results)
    
    # Show the first few rows to verify
    print(results_df.head())
    
    output_path = os.path.join(DATA_DIR, 'processed_report.csv')
    results_df.to_csv(output_path, index=False)
    print(f"\nFull report saved to: {output_path}")

if __name__ == "__main__":
    main()