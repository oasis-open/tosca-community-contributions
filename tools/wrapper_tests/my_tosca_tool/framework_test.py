import subprocess
import os
from pathlib import Path
import pytest
import json

# Set the path to the tosca file
here = os.path.dirname(os.path.abspath(__file__))
# To save re-typing the tosca file name into every test file,
# guess that the tosca file has the same root as the name of this test file
# and that the extension is .yaml
tosca_file_path = here + '/' + Path(__file__).stem.split("_test")[0] + ".yaml"
# If not the case, then uncomment the following line
# and give the correct name of the tosca file
# tosca_file_path = here + '/version.yaml'




def test_valid_tosca(find_wrapper):
    test_tosca_file_path = here + '/valid.yaml'
    command = (f'python3 {find_wrapper} {test_tosca_file_path}')
    result = subprocess.run(command, capture_output=True, text=True, shell=True)
    response = json.loads(result.stdout)
    # extract from the json response the success value and assert that it is True
    assert response["wrapper"]["success"] is True, (
                        f"Expected success True, but response was: {result.stdout} {result.stderr}"
    )

def test_invalid_tosca(find_wrapper):
    tosca_file_path = here + '/not_valid.yaml'
    command = (f'python3 {find_wrapper} {tosca_file_path}')
    result = subprocess.run(command, capture_output=True, text=True, shell=True)
    assert result.returncode == 3, (
                        f"Expected return code 3, but got {result.returncode} with message\n {result.stdout} {result.stderr}"
    )

def test_unreadable_file(find_wrapper):
    tosca_file_path = here + '/unreadable.yaml'  # This file does not exist
    command = (f'python3 {find_wrapper} {tosca_file_path}')
    result = subprocess.run(command, capture_output=True, text=True, shell=True)
    assert result.returncode == 102, (
        f"Expected return code 102, but got {result.returncode} with message\n {result.stdout} {result.stderr}"
    )

def test_cant_action_tosca(find_wrapper):
    tosca_file_path = here + '/cant_action.yaml'
    command = (f'python3 {find_wrapper} {tosca_file_path}')
    result = subprocess.run(command, capture_output=True, text=True, shell=True)
    assert result.returncode == 2, (
        f"Expected return code 2, but got {result.returncode} "
        f"with message\n {result.stdout} {result.stderr}"
    )

def test_get_tool_version(find_wrapper):
    command = (f'python3 {find_wrapper} --version')
    result = subprocess.run(command, capture_output=True, text=True, shell=True)
    assert result.stdout.find("my_tosca_tool") == 0, (
        f"Expected return tool name my_tosca_tool, but got "
        f"message\n {result.stdout} {result.stderr}"
    )
