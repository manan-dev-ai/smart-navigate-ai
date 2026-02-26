import re
from playwright.async_api import Page

async def get_page_state(page: Page) -> str:
    """
    Extracts a clean, LLM-friendly representation of the webpage.
    We grab the visible text and a list of clickable elements.
    """
    print("[Action] Extracting page state for the AI...")
    
    visible_text = await page.evaluate("document.body.innerText")
    
    elements_script = """
    () => {
        const elements = Array.from(document.querySelectorAll('a, button, input'));
        return elements.map(el => {
            const rect = el.getBoundingClientRect();
            return {
                tag: el.tagName.toLowerCase(),
                text: el.innerText || el.value || el.placeholder || el.name || 'Unnamed Element',
                href: el.href || '',
                is_visible: rect.width > 0 && rect.height > 0
            };
        }).filter(el => el.is_visible).slice(0, 40); 
    }
    """
    interactables = await page.evaluate(elements_script)
    
    formatted_elements = "\n".join(
        [f"- [{el['tag'].upper()}] '{el['text'].strip()}'" for el in interactables if el['text'].strip()]
    )
    
    page_state = f"""
=== VISIBLE PAGE TEXT (Truncated) ===
{visible_text[:800]}...

=== INTERACTABLE ELEMENTS ===
{formatted_elements}
"""
    return page_state


async def execute_action(page: Page, action_str: str) -> bool:
    """
    Parses the LLM's command and physically executes it in the browser.
    Returns True if the task is DONE, False otherwise.
    """
    print(f"\n[Hands] Attempting to execute: {action_str}")
    
    try:
        if action_str.startswith("CLICK"):
            match = re.search(r'\["(.*?)"\]', action_str)
            if match:
                target_text = match.group(1)
                print(f"[Hands] 👉 Clicking on element containing: '{target_text}'")
                await page.get_by_text(target_text, exact=False).first.click(timeout=5000)
                return False

        elif action_str.startswith("TYPE"):
            matches = re.findall(r'\["(.*?)"\]', action_str)
            if len(matches) >= 2:
                target_text = matches[0]
                text_to_type = matches[1]
                print(f"[Hands] ⌨️ Typing '{text_to_type}' into '{target_text}'")
                element = page.get_by_text(target_text, exact=False).first
                await element.fill(text_to_type, timeout=5000)
                await element.press("Enter") 
                return False

        elif action_str.startswith("GOTO"):
            match = re.search(r'\["(.*?)"\]', action_str)
            if match:
                url = match.group(1)
                print(f"[Hands] 🌍 Navigating to '{url}'")
                await page.goto(url)
                return False
                
        elif action_str.startswith("DONE"):
            print("[Hands] ✅ AI declared the task complete!")
            return True

        else:
            print("[Hands] ⚠️ Unrecognized command format from AI.")
            return False

    except Exception as e:
        print(f"[Hands] ❌ Failed to execute action: {e}")
        return False
        
    return False


async def capture_screenshot(page: Page, filename="current_view.png"):
    """
    Takes a screenshot of the current browser state so we can display it in the UI.
    """
    print(f"[Action] 📸 Snapping screenshot: {filename}")
    await page.screenshot(path=filename)
    return filename