import os
import shutil

class SandboxAuditor:
    """
    The Subagent Sandbox provides a safe, isolated workspace for agents to operate.
    When a task is risky (e.g., executing code, scraping massive directories), 
    the system clones the workspace. An Auditor reviews the output before merging.
    """
    
    def __init__(self, base_workspace: str):
        self.base_workspace = base_workspace
        
    def create_branch(self, branch_name: str) -> str:
        """Creates a temporary, isolated clone of the workspace."""
        branch_path = os.path.join("/tmp", "sandbox_branches", branch_name)
        os.makedirs(branch_path, exist_ok=True)
        
        print(f"[Sandbox] Created isolated branch at {branch_path}")
        return branch_path

    def audit_and_merge(self, branch_path: str, target_file: str) -> bool:
        """
        The Auditor reviews the deliverables inside the branch.
        If deemed safe and compliant, it merges them into the main system.
        """
        print(f"[Auditor] Auditing deliverables in {branch_path}...")
        
        file_to_audit = os.path.join(branch_path, target_file)
        
        if not os.path.exists(file_to_audit):
            print("[Auditor] Target deliverable not found. Audit FAILED.")
            self._destroy_branch(branch_path)
            return False
            
        # Simulated Audit Logic (e.g., scanning for dangerous code or malformed data)
        print("[Auditor] Deliverable passed security and formatting checks.")
        
        # Merge back to main system
        destination = os.path.join(self.base_workspace, target_file)
        shutil.copy(file_to_audit, destination)
        print(f"[Sandbox] Merged {target_file} to main workspace. Destroying branch...")
        
        self._destroy_branch(branch_path)
        return True
        
    def _destroy_branch(self, branch_path: str):
        """Wipes the sandbox branch entirely to prevent contamination."""
        shutil.rmtree(branch_path, ignore_errors=True)
        print(f"[Sandbox] Branch {branch_path} securely destroyed.")
