from helloworld.hello import hello


def test_hello_default() -> None:
    assert hello() == "Hello, World!"


def test_hello_name() -> None:
    assert hello("Python") == "Hello, Python!"
