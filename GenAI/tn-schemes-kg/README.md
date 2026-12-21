# Tamil Nadu Schemes Chatbot (Knowledge Graph RAG)

Ask questions about the 53 Agriculture - Farmers Welfare Department schemes on [tn.gov.in](https://www.tn.gov.in/scheme_list.php?dep_id=Mg==). Answers come from a knowledge graph, with a link to each scheme's official page.

## How to use

1. Open a terminal in this folder and set up:
   ```
   python -m venv venv
   venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   $env:OPENAI_API_KEY="your-openai-key"
   ```
2. Build the knowledge graph (one time, about 2 minutes):
   ```
   python build_kg.py
   ```
3. Start the chatbot:
   ```
   streamlit run kg_chatbot.py
   ```

## How it works

1. `build_kg.py` downloads every scheme and turns it into facts, e.g. `Distribution of Gypsum → FOR_CROP → Pulses`.
2. `kg_chatbot.py` finds the schemes linked to what you ask about, sends their facts to the AI, and shows the answer with sources.
3. The **Knowledge graph** tab shows all the schemes and how they connect.

## Example questions

- Which schemes help pulses farmers?
- What can manufacturers get?
- Where do I apply for the paddy seed subsidy?
