# Political Debate Arena

A Gradio-based application where two locally running Large Language Models (LLMs) debate political topics about a country selected by the user.

## Features

- **Government Agent:** Defends government policies and decisions.
- **Opposition Agent:** Challenges government policies and proposes alternative approaches.
- **Two Local LLMs:** Uses Qwen 2.5 3B and Llama 3.2 3B through Ollama.
- **Research Retrieval:** Uses DuckDuckGo search snippets to provide supporting research.
- **Source Citations:** Displays research sources and links alongside the debate.
- **Numerical Evidence Validation:** Checks numerical claims against the snippets of their cited sources and flags unsupported claims for manual verification.
- **Multi-round Debate:** Supports up to 10 rounds, producing a maximum of 20 agent responses.
- **Local Execution:** No paid LLM API key is required.

## 1. Requirements

- Python 3.10 or newer
- Ollama installed and running
- Internet connection for model downloads and web research
- Approximately 4–6 GB of free RAM recommended for the two 3B models. Actual requirements depend on quantization and system configuration.

## 2. Install Ollama and Download Models

Download Ollama:

https://ollama.com/download

Pull both models:

```bash
ollama pull qwen2.5:3b
ollama pull llama3.2:3b
```

Check installed models:

```bash
ollama list
```

Make sure Ollama is running before starting the application.

## 3. Set Up the Python Project

### Windows

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Gradio will display a local URL, usually:

http://127.0.0.1:7860

Open this URL in your browser.

## 4. How to Use

1. Enter a country, such as Egypt.
2. Enter a political topic, such as Economic Reforms and Inflation.
3. Select the number of debate rounds (1–10).
4. Click **Start Debate**.
5. Read the alternating Government and Opposition arguments.
6. Expand **Research Sources** to inspect retrieved evidence.
7. Review numerical evidence validation warnings when displayed.

## 5. System Architecture

The application consists of four main components:

- **Gradio Interface (`app.py`):** Accepts user inputs, manages debate rounds, and displays responses and research sources.
- **Government Agent (`agents.py`):** Uses a dedicated system prompt to defend government policies.
- **Opposition Agent (`agents.py`):** Uses a separate system prompt to challenge policies and propose alternatives.
- **Research Module (`research.py`):** Retrieves, cleans, and formats search results from DuckDuckGo.
- **Evidence Validation (`app.py`):** Performs preliminary numerical checks against cited research snippets.

Both agents communicate with locally running Ollama models through its HTTP API.

## 6. Project Structure

```text
Political-Debate-Arena/
│
├── app.py
├── agents.py
├── research.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
└── screenshots/
```

## 7. Evidence and Limitations

Search snippets provide supporting research but do not guarantee that generated arguments are factually correct.

The numerical evidence validator checks whether numbers appear in the snippets of cited sources. It is a preliminary validation mechanism, not a full fact-checking system.

A matching number does not prove that the statistic is accurate, current, or correctly interpreted.

Important claims should always be checked against the original publications.

## 8. Screenshots

Application screenshots are available in the `screenshots/` folder.

They demonstrate:

- Main application interface
- Government and Opposition debate
- Research sources
- Numerical evidence validation

## 9. Troubleshooting

**Cannot connect to Ollama**
- Open the Ollama desktop application.
- Check that the local Ollama service is running.
- Run `ollama list`.

**Model not found**

```bash
ollama pull qwen2.5:3b
ollama pull llama3.2:3b
```

**Slow responses**
- Start with one or two rounds.
- Close other memory-intensive applications.
- Consider using smaller models.

**No research sources appear**
- Check your internet connection.
- DuckDuckGo search may occasionally be unavailable.
- The application can still run without external results, but agents should acknowledge missing evidence.

## 10. GitHub Submission

Do not upload `.env`, credentials, or private configuration files.

```bash
git init
git add .
git commit -m "Build Political Debate Arena"
git branch -M main
git remote add origin https://github.com/samaelmansy014-ctrl/Political-Debate-Arena.git
git push -u origin main
```

 FIX IT