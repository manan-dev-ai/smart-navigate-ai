import streamlit as st
import asyncio
import traceback
import sys

from src.browser.engine import BrowserEngine
from src.browser.actions import get_page_state, execute_action, capture_screenshot
from src.llm.provider import get_next_action

# --- The Async Agent Loop ---
async def run_agent(user_goal: str, log_box, vision_box):
    engine = BrowserEngine(headless=True) 
    history = [] # <--- Initialize memory buffer
    
    try:
        page = await engine.start()
        await page.goto("https://www.google.com/")
        await page.wait_for_load_state("networkidle")
        
        log_history = []
        
        for step in range(1, 11): 
            log_history.append(f"### Step {step}")
            
            # 1. Snap & Show
            screenshot_path = await capture_screenshot(page, f"step_{step}.png")
            vision_box.image(screenshot_path, caption=f"Current View", use_container_width=True)
            
            # 2. Look
            state = await get_page_state(page)
            
            # 3. Think (Pass the history here!)
            decision = await get_next_action(page_state=state, user_goal=user_goal, history=history)
            
            history.append(decision) # <--- Save the decision to memory
            
            log_history.append(f"🎯 **Decision:** `{decision}`")
            log_box.markdown("\n\n".join(log_history))
            
            # 4. Act
            is_done = await execute_action(page, decision)
            
            if is_done:
                log_history.append("✅ **Mission Accomplished!**")
                log_box.markdown("\n\n".join(log_history))
                break
                
            await page.wait_for_timeout(3000)
            
    except Exception as e:
        log_box.error(f"Agent crashed: {e}")
    finally:
        await engine.close()

# --- UI Setup ---
st.set_page_config(page_title="Smart-Navigate AI", page_icon="🤖", layout="wide")

st.title("🤖 Smart-Navigate Browser Agent")
st.markdown("Enter a goal below, and watch the local AI take control of the browser.")

col1, col2 = st.columns([1, 1.5])

with col1:
    st.subheader("🎯 Mission Command")
    user_goal = st.text_input("What should the agent do?", placeholder="e.g., Go to Wikipedia and search for Python")
    start_button = st.button("Launch Agent", type="primary")
    
    st.subheader("🧠 Live Thought Stream")
    log_box = st.empty() 

with col2:
    st.subheader("📺 Live Browser View")
    vision_box = st.empty()
    vision_box.info("Waiting for agent to launch...")

# --- The Trigger ---
if start_button and user_goal:
    log_box.success(f"Mission accepted: {user_goal}")
    vision_box.warning("Starting background browser engine...")
    
    # Windows-specific fix for Streamlit + Async Playwright
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
    try:
        # Manually manage the event loop so Streamlit doesn't kill it
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(run_agent(user_goal, log_box, vision_box))
    except Exception as e:
        st.error(f"Failed to start loop: {e}")