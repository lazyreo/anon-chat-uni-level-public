from utils import email_utils


def test_domain_from_email_valid():
    assert email_utils.domain_from_email("Student@School.EDU") == "school.edu"


def test_domain_from_email_invalid():
    assert email_utils.domain_from_email("not-an-email") is None
    assert email_utils.domain_from_email("@school.edu") is None


def test_is_valid_format():
    assert email_utils.is_valid_format("a@b.edu") is True
    assert email_utils.is_valid_format("bad") is False
