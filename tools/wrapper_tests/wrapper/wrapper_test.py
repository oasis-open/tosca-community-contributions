import os

def _find_wrapper():
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        candidate = os.path.join(d, 'tools/wrappers/wrapper.py')
        if os.path.isfile(candidate):
            return candidate
        d = os.path.dirname(d)
    # if not found return a empty string, but don't error 
    return ""


def test_wrapper_exists():
    wrapper_path = _find_wrapper()
    """Test that wrapper.py exists in the expected location"""
    assert os.path.isfile(wrapper_path), "wrapper.py file not found"
