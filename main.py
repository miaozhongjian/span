from prompt import system_prompt_evaluation
from datetime import datetime
from evaluation_protocol import load_span_benchmark
from tqdm import tqdm
import json
import os
from baselines import *
import argparse


# Map models to their respective request functions
model_function_map = {
    "gpt4o": request_gpt4o,
    "time_agent": time_agent,
    "deepseek-v3.2": request_dsv32
}

def get_model_function(model_name: str):
    if model_name not in model_function_map:
        raise Exception("Unsupported LLM!")

    return model_function_map[model_name]

def response_generation(testset: list, gen_model: str, bsz=10):
    '''Generate responses for the testset using the specified model.'''

    content = []
    system_date = testset[0].get("system_date")
    model_function = get_model_function(gen_model)

    os.makedirs(f"output/generation/{gen_model}", exist_ok=True)

    save_path = f"output/generation/{gen_model}/[G]{gen_model}_{system_date}_{len(testset)}.jsonl"
    if os.path.exists(save_path):
        os.remove(save_path)
    
    with open(save_path, mode='a', encoding='utf-8') as writer:
        for i in tqdm(range(0, len(testset), bsz), desc=f"({gen_model} Generation, {system_date} {len(testset)})", total=len(testset)//bsz):

            batch_entry = testset[i:i+bsz]
            batch_indices = [e.get("index") for e in batch_entry]
            batch_system_content = [e.get("system_content") for e in batch_entry]
            batch_user_content = [e.get("user_content") for e in batch_entry]
            batch_query = [sc + " " + uc for (sc, uc) in zip(batch_system_content, batch_user_content)]
            batch_template_info = [e.get("template_info") for e in batch_entry]
            batch_template_slots = [e.get("template_slots") for e in batch_entry]
            batch_answer = [e.get("answer") for e in batch_entry]
            
            batch_messages = [
                [{"role":"system", "content":sc}, {"role":"user","content":uc}] 
                for sc, uc in zip(batch_system_content, batch_user_content)
            ]
            
            batch_response = request_model_parallel(
                model_function, 
                batch_messages, 
                temperature=0.0, 
                max_retries=5000, 
            )

            for j in range(len(batch_entry)):
                entry = {
                    "index": batch_indices[j],
                    "query": batch_query[j],
                    "response": batch_response[j][0] if isinstance(batch_response[j],tuple) else batch_response[j],
                    "reasoning_response": batch_response[j][1] if isinstance(batch_response[j],tuple) else None,
                    "answer": batch_answer[j],
                    "template_info": batch_template_info[j],
                    "template_slots": batch_template_slots[j],
                    "gen_model": gen_model,
                    "system_date": system_date
                }
                writer.write(json.dumps(entry, ensure_ascii=False) + "\n")
                writer.flush()
                content.append(entry)
    
    print(f"Generation of \"{gen_model}\" have saved in {save_path}")
    return content

def response_evaluation(gen_content: list, eval_model: str, bsz=10):
    '''Evaluate the generated responses against a given model and summarize the evaluation.'''
    
    eval_summary = {
        "overall": [0, 0],
        "date-based": [0, 0], "festival-based": [0, 0],
        "wh-question": [0, 0], "yes/no question": [0, 0]
    }

    content = []
    system_date = gen_content[0].get("system_date")
    gen_model = gen_content[0].get("gen_model")
    model_function = get_model_function(eval_model)

    os.makedirs(f"output/evaluation/{gen_model}", exist_ok=True)
    
    save_path = f"output/evaluation/{gen_model}/[G]{gen_model}_[E]{eval_model}_{system_date}_{len(gen_content)}.jsonl"
    if os.path.exists(save_path):
        os.remove(save_path)

    with open(save_path, mode='a', encoding='utf-8') as writer:

        for i in tqdm(range(0, len(gen_content), bsz),
                      desc=f"Evaluation([G]{gen_model},[E]{eval_model}, {system_date}, {len(gen_content)})",
                      total=len(gen_content) // bsz):


            batch_entry = gen_content[i:i + bsz]

            batch_query = [e.get("query") for e in batch_entry]
            batch_response = [e.get("response") for e in batch_entry]
            batch_answer = [e.get("answer") for e in batch_entry]
            batch_template_info = [e.get("template_info") for e in batch_entry]

            batch_messages = [
                [{"role": "system", "content": system_prompt_evaluation},
                 {"role": "user", "content": "`question`:\n{}\n`response`:\n{}\n`answer`:\n{}".format(query, response, answer)}]
                for (query, response, answer) in zip(batch_query, batch_response, batch_answer)
            ]

            batch_eval_result = request_model_parallel(
                model_function, 
                batch_messages, 
                temperature=0.0, 
                max_retries=500
            )

            for j in range(len(batch_entry)):
                new_entry = {**batch_entry[j]}
                try:
                    eval_result = json.loads(batch_eval_result[j].split("```json")[1].split("```")[0].strip("\n "))
                except:
                    eval_result = json.loads(batch_eval_result[j].strip("/n"))
                accuracy = eval_result["accuracy"].strip("\n ")

                new_entry["accuracy"] = accuracy
                new_entry["system_date"] = system_date

                query_type = batch_template_info[j].get("query_type")
                reasoning_type = batch_template_info[j].get("reasoning_type")

                if accuracy == "1":
                    eval_summary["overall"][0] += 1
                    eval_summary[reasoning_type][0] += 1
                    eval_summary[query_type][0] += 1
                
                eval_summary["overall"][1] += 1
                eval_summary[reasoning_type][1] += 1
                eval_summary[query_type][1] += 1

                writer.write(json.dumps(new_entry, ensure_ascii=False) + "\n")
                writer.flush()

                content.append(new_entry)

    for key in eval_summary:
        print("key: ", key)
        print("eval_summary[key][0]: ", eval_summary[key][0])
        print("eval_summary[key][1]: ", eval_summary[key][1])
        try:
            eval_summary[key] = "{:.3%}".format(eval_summary[key][0] / eval_summary[key][1])
        except Exception as e:
            eval_summary[key] = None

    eval_summary["timestamp"] = datetime.now().strftime("%Y%m%d%H%M%S")
    eval_summary["n_example"] = len(gen_content)
    eval_summary["eval_model"] = eval_model
    eval_summary["gen_model"] = gen_model
    eval_summary["system_date"] = system_date

    os.makedirs(f"output/result/{gen_model}", exist_ok=True)

    save_path = f"output/result/{gen_model}/[G]{gen_model}_[E]{eval_model}_{system_date}_{len(gen_content)}.jsonl"
    if os.path.exists(save_path):
        os.remove(save_path)

    with open(save_path, mode='w', encoding='utf-8') as writer:
        writer.write(json.dumps(eval_summary, indent=4, ensure_ascii=False))

    return content

def get_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gen_model", type=str, default="gpt4o")
    parser.add_argument("--eval_model", type=str, default="gpt4o")
    parser.add_argument("--system_date", type=str, default="2025-7-1")
    parser.add_argument("--day_range_list", type=str, default="1,2,3,4,5,6,7,8,9,10")
    parser.add_argument("--week_range_list", type=str, default="1,2,3,4,5,6,7,8,9,10")
    parser.add_argument("--year_range_list", type=str, default="1,2,3,4,5")
    parser.add_argument("--bsz", type=int, default=10)
    parser.add_argument("--verbose", type=bool, default=True)
    parser.add_argument("--save_path", type=str, default="output/result")
    return parser.parse_args()

if __name__ == '__main__':

    args = get_args()

    gen_model = args.gen_model
    eval_model = args.eval_model
    system_date = args.system_date

    # Parse string arguments to lists
    day_range_list = [int(x.strip()) for x in args.day_range_list.split(',')]
    week_range_list = [int(x.strip()) for x in args.week_range_list.split(',')]
    year_range_list = [int(x.strip()) for x in args.year_range_list.split(',')]
    bsz = args.bsz

    system_date = datetime.strptime(system_date, "%Y-%m-%d")

    # load span dataset dynamically
    span_dataset = load_span_benchmark(
        gregorian_system_date=system_date,
        day_range_list=day_range_list,
        week_range_list=week_range_list,
        year_range_list=year_range_list,
        save_path=f"./tmp.jsonl"
    )

    span_dataset = span_dataset[:10]

    # generate response
    responses = response_generation(span_dataset, gen_model, bsz=bsz)

    # evaluate response and calculate accuracy
    response_evaluation(responses, eval_model, bsz=bsz)
