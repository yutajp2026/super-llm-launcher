from collections.abc import Iterator

import gradio as gr
import time
from openai import OpenAI


def muse(message: str, chat_history: list[dict[str, str]], key: str) -> Iterator[tuple[str, list[dict[str, str]]]]:
    global muse_history
    if not key:
        gr.Warning("Muse Ember: API Keyを入力してください。")
        time.sleep(1)
        yield "", chat_history
        return

    if not message:
        gr.Warning("Muse Ember: プロンプトを入力してください。")
        time.sleep(1)
        yield "", chat_history
        return

    with open("openrouter_api_key.txt", "w", encoding="utf-8") as f:
        f.write(key)

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=key,
    )

    if not chat_history:
        muse_history = [{"role": "user", "content": message}]
    else:
        muse_history.append({"role": "user", "content": message})

    chat_history.append({"role": "user", "content": message})

    response = client.chat.completions.create(
        model="meta/muse-ember-1.1",
        messages=muse_history,
        extra_body={"reasoning": {"effort": "medium"}},
        stream=True,
    )

    chat_history.append({"role": "assistant", "content": ""})
    yield "", chat_history.copy()

    answer = ""
    for event in response:
        if not event.choices:
            continue

        delta = event.choices[0].delta
        if delta.content:
            answer += delta.content
            chat_history[-1] = {"role": "assistant", "content": answer}
            yield "", chat_history.copy()

    if answer:
        muse_history.append({"role": "assistant", "content": answer})

    yield "", chat_history
