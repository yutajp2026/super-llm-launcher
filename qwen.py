from collections.abc import Iterator

from openai import OpenAI
import gradio as gr
import time

def qwen(message: str, chat_history: list[dict[str, str]], key: str) -> Iterator[tuple[str, list[dict[str, str]]]]:
    global qwen_history
    if not key:
        gr.Warning("Qwen: API Keyを入力してください。")
        time.sleep(1)
        yield "", chat_history
        return
        
    if not message:
        gr.Warning("Qwen: プロンプトを入力してください。")
        time.sleep(1)
        yield "", chat_history
        return
    
    with open('groq_api_key.txt', 'w') as f:
        f.write(key) 

    client = OpenAI(
        api_key=key,
        base_url="https://api.groq.com/openai/v1",
    )

    if not chat_history:
        qwen_history = [{"role": "user", "content": message}]
    else:
        qwen_history.append({"role": "user", "content": message})
        
    chat_history.append({"role": "user", "content": message})

    response = client.responses.create(
        input=qwen_history,
        model="qwen/qwen3.8-27b",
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
            qwen_history += event.response.output

    yield "", chat_history
