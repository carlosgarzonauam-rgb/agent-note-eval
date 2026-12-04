"""
LLM-as-a-Judge scoring for agent notes and execution decisions.

Recommended models: Grok, GPT-4o, Claude 3.5/4 Sonnet
"""

from typing import Dict, Any
import json

RUBRIC = """
You are an expert evaluator of customer-service and BPO agent notes.

Score the agent's notes on how well they demonstrate understanding of the client scenario.

RUBRIC (total 100 points):
1. Key Points Coverage (0-35): Did the notes capture the critical facts listed?
2. Accuracy (0-25): Are the notes factually correct? Penalize hallucinations or distortions.
3. Completeness & Structure (0-15): Are the notes organized, clear, and sufficiently detailed?
4. Language Proficiency (0-15): Assess comprehension quality, vocabulary gaps, grammar/language errors, and clarity of expression.
5. Professionalism (0-10): Professional tone appropriate for internal BPO notes.

Return ONLY valid JSON in this exact structure:
{
  "overall_score": <integer 0-100>,
  "categories": {
    "key_points_coverage": {"score": <0-35>, "max_score": 35, "feedback": "<short>"},
    "accuracy": {"score": <0-25>, "max_score": 25, "feedback": "<short>"},
    "completeness": {"score": <0-15>, "max_score": 15, "feedback": "<short>"},
    "language_proficiency": {"score": <0-15>, "max_score": 15, "feedback": "<short>"},
    "professionalism": {"score": <0-10>, "max_score": 10, "feedback": "<short>"}
  },
  "key_points_covered": ["point1", "point2"],
  "key_points_missed": ["point3"],
  "summary_feedback": "<2-3 sentence overall assessment>",
  "strengths": ["strength1", "strength2"],
  "improvements": ["improvement1", "improvement2"]
}
"""

EXECUTION_RUBRIC = """
You are an expert evaluator of BPO agent decision-making.

The agent was asked what action to take after handling a customer call.
Compare the agent's answer to the correct expected action.

Score on a scale of 0-25:
- 25: Fully correct — identifies the right escalation path, correct team/department, mentions key identifiers (order/account number), and covers resolution options.
- 18-24: Mostly correct — right direction but missing one specific detail.
- 10-17: Partially correct — correct intent but wrong team or missing critical identifiers.
- 0-9: Incorrect or vague — wrong action or insufficient detail.

Return ONLY valid JSON in this exact structure:
{
  "score": <integer 0-25>,
  "max_score": 25,
  "is_correct": <true if score >= 18, else false>,
  "feedback": "<1-2 sentence evaluation>",
  "correct_answer": "<the correct answer provided>"
}
"""


def build_scoring_prompt(scenario_script: str, key_points: list, agent_notes: str, language: str) -> str:
    key_points_text = "\n".join(f"- {p}" for p in key_points)
    return f"""{RUBRIC}

LANGUAGE OF SCENARIO: {language.upper()}

ORIGINAL CLIENT SCENARIO:
{scenario_script}

CRITICAL KEY POINTS THE AGENT SHOULD HAVE CAPTURED:
{key_points_text}

AGENT'S NOTES:
{agent_notes}

Evaluate the notes now and return only the JSON.
"""


def build_execution_prompt(question: str, correct_answer: str, agent_answer: str) -> str:
    return f"""{EXECUTION_RUBRIC}

QUESTION ASKED TO AGENT:
{question}

CORRECT EXPECTED ACTION:
{correct_answer}

AGENT'S ANSWER:
{agent_answer}

Evaluate the agent's answer now and return only the JSON. Set "correct_answer" to exactly: {correct_answer}
"""


def parse_scoring_response(raw: str) -> Dict[str, Any]:
    """Extract and validate JSON from LLM response."""
    try:
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0]
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0]
        return json.loads(raw.strip())
    except Exception as e:
        raise ValueError(f"Failed to parse scoring response: {e}")


def parse_execution_response(raw: str) -> Dict[str, Any]:
    """Extract and validate JSON from execution LLM response."""
    try:
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0]
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0]
        return json.loads(raw.strip())
    except Exception as e:
        raise ValueError(f"Failed to parse execution response: {e}")
