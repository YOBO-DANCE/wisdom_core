import os
import shutil
from pathlib import Path

class SandboxEnvironment:
    def __init__(self, base_dir="sandbox_env"):
        """
        Initializes the paths for the agent's isolated environment.
        Uses absolute paths to ensure the agent doesn't wander.
        """
        self.base_dir = Path(base_dir).resolve()
        
        # Sub-directories for organized agent operations
        self.data_dir = self.base_dir / "data"         # Phase 2 Analyzer reads from here
        self.scripts_dir = self.base_dir / "scripts"   # Phase 3 Coder writes python files here
        self.assets_dir = self.base_dir / "assets"     # Phase 5 Reporter saves plots here
        self.models_dir = self.base_dir / "models"     # Phase 4 ML models (.pkl) go here

    def setup_workspace(self, wipe_existing=False):
        """
        Creates the sandbox directories. 
        If wipe_existing is True, it gives the agent a completely fresh start.
        """
        if wipe_existing and self.base_dir.exists():
            print(f"Cleaning existing sandbox at: {self.base_dir}")
            shutil.rmtree(self.base_dir)
            
        # Generate the folder structure
        for directory in [self.data_dir, self.scripts_dir, self.assets_dir, self.models_dir]:
            directory.mkdir(parents=True, exist_ok=True)
            
        print(f"✅ Secure Sandbox Initialized securely at: {self.base_dir}")

    def validate_path(self, target_path) -> bool:
        """
        CRITICAL SECURITY CHECK:
        Ensures any file the agent tries to touch is actually inside the sandbox.
        Prevents directory traversal (e.g., trying to read '../../System32' or root)
        """
        target = Path(target_path).resolve()
        
        # Check if the base_dir is a parent of the target path
        is_safe = self.base_dir in target.parents or target == self.base_dir
        if not is_safe:
            print(f"⚠️ SECURITY ALERT: Agent attempted to access out-of-bounds path: {target}")
        return is_safe