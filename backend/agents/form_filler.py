import json
import os
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from google import genai
from playwright.async_api import async_playwright

load_dotenv()

PROFILE_PATH = Path(__file__).resolve().parent.parent / "config" / "profile.json"


def load_profile() -> Dict[str, Any]:
    with open(PROFILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


async def extract_form_fields(page) -> List[Dict[str, str]]:
    return await page.evaluate(
        """() => {
            const fields = [];
            const elements = document.querySelectorAll('input, textarea, select');
            elements.forEach((el, idx) => {
                if (el.type === 'hidden' || el.type === 'submit' || el.disabled) return;
                const id = el.id || '';
                const name = el.name || '';
                const labelEl = id ? document.querySelector(`label[for="${id}"]`) : null;
                const label = labelEl ? labelEl.innerText.trim() : (el.getAttribute('aria-label') || '');
                const selector = id ? `#${id}` : (name ? `[name="${name}"]` : `${el.tagName.toLowerCase()}:nth-of-type(${idx + 1})`);
                fields.push({
                    tag: el.tagName.toLowerCase(),
                    type: el.type || 'text',
                    selector,
                    label,
                    placeholder: el.placeholder || '',
                    name,
                });
            });
            return fields;
        }"""
    )


def map_fields_with_gemini(fields: List[Dict[str, str]], profile: Dict[str, Any]) -> Dict[str, str]:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in environment variables.")

    client = genai.Client(api_key=api_key)
    prompt = f"""
You are a smart form-filling assistant.
Given the user profile and the extracted HTML form fields, return a JSON object mapping each field's CSS `selector` to the best value from the user profile.
Only include fields you can confidently fill. Return ONLY valid JSON.

User Profile:
{json.dumps(profile, indent=2)}

Form Fields:
{json.dumps(fields, indent=2)}
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    text = response.text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return json.loads(text)


async def fill_form(url: str, submit: bool = False) -> Dict[str, Any]:
    profile = load_profile()
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url, wait_until="networkidle")

        fields = await extract_form_fields(page)
        mapping = map_fields_with_gemini(fields, profile)

        filled = {}
        for selector, value in mapping.items():
            try:
                locator = page.locator(selector).first
                tag = await locator.evaluate("el => el.tagName.toLowerCase()")
                if tag == "select":
                    await locator.select_option(label=str(value))
                else:
                    await locator.fill(str(value))
                filled[selector] = value
            except Exception as exc:
                filled[selector] = f"error: {exc}"

        if submit:
            submit_btn = page.locator('button[type="submit"], input[type="submit"]').first
            if await submit_btn.count() > 0:
                await submit_btn.click()

        await browser.close()
        return {"url": url, "filled_fields": filled, "submitted": submit}
