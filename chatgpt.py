from collections.abc import Iterator

import gradio as gr
from openai import OpenAI
import time

def gpt(message: str, chat_history: list[dict[str, str]], key: str) -> Iterator[tuple[str, list[dict[str, str]]]]:
    global gpt_history
    if not key:
        gr.Warning("ChatGPT: API Keyを入力してください。")
        time.sleep(1)
        yield "", chat_history
        return
        
    if not message:
        gr.Warning("ChatGPT: プロンプトを入力してください。")
        time.sleep(1)
        yield "", chat_history
        return
        
    with open('gpt_api_key.txt', 'w') as f:
        f.write(key) 
    
    client = OpenAI(api_key=key)

    if not chat_history:
        gpt_history = [{"role": "user", "content": message}]
    else:
        gpt_history.append({"role": "user", "content": message})
    
    chat_history.append({"role": "user", "content": message})
    
    response = client.responses.create(
        model="gpt-6-luna",
        input=gpt_history,
        store=False,
        stream=True,
    )

    chat_history.append({"role": "assistant", "content": ""})
    yield "", chat_history.copy()

    answer = ""
    for event in response:
        if event.type == "response.output_text.delta":
            answer += event.delta
            chat_history[-1] = {"role": "assistant", "content": answer}
            yield "", chat_history.copy()
        elif event.type == "response.completed":
            gpt_history += event.response.output

    yield "", chat_history