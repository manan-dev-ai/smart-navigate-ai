import asyncio
from dotenv import load_dotenv

load_dotenv()

from src.browser.engine import BrowserEngine
from src.browser.actions import get_page_state, execute_action
from src.llm.provider import get_next_action

async def main():
    # Define a simple multi-step goal
    user_goal = "Click the 'login' link to go to the login page."
    print(f"\n[System] MISSION: {user_goal}")

    engine = BrowserEngine(headless=False) 
    
    try:
        page = await engine.start()
        
        # Start at Hacker News
        target_url = "https://news.ycombinator.com/"
        print(f"[System] Initiating at {target_url}...\n")
        await page.goto(target_url)
        await page.wait_for_load_state("networkidle")
        
        # The Autonomous Loop (Limit to 5 steps so it doesn't run forever if it gets confused)
        for step in range(1, 6):
            print("="*50)
            print(f"STEP {step}")
            print("="*50)
            
            # 1. Look (Eyes)
            state = await get_page_state(page)
            
            # 2. Think (Brain)
            decision = await get_next_action(page_state=state, user_goal=user_goal)
            
            # 3. Act (Hands)
            is_done = await execute_action(page, decision)
            
            if is_done:
                print("\n[System] Mission Accomplished.")
                break
                
            # Wait a moment for the new page to load after clicking/typing
            await page.wait_for_timeout(3000)
            
    finally:
        print("\n[System] Shutting down...")
        await engine.close()

if __name__ == "__main__":
    asyncio.run(main())