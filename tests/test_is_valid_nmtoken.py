import pytest

from dtdgen import is_valid_name, is_valid_nmtoken


@pytest.mark.parametrize("test_input", [
    "NowIsTheTime",
    "Now2Is34The567Time",
    "Now.Is_The-Time:",
    "1",
    ".Now",
    "_Now",
    "-Now",
    ":Now",
])
def test_good(test_input):
    """These should all be valid"""
    assert is_valid_nmtoken(test_input)


@pytest.mark.parametrize("test_input", [
    "Now is the time",
    "Now;",
])
def test_bad(test_input):
    """These are all invalid"""
    assert not is_valid_nmtoken(test_input)


@pytest.mark.parametrize("name", [
    "ns:element", "_id", "élément", "编号", "\u200c", "\U00010000", "\U000effff",
])
def test_valid_names_are_nmtokens(name):
    assert is_valid_name(name)
    assert is_valid_nmtoken(name)


@pytest.mark.parametrize("char", [
    "0", "-", ".", "\u00b7", "\u0300", "\u036f", "\u203f", "\u2040",
])
def test_name_characters_that_cannot_start_a_name(char):
    assert not is_valid_name(char + "a")
    assert is_valid_name("a" + char)
    assert is_valid_nmtoken(char + "a")


@pytest.mark.parametrize("value", [
    "", "a\n", "a\u00a0b", "\u00d7", "a\u037e", "\u200b", "\ud800", "\U000f0000",
])
def test_invalid_names_and_nmtokens(value):
    assert not is_valid_nmtoken(value)
    assert not is_valid_name(value)
