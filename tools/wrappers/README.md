# Wrappers Directory

To prepare testing of a particular TOSCA processor

1. Copy wrapper_example.py to wrapper_<your_tool>.py
2. Modify wrapper_<your_tool>.py to call the processor to be tested and correctly interpret the results, see inline comments.
3. Copy wrapper_<your_tool>.py to wrapper.py
4. Optionally, to allow validation of your TOSCA processor on Github Codespaces, copy recursively .devcontainer/example to .devcontainer/<your_tool> and modify the enclosed devcontainer.json so that installs your tool.

Note that wrapper.py is included in .gitignore.
