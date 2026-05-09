"""Configuration for pytest."""
import sys
from pathlib import Path
import os
from dotenv import load_dotenv

# Load test environment variables
env_file = Path(__file__).parent.parent / ".env.test"
load_dotenv(env_file)

# Add the backend directory to the path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))
