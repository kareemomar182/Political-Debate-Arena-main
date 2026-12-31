
import re
import gradio as gr

from agents import DebateAgent
from research import Researcher
from config import GOVERNMENT_MODEL, OPPOSITION_MODEL, MAX_ROUNDS


researcher = Researcher()

government_agent = DebateAgent(
    name="Government",
    model=GOVERNMENT_MODEL,
    role="government"
)

opposition_agent = DebateAgent(
    name="Opposition",
    model=OPPOSITION_MODEL,
    role="opposition"
)



def validate_numeric_claims(reply, sources):
    """
    Preliminary numerical evidence check.
    Ignores standalone years and checks numerical claims
    against the snippets of their cited sources.
    """

    source_evidence = {
        str(source["id"]): source.get("snippet", "")
        for source in sources
    }

    warnings = []

    sentences = re.split(
        r"(?<=[.!?])\s+",
        reply
    )

    number_pattern = (
        r"(?<![\w])"
        r"(?:\d{1,3}(?:,\d{3})+|\d+)"
        r"(?:\.\d+)?"
        r"(?![\w])"
    )

    for sentence in sentences:

        citations = re.findall(
            r"\[Source\s+(\d+)\]",
            sentence,
            flags=re.IGNORECASE
        )

        clean_sentence = re.sub(
            r"\[Source\s+\d+\]",
            "",
            sentence,
            flags=re.IGNORECASE
        )

        clean_sentence = re.sub(
            r"https?://\S+",
            "",
            clean_sentence
        )

        # Ignore years and year ranges.
        clean_sentence = re.sub(
            r"\b(?:19|20)\d{2}(?:\s*[/–-]\s*(?:\d{2}|\d{4}))?\b",
            "",
            clean_sentence
        )

        numbers = re.findall(
            number_pattern,
            clean_sentence
        )

        if not numbers:
            continue

        if not citations:
            warnings.append(
                "Unsupported numerical claim (no citation): "
                + sentence.strip()
            )
            continue

        invalid_citations = [
            source_id
            for source_id in citations
            if source_id not in source_evidence
        ]

        if invalid_citations:
            warnings.append(
                "Invalid source citation(s): "
                + ", ".join(invalid_citations)
                + " | "
                + sentence.strip()
            )
            continue

        valid_citations = citations

        cited_evidence = " ".join(
            source_evidence[source_id]
            for source_id in valid_citations
        )

        # Remove years from source evidence too.
        cited_evidence = re.sub(
            r"\b(?:19|20)\d{2}(?:\s*[/–-]\s*(?:\d{2}|\d{4}))?\b",
            "",
            cited_evidence
        )

        evidence_numbers = {
            number.replace(",", "")
            for number in re.findall(
                number_pattern,
                cited_evidence
            )
        }

        for number in numbers:

            normalized_number = number.replace(",", "")

            if normalized_number not in evidence_numbers:
                warnings.append(
                    f"Number {number} was not found in "
                    f"the cited source evidence: "
                    f"{sentence.strip()}"
                )

    if warnings:

        warning_text = "\n\n".join(
            f"- {warning}"
            for warning in warnings
        )

        return (
            reply
            + "\n\n---\n"
            + "### ⚠️ Numerical Evidence Validation\n\n"
            + "**The following claims need manual verification:**\n\n"
            + warning_text
            + "\n\n"
            + "*Automated snippet checks do not guarantee "
              "factual accuracy or correct interpretation.*"
        )

    return (
        reply
        + "\n\n---\n"
        + "### Numerical Evidence Validation\n\n"
        + "No unsupported numerical values were detected "
          "by the preliminary snippet check. Manual verification "
          "is still recommended."
    )

def format_history(history):
    if not history:
        return "No previous arguments."

    return "\n\n".join(
        f"{speaker}: {message}"
        for speaker, message in history
    )


def run_debate(country, topic, rounds):

    country = (country or "").strip()
    topic = (topic or "").strip()

    if not country:
        raise gr.Error("Please enter a country.")

    if not topic:
        raise gr.Error("Please enter a political topic.")

    rounds = max(1, min(int(rounds), MAX_ROUNDS))

    query = (
        f"{country} {topic} "
        "government policy statistics official data recent"
    )

    sources = researcher.search(
        query,
        max_results=6
    )

    if sources:

        research_text = researcher.format_sources(sources)

        source_markdown = "\n\n".join(
            f"**Source {item['id']}: "
            f"[{item['title']}]({item['url']})**\n\n"
            f"{item['snippet'][:350]}"
            for item in sources
        )

    else:

        research_text = (
            "No external search results were available. "
            "Do not invent statistics or citations. "
            "State clearly when reliable evidence is unavailable."
        )

        source_markdown = (
            "_No external sources were retrieved. "
            "Check your internet connection._"
        )

    transcript = []
    debate_history = []

    for round_number in range(1, rounds + 1):

        # ---------------- GOVERNMENT AGENT ----------------

        gov_prompt = (
            f"Country: {country}\n"
            f"Topic: {topic}\n"
            f"Round: {round_number} of {rounds}\n\n"
            f"Research supplied:\n{research_text}\n\n"
            f"Previous debate:\n"
            f"{format_history(debate_history)}\n\n"
            "Present the government's strongest evidence-based "
            "argument. Address the topic directly and respond to "
            "the opposition's previous point when one exists.\n\n"
            "Use citations in the format [Source 1], [Source 2]. "
            "Every numerical claim must be supported by the "
            "specific cited source. Do not invent statistics. "
            "Distinguish historical data from forecasts. "
            "If evidence is insufficient, acknowledge it clearly."
        )

        government_reply = government_agent.respond(gov_prompt)

        # Validate Government numerical claims.
        government_reply = validate_numeric_claims(
            government_reply,
            sources
        )

        debate_history.append(
            ("Government", government_reply)
        )

        transcript.append(
            f"## Round {round_number}\n\n"
            f"### 🏛️ Government Agent\n"
            f"{government_reply}"
        )

        # ---------------- OPPOSITION AGENT ----------------

        
        
        opp_prompt = (
            f"Country: {country}\n"
            f"Topic: {topic}\n"
            f"Round: {round_number} of {rounds}\n\n"
            f"Research supplied:\n{research_text}\n\n"
            f"Previous debate, including the Government's "
            f"argument in this round:\n"
            f"{format_history(debate_history)}\n\n"
            "Present the opposition's strongest evidence-based "
            "counterargument. Respond directly to the Government's "
            "argument. Challenge its reasoning fairly and offer "
            "realistic alternative policies.\n\n"
            "Use citations in the format [Source 1], [Source 2]. "
            "Every numerical claim must be supported by the "
            "specific cited source. Do not invent statistics. "
            "Distinguish historical data from forecasts. "
            "If evidence is insufficient, acknowledge it clearly."
        )



        opposition_reply = opposition_agent.respond(opp_prompt)

        # Validate Opposition numerical claims.
        opposition_reply = validate_numeric_claims(
            opposition_reply,
            sources
        )

        debate_history.append(
            ("Opposition", opposition_reply)
        )

        transcript.append(
            f"### ⚖️ Opposition Agent\n"
            f"{opposition_reply}"
        )

        # Display completed round.
        yield (
            "\n\n".join(transcript),
            f"Completed round {round_number} of {rounds}",
            source_markdown
        )

    yield (
        "\n\n".join(transcript),
        f"Debate completed: {rounds} round(s), "
        f"{rounds * 2} agent responses.",
        source_markdown
    )


# ---------------- GRADIO INTERFACE ----------------

with gr.Blocks(
    title="Political Debate Arena"
) as demo:
    gr.Markdown(    
        """
        # 🗳️ Political Debate Arena

        ### Two AI agents. Two perspectives. One evidence-based debate.

        Enter a country and a political topic, then watch the
        Government and Opposition agents debate using retrieved research.
        """
    )

    with gr.Row():

        with gr.Column(scale=1):

            country = gr.Textbox(
                label="Country",
                placeholder="e.g. Egypt",
                value="Egypt"
            )

            topic = gr.Textbox(
                label="Political topic",
                placeholder="e.g. Economic reforms and inflation",
                lines=3
            )

            rounds = gr.Slider(
                minimum=1,
                maximum=MAX_ROUNDS,
                value=3,
                step=1,
                label="Number of debate rounds (maximum 10)"
            )

            start_button = gr.Button(
                "Start Debate",
                variant="primary",
                size="lg"
            )

            gr.Markdown(
                f"**Government model:** `{GOVERNMENT_MODEL}`  \n"
                f"**Opposition model:** `{OPPOSITION_MODEL}`"
            )

        with gr.Column(scale=2):

            status = gr.Markdown(
                "Ready to start the debate."
            )

            debate_output = gr.Markdown(
                "Your debate will appear here."
            )

    with gr.Accordion(
        "Research sources",
        open=False
    ):

        sources_output = gr.Markdown(
            "Sources used for the debate will appear here."
        )

    start_button.click(
        fn=run_debate,
        inputs=[
            country,
            topic,
            rounds
        ],
        outputs=[
            debate_output,
            status,
            sources_output
        ]
    )

    gr.Markdown(
        """
        ---

        **Note:** AI-generated arguments can contain errors.
        Search results are supporting material, not proof that
        every generated claim is correct. The numerical evidence
        validator checks claims against retrieved snippets, but
        important statistics must still be verified using the
        original linked publications.
        """
    )


if __name__ == "__main__":
    demo.queue().launch(
        theme=gr.themes.Soft(
            primary_hue="indigo",
            secondary_hue="slate"
        )
    )