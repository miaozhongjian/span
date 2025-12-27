import time
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import OpenAI

from prompt import system_prompt_time_agent_stage1, system_prompt_time_agent_stage2, system_prompt_rag

def request_model_parallel(model_function, batch_messages, temperature=0.0, max_retries=1000):

    results = [None] * len(batch_messages)
    with ThreadPoolExecutor(max_workers=len(batch_messages)) as executor:
        future_to_index = {executor.submit(model_function, messages, temperature, max_retries): index for index, messages
                           in enumerate(batch_messages)}

        for future in as_completed(future_to_index):
            index = future_to_index[future]
            try:
                res = future.result()
                results[index] = res
            except Exception as e:
                print(f"Request {batch_messages[index]} fail: {e}")
                results[index] = 'Error, please try again.'

    return results

def request_gpt4o(messages, temperature=0.0, max_retries=5000) -> str:

    openai.api_key = "YOUR_API_KEY"
    model_name = "gpt-4o"

    retry_count = 0
    while retry_count < max_retries:
        try:
            response = openai.ChatCompletion.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
            )
            return response.choices[0].message["content"]
        except Exception as e:
            retry_count += 1
            wait_time = 2 ** retry_count  # exponential backoff
            print(f"Request failed ({retry_count}/{max_retries}): {e}. Retrying in {wait_time}s...")
            time.sleep(wait_time)

    print("Max retries exceeded. Request failed.")
    return None


def time_agent(messages, temperature=0.0, max_retries=5000):
    # 1) code generation
    # 2) code execution
    # 3) summarize code result
    def extract_code(raw_code):
        pattern = r"```python\s*([\s\S]*?)```"
        result = re.findall(pattern, raw_code)
        return result[0] if result else ''

    messages = [
        {"role":"system", "content": system_prompt_time_agent_stage1},
        {"role":"user","content": query}
    ]
    raw_code = request_gpt4o(messages=messages, temperature=temperature, max_retries=max_retries)
    extracted_code = extract_code(raw_code)

    local_namespace = {}
    exec(extracted_code, globals(), local_namespace)
    answer = local_namespace.get("answer")

    time.sleep(1)

    messages = [
        {"role": "system", "content": system_prompt_time_agent_stage2},
        {"role":"user", "content": f"Query: {query}\nAnswer:{answer}"}
    ]
    response = request_gpt4o(messages=messages, temperature=temperature, max_retries=max_retries)

    return response

if __name__ == '__main__':

    query = "Today's date on the Gregorian calendar is \"1960-7-1\". Was the Hebrew calendar date 1 days ago equivalent to the date \"5 Tammuz 5720\"?"
    query = "Today's date on the Gregorian calendar is \"1960-7-1\". Was the Islamic calendar date 5 days ago equivalent to the date \"1 Muharram 1380\"?"

    messages = [
        {"role": "system","content":""},
        {"role":"user", "content": query}
    ]