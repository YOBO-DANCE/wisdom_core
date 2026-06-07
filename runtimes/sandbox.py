import subprocess
import sys
from pathlib import Path

class CodeExecutor:
    def __init__(self, sandbox_dir="sandbox_env"):
        """
        Binds the executor to the sandbox directory we created in Step 1.1.
        """
        self.sandbox_dir = Path(sandbox_dir).resolve()
        self.scripts_dir = self.sandbox_dir / "scripts"

    def execute_script(self, script_name: str, timeout_seconds: int = 15) -> dict:
        """
        Executes a python script inside the sandbox.
        Captures standard output (prints) and standard error (tracebacks).
        Returns a dictionary that the LLM can easily parse.
        """
        script_path = self.scripts_dir / script_name

        # 1. Sanity check: Does the script actually exist?
        if not script_path.exists():
            return {
                "success": False, 
                "output": "", 
                "error": f"File not found: {script_path.name}"
            }

        # 2. Build the execution command
        # sys.executable ensures we use the exact same Python environment running this script
        command = [sys.executable, str(script_path)]

        try:
            print(f"\n⚙️  Executing '{script_name}' in sandbox...")
            
            # 3. Run the isolated process
            # cwd=self.sandbox_dir ensures relative paths in the script resolve inside the sandbox
            result = subprocess.run(
                command,
                cwd=self.sandbox_dir, 
                capture_output=True,
                text=True,
                timeout=timeout_seconds
            )

            # 4. Evaluate the outcome
            if result.returncode == 0:
                print("✅ Execution Successful.")
                return {
                    "success": True,
                    "output": result.stdout.strip(),
                    "error": ""
                }
            else:
                print("❌ Execution Failed (Caught Traceback).")
                return {
                    "success": False,
                    "output": result.stdout.strip(),
                    "error": result.stderr.strip() # This error string is what we feed back to the AI
                }

        # 5. Trap Infinite Loops
        except subprocess.TimeoutExpired:
            print(f"⚠️ Execution timed out after {timeout_seconds} seconds.")
            return {
                "success": False,
                "output": "",
                "error": f"TimeoutExpired: Script took longer than {timeout_seconds} seconds. Check for infinite loops or massive datasets."
            }
            
        # 6. Trap System-level execution faults
        except Exception as e:
            print(f"🛑 Critical System Error.")
            return {
                "success": False,
                "output": "",
                "error": f"System Error during execution: {str(e)}"
            }