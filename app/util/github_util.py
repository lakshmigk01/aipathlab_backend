import subprocess
import os

def checkout_github_repo(github_repo_url, access_token):
    clone_url = github_repo_url.replace("https://", f"https://{access_token}@")
    subprocess.run(["git", "clone", clone_url], check=True)
    repo_name = github_repo_url.split('/')[-1].replace('.git', '')

    
def push_to_github(repo_name):
    os.chdir(repo_name)
    subprocess.run(["touch", "test.txt"], check=True)
    # Add changes
    subprocess.run(["git", "add", "."], check=True)
    # Commit changes
    commit_message = "Your commit message here"  # Replace with your commit message
    subprocess.run(["git", "commit", "-m", commit_message], check=True)
    # Push changes
    subprocess.run(["git", "push"], check=True)


checkout_github_repo('https://github.com/aipathflow/cobol_demo.git','REDACTED_GITHUB_TOKEN')
push_to_github('cobol_demo')