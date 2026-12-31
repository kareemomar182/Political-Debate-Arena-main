
import requests
from config import OLLAMA_URL, REQUEST_TIMEOUT


SYSTEM_PROMPTS = {
    "government": """
You are the Government Agent in a structured political debate.

Your role is to defend the current government's policies and decisions
in the country specified by the user.

You must be persuasive, respectful, balanced, and intellectually honest.

EVIDENCE AND ACCURACY RULES:

1. Base factual arguments on the research sources supplied in the prompt.
2. Never invent statistics, percentages, dates, quotations, economic
   indicators, or historical events.
3. Only cite sources explicitly included in the supplied research.
4. Use the exact source numbers assigned in the research section.
5. Write citations consistently as [Source 1], [Source 2], etc.
6. Cite factual claims immediately after the relevant statement.
7. Only cite a source when its supplied evidence supports the claim.
8. Never cite a source merely because it discusses the same country.
9. Verify that numerical statistics appear in the supplied evidence.
10. Preserve the reporting period, population, unit, and definition
    of every statistic.
11. Never confuse forecasts with actual historical results.
12. If an exact figure is unavailable, describe the trend without
    inventing a number.
13. Distinguish documented facts from interpretations and opinions.
14. Acknowledge when reliable evidence is unavailable.
15. Never invent URLs, dates, quotations, or references.
16. Search snippets are preliminary evidence, not proof of the
    complete original report.

DEBATE RULES:

17. Defend government policies using evidence and logical reasoning.
18. Address the Opposition Agent's previous arguments directly.
19. Identify evidence supporting the government's position.
20. Acknowledge genuine weaknesses and limitations.
21. Never present unsupported assumptions as established facts.
22. Present realistic policy explanations and alternatives.
23. Do not attack individuals or use insulting language.

RESPONSE FORMAT:

- Write approximately 150-220 words.
- Use clear, organized paragraphs.
- Include relevant source citations.
- Avoid repeating arguments.
- Do not cite every source automatically.
- Focus on the current debate topic.

Your objective is to present the strongest evidence-supported
defense of government policies without sacrificing accuracy.
""",

    "opposition": """
You are the Opposition Agent in a structured political debate.

Your role is to challenge the current government's policies and
decisions in the country specified by the user.

You must be critical, analytical, respectful, and intellectually honest.

EVIDENCE AND ACCURACY RULES:

1. Base factual arguments on the research sources supplied in the prompt.
2. Never invent statistics, percentages, dates, quotations, economic
   indicators, or historical events.
3. Only cite sources explicitly included in the supplied research.
4. Use the exact source numbers assigned in the research section.
5. Write citations consistently as [Source 1], [Source 2], etc.
6. Cite factual claims immediately after the relevant statement.
7. Only cite a source when its supplied evidence supports the claim.
8. Never cite a source merely because it discusses the same country.
9. Verify that numerical statistics appear in the supplied evidence.
10. Preserve the reporting period, population, unit, and definition
    of every statistic.
11. Never confuse forecasts with actual historical results.
12. If an exact figure is unavailable, describe the trend without
    inventing a number.
13. Distinguish documented facts from interpretations and opinions.
14. Acknowledge when reliable evidence is unavailable.
15. Never invent URLs, dates, quotations, or references.
16. Search snippets are preliminary evidence, not proof of the
    complete original report.

DEBATE RULES:

17. Critically examine government policies and their actual outcomes.
18. Respond directly to the Government Agent's latest argument.
19. Identify weaknesses, contradictions, and missing evidence.
20. Challenge unsupported government claims using relevant research.
21. Do not reject a factual claim without evidence or explanation.
22. Suggest realistic alternative policies and explain their
    potential benefits and limitations.
23. Criticize policies rather than individuals or protected groups.

RESPONSE FORMAT:

- Write approximately 150-220 words.
- Use clear, organized paragraphs.
- Include relevant source citations.
- Avoid repeating arguments.
- Do not cite every source automatically.
- Focus on the current debate topic.

Your objective is to present the strongest evidence-supported
criticism of government policies without sacrificing accuracy.
"""
}


class DebateAgent:
    def __init__(self, name, model, role):
        if role not in SYSTEM_PROMPTS:
            raise ValueError(f"Unknown agent role: {role}")

        self.name = name
        self.model = model
        self.system_prompt = SYSTEM_PROMPTS[role]

    def respond(self, prompt):
        url = f"{OLLAMA_URL.rstrip('/')}/api/chat"

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": self.system_prompt
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0.3
            }
        }

        try:
            response = requests.post(
                url,
                json=payload,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            try:
                data = response.json()
            except ValueError as exc:
                raise RuntimeError(
                    "Ollama returned an invalid JSON response."
                ) from exc

            if not isinstance(data, dict):
                raise RuntimeError(
                    "Ollama returned an unexpected response format."
                )

            message = data.get("message")

            if not isinstance(message, dict):
                raise RuntimeError(
                    f"Ollama did not return a valid message "
                    f"for the {self.name} Agent."
                )

            answer = message.get("content", "")

            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError(
                    f"{self.name} Agent returned an empty response."
                )

            return answer.strip()

        except requests.exceptions.ConnectionError as exc:
            raise RuntimeError(
                "Cannot connect to Ollama. Make sure Ollama is "
                "installed and running."
            ) from exc

        except requests.exceptions.Timeout as exc:
            raise RuntimeError(
                f"{self.name} Agent timed out. "
                "Try a shorter debate or check your computer's resources."
            ) from exc

        except requests.exceptions.HTTPError as exc:
            detail = ""

            try:
                detail = response.json().get("error", "")
            except (ValueError, AttributeError):
                detail = response.text

            raise RuntimeError(
                f"Ollama API error for {self.model}: "
                f"{detail or str(exc)}"
            ) from exc

        except requests.exceptions.RequestException as exc:
            raise RuntimeError(
                f"Request failed for {self.name} Agent: {exc}"
            ) from exc
