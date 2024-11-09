import os
from pathlib import Path
import requests
import json
import subprocess
import argparse


#AIGATEWAY_URL=  'https://bauvvkehwe.us-west-2.awsapprunner.com/aigateway'

def checkout_github_repo(github_repo_url, access_token):
    clone_url = github_repo_url.replace("https://", f"https://{access_token}@")
    subprocess.run(["git", "clone", clone_url], check=True)
    repo_name = github_repo_url.split('/')[-1].replace('.git', '')
    return repo_name

    
def push_to_github(repo_name):
    os.chdir(f'./{repo_name}')
    subprocess.run(["touch", "test.txt"], check=True)
    # Add changes
    subprocess.run(["git", "add", "."], check=True)
    # Commit changes
    commit_message = "Your commit message here"  # Replace with your commit message
    subprocess.run(["git", "commit", "-m", commit_message], check=True)
    # Push changes
    subprocess.run(["git", "push"], check=True)

def process_file(ai_gateway_url, file_path, type, model_id, source, max_tokens=4096):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

        content=content.replace('\n', '')
        if type == 'DIAGRAM':
            content=content.replace('[', ' ').replace(']',' ').replace('|',' ')
        
        request_data = {
                "modelId" : model_id,
                "max_tokens": max_tokens,
                "source": source,
                "target": type,
                "chat_message": content,
                "prior_messages": []
        }
        #print(request_data)
        full_response =  requests.post(ai_gateway_url, json=request_data) 
        response_text = json.loads(full_response.text)
        return response_text['response']
    
    except Exception as e:
        return f"Error processing {file_path}: {e}\n"

def process_files_in_batches(batch_params):
    # Create an output folder if it doesn't exist
    print(f'output folder = {batch_params["output_path"]}')
    os.makedirs(batch_params["output_path"], exist_ok=True)
    print(f'source path = {batch_params["input_path"]}')
    # Get all text files in the folder
    text_files = [f for f in os.listdir(batch_params["input_path"]) if any(f.endswith(ext) for ext in batch_params["file_extensions"])] 
    print(f'Total files to process = {len(text_files)} ')
    # Process files in batches
    count = 0
    for i in range(0, len(text_files), batch_params["batch_size"]):
        batch_files = text_files[i:i + batch_params["batch_size"]]
        batch_results = []
        # If the file is already processed, skip
        
        for filename in batch_files:
            file_path = os.path.join(batch_params["input_path"], filename)
            output_path = os.path.join(batch_params["output_path"], f'{filename}{batch_params["output_filename_ext"]}')
            if Path(output_path).is_file():
                continue
            results = process_file(file_path, batch_params["type"], batch_params['model_id'], batch_params['source'], batch_params['max_tokens'])
            batch_results.append(results)
            # Optionally, print progress
            print(f"Processed: {filename}")
            count += 1
            if count >= 3:
                    break
        # Write batch results to separate output files
        for j, results in enumerate(batch_results):
            output_file_path = os.path.join(batch_params['output_path'], f"{batch_files[j]}")
            # replace file_extension in output_file_path with output_filename_ext
            for file_ext in batch_params['file_extensions']:
                output_file_path = output_file_path.replace(file_ext, batch_params['output_filename_ext'])
            
            with open(output_file_path, 'w', encoding='utf-8') as output_file:
                if batch_params['type'] == 'DIAGRAM':
                    results=results.replace('```mermaid','').replace('```','')
                output_file.write(results)
                output_file.close()

            # if the type is diagram, generate the diagram in svg format
            if batch_params['type'] == 'DIAGRAM':
                try:
                    #replace the file extension in the output file path with .svg
                    subprocess.run(["mmdc", "-i", output_file_path, "-o", output_file_path.replace('.mmd', '.svg')])
                    # delete the mmd file
                    os.remove(output_file_path)
                except Exception as e:
                    print(f"Error generating diagram for {output_file_path}: {e}\n")
    print(f'Batch processing complete. Process {count} files successfully. Results saved in the output_summary folder.')

def parse_args():
    parser = argparse.ArgumentParser(description="Process batch summary")
    parser.add_argument('--model_id', type=str, required=True, help='Model ID')
    parser.add_argument('--source', type=str, required=True, help='Source language')
    parser.add_argument('--max_tokens', type=int, required=True, help='Maximum tokens')
    parser.add_argument('--input_path', type=str, required=True, help='Input path')
    parser.add_argument('--output_path', type=str, required=True, help='Output path')
    parser.add_argument('--output_filename_ext', type=str, required=True, help='Output filename extension')
    parser.add_argument('--type', type=str, required=True, help='Type of processing')
    parser.add_argument('--batch_size', type=int, required=True, help='Batch size')
    parser.add_argument('--githuburl', type=str, required=True, help='Github URL')
    parser.add_argument('--githubtoken', type=str, required=True, help='Github access token')   
    parser.add_argument('--ai_gateway_url', type=str, help='AI Gateway URL')
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()
    batch_params = {
        'ai_gateway_url': args.ai_gateway_url,
        'model_id': args.model_id,
        'source': args.source,
        'max_tokens': args.max_tokens,
        'file_extensions': ['.cbl', '.cob'],
        'input_path': args.input_path,
        'output_path': args.output_path,
        'output_filename_ext': args.output_filename_ext,
        'type': args.type,
        'batch_size': args.batch_size
    }
    repo_name=checkout_github_repo(args.githuburl, args.githubtoken)    
    process_files_in_batches(batch_params)
    push_to_github(repo_name)  # Assuming repo_name is the second part of the input_path

# Example usage

""" batch_params = {
    'model_id': "gpt-4o",
    'source': "COBOL",
    'max_tokens': 4096,
    'file_extensions': ['.cbl', '.cob'],
    'input_path': f'./{repo_name}/cobol_input',
    'output_path': f'./{repo_name}/cobol_output_diagram',
    'output_filename_ext': '.mmd',
    'type': 'DIAGRAM',
    'batch_size': 1  
}
process_files_in_batches(batch_params)
push_to_github(repo_name) """
