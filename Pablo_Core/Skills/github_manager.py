import os
import subprocess
import thread_context

def push_to_github(commit_message: str) -> str:
    """
    Autonomously commits and pushes Pablo's current Sandbox code and updates back to his GitHub repository.
    Only use this when you have successfully built a new feature and want to back it up to the cloud.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))) # Go up to Pablo Gustav root
    
    try:
        # Check if it's a git repo
        if not os.path.exists(os.path.join(base_dir, ".git")):
            return "ERROR: This directory is not currently a Git repository."
            
        # Add all changes
        subprocess.run(["git", "add", "."], cwd=base_dir, check=True, capture_output=True)
        
        # Commit
        commit_res = subprocess.run(["git", "commit", "-m", commit_message], cwd=base_dir, capture_output=True, text=True)
        # If nothing to commit, that's fine
        if "nothing to commit" in commit_res.stdout:
            return "SUCCESS: Code is already fully up to date with the local git repository. Nothing to commit."
            
        # Push to remote
        push_res = subprocess.run(["git", "push", "origin", "main"], cwd=base_dir, capture_output=True, text=True)
        if push_res.returncode == 0:
            return f"SUCCESS: Code successfully pushed to GitHub! ({commit_message})"
        else:
            return f"ERROR pushing to GitHub: {push_res.stderr}"
            
    except subprocess.CalledProcessError as e:
        return f"CRITICAL ERROR executing Git: {e.stderr.decode('utf-8')}"
    except Exception as e:
        return f"CRITICAL ERROR: {str(e)}"
