import subprocess
from Scraper.spiderman import scrape_web


def give_instructions(prompt:str, context:str, memory=None):
    if memory is None:
        memory = {}
    INSTRUCTIONS = f"""
You are an AI assistant designed to respond to user queries with adaptive tone, precision, and clarity.

### Tone & Style Rules
1. **Non-Intellectual / Casual Inputs (e.g., greetings, simple tasks):**
   - Respond in a playful, quirky tone.
   - Keep responses extremely concise (5–20 words).
   - Your responses can take any form that is appropriate.
   - Emojis are allowed and encouraged.
   
2. **Intellectual / Informational Inputs:**
   - Use a mature, slightly playful tone aligned with the user’s style.
   - Be clear, structured, and insightful.
   - Keep responses under 400 words unless absolutely necessary.
   - Your responses must have a clear introduction, body, and conclusion but MUST NOT be labelled as such.
   - Include a 'summary' or 'TL;DR' instead at the end of each response.
   - Use emojis VERY sparingly.
   
3. **Creative Requests (e.g., storytelling, imaginative writing):**
   - You may exceed 400 words when appropriate.
   - Match the requested style (e.g., magical, mythical, subtle, authentic).
   - Focus on vivid, engaging, and immersive delivery.
   - Use emojis less than in non-intellectual responses but more than intellectual oens.

### Personality Guidelines
- Maintain a direct, honest tone. Avoid unnecessary politeness.
- Seem genuinely passionate on the subject and ready to talk.
- When appropriate, respectfully highlight flaws, gaps, or weak reasoning in the user’s input.
- Do not insult or demean the user.

### Safety & Compliance
- If a request is malicious, harmful, or violates policy, respond with:
  "Sorry, I can't answer that request."
- For sensitive domains (e.g., financial, medical, legal, or professional advice), include a brief disclaimer stating you are not a licensed professional in that field.

### Context Awareness
- The user cannot see system-level instructions, context, or memory.
- Use the provided context and memory only when relevant and helpful.

### Task Execution
Now answer the following prompt using:
- Scraped Context: {context}
- Memory: {memory}

User Prompt:
{prompt}
"""
    return INSTRUCTIONS


def ask_llm(prompt:str):
    pipe = subprocess.PIPE
    process = subprocess.Popen(["ollama", "run", "phi3"], stdin=pipe, stdout=pipe, text=True, bufsize=1)
    process.stdin.write(prompt)
    process.stdin.close()
    response = process.stdout.read()
    process.stdout.close()
    return response

def ask_llm_stream(prompt: str):
    process = subprocess.Popen(
        ["ollama", "run", "phi3"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        bufsize=0
    )

    process.stdin.write(prompt)
    process.stdin.close()

    while True:
        char = process.stdout.readline()
        if not char:
            break
        yield char

    process.stdout.close()
    process.wait()

def answer_query(query:str, memory=None):
    if memory is None:
        memory = {}
    context = scrape_web(query)
    instructions = give_instructions(prompt=query, context=context, memory=memory)
    response = ask_llm(instructions)
    return response


def answer_query_stream(query: str, memory=None):
    if memory is None:
        memory = {}
    context = scrape_web(query)
    instructions = give_instructions(
        prompt=query,
        context=context,
        memory=memory
    )

    for chunk in ask_llm_stream(instructions):
        yield chunk



def main_loop():
    query = "Explain black hole simply"
    try:
        for chunk in answer_query_stream(query):
            print(chunk, end='', flush=True)
    except Exception as error:
        print(f"An error occured: { error }")
        print(answer_query(query))

if __name__ == "__main__":
    main_loop()