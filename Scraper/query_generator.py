from ddgs import DDGS
import requests, subprocess, json, re, wikipedia

model = "phi3"
ollama_route = "http://localhost:11434/api/generate"

# INSTRUCTIONS
def generate_intructions(user_prompt):
    return f"""
Return ONLY a JSON array (Python list) of search query strings.
Return ONLY a JSON array.

DO NOT use markdown.
DO NOT wrap in ``` blocks.
Rules:
- NO explanations
- NO extra text
- ONLY a list

User query: "{user_prompt}"

Example:
["example query 1", "example query 2"]
Based on {user_prompt}, return a Python list and ONLY a list(no explanation, headings, conclusion, or whatnot) of strings of suitable Google ready search queries to get context on what the user is asking. If the user's query doesn't need any search queries, return an empty list. E.g: 1. User query --> "How many houses does the world's richest man have?" Example response --> ["Who is the world's richest man?", "How many houses does the world's richest man have?", "Overview of all the houses owned by the world's richest man", "Comparison between the number of houses the world's richest man has and other billionaires", "When where the houses of the worls'd richest man built and bought?"] 2. User query --> "Hello! How are you?" Example response --> [] 3. User query --> "Explain the solar system llike I'm five." Example response --> ["In-depth explanation of the solar system", "Common facts on the solar system"] 4. User query --> "How many words have I typed or spoken in this chat?" Example response --> [] 5. User query --> "best budget phones 2026" Example response --> [ "best budget smartphones 2026 review", "top cheap phones specs comparison 2026", "budget phones price performance analysis" ] Note: Your job isn't to answer the user's query or adapt to their tone. Your job is just to return a Python list containing appropriate searches needed for that task. You MUST return a LIST. NO EXPLANATIONS. NO EXTRA TEXT.
"""


# 🧠 NON-STREAM VERSION (SAFE)
def generate_query(user_prompt, model=model):
    print("Generation started")

    prompt = generate_intructions(user_prompt)

    try:
        response = requests.post(
            ollama_route,
            json={
                "model": model,
                "prompt": prompt,
                "stream": False
            },
            timeout=30
        )

        data = response.json()

        # 🧠 Debug (very important)
        print("RAW RESPONSE:", data)

        if "response" not in data:
            print("⚠️ No 'response' key in Ollama output")
            return []

        text = data["response"].strip()

        # 🔥 Clean + parse
        try:
            parsed = json.loads(text.replace("'", '"'))
            if isinstance(parsed, list):
                return parsed
        except Exception as e:
            print("⚠️ JSON parse error:", e)

        print("⚠️ Failed to parse LLM output. Returning empty list.")
        return []

    except Exception as error:
        print(f"❌ Request error: {error}")
        return []


# 🌊 STREAMING VERSION (SEPARATE!)
def generate_query_stream(user_prompt, model=model):
    print("Streaming started")

    prompt = generate_intructions(user_prompt)


    buffer = ""

    try:
        with requests.post(
            ollama_route,
            json={
                "model": model,
                "prompt": prompt,
                "stream": True
            },
            stream=True,
            timeout=60
        ) as r:

            for line in r.iter_lines():
                if line:
                    chunk = json.loads(line.decode("utf-8"))
                    token = chunk.get("response", "")
                    buffer += token

                    # 👇 real-time output
                    print(token, end="", flush=True)

        print("\n")

        # 🔥 Parse final buffer
        try:
            parsed = json.loads(buffer.replace("'", '"'))
            return parsed if isinstance(parsed, list) else []
        except Exception as e:
            print("⚠️ Could not parse streamed output:", e)
            return []

    except Exception as error:
        print(f"❌ Streaming error: {error}")
        return []

# TEXT EXTRACTION
def extract_list_from_text(text):
    if not text:
        return []

    # 🔥 Remove markdown code blocks
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)

    # 🔥 Find first [ ... ] block
    match = re.search(r"\[.*?\]", text, re.DOTALL)

    if not match:
        print("⚠️ No list found in output")
        return []

    list_str = match.group(0)

    # 🔥 Parse safely
    try:
        return json.loads(list_str.replace("'", '"'))
    except Exception as e:
        print("⚠️ JSON parse error:", e)
        return []

def extract_list_from_output(text):
    # Find the first [...] block (non-greedy)
    match = re.search(r"\[.*?\]", text, re.DOTALL)
    
    if not match:
        return []

    raw_list = match.group(0)

    try:
        return json.loads(raw_list)  # Proper parsing
    except json.JSONDecodeError:
        return []
# DIRECT NON-STREAMING LOOP
def generate_query_with_subprocess(user_prompt, model=model):
    print("Started subprocess generation")
    prompt = generate_intructions(user_prompt)
    process = subprocess.Popen(["ollama", "run", model], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    process.stdin.write(prompt)
    process.stdin.close()
    result = ""
    for line in process.stdout:
        result += f"{line} \n \n"
    process.stdout.close()
    new_result = extract_list_from_output(result)
    return result, list(new_result)


# 🧪 TEST LOOP
def main_loop():
#   question = "How many more titles does Floyd Mayweather have than Muhammad Ali?"
    question = "Who are the richest people to ever live?"
    try:
        # 🔹 choose ONE:
        result, other_result = generate_query_with_subprocess(question)
        # result = generate_query_stream(question)

    except Exception as error:
        print(f"Error: {error}")
        print("Starting Ollama manually...")

        subprocess.run(["ollama", "run", model])
        result, other_result = generate_query(question)

    print("\nFinal Result:")
    print(result, other_result)
    for n in other_result:
        print(wikipedia.summary(n, sentences=5))
        


if __name__ == "__main__":
    main_loop()