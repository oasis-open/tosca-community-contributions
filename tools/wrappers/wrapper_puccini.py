# A wrapper which uses the puccini installed in a docker container as per https://puccini.cloud/install/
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
            # replace \n within the output to make it easier to read in the json 
            "stdout": result.stdout.replace("\n", " "),
            "stderr": result.stderr.replace("\n", " "),
            "return_code": result.returncode
        }
    }
    print(json.dumps(response, indent=2))

def main():
    file_path = sys.argv[1]
    
    ################################################
    # Modify the command below to run the TOSCA processor to be tested
    relative_path = os.path.relpath(file_path, os.getcwd())
    processor_command = ["docker", "run", "--network=host", "--volume=puccini:/tmp/floria", f"--volume={os.getcwd()}:/work:Z", "codeberg.org/tliron/puccini", "puccini-tosca", "compile", f"{relative_path}"]  
    # Modify the command below to show the version sttring of the tool
    processor_version_command = ["docker", "run", "--network=host", "--volume=puccini:/tmp/floria", f"--volume={os.getcwd()}:/work:Z", "codeberg.org/tliron/puccini", "puccini-tosca", "version"]  
    ################################################

    #Initialize variables
    pSuccess = False
    pError = False
    pErrorReason = ""
    
    # Confirm that the correct number of arguments were passed
    if len(sys.argv) != 2:
        print("Wrapper Usage: python wrapper.py <path_to_file>")
        sys.exit(101)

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

    ################################################
    # Modify the the conditions in the clauses below to match the behavior of the TOSCA processor output
    # Ensure that each case has a unique matching condition

    # Condition if the TOSCA file was processed successfully
    # the return code is 0 and stderr is empty
    if (result.returncode == 0) and (result.stderr == ""):
        pSuccess = True
        printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
        sys.exit(0)
    # Condition if the file was not valid TOSCA
    # first line of stderr is 'TOSCA Errors' and the return code is 1
    elif (result.stderr.startswith('TOSCA Errors\n')) and (result.returncode == 1):
        pError = True
        pErrorReason = "InvalidTOSCA"
        printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)

        sys.exit(10)
    # Condition if the file was valid TOSCA but the content could not be processed
    # puccini ouput does not distingish this condition.
    # elif ((result.returncode == 1) and (result.stdout == "TOSCA file is valid but not deployable\n")):
    #     pError = True
    #     pErrorReason = "CannotActionFile"
    #     printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
    #     sys.exit(2)
    # Condition if the TOSCA file could not be found or read
    # Stderr contains 'CSAR Errors' and 'URL: unreachable:'
    elif (result.stderr.startswith('CSAR Errors\n')):
        if 'URL: unreachable' in result.stderr:
            pError = True
            pErrorReason = "CannotReadFile"
            printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
            sys.exit(3)
    else:
        print(f"Wrapper got error from processor: An unknown error occurred with exit code {result.returncode}, error {result.stderr}, and stdout {result.stdout}")
        pError = True
        pErrorReason = "Unknown"
        printJsonResponse(pSuccess, pError, pErrorReason, processor_command, result)
        sys.exit(99)
    ################################################
    
if __name__ == "__main__":
    main()