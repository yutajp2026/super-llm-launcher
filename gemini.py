from collections.abc import Iterator

import gradio as gr
from google import genai
import time

def gemini(message: str, chat_history: list[dict[str, str]], key: str) -> Iterator[tuple[str, list[dict[str, str]]]]:
    global gemini_history
    if not key:
        gr.Warning("Gemini: API Keyを入力してください。")
        time.sleep(1)
        yield "", chat_history
        return
    
    if not message:
        gr.Warning("Gemini: プロンプトを入力してください。")
        time.sleep(1)
        yield "", chat_history
        return
    
    with open('gemini_api_key.txt', 'w') as f:
        f.write(key)

    client = genai.Client(api_key=key)

    if not chat_history:
        gemini_history = [
                {
                    "type": "user_input",
                    "content": [{"type": "text", "text": message}],
                }
            ]
    else:
        gemini_history.append(
            {
                "type": "user_input",
                "content": [{"type": "text", "text": message}],
            }
        )

    chat_history.append({"role": "user", "content": message})

    interaction = client.interactions.create(
        model="gemini-3.5-flash",
        input=gemini_history,
        stream=True,
    )

    chat_history.append({"role": "assistant", "content": ""})
    yield "", chat_history.copy()

    answer = ""
    for event in interaction:
        if getattr(event, "event_type", None) == "step.delta":
            delta = getattr(event, "delta", None)
            if getattr(delta, "type", None) == "text":
                text = getattr(delta, "text", "")
                if text:
                    answer += text
                    chat_history[-1] = {"role": "assistant", "content": answer}
                    yield "", chat_history.copy()

    if answer:
        gemini_history.append(
            {
                "type": "model_output",
                "content": [{"type": "text", "text": answer}],
            }
        )

    yield "", chat_history