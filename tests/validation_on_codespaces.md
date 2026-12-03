# Validation on GitHub Codespaces

A codespace runs the test suite in a container prepared for one TOSCA processor, so nothing needs
installing locally. Each processor has its own dev container configuration under
[`.devcontainer`](../.devcontainer):

- **`tosca-core`**: the [tosca-core](https://github.com/ubicity-corp/tosca-core) parser and
  validator, installed from PyPI.
- **`example`**: the example wrapper, a template for adding a processor of your own (see the
  [wrapper documentation](../tools/wrappers/README.md)).

## Set-up

1. On the repository's GitHub page, open **Code**, then **Codespaces**, then **New with options**.
2. Under **Dev container configuration**, choose the processor to test, for example
   **tosca-core validation check**, and create the codespace.
3. When the container has been created, it holds a virtual environment in `.venv` with pytest and
   the processor installed, and the processor's wrapper copied to `tools/wrappers/wrapper.py`.

## Running the tests

From the repository root, in the codespace's terminal:

```sh
pytest tests/tosca_2_0
```

or a single directory or test file, as described in [validation](validation.md). The tests also
appear in the editor's Testing view.
