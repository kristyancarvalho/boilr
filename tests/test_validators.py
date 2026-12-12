import pytest

from boilr.validators import commit_message_error, email_error, project_name_error


@pytest.mark.parametrize("name", ["boilr", "my-app_2", "a.b"])
def test_valid_project_names(name: str) -> None:
    assert project_name_error(name) is None


@pytest.mark.parametrize("name", ["", "..", "../x", "-x", "a b", "x.git", "a" * 101])
def test_invalid_project_names(name: str) -> None:
    assert project_name_error(name) is not None


@pytest.mark.parametrize("message", ["chore(repo): add readme", "feat(api): add login"])
def test_valid_commit_messages(message: str) -> None:
    assert commit_message_error(message) is None


@pytest.mark.parametrize("message", ["add readme", "chore: add readme", "typo(repo): x", "fix(a):"])
def test_invalid_commit_messages(message: str) -> None:
    assert commit_message_error(message) is not None


def test_email() -> None:
    assert email_error("a@b.com") is None
    assert email_error("a@b") is not None
