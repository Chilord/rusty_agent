# summarize_context()
import subprocess

model = 'gemma3'

def summarize_context(results):
    text = ""

    for r in results[:5]:
        text += f"""
Title: {r.get('title')}
Content: {r.get('content')}
---
"""

    prompt = f"Summarize this clearly:\n{text}"

    process = subprocess.Popen(
        ["ollama", "run", model],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        bufsize=1
    )

    process.stdin.write(prompt)
    process.stdin.close()

    result = process.stdout.read()
    process.stdout.close()

    return result