import subprocess
import os
import pytest


def print_tool_version(wrapper_path):
    """
    Prints the version of the tool being tested. 
    """
    command = (f'python3 {wrapper_path} --version')
    result = subprocess.run(command, capture_output=True, text=True, shell=True, check=True)
    response = result.stdout.strip()
    print(f"\nTesting this tool: {response}")
    return response

@pytest.fixture(autouse=True, scope="session")
def find_wrapper():
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        candidate = os.path.join(d, 'tools/wrappers/wrapper.py')
        if os.path.isfile(candidate):
            print_tool_version(candidate) 
            return candidate
        d = os.path.dirname(d)
    raise FileNotFoundError('wrapper.py not found')




