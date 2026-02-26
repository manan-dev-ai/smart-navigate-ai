import os
from openai import AsyncOpenAI
from src.llm.prompts import SYSTEM_PROMPT

client = AsyncOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama" 
)

async def get_next_action(page_state: str, user_goal: str, history: list) -> str:
    print("[Brain] Thinking with memory...")
    
    # Format the history list into a readable string for the AI
    history_str = "\n".join([f"- Step {i+1}: {action}" for i, action in enumerate(history)]) if history else "No actions taken yet."

    prompt = f"""
USER GOAL: {user_goal}

PREVIOUS ACTIONS TAKEN:
{history_str}

CURRENT PAGE STATE:
{page_state}

Based on the goal and your previous actions, what is the SINGLE next best action? 
If you are repeating an action that didn't work, try a different approach.
"""

    try:
        response = await client.chat.completions.create(
            model="llama3.2",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0,
            max_tokens=50
        )
        
        action = response.choices[0].message.content.strip()
        print(f"[Brain] Decision: {action}")
        return action
        
    except Exception as e:
        print(f"[Brain] Error: {e}")
        return "ERROR"