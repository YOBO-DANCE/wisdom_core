# wisdom_core/core/orchestrator.py
import json
import urllib.request
import re
from pathlib import Path

class IntentOrchestrator:
    def __init__(self, ollama_host="http://localhost:11434/api/generate", model="qwen2.5-coder:7b"):
        """
        The Central Nervous System. Parses human input, determines execution paths,
        and dynamically assigns the situational persona.
        """
        self.ollama_host = ollama_host
        self.model = model
        
        # System directives to force the local LLM to behave like a pure deterministic routing machine
        self.routing_directive = (
            "You are the structural router for WISDOM, an advanced AI personal assistant.\n"
            "Analyze the user's input and categorize their intent into a strict JSON scheme.\n"
            "CRITICAL: Output ONLY a valid JSON object. No explanation, no markdown text blocks, no fluff.\n\n"
            "Categories for 'primary_intent':\n"
            "- 'CASUAL_CHITCHAT': Greetings, life questions, philosophy, status checks, witty banter.\n"
            "- 'DATA_PIPELINE': Reading files, cleaning data, managing CSVs, calculating data stats.\n"
            "- 'SYSTEM_COMMAND': Running shell tasks, creating scripts, general automation.\n\n"
            "Categories for 'persona_mode':\n"
            "- 'CASUAL_WITTY': Default conversational state. Sarcastic, Stark-esque, friendly but confident.\n"
            "- 'CRISIS_PROFESSIONAL': High-stakes processing. Technical, sharp, direct, zero fluff.\n\n"
            "JSON Format Required:\n"
            "{\n"
            "  \"primary_intent\": \"string\",\n"
            "  \"persona_mode\": \"string\",\n"
            "  \"contains_compound_tasks\": true/false,\n"
            "  \"extracted_entities\": {\"target_files\": [], \"keywords\": []}\n"
            "}"
        )

    def _query_local_llm(self, prompt: str, system_prompt: str) -> str:
        """Native network pipe to speak to our local Ollama core without external libraries."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "options": {"temperature": 0.0} # Absolute determinism for classification
        }
        try:
            data = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(
                self.ollama_host, 
                data=data, 
                headers={'Content-Type': 'application/json'}
            )
            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result.get("response", "").strip()
        except Exception as e:
            return f"ROUTING_ERROR: Connection failed to Ollama matrix. Details: {str(e)}"

    def parse_intent(self, user_input: str) -> dict:
        """
        Takes raw human language and classifies it into an engine-readable execution structure.
        Uses fallback mechanisms if the local model fails JSON formatting rules.
        """
        raw_response = self._query_local_llm(prompt=user_input, system_prompt=self.routing_directive)
        
        # Defensive cleanup: Strip backticks if the LLM broke rules and added markdown wrapping
        clean_json_str = re.sub(r"```[a-zA-Z]*\n|```", "", raw_response).strip()
        
        try:
            intent_profile = json.loads(clean_json_str)
            return intent_profile
        except json.JSONDecodeError:
            # Fallback deterministic parser if JSON decoding encounters a hiccup
            print("⚠️ [ORCHESTRATOR LOG] LLM JSON parsing hiccup. Deploying string matching fallback.")
            input_lower = user_input.lower()
            data_triggers = ["csv", "dataset", "clean", "dataframe", "file", "math_score"]
            
            is_data = any(t in input_lower for t in data_triggers)
            return {
                "primary_intent": "DATA_PIPELINE" if is_data else "CASUAL_CHITCHAT",
                "persona_mode": "CRISIS_PROFESSIONAL" if is_data else "CASUAL_WITTY",
                "contains_compound_tasks": False,
                "extracted_entities": {"target_files": [], "keywords": []}
            }

    def dispatch_route(self, user_input: str, memory_manager, agent_core) -> str:
        """
        The ultimate decision maker. Evaluates the intent profile, routes tasks to the 
        correct engineering tools, updates conversational history, and standardizes output.
        """
        # 1. Parse what the user actually means
        profile = self.parse_intent(user_input)
        intent = profile.get("primary_intent", "CASUAL_CHITCHAT")
        mode = profile.get("persona_mode", "CASUAL_WITTY")
        
        print(f"🧠 [DECISION CORE] Target Intent: {intent} | Mode: {mode}")

        # 2. Execute Routing Decisions
        if intent == "DATA_PIPELINE":
            # Instantly switch Wisdom to hyper-focused execution mode
            print("🤖 WISDOM: Processing structural parameters. Accessing secure runtime layer...")
            
            # Extract target file or fall back to our baseline dataset
            files = profile.get("extracted_entities", {}).get("target_files", [])
            target_file = files[0] if files else "student_scores.csv"
            
            # Delegate tracking over to the code generation module (agent_core)
            # This triggers our clean, self-correcting ReAct loop
            execution_result = agent_core.run_autonomous_task(
                dataset_name=target_file,
                task_request=user_input
            )
            return execution_result
            
        else:
            # Casual Chitchat or General Strategy Mode
            # Pull conversational context using the memory manager module
            rolling_context = memory_manager.build_history_string(user_input)
            
            # Load the classic Stark-esque personality directive
            persona_directive = (
                "You are WISDOM, an advanced, highly articulate personal assistant based on the Marvel persona. "
                f"Respond using a {mode} persona profile. Maintain a brilliant, slightly sarcastic, "
                "yet fiercely loyal tone. Always address the user as 'Sir'."
            )
            
            response = self._query_local_llm(prompt=rolling_context, system_prompt=persona_directive)
            return response