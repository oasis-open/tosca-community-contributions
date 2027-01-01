# A Wrapper for tosca-core https://github.com/ubicity-corp/tosca-core

import shutil
import subprocess
import sys
import os

import json

def printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result):
    response = {
        "wrapper": {
            "executedCommand": processor_command,
            "success": pSuccess,
            "error": pError,
            "errorReason": pErrorReason
            #"outputs": "not yet implemented"
        },
        "processorResult": {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "return_code": result.returncode
        }
    }
    print(json.dumps(response, indent=2))

def find_tosca_validate():
    # The tests run this wrapper with the system python3, whose PATH need not
    # include the virtual environment tosca-core is installed in. Look on PATH
    # first, then beside the repository's .venv.
    found = shutil.which("tosca-validate")
    if found:
        return found
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    candidate = os.path.join(repo, ".venv", "bin", "tosca-validate")
    return candidate if os.access(candidate, os.X_OK) else None

def main():
    # Confirm that the correct number of arguments were passed
    if len(sys.argv) != 2:
        print("Wrapper Usage: python wrapper.py <path_to_file>")
        sys.exit(101)

    file_path = sys.argv[1]

    # A missing validator must not read as a verdict: an exception here would
    # exit 1, which every test expecting rejection counts as a pass.
    tosca_validate = find_tosca_validate()
    if tosca_validate is None:
        print("Wrapper Error: tosca-validate not found; install tosca-core.")
        sys.exit(99)

    ################################################
    # Modify the command below to run the TOSCA processor to be tested
    processor_command = [tosca_validate, "-f", "json", file_path]
    # Modify the command below to show the version sttring of the tool
    processor_version_command = ["tosca_validate", "--version"]
    ################################################

    #Initialize variables
    pSuccess = False
    pError = False
    pErrorReason = ""

    # is this a version request or a file processing request?
    if sys.argv[1] == "--version":
        # Run the processor with the version command
        result = subprocess.run(processor_version_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode == 0:
            print(result.stdout)
            sys.exit(0)
        else:
            print(f"Wrapper Error: Failed to get version from processor. Exit code {result.returncode}, error {result.stderr}")
            sys.exit(103)
    else:
        # Confirm that the file exists
        if not os.path.isfile(file_path):
            print(f"Wrapper Error: {file_path} is not a valid file.")
            sys.exit(102)

    #Run the processor
    result = subprocess.run(  
    processor_command,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
    )

    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        report = None

    results = report.get("results") if isinstance(report, dict) else None
    valid_report = (
        isinstance(report, dict)
        and report.get("format") == 1
        and isinstance(results, list)
        and bool(results)
        and all(isinstance(item, dict) for item in results)
    )

    # A fatal reason means the target could not be read.
    if (
        result.returncode == 1
        and valid_report
        and any(item.get("fatal") is not None for item in results)
    ):
        pError = True
        pErrorReason = "CannotReadFile"
        printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
        sys.exit(3)
    # Findings indicate that the target failed validation.
    elif (
        result.returncode == 1
        and valid_report
        and any(item.get("findings") for item in results)
    ):
        pError = True
        pErrorReason = "InvalidTOSCA"
        printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
        sys.exit(10)
    # Exit status 0 means every target was valid; not_checked does not affect ok.
    elif (
        result.returncode == 0
        and valid_report
        and all(item.get("ok") is True for item in results)
    ):
        pSuccess = True
        printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
        sys.exit(0)
    # Anything else, including exit status 2 (a usage error, a catalog that
    # cannot be built, or a target a restricted catalog refuses), is the
    # harness's failure rather than a verdict on the file.
    else:
        pError = True
        pErrorReason = "Unknown"
        printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
        sys.exit(99)
    ################################################
    
if __name__ == "__main__":
    main()