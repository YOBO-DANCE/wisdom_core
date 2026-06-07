# wisdom_core/core/security.py
import re
import json
from pathlib import Path

class SecurityGatekeeper:
    def __init__(self, policy_path: str = "config/security_policy.json"):
        self.policy_path = Path(policy_path)
        self.load_policy()

    def load_policy(self):
        """Loads allowed directories and banned expressions from config."""
        if self.policy_path.exists():
            with open(self.policy_path, "r") as f:
                policy = json.load(f)
        else:
            # Fallback default hardcoded guardrails
            policy = {
                "sandbox_root": "sandbox_env",
                "banned_modules": ["ctypes", "pynput"],
                "banned_substrings": ["rmdir /s", "rm -rf", "format C:", "os.system"]
            }
        
        self.sandbox_root = Path(policy.get("sandbox_root", "sandbox_env")).resolve()
        self.banned_modules = policy.get("banned_modules", [])
        self.banned_substrings = policy.get("banned_substrings", [])

    def validate_path(self, target_path: str) -> bool:
        """
        Ensures the AI never reaches outside the designated lab directory.
        Prevents directory traversal attacks (e.g., '../../Windows/System32').
        """
        try:
            target = Path(target_path).resolve()
            # The sandbox root must be an ancestor of the target path, or equal to it
            is_safe = self.sandbox_root in target.parents or target == self.sandbox_root
            
            if not is_safe:
                print(f"🚨 SECURITY BLOCKED: Agent attempted out-of-bounds path access: {target}")
            return is_safe
        except Exception:
            return False

    def validate_code_safety(self, script_contents: str) -> tuple[bool, str]:
        """
        Statically scans the generated code for dangerous system functions
        before passing it to the runtime executor.
        """
        # Check against dangerous string literals / shell commands
        for forbidden in self.banned_substrings:
            if forbidden in script_contents:
                return False, f"Banned expression detected: '{forbidden}'"

        # Check for dangerous library imports using regex
        for module in self.banned_modules:
            pattern = rf"\b(import\s+{module}|from\s+{module}\s+import)\b"
            if re.search(pattern, script_contents):
                return False, f"Unauthorized module import attempt: '{module}'"

        return True, "Code cleared for sandbox execution."