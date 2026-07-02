import os
import json
from datetime import datetime
from anthropic import Anthropic
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

claude = Anthropic()
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

CURRENT_DATE = datetime.now().strftime("%B %d, %Y")


# --- GENERATOR AGENT ---
# Creates savings recommendations based on user profile
def generator_agent(user_profile, location, category, feedback=None):
    feedback_section = ""
    if feedback:
        feedback_section = f"""
Previous attempt was rejected. Improve based on this feedback:
{feedback}
"""

    response = claude.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        system=f"""You are a savings recommendation specialist. Today is {CURRENT_DATE}.

Generate 3 specific, actionable savings recommendations for the given user.

Requirements:
- Reference actual local businesses or services by name
- Include specific dollar amounts or percentages
- Be immediately actionable — user should be able to act today
- Be relevant to the current time of year
- Tailor to the user's specific family situation{feedback_section}""",
        messages=[{
            "role": "user",
            "content": f"""User Profile: {user_profile}
Location: {location}
Category: {category}

Generate 3 high quality savings recommendations."""
        }]
    )

    return response.content[0].text


# --- EVALUATOR AGENT ---
# Scores and critiques the generator's output
def evaluator_agent(recommendations, user_profile, location, category):
    response = claude.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        system="""You are a quality control evaluator for a savings app.

Score recommendations on these criteria (each out of 10):
1. Specificity — Are actual business names, addresses, or apps mentioned?
2. Actionability — Can the user act on this today without more research?
3. Relevance — Is it tailored to this specific user's situation?
4. Accuracy — Are the savings amounts realistic and credible?
5. Timeliness — Is it relevant to the current time of year?

Return a JSON object:
{
  "scores": {
    "specificity": 0-10,
    "actionability": 0-10,
    "relevance": 0-10,
    "accuracy": 0-10,
    "timeliness": 0-10
  },
  "overall_score": 0-10,
  "passed": true|false,
  "feedback": "specific critique and what needs improvement",
  "strengths": "what was done well"
}

Pass threshold is overall_score >= 7.
Return only valid JSON, nothing else.""",
        messages=[{
            "role": "user",
            "content": f"""User Profile: {user_profile}
Location: {location}
Category: {category}

Recommendations to evaluate:
{recommendations}

Score these recommendations."""
        }]
    )

    try:
        text = response.content[0].text
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "overall_score": 5,
            "passed": False,
            "feedback": "Could not parse evaluation",
            "strengths": "",
            "scores": {}
        }


# --- THE EVALUATOR-OPTIMIZER LOOP ---
def evaluator_optimizer_loop(user_profile, location, category, max_iterations=3):
    iterations = []
    feedback = None

    for i in range(max_iterations):
        print(f"\n🔄 Iteration {i + 1} of {max_iterations}")

        # Generate recommendations
        print(f"  ✍️  Generator creating recommendations...")
        recommendations = generator_agent(
            user_profile, location, category, feedback
        )

        # Evaluate recommendations
        print(f"  🔍 Evaluator scoring output...")
        evaluation = evaluator_agent(
            recommendations, user_profile, location, category
        )

        iteration_data = {
            "iteration": i + 1,
            "recommendations": recommendations,
            "evaluation": evaluation,
            "passed": evaluation.get("passed", False)
        }
        iterations.append(iteration_data)

        score = evaluation.get("overall_score", 0)
        passed = evaluation.get("passed", False)

        print(f"  📊 Score: {score}/10 — {'✅ PASSED' if passed else '❌ Failed'}")

        if passed:
            print(f"  🎯 Quality threshold met on iteration {i + 1}")
            break
        else:
            feedback = evaluation.get("feedback", "")
            print(f"  💬 Feedback: {feedback[:100]}...")

    return iterations