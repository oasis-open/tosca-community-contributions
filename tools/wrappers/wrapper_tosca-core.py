# A Wrapper for tosca-core https://github.com/ubicity-corp/tosca-core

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

def main():
    file_path = sys.argv[1]

    ################################################
    # Modify the command below to run the TOSCA processor to be tested
    processor_command = ["tosca-validate", "-f", "json", file_path]
    ################################################

    #Initialize variables
    pSuccess = False
    pError = False
    pErrorReason = ""
    
    # Confirm that the correct number of arguments were passed
    if len(sys.argv) != 2:
        print("Wrapper Usage: python wrapper.py <path_to_file>")
        sys.exit(101)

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

    # Exit status 2 takes precedence when a restricted catalog refuses a target.
    if (
        result.returncode == 2
        and valid_report
        and any(item.get("refused") is not None for item in results)
    ):
        pError = True
        pErrorReason = "CannotActionFile"
        printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
        sys.exit(2)
    # A fatal reason means the target could not be read.
    elif (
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
        sys.exit(1)
    # Exit status 0 means every target was valid; not_checked does not affect ok.
    elif (
        result.returncode == 0
        and valid_report
        and all(item.get("ok") is True for item in results)
    ):
        pSuccess = True
        printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
        sys.exit(0)
    else:
        pError = True
        pErrorReason = "Unknown"
        printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
        sys.exit(99)
    ################################################
    
if __name__ == "__main__":
    main()