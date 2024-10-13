import os
from pathlib import Path
import requests
import json

def process_file(file_path, type):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

        content=content.replace('\n', '')
        if type == 'DIAGRAM':
            content=content.replace('[', ' ').replace(']',' ').replace('|',' ')
        request_data = {
                "modelId" : "gpt-4o",
                "max_tokens": 4096,
                "source": "COBOL",
                "target": type,
                "chat_message": content,
                "prior_messages": []
        }
        full_response =  requests.post('https://bauvvkehwe.us-west-2.awsapprunner.com/aigateway', json=request_data)  
        response_text = json.loads(full_response.text)
        return response_text['response']
    except Exception as e:
        return f"Error processing {file_path}: {e}\n"

def process_files_in_batches(input_path, output_folder, batch_size,output_filename_ext,type):
    # Create an output folder if it doesn't exist
    print(f'output folder = {output_folder}')
    os.makedirs(output_folder, exist_ok=True)
    print(f'source path = {input_path}')
    # Get all text files in the folder
    text_files = [f for f in os.listdir(input_path) if f.endswith('.cbl') or f.endswith('.cob') ]
    print(f'Total files to process = {len(text_files)} ')
    
    # Process files in batches
    count = 0
    for i in range(0, len(text_files), batch_size):
        batch_files = text_files[i:i + batch_size]
        batch_results = []
        # If the file is already processed, skip


        for filename in batch_files:
            file_path = os.path.join(input_path, filename)
            output_path = os.path.join(output_folder, f'{filename}{output_filename_ext}')
            if Path(output_path).is_file():
                continue

            results = process_file(file_path, type)
            batch_results.append(results)
            # Optionally, print progress
            print(f"Processed: {filename}")
            count += 1
            if count >= 3:
                    break

        # Write batch results to separate output files
        for j, results in enumerate(batch_results):
            output_file_path = os.path.join(output_folder, f"{batch_files[j]}{output_filename_ext}")
            with open(output_file_path, 'w', encoding='utf-8') as output_file:
                if type == 'DIAGRAM':
                    results=results.replace('```mermaid','').replace('```','')
                output_file.write(results)
    print(f'Batch processing complete. Process {count} files successfully. Results saved in the output_summary folder.')

# Example usage
input_path = '../cobol_input'  # Replace with your folder path
output_path = '../cobol_output_diagram'
output_filename_ext = '_results.mmd'
type='DIAGRAM'
batch_size = 1  # Set the number of files to process at a time
process_files_in_batches(input_path, output_path, batch_size,output_filename_ext,type)