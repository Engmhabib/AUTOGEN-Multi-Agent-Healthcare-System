from locust import HttpUser, task, between
import json
import random


class AutoGenAPIUser(HttpUser):
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests

    def on_start(self):
        """Called when a simulated user starts running"""
        # Test health check on start
        response = self.client.get("/")
        if response.status_code == 200:
            print("✅ API is healthy")
        else:
            print(f"❌ API health check failed: {response.status_code}")

    @task(3)
    def health_check(self):
        """Test the health endpoint - most frequent task"""
        with self.client.get("/", catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Health check failed: {response.status_code}")

    @task(2)
    def execute_workflow_patient_123(self):
        """Test workflow execution for patient_123"""
        payload = {
            "patient_id": "patient_123",
            "workflow_id": "healthcare_discharge_summary",
        }

        with self.client.post(
            "/workflow/execute", json=payload, catch_response=True
        ) as response:
            if response.status_code == 200:
                try:
                    json_response = response.json()
                    session_id = json_response.get("session_id")
                    if session_id:
                        # Store session_id for status checks
                        self.session_id = session_id
                        response.success()
                    else:
                        response.failure("No session_id in response")
                except json.JSONDecodeError:
                    response.failure("Invalid JSON response")
            else:
                response.failure(f"Workflow execution failed: {response.status_code}")

    @task(2)
    def execute_workflow_patient_456(self):
        """Test workflow execution for patient_456"""
        payload = {
            "patient_id": "patient_456",
            "workflow_id": "healthcare_discharge_summary",
        }

        with self.client.post(
            "/workflow/execute", json=payload, catch_response=True
        ) as response:
            if response.status_code == 200:
                try:
                    json_response = response.json()
                    session_id = json_response.get("session_id")
                    if session_id:
                        self.session_id = session_id
                        response.success()
                    else:
                        response.failure("No session_id in response")
                except json.JSONDecodeError:
                    response.failure("Invalid JSON response")
            else:
                response.failure(f"Workflow execution failed: {response.status_code}")

    @task(1)
    def check_workflow_status(self):
        """Test workflow status check"""
        if hasattr(self, "session_id"):
            with self.client.get(
                f"/workflow/status/{self.session_id}", catch_response=True
            ) as response:
                if response.status_code == 200:
                    try:
                        json_response = response.json()
                        if "status" in json_response:
                            response.success()
                        else:
                            response.failure("No status in response")
                    except json.JSONDecodeError:
                        response.failure("Invalid JSON response")
                else:
                    response.failure(f"Status check failed: {response.status_code}")

    @task(1)
    def list_sessions(self):
        """Test session listing"""
        with self.client.get("/workflow/sessions", catch_response=True) as response:
            if response.status_code == 200:
                try:
                    json_response = response.json()
                    if isinstance(json_response, list):
                        response.success()
                    else:
                        response.failure("Response is not a list")
                except json.JSONDecodeError:
                    response.failure("Invalid JSON response")
            else:
                response.failure(f"Session listing failed: {response.status_code}")

    @task(1)
    def test_docs_endpoint(self):
        """Test the API documentation endpoint"""
        with self.client.get("/docs", catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Docs endpoint failed: {response.status_code}")


class StressTestUser(HttpUser):
    """More aggressive user for stress testing"""

    wait_time = between(0.1, 0.5)  # Faster requests

    @task
    def rapid_health_checks(self):
        """Rapid fire health checks for stress testing"""
        self.client.get("/")

    @task
    def rapid_workflow_execution(self):
        """Rapid workflow execution"""
        patient_id = random.choice(["patient_123", "patient_456"])
        payload = {"patient_id": patient_id}
        self.client.post("/workflow/execute", json=payload)
