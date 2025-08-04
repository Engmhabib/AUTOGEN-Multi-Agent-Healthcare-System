import autogen
from typing import Dict, List, Optional
import json
from ehr_tool import get_patient_data
import os


class HealthcareWorkflow:
    def __init__(self, config_path: str = "autogen_workflow_config.json"):
        self.config = self._load_config(config_path)
        self.setup_agents()

    def _load_config(self, config_path: str) -> Dict:
        with open(config_path, "r") as f:
            return json.load(f)

    def setup_agents(self):
        # Configure agents with simplified configuration
        config_list = [
            {
                "model": "gpt-4",
                "api_key": os.getenv("OPENAI_API_KEY", "dummy-key-for-testing"),
            }
        ]

        llm_config = {
            "config_list": config_list,
            "temperature": 0,
            "request_timeout": 120,
        }

        # Create the clinical data extractor agent
        self.data_extractor = autogen.AssistantAgent(
            name="clinical_data_extractor",
            system_message="You are a clinical data extraction specialist. Your role is to analyze patient records and extract relevant clinical information.",
            llm_config=llm_config,
        )

        # Create the discharge summary generator agent
        self.summary_generator = autogen.AssistantAgent(
            name="discharge_summary_generator",
            system_message="You are a medical professional specialized in creating comprehensive discharge summaries. Use the extracted clinical data to generate clear and accurate summaries.",
            llm_config=llm_config,
        )

        # Create the user proxy agent
        self.user_proxy = autogen.UserProxyAgent(
            name="user_proxy",
            human_input_mode="NEVER",
            max_consecutive_auto_reply=10,
            code_execution_config=False,
        )

    def process_patient_data(self, patient_id: str) -> Dict:
        """
        Process patient data through the multi-agent workflow
        """
        try:
            # Get patient data
            patient_data = get_patient_data(patient_id)

            # For now, return a mock response until OpenAI API key is configured
            if (
                not os.getenv("OPENAI_API_KEY")
                or os.getenv("OPENAI_API_KEY") == "dummy-key-for-testing"
            ):
                return {
                    "patient_id": patient_id,
                    "status": "mock_processing",
                    "message": "Mock workflow processing - OpenAI API key required for actual agent interaction",
                    "patient_data": patient_data,
                    "discharge_summary": f"Mock discharge summary for patient {patient_id} - {patient_data.get('name', 'Unknown')} with {patient_data.get('diagnosis', 'Unknown diagnosis')}",
                }

            # Initialize the chat with data extractor
            self.user_proxy.initiate_chat(
                self.data_extractor,
                message=f"Please analyze this patient data and extract key clinical information: {json.dumps(patient_data)}",
            )

            # Get the extracted data from the last message
            extracted_data = self.user_proxy.last_message()

            # Generate discharge summary
            self.user_proxy.initiate_chat(
                self.summary_generator,
                message=f"Please generate a discharge summary based on this clinical data: {extracted_data}",
            )

            # Get the generated summary
            summary = self.user_proxy.last_message()

            return {
                "patient_id": patient_id,
                "status": "completed",
                "extracted_data": extracted_data,
                "discharge_summary": summary,
            }

        except Exception as e:
            return {
                "patient_id": patient_id,
                "status": "error",
                "error": str(e),
                "message": "Error occurred during workflow processing",
            }
